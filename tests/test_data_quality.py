"""
Unit tests for data quality contracts and schemas.
"""

import pytest
import pandas as pd
from src.quality.schemas import (
    SilverGWObsSchema, SilverMetSchema, SilverStationsSchema, SilverUrbanSchema, SchemaValidationError
)
from src.quality.dq_checker import DataQualityChecker

def test_silver_stations_schema():
    df = pd.read_csv("data/silver/stations.csv")
    assert SilverStationsSchema.validate(df) is True
    assert len(df) == 10

def test_silver_gw_obs_schema():
    df = pd.read_csv("data/silver/gw_obs.csv")
    assert SilverGWObsSchema.validate(df) is True
    assert (df["gw_depth_m_bgl"] >= 0).all()

def test_silver_met_schema():
    df = pd.read_csv("data/silver/met.csv")
    assert SilverMetSchema.validate(df) is True
    assert (df["rainfall_mm"] >= 0).all()

def test_station_scorecard():
    gw_df = pd.read_csv("data/silver/gw_obs.csv")
    scorecard = DataQualityChecker.calculate_station_scorecard(gw_df, "2012-01-01", "2026-10-01")
    assert len(scorecard) == 10
    assert (scorecard["quality_score"] >= 80.0).all()
