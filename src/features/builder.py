"""
Leakage-Safe Feature Store Builder for Track A Monthly Forecasting.
Constructs Gold feature tables with strict point-in-time alignment,
lag transformations, Antecedent Precipitation Index (API), and urban embeddings.
"""

import os
import math
import pandas as pd
import numpy as np
from typing import Tuple, List, Dict, Any

from src.utils.logger import logger

class FeatureStoreBuilder:
    def __init__(self, data_dir: str = "data"):
        self.silver_dir = os.path.join(data_dir, "silver")
        self.gold_dir = os.path.join(data_dir, "gold")
        os.makedirs(self.gold_dir, exist_ok=True)
        
    def load_silver_tables(self) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """Loads canonical silver tables."""
        gw_df = pd.read_csv(os.path.join(self.silver_dir, "gw_obs.csv"))
        met_df = pd.read_csv(os.path.join(self.silver_dir, "met.csv"))
        stations_df = pd.read_csv(os.path.join(self.silver_dir, "stations.csv"))
        urban_df = pd.read_csv(os.path.join(self.silver_dir, "urban.csv"))
        
        gw_df["ts"] = pd.to_datetime(gw_df["ts"])
        met_df["ts"] = pd.to_datetime(met_df["ts"])
        return gw_df, met_df, stations_df, urban_df

    def compute_antecedent_precipitation_index(self, rain_series: pd.Series, k: float = 0.85) -> pd.Series:
        """Calculates Antecedent Precipitation Index (API_t = P_t + k * API_{t-1})."""
        api_values = np.zeros(len(rain_series))
        p = rain_series.values
        current_api = 0.0
        for i in range(len(p)):
            current_api = p[i] + (k * current_api)
            api_values[i] = current_api
        return pd.Series(api_values, index=rain_series.index)

    def build_gold_feature_table(self, k_api: float = 0.85) -> pd.DataFrame:
        """
        Builds the canonical Gold Feature matrix.
        Grain: (station_id, forecast_origin_date) containing strictly information <= origin.
        """
        logger.info("Building Gold point-in-time feature store...")
        gw_df, met_df, stations_df, urban_df = self.load_silver_tables()
        
        # Sort and clean meteorology series
        met_sorted = met_df.sort_values("ts").drop_duplicates(subset=["ts"]).set_index("ts")
        met_sorted["api_k85"] = self.compute_antecedent_precipitation_index(met_sorted["rainfall_mm"], k=k_api)
        
        # Meteorology lag features
        for lag in [1, 2, 3, 6, 12]:
            met_sorted[f"rain_lag_{lag}"] = met_sorted["rainfall_mm"].shift(lag)
        for w in [3, 6, 12]:
            met_sorted[f"rain_cum_{w}m"] = met_sorted["rainfall_mm"].rolling(w).sum()
        met_sorted["temp_lag_1"] = met_sorted["temp_c"].shift(1)
        met_sorted["rh_lag_1"] = met_sorted["rh_pct"].shift(1)

        gold_rows = []
        
        for stn_id, stn_gw in gw_df.groupby("station_id"):
            stn_gw = stn_gw.sort_values("ts").reset_index(drop=True)
            
            # Static metadata for this station
            stn_meta = stations_df[stations_df["station_id"] == stn_id].iloc[0]
            stn_urban = urban_df[urban_df["station_id"] == stn_id]
            
            # Groundwater depth lag features (Point-in-time strictly <= t)
            stn_gw["gw_lag_1"] = stn_gw["gw_depth_m_bgl"].shift(0) # Current observed at origin t
            stn_gw["gw_lag_2"] = stn_gw["gw_depth_m_bgl"].shift(1) # Observation at t-1
            stn_gw["gw_lag_3"] = stn_gw["gw_depth_m_bgl"].shift(2)
            stn_gw["gw_lag_6"] = stn_gw["gw_depth_m_bgl"].shift(5)
            stn_gw["gw_lag_12"] = stn_gw["gw_depth_m_bgl"].shift(11)
            
            stn_gw["gw_change_1m"] = stn_gw["gw_lag_1"] - stn_gw["gw_lag_2"]
            stn_gw["gw_change_12m"] = stn_gw["gw_lag_1"] - stn_gw["gw_lag_12"]
            stn_gw["gw_rolling_mean_3m"] = stn_gw["gw_lag_1"].rolling(3).mean()
            stn_gw["gw_rolling_mean_6m"] = stn_gw["gw_lag_1"].rolling(6).mean()
            stn_gw["gw_rolling_std_6m"] = stn_gw["gw_lag_1"].rolling(6).std()
            
            # Forecast targets (Future labels for training: t+1, t+3, t+6)
            stn_gw["target_h1"] = stn_gw["gw_depth_m_bgl"].shift(-1)
            stn_gw["target_h3"] = stn_gw["gw_depth_m_bgl"].shift(-3)
            stn_gw["target_h6"] = stn_gw["gw_depth_m_bgl"].shift(-6)
            
            for _, row in stn_gw.iterrows():
                dt = row["ts"]
                year = dt.year
                month = dt.month
                
                # Fetch point-in-time meteorology features
                if dt in met_sorted.index:
                    met_row = met_sorted.loc[dt]
                else:
                    continue
                    
                # Fetch urban features for this station & year (or closest prior year)
                u_match = stn_urban[stn_urban["year"] == year]
                if len(u_match) == 0:
                    u_match = stn_urban.sort_values("year").iloc[[-1]]
                u_row = u_match.iloc[0]
                
                # Harmonic calendar encoding
                sin_m = math.sin(2 * math.pi * month / 12.0)
                cos_m = math.cos(2 * math.pi * month / 12.0)
                
                record = {
                    "station_id": stn_id,
                    "origin_date": dt.strftime("%Y-%m-%d"),
                    "year": year,
                    "month": month,
                    "sin_month": round(sin_m, 4),
                    "cos_month": round(cos_m, 4),
                    
                    # Groundwater Lags
                    "gw_lag_1": row["gw_lag_1"],
                    "gw_lag_2": row["gw_lag_2"],
                    "gw_lag_3": row["gw_lag_3"],
                    "gw_lag_6": row["gw_lag_6"],
                    "gw_lag_12": row["gw_lag_12"],
                    "gw_change_1m": row["gw_change_1m"],
                    "gw_change_12m": row["gw_change_12m"],
                    "gw_rolling_mean_3m": row["gw_rolling_mean_3m"],
                    "gw_rolling_mean_6m": row["gw_rolling_mean_6m"],
                    "gw_rolling_std_6m": row["gw_rolling_std_6m"],
                    
                    # Meteorology Features
                    "rainfall_mm": met_row["rainfall_mm"],
                    "rain_lag_1": met_row["rain_lag_1"],
                    "rain_lag_2": met_row["rain_lag_2"],
                    "rain_lag_3": met_row["rain_lag_3"],
                    "rain_cum_3m": met_row["rain_cum_3m"],
                    "rain_cum_6m": met_row["rain_cum_6m"],
                    "rain_cum_12m": met_row["rain_cum_12m"],
                    "api_k85": met_row["api_k85"],
                    "temp_c": met_row["temp_c"],
                    "rh_pct": met_row["rh_pct"],
                    
                    # Terrain & Geospatial Static
                    "elevation_m": stn_meta["elevation_m"],
                    "slope_deg": stn_meta["slope_deg"],
                    "dist_water_m": stn_meta["dist_water_m"],
                    "latitude": stn_meta["latitude"],
                    "longitude": stn_meta["longitude"],
                    "bda_zone": stn_meta["bda_zone"],
                    "aquifer_type": stn_meta["aquifer_type"],
                    
                    # Urbanization & Remote Sensing
                    "builtin_250m": u_row["builtin_250m"],
                    "builtin_500m": u_row["builtin_500m"],
                    "builtin_1km": u_row["builtin_1km"],
                    "builtin_2km": u_row["builtin_2km"],
                    "ndbi": u_row["ndbi"],
                    "ndvi": u_row["ndvi"],
                    "road_density": u_row["road_density"],
                    "bldg_density": u_row["bldg_density"],
                    "urban_index": u_row["urban_index"],
                    
                    # Targets
                    "target_h1": row["target_h1"],
                    "target_h3": row["target_h3"],
                    "target_h6": row["target_h6"]
                }
                gold_rows.append(record)
                
        gold_df = pd.DataFrame(gold_rows)
        # Drop rows where lag_12 is NaN due to warm-up
        gold_clean = gold_df.dropna(subset=["gw_lag_12", "rain_cum_12m"]).reset_index(drop=True)
        gold_path = os.path.join(self.gold_dir, "gold_features.csv")
        gold_clean.to_csv(gold_path, index=False)
        logger.info(f"Gold feature store built successfully with {len(gold_clean)} rows. Saved to {gold_path}")
        return gold_clean

if __name__ == "__main__":
    builder = FeatureStoreBuilder()
    builder.build_gold_feature_table()
