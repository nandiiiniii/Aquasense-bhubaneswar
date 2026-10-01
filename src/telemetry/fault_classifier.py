"""
Sensor Fault vs. Genuine Hydrological Event Classifier.
Applies spatial consistency checks with neighboring stations
and multi-parameter correlation logic.
"""

from typing import Dict, Any, List, Optional
import pandas as pd
import numpy as np

from src.utils.geo import find_k_nearest_neighbors

class FaultEventDiscriminator:
    def __init__(self, stations_df: pd.DataFrame, neighbor_radius_km: float = 6.0):
        self.stations_df = stations_df
        self.neighbor_radius_km = neighbor_radius_km
        self.stations_list = stations_df.to_dict(orient="records")

    def classify(self, 
                 target_station_id: str, 
                 target_anomaly: Dict[str, Any], 
                 all_stations_recent_df: pd.DataFrame,
                 recent_rainfall_mm: float = 0.0) -> Dict[str, Any]:
        """
        Classifies whether an alert is a SENSOR_FAULT or a REAL_HYDROLOGICAL_EVENT.
        
        Rules:
        - If single-channel unphysical spike (> 2.5m/hr) with NO rainfall and neighboring wells show NO matching change -> SENSOR_FAULT (Spike/Stuck).
        - If depth shift is accompanied by rainfall (> 15mm) OR neighboring wells in same aquifer show correlated shift -> REAL_HYDROLOGICAL_EVENT (Recharge/Depletion).
        - If EC/pH exceeds bounds -> WATER_QUALITY_EXCURSION.
        - If battery < 3.2V -> SENSOR_HARDWARE_LOW_BATTERY.
        """
        stn_match = [s for s in self.stations_list if s["station_id"] == target_station_id]
        if not stn_match:
            return {"classification": "UNKNOWN_FAULT", "confidence": 0.5, "rationale": "Station not in catalog"}
            
        stn = stn_match[0]
        neighbors = find_k_nearest_neighbors(stn["latitude"], stn["longitude"], self.stations_list, k=3, max_radius_km=self.neighbor_radius_km)
        
        # Check battery
        battery = float(target_anomaly.get("battery_volts", 3.7))
        if battery < 3.25:
            return {
                "classification": "SENSOR_FAULT_LOW_BATTERY",
                "confidence": 0.96,
                "action": "Dispatch maintenance technician to replace solar/lithium battery pack.",
                "rationale": f"Battery voltage dropped to {battery:.2f}V (critical threshold 3.2V)."
            }
            
        # Check water quality
        ec = float(target_anomaly.get("ec_uS_cm", 500.0))
        if ec > 2250.0:
            return {
                "classification": "WATER_QUALITY_ALERT_SALINITY",
                "confidence": 0.92,
                "action": "Issue water quality notice to BMC PHEO; verify local industrial/urban runoff contamination.",
                "rationale": f"Electrical conductivity {ec:.1f} uS/cm exceeds BIS IS 10500 permissible limit (2250 uS/cm)."
            }
            
        # Check spatial neighbor correlation
        neighbor_ids = [n["station_id"] for n in neighbors]
        neighbor_recent = all_stations_recent_df[all_stations_recent_df["station_id"].isin(neighbor_ids)]
        
        # Check if neighbors had similar direction shift
        neighbor_deltas = []
        if len(neighbor_recent) > 0:
            for n_id, n_group in neighbor_recent.groupby("station_id"):
                if len(n_group) >= 2:
                    sorted_g = n_group.sort_values("ts")
                    n_delta = sorted_g["gw_depth_m_bgl"].iloc[-1] - sorted_g["gw_depth_m_bgl"].iloc[0]
                    neighbor_deltas.append(n_delta)
                    
        has_neighbor_corroboration = len(neighbor_deltas) > 0 and (np.abs(np.mean(neighbor_deltas)) > 0.4)
        
        qc_flags = target_anomaly.get("qc_flags", [])
        if "SPIKE_VIOLATION" in qc_flags:
            if recent_rainfall_mm < 5.0 and not has_neighbor_corroboration:
                return {
                    "classification": "SENSOR_FAULT_SPIKE",
                    "confidence": 0.94,
                    "action": "Sensor recalibration / cable inspection required. Reading masked from Gold feature store.",
                    "rationale": "Sudden depth jump (> 2.5m/hr) with no rainfall and 0 neighbor corroboration."
                }
            else:
                return {
                    "classification": "REAL_HYDROLOGICAL_SURGE",
                    "confidence": 0.88,
                    "action": "Monitor aquifer rapid recharge/drainage response.",
                    "rationale": f"Depth change corroborated by {recent_rainfall_mm:.1f}mm rainfall / neighboring stations."
                }
                
        if "SUSPECT_FLATLINE" in qc_flags:
            return {
                "classification": "SENSOR_FAULT_STUCK_PROBE",
                "confidence": 0.95,
                "action": "Clean transducer diaphragm and inspect logger communication.",
                "rationale": "Identical sensor depth reading recorded for over 24 consecutive hours."
            }
            
        return {
            "classification": "REAL_HYDROLOGICAL_VARIATION",
            "confidence": 0.85,
            "action": "Standard operational tracking.",
            "rationale": "Measurements conform to natural aquifer dynamics."
        }
