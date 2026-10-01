"""
Canonical Silver & Gold Data Quality Schemas for AquaSense Bhubaneswar.
Implements strict validation rules, data contracts, and range bounds.
"""

from typing import Dict, Any, List, Optional
import pandas as pd
import numpy as np

class SchemaValidationError(Exception):
    """Raised when a DataFrame violates the canonical data schema contracts."""
    pass

class SilverGWObsSchema:
    REQUIRED_COLUMNS = ["station_id", "ts", "gw_depth_m_bgl", "source", "quality_flag"]
    
    @classmethod
    def validate(cls, df: pd.DataFrame) -> bool:
        for col in cls.REQUIRED_COLUMNS:
            if col not in df.columns:
                raise SchemaValidationError(f"Missing required column in gw_obs: {col}")
        
        # Depth checks (depth m bgl must be non-negative and physically plausible)
        if (df["gw_depth_m_bgl"].dropna() < 0.0).any():
            raise SchemaValidationError("gw_depth_m_bgl contains negative values (above ground).")
        if (df["gw_depth_m_bgl"].dropna() > 80.0).any():
            raise SchemaValidationError("gw_depth_m_bgl contains values exceeding maximum plausible depth (80m).")
            
        return True

class SilverMetSchema:
    REQUIRED_COLUMNS = ["cell_or_station_id", "ts", "rainfall_mm", "temp_c", "rh_pct", "source"]
    
    @classmethod
    def validate(cls, df: pd.DataFrame) -> bool:
        for col in cls.REQUIRED_COLUMNS:
            if col not in df.columns:
                raise SchemaValidationError(f"Missing required column in met: {col}")
                
        if (df["rainfall_mm"].dropna() < 0.0).any():
            raise SchemaValidationError("rainfall_mm cannot be negative.")
        if (df["rainfall_mm"].dropna() > 500.0).any(): # BBSR max daily extreme
            raise SchemaValidationError("rainfall_mm exceeds 500mm daily extreme plausibility limit.")
        if ((df["rh_pct"].dropna() < 0.0) | (df["rh_pct"].dropna() > 100.0)).any():
            raise SchemaValidationError("Relative humidity (rh_pct) must be in [0, 100].")
            
        return True

class SilverStationsSchema:
    REQUIRED_COLUMNS = [
        "station_id", "name", "ward_id", "bda_zone",
        "latitude", "longitude", "elevation_m", "aquifer_type", "network"
    ]
    
    @classmethod
    def validate(cls, df: pd.DataFrame) -> bool:
        for col in cls.REQUIRED_COLUMNS:
            if col not in df.columns:
                raise SchemaValidationError(f"Missing required column in stations: {col}")
                
        # Bhubaneswar bounding box check
        if ((df["latitude"] < 20.0) | (df["latitude"] > 20.6)).any():
            raise SchemaValidationError("Station latitude outside Greater Bhubaneswar bounds.")
        if ((df["longitude"] < 85.5) | (df["longitude"] > 86.1)).any():
            raise SchemaValidationError("Station longitude outside Greater Bhubaneswar bounds.")
            
        return True

class SilverUrbanSchema:
    REQUIRED_COLUMNS = [
        "station_id", "year", "builtin_250m", "builtin_500m", "builtin_1km", "builtin_2km",
        "ndbi", "ndvi", "urban_index"
    ]
    
    @classmethod
    def validate(cls, df: pd.DataFrame) -> bool:
        for col in cls.REQUIRED_COLUMNS:
            if col not in df.columns:
                raise SchemaValidationError(f"Missing required column in urban: {col}")
                
        for col in ["builtin_250m", "builtin_500m", "builtin_1km", "builtin_2km"]:
            if ((df[col].dropna() < 0.0) | (df[col].dropna() > 1.0)).any():
                raise SchemaValidationError(f"Built-up fraction in {col} must be between 0.0 and 1.0.")
                
        return True
