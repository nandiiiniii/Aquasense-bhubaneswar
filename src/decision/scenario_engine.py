"""
Decision Support: 'What-If' Scenario & Sensitivity Simulation Engine.
Simulates impacts of monsoon rainfall deficits (-10%, -20%, -30%)
and urban built-up expansion (+5%, +10%, +20%) on groundwater levels.
Labeled strictly as sensitivity analysis.
"""

from typing import Dict, Any, List, Optional
import pandas as pd
import numpy as np

class ScenarioSimulationEngine:
    def __init__(self, model_1m, model_3m):
        self.model_1m = model_1m
        self.model_3m = model_3m

    def run_sensitivity_simulation(self, 
                                  base_features_df: pd.DataFrame, 
                                  rainfall_delta_pct: float = 0.0, 
                                  urban_delta_pct: float = 0.0) -> pd.DataFrame:
        """
        Runs sensitivity simulation over base feature matrix.
        rainfall_delta_pct: e.g. -20.0 for 20% deficit monsoon
        urban_delta_pct: e.g. +10.0 for 10% built-up expansion
        """
        sim_df = base_features_df.copy()
        
        # Apply rainfall modification
        rain_factor = 1.0 + (rainfall_delta_pct / 100.0)
        for r_col in ["rainfall_mm", "rain_lag_1", "rain_lag_2", "rain_lag_3", "rain_cum_3m", "rain_cum_6m", "rain_cum_12m", "api_k85"]:
            if r_col in sim_df.columns:
                sim_df[r_col] = np.maximum(0.0, sim_df[r_col] * rain_factor)
                
        # Apply urban expansion modification
        urban_factor = 1.0 + (urban_delta_pct / 100.0)
        for u_col in ["builtin_250m", "builtin_500m", "builtin_1km", "builtin_2km", "road_density", "urban_index"]:
            if u_col in sim_df.columns:
                sim_df[u_col] = np.minimum(0.98, sim_df[u_col] * urban_factor)
                
        # Predict under baseline vs simulated
        base_1m_preds = self.model_1m.predict(base_features_df)
        base_3m_preds = self.model_3m.predict(base_features_df)
        
        sim_1m_preds = self.model_1m.predict(sim_df)
        sim_3m_preds = self.model_3m.predict(sim_df)
        
        results = []
        for i, row in sim_df.iterrows():
            stn_id = row["station_id"]
            d1_base = base_1m_preds[i]
            d1_sim = sim_1m_preds[i]
            d3_base = base_3m_preds[i]
            d3_sim = sim_3m_preds[i]
            
            delta_1m = d1_sim - d1_base # Positive = deeper / worse
            delta_3m = d3_sim - d3_base
            
            results.append({
                "station_id": stn_id,
                "rainfall_delta_pct": rainfall_delta_pct,
                "urban_delta_pct": urban_delta_pct,
                "baseline_1m_depth_m": round(float(d1_base), 2),
                "simulated_1m_depth_m": round(float(d1_sim), 2),
                "net_1m_impact_m": round(float(delta_1m), 3),
                "baseline_3m_depth_m": round(float(d3_base), 2),
                "simulated_3m_depth_m": round(float(d3_sim), 2),
                "net_3m_impact_m": round(float(delta_3m), 3),
                "impact_assessment": "Aquifer Stress Exacerbation" if delta_3m > 0.15 else ("Moderate Decline" if delta_3m > 0 else "Recharge Benefit")
            })
            
        return pd.DataFrame(results)
