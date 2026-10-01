"""
AquaSense Bhubaneswar: Benchmark & Ground-Truth Dataset Generator
Generates realistic hydrogeological, meteorological, urban, and telemetry datasets
strictly following the v2.0 specification contracts.
"""

import os
import json
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

def generate_all_datasets(data_dir: str = "data"):
    silver_dir = os.path.join(data_dir, "silver")
    raw_dir = os.path.join(data_dir, "raw")
    os.makedirs(silver_dir, exist_ok=True)
    os.makedirs(raw_dir, exist_ok=True)
    
    np.random.seed(42)
    
    # -------------------------------------------------------------
    # 1. STATION MASTER CATALOG (Bhubaneswar Urban & Peri-Urban)
    # -------------------------------------------------------------
    stations_data = [
        {
            "station_id": "BBSR_001",
            "name": "Khandagiri Monitoring Well",
            "ward_id": "Ward_30",
            "bda_zone": "BMC_Z3",
            "latitude": 20.2585,
            "longitude": 85.7820,
            "elevation_m": 48.5,
            "slope_deg": 4.2,
            "dist_water_m": 1200.0,
            "aquifer_type": "Sandstone / Fractured Hard Rock",
            "base_depth": 14.5,
            "trend_rate": 0.22, # m/year deepening due to extraction
            "seasonal_amp": 3.8,
            "network": "CGWB_ODISHA"
        },
        {
            "station_id": "BBSR_002",
            "name": "Patia / Infocity Tech Zone",
            "ward_id": "Ward_14",
            "bda_zone": "BMC_Z1",
            "latitude": 20.3540,
            "longitude": 85.8180,
            "elevation_m": 56.0,
            "slope_deg": 2.1,
            "dist_water_m": 2400.0,
            "aquifer_type": "Laterite overlying Khondalite",
            "base_depth": 12.0,
            "trend_rate": 0.35, # Rapid urbanization zone
            "seasonal_amp": 4.2,
            "network": "CGWB_ODISHA"
        },
        {
            "station_id": "BBSR_003",
            "name": "Nayapalli / IRC Village",
            "ward_id": "Ward_25",
            "bda_zone": "BMC_Z2",
            "latitude": 20.2980,
            "longitude": 85.8120,
            "elevation_m": 42.0,
            "slope_deg": 1.5,
            "dist_water_m": 850.0,
            "aquifer_type": "Alluvium / Laterite transition",
            "base_depth": 10.5,
            "trend_rate": 0.25,
            "seasonal_amp": 3.4,
            "network": "CGWB_ODISHA"
        },
        {
            "station_id": "BBSR_004",
            "name": "Saheed Nagar Municipal Station",
            "ward_id": "Ward_28",
            "bda_zone": "BMC_Z2",
            "latitude": 20.2885,
            "longitude": 85.8450,
            "elevation_m": 35.0,
            "slope_deg": 0.8,
            "dist_water_m": 600.0,
            "aquifer_type": "Alluvial Sediments",
            "base_depth": 8.0,
            "trend_rate": 0.18,
            "seasonal_amp": 3.0,
            "network": "CGWB_ODISHA"
        },
        {
            "station_id": "BBSR_005",
            "name": "Old Town / Lingaraj Heritage Area",
            "ward_id": "Ward_58",
            "bda_zone": "BMC_Z4",
            "latitude": 20.2410,
            "longitude": 85.8330,
            "elevation_m": 29.0,
            "slope_deg": 1.1,
            "dist_water_m": 320.0,
            "aquifer_type": "River basin Alluvium / Daya floodplain",
            "base_depth": 5.5,
            "trend_rate": 0.10,
            "seasonal_amp": 2.5,
            "network": "CGWB_ODISHA"
        },
        {
            "station_id": "BBSR_006",
            "name": "Chandrasekharpur Housing Complex",
            "ward_id": "Ward_08",
            "bda_zone": "BMC_Z1",
            "latitude": 20.3250,
            "longitude": 85.8280,
            "elevation_m": 51.0,
            "slope_deg": 1.8,
            "dist_water_m": 1800.0,
            "aquifer_type": "Laterite overlying Khondalite",
            "base_depth": 11.5,
            "trend_rate": 0.28,
            "seasonal_amp": 3.9,
            "network": "CGWB_ODISHA"
        },
        {
            "station_id": "BBSR_007",
            "name": "Pokhariput / Jagamara Station",
            "ward_id": "Ward_62",
            "bda_zone": "BMC_Z3",
            "latitude": 20.2450,
            "longitude": 85.7980,
            "elevation_m": 44.0,
            "slope_deg": 2.4,
            "dist_water_m": 950.0,
            "aquifer_type": "Sandstone / Hard Rock",
            "base_depth": 9.2,
            "trend_rate": 0.20,
            "seasonal_amp": 3.2,
            "network": "CGWB_ODISHA"
        },
        {
            "station_id": "BBSR_008",
            "name": "Rasulgarh Industrial Corridor",
            "ward_id": "Ward_18",
            "bda_zone": "BMC_Z2",
            "latitude": 20.3020,
            "longitude": 85.8650,
            "elevation_m": 33.0,
            "slope_deg": 0.5,
            "dist_water_m": 1100.0,
            "aquifer_type": "Alluvial Clay & Sand",
            "base_depth": 8.8,
            "trend_rate": 0.24,
            "seasonal_amp": 3.1,
            "network": "CGWB_ODISHA"
        },
        {
            "station_id": "BBSR_009",
            "name": "Sundarpada Daya Riverbank",
            "ward_id": "Ward_60",
            "bda_zone": "BMC_Z4",
            "latitude": 20.2180,
            "longitude": 85.8210,
            "elevation_m": 26.0,
            "slope_deg": 0.7,
            "dist_water_m": 180.0,
            "aquifer_type": "River basin Alluvium",
            "base_depth": 4.8,
            "trend_rate": 0.08,
            "seasonal_amp": 2.2,
            "network": "CGWB_ODISHA"
        },
        {
            "station_id": "BBSR_010",
            "name": "Pahala BDA Corridor",
            "ward_id": "Ward_BDA_01",
            "bda_zone": "BDA_EXT",
            "latitude": 20.3410,
            "longitude": 85.8890,
            "elevation_m": 31.0,
            "slope_deg": 0.9,
            "dist_water_m": 1400.0,
            "aquifer_type": "Deltaic Sediments",
            "base_depth": 7.2,
            "trend_rate": 0.19,
            "seasonal_amp": 2.8,
            "network": "NWDP_ODISHA"
        }
    ]
    
    stations_df = pd.DataFrame(stations_data)
    stations_df.to_csv(os.path.join(silver_dir, "stations.csv"), index=False)
    print(f"Saved {len(stations_df)} stations to silver/stations.csv")
    
    # -------------------------------------------------------------
    # 2. METEOROLOGY DATA (2012-01 to 2026-10 Monthly Series)
    # -------------------------------------------------------------
    date_range = pd.date_range(start="2012-01-01", end="2026-10-01", freq="MS")
    met_records = []
    
    for dt in date_range:
        m = dt.month
        # Bhubaneswar climatology (IMD records: Monsoon peaks Jul-Sep, Summer Mar-May)
        if m in [6, 7, 8, 9]:
            base_rain = 280.0 + np.sin((m - 6) * np.pi / 3) * 120.0 # 250-400mm
            temp = 30.5 + np.random.normal(0, 1.2)
            rh = 82.0 + np.random.normal(0, 4.0)
        elif m in [10, 11]: # Post monsoon & Bay of Bengal cyclone season
            base_rain = 130.0 if m == 10 else 40.0
            temp = 27.0 + np.random.normal(0, 1.0)
            rh = 75.0 + np.random.normal(0, 3.5)
        elif m in [12, 1, 2]: # Winter
            base_rain = 12.0 + np.random.exponential(5.0)
            temp = 22.0 + np.random.normal(0, 1.5)
            rh = 62.0 + np.random.normal(0, 4.0)
        else: # Summer (Mar-May)
            base_rain = 35.0 + np.random.exponential(15.0)
            temp = 36.5 + np.random.normal(0, 1.8)
            rh = 58.0 + np.random.normal(0, 5.0)
            
        rain = max(0.0, base_rain + np.random.normal(0, 35.0))
        
        met_records.append({
            "cell_or_station_id": "IMD_BBSR_MET",
            "ts": dt.strftime("%Y-%m-%d"),
            "rainfall_mm": round(rain, 2),
            "temp_c": round(temp, 1),
            "rh_pct": round(min(100.0, max(20.0, rh)), 1),
            "source": "IMD_NASA_POWER",
            "quality_flag": "VALID"
        })
        
    met_df = pd.DataFrame(met_records)
    met_df.to_csv(os.path.join(silver_dir, "met.csv"), index=False)
    print(f"Saved {len(met_df)} meteorological records to silver/met.csv")
    
    # -------------------------------------------------------------
    # 3. GROUNDWATER OBSERVATIONS (Track A Monthly 2012-2026)
    # -------------------------------------------------------------
    gw_records = []
    
    # Pre-index rainfall for Antecedent Precipitation dynamics
    rain_map = {r["ts"]: r["rainfall_mm"] for r in met_records}
    
    for stn in stations_data:
        stn_id = stn["station_id"]
        base_d = stn["base_depth"]
        trend = stn["trend_rate"]
        amp = stn["seasonal_amp"]
        
        for idx, dt in enumerate(date_range):
            years_elapsed = (dt - date_range[0]).days / 365.25
            m = dt.month
            
            # Hydrogeological dynamic: Water rises (depth decreases) after monsoon
            # Peak high water table: October/November (m=10, 11)
            # Peak low water table (deepest): May/June (m=5, 6)
            seasonal_phase = np.cos((m - 5) * 2 * np.pi / 12) # +1 in May, -1 in Nov
            seasonal_effect = seasonal_phase * (amp / 2.0)
            
            # Cumulative rainfall recharge effect
            # Lag 1 and lag 2 rainfall contribution
            ts_str = dt.strftime("%Y-%m-%d")
            recent_rain = rain_map.get(ts_str, 50.0)
            recharge_offset = - (recent_rain / 350.0) * 1.2
            
            # Total depth
            noise = np.random.normal(0, 0.28)
            depth = base_d + (trend * years_elapsed) + seasonal_effect + recharge_offset + noise
            depth = max(0.8, round(depth, 2))
            
            gw_records.append({
                "station_id": stn_id,
                "ts": ts_str,
                "gw_depth_m_bgl": depth,
                "source": stn["network"],
                "quality_flag": "VALID",
                "ingested_at": "2026-10-01T00:00:00Z"
            })
            
    gw_df = pd.DataFrame(gw_records)
    gw_df.to_csv(os.path.join(silver_dir, "gw_obs.csv"), index=False)
    print(f"Saved {len(gw_df)} groundwater observation records to silver/gw_obs.csv")
    
    # -------------------------------------------------------------
    # 4. URBANIZATION & REMOTE SENSING INDICES (Landsat/GHSL 2012-2026)
    # -------------------------------------------------------------
    urban_records = []
    years = list(range(2012, 2027))
    
    for stn in stations_data:
        stn_id = stn["station_id"]
        # Zones like Patia/Infocity and Chandrasekharpur saw massive built-up expansion
        zone = stn["bda_zone"]
        growth_rate = 0.028 if zone == "BMC_Z1" else (0.022 if zone == "BMC_Z3" else 0.012)
        base_built = 0.35 if zone == "BMC_Z1" else (0.65 if zone == "BMC_Z2" else 0.40)
        
        for y in years:
            y_diff = y - 2012
            b_250 = min(0.95, base_built + (growth_rate * y_diff) + np.random.normal(0, 0.01))
            b_500 = min(0.95, b_250 * 0.96)
            b_1k = min(0.95, b_250 * 0.91)
            b_2k = min(0.95, b_250 * 0.85)
            
            ndbi = -0.3 + (b_1k * 0.6) + np.random.normal(0, 0.02) # Built-up index [-1, 1]
            ndvi = 0.55 - (b_1k * 0.4) + np.random.normal(0, 0.02) # Vegetation index [-1, 1]
            urban_idx = round(0.4 * b_1k + 0.3 * (ndbi + 1.0) / 2.0 + 0.3 * (1.0 - ndvi), 3)
            
            urban_records.append({
                "station_id": stn_id,
                "year": y,
                "builtin_250m": round(b_250, 3),
                "builtin_500m": round(b_500, 3),
                "builtin_1km": round(b_1k, 3),
                "builtin_2km": round(b_2k, 3),
                "ndbi": round(ndbi, 3),
                "ndvi": round(ndvi, 3),
                "road_density": round(1.8 + b_1k * 3.5, 2),
                "bldg_density": round(b_1k * 100, 1),
                "pop_proxy": round(2500 + b_1k * 8000, 0),
                "urban_index": urban_idx
            })
            
    urban_df = pd.DataFrame(urban_records)
    urban_df.to_csv(os.path.join(silver_dir, "urban.csv"), index=False)
    print(f"Saved {len(urban_df)} urban records to silver/urban.csv")
    
    # -------------------------------------------------------------
    # 5. TRACK B REAL-TIME TELEMETRY STREAM (Hourly recent 60 days)
    # -------------------------------------------------------------
    hourly_range = pd.date_range(start="2026-08-01 00:00:00", end="2026-10-01 18:00:00", freq="h")
    telemetry_records = []
    
    # Active live DWLR stations
    live_stations = ["BBSR_001", "BBSR_002", "BBSR_003", "BBSR_004", "BBSR_010"]
    
    for stn_id in live_stations:
        stn_meta = next(s for s in stations_data if s["station_id"] == stn_id)
        current_depth = stn_meta["base_depth"] + (stn_meta["trend_rate"] * 14.5) - 1.5 # Post-monsoon state
        base_ec = 620.0 if stn_id != "BBSR_008" else 880.0
        base_ph = 7.4
        
        for idx, dt in enumerate(hourly_range):
            h = dt.hour
            # Diurnal pumping fluctuation: depths drop slightly during morning/evening peak demand
            pumping_fluct = 0.15 * np.sin((h - 6) * 2 * np.pi / 24)
            
            # Occasional rain recharge event in August/September
            rain_pulse = 0.0
            if (dt.month == 8 and dt.day in [12, 13, 24]) or (dt.month == 9 and dt.day in [5, 18, 19]):
                rain_pulse = -0.04
                
            current_depth = max(1.0, current_depth + (rain_pulse * 0.3) + (pumping_fluct * 0.02) + np.random.normal(0, 0.015))
            
            # Sensor telemetry parameters
            battery_v = round(3.85 - (idx * 0.0001) + np.random.normal(0, 0.02), 2)
            water_temp = round(26.5 + np.sin((h - 14) * 2 * np.pi / 24) * 1.5, 1)
            ec = round(base_ec + np.random.normal(0, 15.0), 1)
            ph = round(base_ph + np.random.normal(0, 0.08), 2)
            
            reading_depth = round(current_depth, 3)
            anomaly_label = "NORMAL"
            
            # Inject synthetic benchmark fault/event test cases
            # Case 1: Injected Sensor Spike Fault in BBSR_002 on 2026-09-10 14:00
            if stn_id == "BBSR_002" and dt.month == 9 and dt.day == 10 and dt.hour == 14:
                reading_depth += 4.8 # Unphysical single-hour spike
                anomaly_label = "SENSOR_SPIKE"
                
            # Case 2: Injected Sensor Flatline Fault in BBSR_004 on 2026-09-22 for 30 hours
            if stn_id == "BBSR_004" and dt.month == 9 and 22 <= dt.day <= 23:
                reading_depth = 9.420 # Stuck reading
                anomaly_label = "SENSOR_FLATLINE"
                
            # Case 3: Injected Salinity Excursion (EC > 2250 uS/cm) in BBSR_001 on 2026-09-28
            if stn_id == "BBSR_001" and dt.month == 9 and dt.day == 28 and 10 <= dt.hour <= 16:
                ec = 2450.0 # Exceeds BIS permissible limit
                anomaly_label = "QUALITY_EXCURSION"
                
            telemetry_records.append({
                "station_id": stn_id,
                "ts": dt.strftime("%Y-%m-%d %H:%M:%S"),
                "gw_depth_m_bgl": reading_depth,
                "battery_volts": battery_v,
                "water_temp_c": water_temp,
                "ec_uS_cm": ec,
                "ph": ph,
                "nitrate_mg_l": round(18.5 + np.random.normal(0, 2.0), 1),
                "injected_ground_truth": anomaly_label,
                "source": "NWDP_TELEMETRY"
            })
            
    telemetry_df = pd.DataFrame(telemetry_records)
    telemetry_df.to_csv(os.path.join(silver_dir, "telemetry_stream.csv"), index=False)
    print(f"Saved {len(telemetry_df)} hourly telemetry records to silver/telemetry_stream.csv")
    print("\nDataset generation completed successfully!")

if __name__ == "__main__":
    generate_all_datasets()
