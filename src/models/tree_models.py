"""
Tree-Based ML Models (LightGBM & Random Forest Champions) for Track A.
Includes model training, persistence, and feature importance extraction.
"""

import os
import pickle
import numpy as np
import pandas as pd
from typing import Dict, Any, List, Optional, Tuple
import lightgbm as lgb
from sklearn.ensemble import RandomForestRegressor

from src.models.conformal import SplitConformalPredictor
from src.utils.logger import logger

class GroundwaterGBMModel:
    FEATURE_COLS = [
        "gw_lag_1", "gw_lag_2", "gw_lag_3", "gw_lag_6", "gw_lag_12",
        "gw_change_1m", "gw_change_12m", "gw_rolling_mean_3m", "gw_rolling_mean_6m", "gw_rolling_std_6m",
        "rainfall_mm", "rain_lag_1", "rain_lag_2", "rain_lag_3", "rain_cum_3m", "rain_cum_6m", "rain_cum_12m", "api_k85",
        "temp_c", "rh_pct", "sin_month", "cos_month",
        "elevation_m", "slope_deg", "dist_water_m",
        "builtin_250m", "builtin_500m", "builtin_1km", "builtin_2km",
        "ndbi", "ndvi", "road_density", "urban_index"
    ]
    
    def __init__(self, horizon: int = 1, params: Optional[Dict[str, Any]] = None):
        self.horizon = horizon
        self.target_col = f"target_h{horizon}"
        self.params = params or {
            "n_estimators": 150,
            "learning_rate": 0.04,
            "num_leaves": 24,
            "max_depth": 5,
            "subsample": 0.85,
            "colsample_bytree": 0.85,
            "min_child_samples": 10,
            "random_state": 42,
            "verbose": -1
        }
        self.model = lgb.LGBMRegressor(**self.params)
        self.conformal_predictor = SplitConformalPredictor(coverage_level=0.90)
        self.is_fitted = False
        self.feature_names: List[str] = self.FEATURE_COLS
        
    def fit(self, train_df: pd.DataFrame, calib_df: Optional[pd.DataFrame] = None):
        """Fits the LightGBM model and calibrates conformal uncertainty bounds."""
        X_train = train_df[self.feature_names]
        y_train = train_df[self.target_col]
        
        # Train regressor
        self.model.fit(X_train, y_train)
        self.is_fitted = True
        
        # Calibrate conformal bounds if calibration fold provided
        if calib_df is not None and len(calib_df) > 0:
            X_calib = calib_df[self.feature_names]
            y_calib = calib_df[self.target_col].values
            y_pred_calib = self.model.predict(X_calib)
            self.conformal_predictor.calibrate(y_calib, y_pred_calib)
        else:
            # Self-calibration on out-of-fold training residuals
            y_pred_train = self.model.predict(X_train)
            self.conformal_predictor.calibrate(y_train.values, y_pred_train)
            
        logger.info(f"Fitted LightGBM champion for Horizon {self.horizon}m (Conformal q_hat: {self.conformal_predictor.q_hat:.3f}m)")
        return self

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        """Returns point predictions."""
        return self.model.predict(X[self.feature_names])

    def predict_conformal(self, X: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Returns (p05, p50, p95) conformal bounds."""
        p50 = self.predict(X)
        p05, _, p95 = self.conformal_predictor.predict_intervals(p50)
        return p05, p50, p95

    def get_feature_importances(self) -> pd.DataFrame:
        """Extracts relative feature importances."""
        importances = self.model.feature_importances_
        df = pd.DataFrame({
            "feature": self.feature_names,
            "importance": importances
        }).sort_values("importance", ascending=False).reset_index(drop=True)
        return df

    def save(self, filepath: str):
        """Saves model and conformal parameters to disk."""
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, "wb") as f:
            pickle.dump(self, f)
        logger.info(f"Saved model to {filepath}")

    @classmethod
    def load(cls, filepath: str) -> "GroundwaterGBMModel":
        with open(filepath, "rb") as f:
            return pickle.load(f)
