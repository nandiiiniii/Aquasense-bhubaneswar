"""
Decision Support: Templated Plain-Language Groundwater Status Briefing Generator.
Produces structured operational summaries for BMC Commissioners, PHEO Engineers, and BDA Planners.
"""

from typing import Dict, Any, List
import pandas as pd
from datetime import datetime

class BriefingGenerator:
    @staticmethod
    def generate_executive_briefing(risk_df: pd.DataFrame, zone_summary: pd.DataFrame, critical_alerts: List[Dict[str, Any]]) -> str:
        """Generates a structured executive briefing grounded strictly in system outputs."""
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
        
        critical_wells = risk_df[risk_df["risk_tier"] == "CRITICAL"]
        high_wells = risk_df[risk_df["risk_tier"] == "HIGH"]
        
        top_stressed_zone = zone_summary.iloc[0]["bda_zone"] if len(zone_summary) > 0 else "N/A"
        top_zone_score = zone_summary.iloc[0]["avg_risk_score"] if len(zone_summary) > 0 else 0.0
        
        lines = [
            f"# AquaSense Bhubaneswar — Executive Groundwater Advisory",
            f"**Issued On:** {now_str} | **Audience:** BMC Engineering, BDA Urban Planning, Odisha CGWB",
            "",
            "## 1. Executive Summary",
            f"- **City-Wide Highest Vulnerability Zone:** `{top_stressed_zone}` (Vulnerability Score: **{top_zone_score}/100**).",
            f"- **Critical Monitoring Wells:** {len(critical_wells)} stations exceed critical depth/depletion thresholds.",
            f"- **High Stress Wells:** {len(high_wells)} stations under elevated extraction stress.",
            f"- **Active High-Severity Telemetry Alerts:** {len(critical_alerts)} active alerts requiring immediate field inspection.",
            "",
            "## 2. Zone-by-Zone Risk Breakdown",
            "| Zone | Average Risk Score | Risk Tier | Stations | Avg Current Depth (m bgl) | Avg 3-Month Forecast (m bgl) |",
            "|---|---|---|---|---|---|"
        ]
        
        for _, z in zone_summary.iterrows():
            lines.append(f"| {z['bda_zone']} | **{z['avg_risk_score']}** | `{z['risk_tier']}` | {z['station_count']} | {z['avg_current_depth']:.2f}m | {z['avg_forecast_3m']:.2f}m |")
            
        lines.append("")
        lines.append("## 3. High-Priority Station Interventions")
        
        for _, w in risk_df.head(4).iterrows():
            lines.append(f"### • Station {w['station_id']} — {w['station_name']} ({w['ward_id']})")
            lines.append(f"- **Current Depth:** `{w['current_depth_m']}m bgl` | **3-Month Projected Depth:** `{w['forecast_3m_depth_m']}m bgl`")
            lines.append(f"- **Annual Depletion Trend:** `{w['annual_depletion_rate_m_yr']} m/year` | **Risk Index:** `{w['risk_score']}/100` ({w['risk_tier']})")
            lines.append(f"- **Mandated Action:** {w['recommended_action']}")
            lines.append("")
            
        if critical_alerts:
            lines.append("## 4. Immediate Operational Telemetry Alerts")
            for a in critical_alerts[:3]:
                lines.append(f"- **[{a.get('type', 'ALERT')}]** Station `{a.get('station_id')}`: {a.get('rationale', 'Inspection required')} *(Action: {a.get('action', 'Inspect')})*")
            lines.append("")
            
        lines.append("> [!NOTE]")
        lines.append("> All forecast estimates include 90% conformal empirical prediction intervals. Decision support outputs are advisory.")
        
        return "\n".join(lines)
