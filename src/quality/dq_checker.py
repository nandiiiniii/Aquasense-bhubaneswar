"""
Data Quality Checker and Scorecard Generator for AquaSense Bhubaneswar.
Evaluates completeness, latency, flatline, spike anomalies, and quality scorecards.
"""

from typing import Dict, Any, List
import pandas as pd
import numpy as np

class DataQualityChecker:
    @staticmethod
    def calculate_station_scorecard(gw_df: pd.DataFrame, expected_start: str, expected_end: str, freq: str = "MS") -> pd.DataFrame:
        """Calculates completeness, missing rate, outlier count, and overall quality score per station."""
        expected_range = pd.date_range(start=expected_start, end=expected_end, freq=freq)
        total_expected_slots = len(expected_range)
        
        scorecards = []
        gw_df["ts"] = pd.to_datetime(gw_df["ts"])
        
        for station_id, group in gw_df.groupby("station_id"):
            observed_count = group["gw_depth_m_bgl"].notna().sum()
            completeness = min(1.0, observed_count / max(1, total_expected_slots))
            
            # First-differences spike check
            sorted_group = group.sort_values("ts")
            diffs = sorted_group["gw_depth_m_bgl"].diff().abs()
            mad = diffs.median() if len(diffs) > 0 else 0.5
            outliers = (diffs > (3.5 * max(mad, 0.2))).sum()
            
            # Latency from latest timestamp
            latest_ts = sorted_group["ts"].max()
            
            # Composite quality score [0, 100]
            quality_score = max(0.0, min(100.0, (completeness * 80.0) - (outliers * 3.0) + 20.0))
            
            scorecards.append({
                "station_id": station_id,
                "observed_records": int(observed_count),
                "expected_records": int(total_expected_slots),
                "completeness_pct": round(completeness * 100.0, 2),
                "outlier_count": int(outliers),
                "latest_reading": str(latest_ts),
                "quality_score": round(quality_score, 1),
                "quality_tier": "A (Excellent)" if quality_score >= 80 else ("B (Good)" if quality_score >= 60 else "C (Needs Review)")
            })
            
        return pd.DataFrame(scorecards)

    @staticmethod
    def detect_streaming_anomalies(stream_df: pd.DataFrame) -> pd.DataFrame:
        """Performs range, spike, and flatline checks on high-frequency Track B telemetry."""
        df = stream_df.copy()
        df["ts"] = pd.to_datetime(df["ts"])
        df = df.sort_values(["station_id", "ts"])
        
        df["is_range_violation"] = (df["gw_depth_m_bgl"] < 0.0) | (df["gw_depth_m_bgl"] > 60.0)
        
        # Hourly delta spike check (> 2.5m/hr)
        df["hourly_delta"] = df.groupby("station_id")["gw_depth_m_bgl"].diff()
        df["is_spike"] = df["hourly_delta"].abs() > 2.5
        
        # Flatline check (identical value for >= 24 consecutive hours)
        df["val_change"] = (df["hourly_delta"] != 0).astype(int)
        df["flatline_group"] = df.groupby("station_id")["val_change"].cumsum()
        flatline_counts = df.groupby(["station_id", "flatline_group"])["ts"].transform("count")
        df["is_flatline"] = flatline_counts >= 24
        
        df["qc_flag"] = "GOOD"
        df.loc[df["is_range_violation"], "qc_flag"] = "BAD_RANGE"
        df.loc[df["is_spike"], "qc_flag"] = "BAD_SPIKE"
        df.loc[df["is_flatline"], "qc_flag"] = "SUSPECT_FLATLINE"
        
        return df
