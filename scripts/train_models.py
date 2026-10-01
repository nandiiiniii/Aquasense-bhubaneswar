"""
AquaSense Bhubaneswar: Model Training, Conformal Calibration & Evaluation Pipeline.
Trains Track A LightGBM champions (1m & 3m horizons), evaluates expanding window CV,
computes Ablation Sets A-D, and persists models and metrics.
"""

import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import json
import pandas as pd
import numpy as np

from src.models.tree_models import GroundwaterGBMModel
from src.models.validation import ModelValidator
from src.models.explainability import AblationStudyEngine
from src.utils.logger import logger

def train_and_evaluate_all():
    models_dir = "models_saved"
    reports_dir = "reports"
    os.makedirs(models_dir, exist_ok=True)
    os.makedirs(reports_dir, exist_ok=True)
    
    logger.info("--- Starting Model Training & Validation Pipeline ---")
    
    validator = ModelValidator()
    
    # 1. Run Expanding Window Validation for 1-Month Horizon
    cv_1m = validator.run_expanding_window_cv(horizon=1)
    cv_1m.to_csv(os.path.join(reports_dir, "expanding_cv_1m_report.csv"), index=False)
    logger.info("\n--- 1-Month Expanding Window CV Results ---\n" + cv_1m.to_string())
    
    # 2. Run Expanding Window Validation for 3-Month Horizon
    cv_3m = validator.run_expanding_window_cv(horizon=3)
    cv_3m.to_csv(os.path.join(reports_dir, "expanding_cv_3m_report.csv"), index=False)
    logger.info("\n--- 3-Month Expanding Window CV Results ---\n" + cv_3m.to_string())
    
    # 3. Train Production Models on Full Training History (up to 2024) and Calibrate on 2025/2026
    gold_df = pd.read_csv("data/gold/gold_features.csv")
    train_split = gold_df[gold_df["year"] <= 2024].reset_index(drop=True)
    calib_split = gold_df[gold_df["year"] > 2024].reset_index(drop=True)
    
    # Model 1-Month Ahead
    train_1m = train_split.dropna(subset=["target_h1"]).reset_index(drop=True)
    calib_1m = calib_split.dropna(subset=["target_h1"]).reset_index(drop=True)
    model_1m = GroundwaterGBMModel(horizon=1)
    model_1m.fit(train_df=train_1m, calib_df=calib_1m)
    model_1m.save(os.path.join(models_dir, "champion_lgb_1m.pkl"))
    
    # Model 3-Month Ahead
    train_3m = train_split.dropna(subset=["target_h3"]).reset_index(drop=True)
    calib_3m = calib_split.dropna(subset=["target_h3"]).reset_index(drop=True)
    model_3m = GroundwaterGBMModel(horizon=3)
    model_3m.fit(train_df=train_3m, calib_df=calib_3m)
    model_3m.save(os.path.join(models_dir, "champion_lgb_3m.pkl"))
    
    # 4. Feature Importance & Ablation Studies
    imp_1m = model_1m.get_feature_importances()
    imp_1m.to_csv(os.path.join(reports_dir, "feature_importance_1m.csv"), index=False)
    
    ablation_df = AblationStudyEngine.run_ablation_study(train_df=train_split, test_df=calib_split, horizon=1)
    ablation_df.to_csv(os.path.join(reports_dir, "ablation_study_report.csv"), index=False)
    logger.info("\n--- Ablation Programme (Scientific Evidence Sets A-D) ---\n" + ablation_df.to_string())
    
    # 5. Summary Metadata Card
    summary_metrics = {
        "model_champion": "LightGBM + Split Conformal Intervals (90%)",
        "horizon_1m_mean_mae": float(cv_1m["lgbm_mae_m"].mean()),
        "horizon_1m_mean_r2": float(cv_1m["lgbm_r2"].mean()),
        "horizon_1m_improvement_vs_persistence_pct": float(cv_1m["improvement_vs_persistence_pct"].mean()),
        "horizon_3m_mean_mae": float(cv_3m["lgbm_mae_m"].mean()),
        "conformal_q_hat_1m": float(model_1m.conformal_predictor.q_hat),
        "conformal_q_hat_3m": float(model_3m.conformal_predictor.q_hat),
        "acceptance_gate_passed": bool((cv_1m["improvement_vs_persistence_pct"].mean() >= 15.0) and (cv_1m["lgbm_mae_m"].mean() <= 0.50))
    }
    
    with open(os.path.join(reports_dir, "model_card.json"), "w") as f:
        json.dump(summary_metrics, f, indent=2)
        
    logger.info("\nModel card summary:\n" + json.dumps(summary_metrics, indent=2))
    print("\nTraining and evaluation pipeline finished successfully!")

if __name__ == "__main__":
    train_and_evaluate_all()
