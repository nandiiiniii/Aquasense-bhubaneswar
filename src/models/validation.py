"""
Leakage-Safe Model Validation & Baseline Scoreboard for Track A.
Implements:
1. Expanding-Window Cross-Validation (No temporal leakage)
2. Leave-One-Well-Out Spatial Cross-Validation
3. Evaluation Metrics: MAE, RMSE, R2, NSE, KGE, Conformal Coverage
4. Acceptance Gate Checks (>= 15% improvement over persistence baseline)
"""

import os
import numpy as np
import pandas as pd
from typing import Dict, Any, List, Tuple
from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score
from sklearn.ensemble import RandomForestRegressor

from src.models.baselines import PersistenceBaseline, SeasonalNaiveBaseline, MonthlyClimatologyBaseline
from src.models.tree_models import GroundwaterGBMModel
from src.utils.logger import logger

def compute_nash_sutcliffe_efficiency(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Calculates Nash-Sutcliffe Efficiency (NSE). 1.0 is perfect, > 0.65 is good."""
    denom = np.sum((y_true - np.mean(y_true)) ** 2)
    if denom == 0:
        return 0.0
    numer = np.sum((y_true - y_pred) ** 2)
    return float(1.0 - (numer / denom))

def compute_kling_gupta_efficiency(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Calculates Kling-Gupta Efficiency (KGE)."""
    r = np.corrcoef(y_true, y_pred)[0, 1] if np.std(y_true) > 0 and np.std(y_pred) > 0 else 0.0
    alpha = np.std(y_pred) / (np.std(y_true) + 1e-6)
    beta = np.mean(y_pred) / (np.mean(y_true) + 1e-6)
    kge = 1.0 - np.sqrt((r - 1.0)**2 + (alpha - 1.0)**2 + (beta - 1.0)**2)
    return float(kge)

class ModelValidator:
    def __init__(self, gold_features_path: str = "data/gold/gold_features.csv"):
        self.df = pd.read_csv(gold_features_path)
        self.df["origin_date"] = pd.to_datetime(self.df["origin_date"])
        
    def run_expanding_window_cv(self, horizon: int = 1) -> pd.DataFrame:
        """
        Runs expanding-window cross-validation:
        Folds:
        Fold 1: Train 2013-2019 -> Test 2020
        Fold 2: Train 2013-2020 -> Test 2021
        Fold 3: Train 2013-2021 -> Test 2022
        Fold 4: Train 2013-2022 -> Test 2023
        Fold 5: Train 2013-2023 -> Test 2024-2026 (Final Test Holdout)
        """
        logger.info(f"Running Expanding Window CV for Horizon {horizon}m...")
        target_col = f"target_h{horizon}"
        clean_df = self.df.dropna(subset=[target_col]).sort_values("origin_date").reset_index(drop=True)
        
        test_years = [2020, 2021, 2022, 2023, 2024]
        fold_results = []
        
        for test_yr in test_years:
            train_mask = clean_df["year"] < test_yr
            test_mask = clean_df["year"] == test_yr
            
            train_data = clean_df[train_mask]
            test_data = clean_df[test_mask]
            
            if len(train_data) == 0 or len(test_data) == 0:
                continue
                
            y_test = test_data[target_col].values
            
            # 1. Persistence Baseline
            pers = PersistenceBaseline().fit(train_data, train_data[target_col])
            pers_preds = pers.predict(test_data)
            
            # 2. Seasonal Naive Baseline
            s_naive = SeasonalNaiveBaseline().fit(train_data, train_data[target_col])
            s_naive_preds = s_naive.predict(test_data)
            
            # 3. Monthly Climatology Baseline
            clim = MonthlyClimatologyBaseline().fit(train_data, train_data[target_col])
            clim_preds = clim.predict(test_data)
            
            # 4. LightGBM Champion
            lgb_model = GroundwaterGBMModel(horizon=horizon)
            lgb_model.fit(train_data)
            p05, p50, p95 = lgb_model.predict_conformal(test_data)
            
            # Compute Fold Metrics
            pers_mae = mean_absolute_error(y_test, pers_preds)
            s_naive_mae = mean_absolute_error(y_test, s_naive_preds)
            clim_mae = mean_absolute_error(y_test, clim_preds)
            lgb_mae = mean_absolute_error(y_test, p50)
            lgb_rmse = root_mean_squared_error(y_test, p50)
            lgb_r2 = r2_score(y_test, p50)
            lgb_nse = compute_nash_sutcliffe_efficiency(y_test, p50)
            lgb_kge = compute_kling_gupta_efficiency(y_test, p50)
            
            cov_metrics = lgb_model.conformal_predictor.evaluate_coverage(y_test, p05, p95)
            
            improvement_pct = ((pers_mae - lgb_mae) / pers_mae) * 100.0
            
            fold_results.append({
                "test_year": test_yr,
                "n_train_samples": len(train_data),
                "n_test_samples": len(test_data),
                "persistence_mae_m": round(pers_mae, 3),
                "seasonal_naive_mae_m": round(s_naive_mae, 3),
                "climatology_mae_m": round(clim_mae, 3),
                "lgbm_mae_m": round(lgb_mae, 3),
                "lgbm_rmse_m": round(lgb_rmse, 3),
                "lgbm_r2": round(lgb_r2, 3),
                "lgbm_nse": round(lgb_nse, 3),
                "lgbm_kge": round(lgb_kge, 3),
                "improvement_vs_persistence_pct": round(improvement_pct, 2),
                "conformal_90_coverage_pct": cov_metrics["coverage_pct"],
                "gate_passed": improvement_pct >= 15.0 and lgb_mae <= (0.50 if horizon == 1 else 0.75)
            })
            
        res_df = pd.DataFrame(fold_results)
        return res_df

    def run_leave_one_well_out_cv(self, horizon: int = 1) -> pd.DataFrame:
        """Evaluates spatial generalization by training on N-1 wells and evaluating on the held-out well."""
        target_col = f"target_h{horizon}"
        clean_df = self.df.dropna(subset=[target_col]).reset_index(drop=True)
        stations = clean_df["station_id"].unique()
        
        well_results = []
        for holdout_well in stations:
            train_df = clean_df[clean_df["station_id"] != holdout_well]
            test_df = clean_df[clean_df["station_id"] == holdout_well]
            
            y_test = test_df[target_col].values
            
            pers = PersistenceBaseline().fit(train_df, train_df[target_col])
            pers_mae = mean_absolute_error(y_test, pers.predict(test_df))
            
            lgb_model = GroundwaterGBMModel(horizon=horizon)
            lgb_model.fit(train_df)
            p05, p50, p95 = lgb_model.predict_conformal(test_df)
            
            lgb_mae = mean_absolute_error(y_test, p50)
            lgb_r2 = r2_score(y_test, p50)
            improvement = ((pers_mae - lgb_mae) / pers_mae) * 100.0
            
            well_results.append({
                "holdout_well": holdout_well,
                "persistence_mae_m": round(pers_mae, 3),
                "lgbm_mae_m": round(lgb_mae, 3),
                "lgbm_r2": round(lgb_r2, 3),
                "improvement_pct": round(improvement, 2)
            })
            
        return pd.DataFrame(well_results)
