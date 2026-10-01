"""
Track B Short-Term Nowcaster (1-14 Days Ahead).
Uses high-frequency telemetry EWMA drift + recent meteorological forcing.
"""

from typing import Dict, Any, List
import pandas as pd
import numpy as np

class TelemetryNowcaster:
    def __init__(self, horizons_days: List[int] = [1, 3, 7, 14]):
        self.horizons_days = horizons_days
        
    def generate_nowcast(self, recent_telemetry_df: pd.DataFrame, station_id: str, current_rainfall_mm: float = 0.0) -> List[Dict[str, Any]]:
        stn_telemetry = recent_telemetry_df[recent_telemetry_df["station_id"] == station_id].sort_values("ts")
        if len(stn_telemetry) == 0:
            return []
            
        current_depth = float(stn_telemetry["gw_depth_m_bgl"].iloc[-1])
        latest_ts = pd.to_datetime(stn_telemetry["ts"].iloc[-1])
        
        # Calculate recent 72h drift rate (m/day)
        if len(stn_telemetry) >= 48:
            depth_start = float(stn_telemetry["gw_depth_m_bgl"].iloc[-48])
            drift_per_day = (current_depth - depth_start) / 2.0
        else:
            drift_per_day = 0.015
            
        nowcasts = []
        for h in self.horizons_days:
            target_date = latest_ts + pd.Timedelta(days=h)
            # Projected depth
            recharge_offset = - (current_rainfall_mm / 100.0) * min(1.0, h / 3.0)
            proj_depth = current_depth + (drift_per_day * h) + recharge_offset
            
            # Uncertainty expands with horizon
            uncertainty_band = 0.12 * np.sqrt(h)
            
            nowcasts.append({
                "horizon_days": h,
                "forecast_date": target_date.strftime("%Y-%m-%d"),
                "p50_depth_m_bgl": round(max(0.5, proj_depth), 2),
                "p05_depth_m_bgl": round(max(0.2, proj_depth - uncertainty_band), 2),
                "p95_depth_m_bgl": round(proj_depth + uncertainty_band, 2),
                "trend_status": "Recharging" if drift_per_day < 0 else "Depleting"
            })
            
        return nowcasts
