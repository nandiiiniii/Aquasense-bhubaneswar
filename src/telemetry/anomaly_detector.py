"""
3-Tier Anomaly Detection Engine for AquaSense Bhubaneswar:
- Tier 1: Deterministic Physical Bounds & Plausibility
- Tier 2: CUSUM / Statistical Shift Detection
- Tier 3: Multivariate Isolation Forest
"""

import numpy as np
import pandas as pd
from typing import Dict, Any, List, Tuple
from sklearn.ensemble import IsolationForest

class MultiTierAnomalyDetector:
    def __init__(self, cusum_threshold: float = 4.0, cusum_drift: float = 0.5):
        self.cusum_threshold = cusum_threshold
        self.cusum_drift = cusum_drift
        self.iso_forest = IsolationForest(contamination=0.03, random_state=42)
        self.is_iso_fitted = False
        
    def fit_isolation_forest(self, historical_df: pd.DataFrame):
        """Fits multivariate Isolation Forest on normal baseline telemetry features."""
        features = historical_df[["gw_depth_m_bgl", "water_temp_c", "ec_uS_cm", "ph"]].dropna()
        if len(features) > 50:
            self.iso_forest.fit(features)
            self.is_iso_fitted = True

    def evaluate_cusum(self, series: np.ndarray) -> np.ndarray:
        """Calculates Two-Sided CUSUM anomaly indicator."""
        n = len(series)
        if n < 5:
            return np.zeros(n, dtype=bool)
            
        mean_val = np.mean(series[:min(24, n)])
        std_val = max(0.05, np.std(series[:min(24, n)]))
        
        s_pos = 0.0
        s_neg = 0.0
        anomalies = np.zeros(n, dtype=bool)
        
        for i in range(n):
            z = (series[i] - mean_val) / std_val
            s_pos = max(0.0, s_pos + z - self.cusum_drift)
            s_neg = max(0.0, s_neg - z - self.cusum_drift)
            
            if s_pos > self.cusum_threshold or s_neg > self.cusum_threshold:
                anomalies[i] = True
                s_pos = 0.0
                s_neg = 0.0
                
        return anomalies

    def analyze_stream_window(self, window_df: pd.DataFrame) -> pd.DataFrame:
        """Evaluates all 3 tiers across a rolling window of recent telemetry."""
        df = window_df.copy()
        df["ts"] = pd.to_datetime(df["ts"])
        df = df.sort_values("ts").reset_index(drop=True)
        
        # Tier 1: Deterministic Physics
        df["tier1_physical_anomaly"] = (
            (df["gw_depth_m_bgl"] < 0.0) |
            (df["gw_depth_m_bgl"] > 60.0) |
            (df["gw_depth_m_bgl"].diff().abs() > 2.5) |
            (df["battery_volts"] < 3.2)
        )
        
        # Tier 2: CUSUM Statistical Shift
        depths = df["gw_depth_m_bgl"].values
        df["tier2_cusum_anomaly"] = self.evaluate_cusum(depths)
        
        # Tier 3: Multivariate Isolation Forest
        if not self.is_iso_fitted:
            self.fit_isolation_forest(df)
            
        feature_cols = ["gw_depth_m_bgl", "water_temp_c", "ec_uS_cm", "ph"]
        if self.is_iso_fitted:
            preds = self.iso_forest.predict(df[feature_cols].fillna(0.0))
            df["tier3_ml_anomaly"] = preds == -1
        else:
            df["tier3_ml_anomaly"] = False
            
        # Composite score
        df["anomaly_detected"] = df["tier1_physical_anomaly"] | df["tier2_cusum_anomaly"] | df["tier3_ml_anomaly"]
        return df
