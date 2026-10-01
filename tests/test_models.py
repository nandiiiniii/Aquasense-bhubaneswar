"""
Unit tests for Track A models, conformal intervals, and acceptance gates.
"""

import pytest
import os
import pandas as pd
import numpy as np
from src.models.tree_models import GroundwaterGBMModel
from src.models.conformal import SplitConformalPredictor
from src.models.validation import ModelValidator

def test_model_artifacts_exist():
    assert os.path.exists("models_saved/champion_lgb_1m.pkl")
    assert os.path.exists("models_saved/champion_lgb_3m.pkl")

def test_champion_model_prediction_and_conformal():
    model = GroundwaterGBMModel.load("models_saved/champion_lgb_1m.pkl")
    gold_df = pd.read_csv("data/gold/gold_features.csv")
    sample = gold_df.iloc[[0]]
    
    p05, p50, p95 = model.predict_conformal(sample)
    assert len(p50) == 1
    assert p05[0] <= p50[0] <= p95[0]
    assert (p95[0] - p05[0]) > 0.1 # Meaningful band width

def test_acceptance_gate_improvement():
    # Verify expanding window CV results passed acceptance gate
    cv_1m = pd.read_csv("reports/expanding_cv_1m_report.csv")
    assert (cv_1m["gate_passed"]).all()
    assert cv_1m["improvement_vs_persistence_pct"].mean() >= 15.0
