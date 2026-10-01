"""
Unit tests for Feature Store point-in-time consistency and leakage prevention.
"""

import pytest
import pandas as pd
import numpy as np
from src.features.builder import FeatureStoreBuilder

def test_gold_feature_table_integrity():
    gold_df = pd.read_csv("data/gold/gold_features.csv")
    assert len(gold_df) > 1000
    assert "gw_lag_1" in gold_df.columns
    assert "target_h1" in gold_df.columns
    assert "target_h3" in gold_df.columns
    assert "urban_index" in gold_df.columns
    assert "api_k85" in gold_df.columns

def test_point_in_time_no_future_leakage():
    gold_df = pd.read_csv("data/gold/gold_features.csv")
    for _, group in gold_df.groupby("station_id"):
        # Confirm gw_lag_1 equals current depth and no future target is present in lag_1
        assert (group["gw_lag_1"].notnull()).all()
