"""
Baseline Forecast Models for Track A:
1. Persistence (y_{t+h} = y_t)
2. Seasonal Naive (y_{t+h} = y_{t+h-12})
3. Climatology / Monthly Mean
4. SARIMAX Statistical Baseline
"""

import numpy as np
import pandas as pd
from typing import Dict, Any, Optional

class PersistenceBaseline:
    """Predicts future depth as the latest observed depth at origin t."""
    def fit(self, X: pd.DataFrame, y: pd.Series):
        return self
        
    def predict(self, X: pd.DataFrame) -> np.ndarray:
        return X["gw_lag_1"].values

class SeasonalNaiveBaseline:
    """Predicts future depth as the observed depth in the same calendar month 12 months prior."""
    def fit(self, X: pd.DataFrame, y: pd.Series):
        return self
        
    def predict(self, X: pd.DataFrame) -> np.ndarray:
        if "gw_lag_12" in X.columns:
            return X["gw_lag_12"].fillna(X["gw_lag_1"]).values
        return X["gw_lag_1"].values

class MonthlyClimatologyBaseline:
    """Predicts monthly mean depth computed from historical training data per station and month."""
    def __init__(self):
        self.climatology_map: Dict[str, Dict[int, float]] = {}
        
    def fit(self, X: pd.DataFrame, y: pd.Series):
        df = X.copy()
        df["target"] = y
        for (stn, m), group in df.groupby(["station_id", "month"]):
            if stn not in self.climatology_map:
                self.climatology_map[stn] = {}
            self.climatology_map[stn][m] = group["target"].mean()
        return self
        
    def predict(self, X: pd.DataFrame) -> np.ndarray:
        preds = []
        for _, row in X.iterrows():
            stn = row["station_id"]
            m = row["month"]
            if stn in self.climatology_map and m in self.climatology_map[stn]:
                preds.append(self.climatology_map[stn][m])
            else:
                preds.append(row["gw_lag_1"])
        return np.array(preds)
