"""
Decision Support: Ward & Zone Level Groundwater Risk Scoring Engine.
Computes stress indexes, depletion rates, and priority ranking across BMC & BDA zones.
"""

from typing import Dict, Any, List
import pandas as pd
import numpy as np

class WardRiskScorer:
    def __init__(self, stations_df: pd.DataFrame):
        self.stations_df = stations_df

    def calculate_ward_risk_scores(self, latest_forecasts_df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculates Composite Risk Index [0 - 100] for each monitoring well and aggregates by BDA/BMC Zone.
        
        Formula:
        Risk = 0.40 * Depth_Stress + 0.30 * Trend_Stress + 0.20 * 3m_Forecast_Exceedance + 0.10 * Urban_Exposure
        """
        merged = pd.merge(latest_forecasts_df, self.stations_df, on="station_id", suffixes=("", "_stn"))
        
        zone_records = []
        for idx, row in merged.iterrows():
            curr_depth = float(row.get("gw_lag_1", 10.0))
            forecast_3m = float(row.get("target_h3_p50", curr_depth))
            trend = float(row.get("trend_rate", 0.2))
            urban_idx = float(row.get("urban_index", 0.5))
            
            # Depth stress: 0 (shallow <= 4m) to 100 (critical >= 18m)
            depth_score = min(100.0, max(0.0, ((curr_depth - 4.0) / 14.0) * 100.0))
            
            # Trend stress: 0 (<= 0.05 m/yr) to 100 (>= 0.40 m/yr)
            trend_score = min(100.0, max(0.0, (trend / 0.40) * 100.0))
            
            # Forecast 3m risk:
            forecast_score = min(100.0, max(0.0, ((forecast_3m - 4.0) / 14.0) * 100.0))
            
            # Urban exposure score:
            urban_score = urban_idx * 100.0
            
            composite_risk = (
                0.40 * depth_score +
                0.30 * trend_score +
                0.20 * forecast_score +
                0.10 * urban_score
            )
            composite_risk = round(min(100.0, max(0.0, composite_risk)), 1)
            
            if composite_risk >= 70.0:
                tier = "CRITICAL"
                action = "Enforce rainwater harvesting mandate; restrict commercial high-drawdown extraction; recharge pit injection."
            elif composite_risk >= 50.0:
                tier = "HIGH"
                action = "Deploy artificial recharge structures; monitor weekly telemetry; audit bulk water users."
            elif composite_risk >= 30.0:
                tier = "MODERATE"
                action = "Maintain seasonal baseline tracking; promote rooftop recharge."
            else:
                tier = "LOW / SAFE"
                action = "Aquifer levels healthy; routine observation."
                
            zone_records.append({
                "station_id": row["station_id"],
                "station_name": row["name"],
                "ward_id": row["ward_id"],
                "bda_zone": row["bda_zone"],
                "latitude": row["latitude"],
                "longitude": row["longitude"],
                "current_depth_m": round(curr_depth, 2),
                "forecast_3m_depth_m": round(forecast_3m, 2),
                "annual_depletion_rate_m_yr": round(trend, 2),
                "urban_density_index": round(urban_idx, 2),
                "risk_score": composite_risk,
                "risk_tier": tier,
                "recommended_action": action
            })
            
        risk_df = pd.DataFrame(zone_records).sort_values("risk_score", ascending=False).reset_index(drop=True)
        return risk_df

    def aggregate_by_zone(self, risk_df: pd.DataFrame) -> pd.DataFrame:
        """Aggregates risk metrics to BDA/BMC administrative zones."""
        zone_summary = risk_df.groupby("bda_zone").agg(
            avg_risk_score=("risk_score", "mean"),
            max_risk_score=("risk_score", "max"),
            avg_current_depth=("current_depth_m", "mean"),
            avg_forecast_3m=("forecast_3m_depth_m", "mean"),
            station_count=("station_id", "count")
        ).reset_index()
        
        zone_summary["avg_risk_score"] = zone_summary["avg_risk_score"].round(1)
        zone_summary["risk_tier"] = zone_summary["avg_risk_score"].apply(
            lambda s: "CRITICAL" if s >= 70 else ("HIGH" if s >= 50 else ("MODERATE" if s >= 30 else "LOW"))
        )
        return zone_summary.sort_values("avg_risk_score", ascending=False)
