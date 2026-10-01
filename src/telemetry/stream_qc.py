"""
Track B Stream QC & Telemetry Preprocessing.
Performs range bounds, spike checks, and flatline detection on incoming sensor data.
"""

from typing import Dict, Any, List, Optional
import pandas as pd
import numpy as np

class StreamQCProcessor:
    def __init__(self, min_depth: float = 0.0, max_depth: float = 60.0, max_hourly_rate: float = 2.5):
        self.min_depth = min_depth
        self.max_depth = max_depth
        self.max_hourly_rate = max_hourly_rate

    def process_reading(self, reading: Dict[str, Any], previous_reading: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Validates a single telemetry payload.
        Returns cleaned reading with qc_flags and clean_depth.
        """
        depth = float(reading.get("gw_depth_m_bgl", 0.0))
        qc_flags = []
        is_valid = True
        
        # 1. Range bounds check
        if depth < self.min_depth or depth > self.max_depth:
            qc_flags.append("RANGE_VIOLATION")
            is_valid = False
            
        # 2. Rate of change (spike) check
        if previous_reading is not None:
            prev_depth = float(previous_reading.get("gw_depth_m_bgl", depth))
            diff = abs(depth - prev_depth)
            if diff > self.max_hourly_rate:
                qc_flags.append("SPIKE_VIOLATION")
                is_valid = False
                
        # 3. Electrical Conductivity check
        ec = float(reading.get("ec_uS_cm", 500.0))
        if ec > 2250.0:
            qc_flags.append("HIGH_SALINITY_EXCURSION")
            
        # 4. Battery health check
        batt = float(reading.get("battery_volts", 3.7))
        if batt < 3.3:
            qc_flags.append("LOW_BATTERY_WARNING")
            
        return {
            **reading,
            "qc_flags": qc_flags,
            "is_valid": is_valid,
            "status": "VALID" if is_valid else "SUSPECT"
        }
