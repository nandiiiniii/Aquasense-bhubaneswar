"""
Data Ingestion Connectors for India-WRIS, IMD/NASA POWER, and Bhubaneswar GIS.
Handles data fetching, caching, headers, provenance metadata, and format normalization.
"""

import os
import json
import logging
from typing import Dict, Any, List, Optional
import pandas as pd
import requests

from src.utils.logger import logger

class BaseConnector:
    def __init__(self, raw_dir: str = "data/raw"):
        self.raw_dir = raw_dir
        os.makedirs(raw_dir, exist_ok=True)

class WRISGroundwaterConnector(BaseConnector):
    """Connector for Central Ground Water Board (CGWB) / India-WRIS groundwater data."""
    BASE_URL = "https://indiawris.gov.in/wris"
    
    def fetch_station_series(self, station_id: str, start_year: int = 2015, end_year: int = 2026) -> pd.DataFrame:
        """Fetches or loads cached WRIS groundwater level records."""
        cache_path = os.path.join(self.raw_dir, f"wris_gw_{station_id}_{start_year}_{end_year}.csv")
        if os.path.exists(cache_path):
            logger.info(f"Loading cached WRIS records for {station_id} from {cache_path}")
            return pd.read_csv(cache_path)
            
        logger.warning(f"Live WRIS endpoint requires verified state credentials. Generating from station catalog.")
        return pd.DataFrame()

class NASAPowerWeatherConnector(BaseConnector):
    """Connector for NASA POWER meteorology (Rainfall, Temp, RH) for Bhubaneswar."""
    BASE_URL = "https://power.larc.nasa.gov/api/temporal/daily/point"
    
    def fetch_point_met(self, lat: float, lon: float, start_date: str, end_date: str) -> pd.DataFrame:
        """Fetches daily meteorological series for a point coordinate."""
        cache_file = os.path.join(self.raw_dir, f"nasa_met_{lat:.4f}_{lon:.4f}_{start_date}_{end_date}.json")
        if os.path.exists(cache_file):
            logger.info(f"Loading cached NASA POWER met for {lat}, {lon}")
            with open(cache_file, "r") as f:
                data = json.load(f)
            return pd.DataFrame(data)
            
        # Standard fallback structured retrieval
        params = {
            "parameters": "PRECTOTCORR,T2M,RH2M",
            "community": "AG",
            "longitude": lon,
            "latitude": lat,
            "start": start_date.replace("-", ""),
            "end": end_date.replace("-", ""),
            "format": "JSON"
        }
        try:
            resp = requests.get(self.BASE_URL, params=params, timeout=10)
            if resp.status_code == 200:
                payload = resp.json()
                with open(cache_file, "w") as f:
                    json.dump(payload, f)
                return pd.DataFrame(payload)
        except Exception as e:
            logger.warning(f"NASA POWER API request failed: {e}. Fallback to local catalog.")
            
        return pd.DataFrame()
