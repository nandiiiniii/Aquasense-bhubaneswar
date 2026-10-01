"""
Unit tests for Track B stream QC, anomaly detector, and fault discriminator.
"""

import pytest
import pandas as pd
from src.telemetry.stream_qc import StreamQCProcessor
from src.telemetry.anomaly_detector import MultiTierAnomalyDetector
from src.telemetry.fault_classifier import FaultEventDiscriminator

def test_stream_qc_spike_detection():
    qc = StreamQCProcessor()
    prev = {"gw_depth_m_bgl": 10.0}
    curr = {"gw_depth_m_bgl": 14.8} # 4.8m jump > 2.5m/hr
    res = qc.process_reading(curr, prev)
    assert res["is_valid"] is False
    assert "SPIKE_VIOLATION" in res["qc_flags"]

def test_fault_event_discriminator():
    stations_df = pd.read_csv("data/silver/stations.csv")
    discriminator = FaultEventDiscriminator(stations_df)
    
    anomaly_spike = {
        "gw_depth_m_bgl": 14.8,
        "battery_volts": 3.8,
        "ec_uS_cm": 600.0,
        "qc_flags": ["SPIKE_VIOLATION"]
    }
    
    recent_all = pd.DataFrame([
        {"station_id": "BBSR_001", "ts": "2026-09-10 13:00:00", "gw_depth_m_bgl": 12.0},
        {"station_id": "BBSR_001", "ts": "2026-09-10 14:00:00", "gw_depth_m_bgl": 12.02}
    ])
    
    cls_res = discriminator.classify("BBSR_002", anomaly_spike, recent_all, recent_rainfall_mm=0.0)
    assert cls_res["classification"] == "SENSOR_FAULT_SPIKE"
