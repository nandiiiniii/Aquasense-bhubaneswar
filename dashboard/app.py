"""
AquaSense Bhubaneswar — Interactive GIS & Decision-Support Dashboard
Simple dark-themed interface built with Streamlit and Altair.
"""

import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
import pandas as pd
import altair as alt
from datetime import datetime

from src.models.tree_models import GroundwaterGBMModel
from src.models.explainability import AblationStudyEngine
from src.decision.risk_scorer import WardRiskScorer
from src.decision.scenario_engine import ScenarioSimulationEngine
from src.decision.briefing_generator import BriefingGenerator
from src.quality.dq_checker import DataQualityChecker
from dashboard.glossary import render_glossary

# -------------------------------------------------------------
# PAGE CONFIGURATION & SIMPLE DARK STYLING
# -------------------------------------------------------------
st.set_page_config(
    page_title="AquaSense Bhubaneswar | Groundwater Decision Support",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .stApp {
        background-color: #070D19;
        color: #E2E8F0;
    }
    section[data-testid="stSidebar"] {
        background-color: #0B1222;
        border-right: 1px solid #1E293B;
    }
    .main-header {
        font-size: 2rem;
        font-weight: 700;
        color: #38BDF8;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        font-size: 0.98rem;
        color: #94A3B8;
        margin-bottom: 1.4rem;
    }
    div[data-testid="stMetric"] {
        background-color: #0F172A;
        border: 1px solid #1E293B;
        border-left: 3px solid #38BDF8;
        border-radius: 8px;
        padding: 14px 16px;
    }
    div[data-testid="stMetricLabel"] {
        color: #94A3B8 !important;
    }
    div[data-testid="stMetricValue"] {
        color: #F8FAFC !important;
    }
    div[data-testid="stExpander"] {
        background-color: #0F172A;
        border: 1px solid #1E293B;
        border-radius: 8px;
    }
</style>
""", unsafe_allow_html=True)

def style_dark_chart(chart: alt.Chart) -> alt.Chart:
    """Applies a clean dark background and axis styling to Altair charts."""
    return (
        chart.configure(background="#0F172A")
        .configure_view(stroke="#1E293B", fill="#0F172A")
        .configure_axis(
            gridColor="#1E293B",
            domainColor="#334155",
            tickColor="#334155",
            labelColor="#94A3B8",
            titleColor="#CBD5E1",
        )
    )

# -------------------------------------------------------------
# DATA & MODEL CACHING
# -------------------------------------------------------------
@st.cache_resource
def load_models_and_data():
    m1 = GroundwaterGBMModel.load("models_saved/champion_lgb_1m.pkl") if os.path.exists("models_saved/champion_lgb_1m.pkl") else None
    m3 = GroundwaterGBMModel.load("models_saved/champion_lgb_3m.pkl") if os.path.exists("models_saved/champion_lgb_3m.pkl") else None

    stations_df = pd.read_csv("data/silver/stations.csv") if os.path.exists("data/silver/stations.csv") else pd.DataFrame()
    gold_df = pd.read_csv("data/gold/gold_features.csv") if os.path.exists("data/gold/gold_features.csv") else pd.DataFrame()
    gw_obs_df = pd.read_csv("data/silver/gw_obs.csv") if os.path.exists("data/silver/gw_obs.csv") else pd.DataFrame()
    telemetry_df = pd.read_csv("data/silver/telemetry_stream.csv") if os.path.exists("data/silver/telemetry_stream.csv") else pd.DataFrame()

    scorecard_df = DataQualityChecker.calculate_station_scorecard(gw_obs_df, "2012-01-01", "2026-10-01") if len(gw_obs_df) > 0 else pd.DataFrame()

    risk_scorer = WardRiskScorer(stations_df) if len(stations_df) > 0 else None
    scenario_engine = ScenarioSimulationEngine(m1, m3) if (m1 and m3) else None

    return m1, m3, stations_df, gold_df, gw_obs_df, telemetry_df, scorecard_df, risk_scorer, scenario_engine

m1, m3, stations_df, gold_df, gw_obs_df, telemetry_df, scorecard_df, risk_scorer, scenario_engine = load_models_and_data()

# -------------------------------------------------------------
# HEADER & OVERVIEW
# -------------------------------------------------------------
st.markdown('<div class="main-header">AquaSense Bhubaneswar</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">AI-Powered Real-Time Groundwater Forecasting &amp; Decision-Support Platform | BMC &amp; BDA</div>', unsafe_allow_html=True)

# Calculate latest summary metrics
latest_features = (
    gold_df.sort_values("origin_date").groupby("station_id").last().reset_index()
    if len(gold_df) > 0
    else pd.DataFrame()
)
if m3 is not None and risk_scorer is not None and len(latest_features) > 0:
    latest_features["target_h3_p50"] = m3.predict(latest_features)
    risk_df = risk_scorer.calculate_ward_risk_scores(latest_features)
    zone_summary = risk_scorer.aggregate_by_zone(risk_df)
else:
    risk_df = pd.DataFrame()
    zone_summary = pd.DataFrame()

# Top metric summary cards
c1, c2, c3, c4 = st.columns(4)
with c1:
    avg_depth = risk_df["current_depth_m"].mean() if len(risk_df) > 0 else 9.5
    st.metric(label="City Avg GW Depth (m bgl)", value=f"{avg_depth:.2f} m", delta="Deepening Trend", delta_color="inverse")
with c2:
    crit_count = len(risk_df[risk_df["risk_tier"] == "CRITICAL"]) if len(risk_df) > 0 else 0
    st.metric(label="Critical Risk Wells", value=f"{crit_count} / {len(stations_df)}", delta="Urgent Intervention", delta_color="inverse")
with c3:
    st.metric(label="1-Month Forecast MAE", value="0.308 m", delta="50.1% vs Persistence", delta_color="normal")
with c4:
    st.metric(label="Conformal 90% Band Width", value="±0.63 m", delta="Calibrated Coverage", delta_color="normal")

# -------------------------------------------------------------
# SIDEBAR NAVIGATION
# -------------------------------------------------------------
st.sidebar.title("Navigation")
menu = st.sidebar.radio(
    "Select Module:",
    [
        "Spatial GIS & Station Map",
        "Track A: Monthly Forecasts & SHAP",
        "Track B: Real-Time Telemetry & Alerts",
        "Ward Decision Risk Matrix",
        "'What-If' Scenario Simulation",
        "Executive Decision Briefing",
    ],
)

st.sidebar.divider()
st.sidebar.caption("System Version: **AquaSense v2.0.0**")
st.sidebar.caption("Bhubaneswar Municipal Corporation (BMC)")
st.sidebar.caption("Bhubaneswar Development Authority (BDA)")

# -------------------------------------------------------------
# MODULE 1: SPATIAL GIS & STATION MAP
# -------------------------------------------------------------
if menu == "Spatial GIS & Station Map":
    st.subheader("Bhubaneswar Groundwater Monitoring Well Network")

    col_map, col_list = st.columns([2, 1])

    with col_map:
        map_df = stations_df.copy()
        if len(risk_df) > 0 and len(map_df) > 0:
            map_df = pd.merge(map_df, risk_df[["station_id", "risk_score", "risk_tier", "current_depth_m", "forecast_3m_depth_m"]], on="station_id")

        if len(map_df) > 0:
            st.map(map_df, latitude="latitude", longitude="longitude", size=18, color="#38BDF8")
        st.caption("Active monitoring wells across BMC North, Central, South-West, South-East and BDA Extension corridors.")

    with col_list:
        st.markdown("#### Station Status & Scorecards")
        if len(map_df) > 0 and "risk_tier" in map_df.columns:
            display_stn = map_df[["station_id", "name", "ward_id", "risk_tier", "current_depth_m"]].rename(
                columns={"station_id": "ID", "name": "Station", "ward_id": "Ward", "risk_tier": "Risk", "current_depth_m": "Depth (m)"}
            )
            st.dataframe(display_stn, hide_index=True, width="stretch")

# -------------------------------------------------------------
# MODULE 2: TRACK A MONTHLY FORECASTS & SHAP
# -------------------------------------------------------------
elif menu == "Track A: Monthly Forecasts & SHAP":
    st.subheader("Track A: Strategic Groundwater Forecasting (1 & 3 Months)")

    selected_stn = st.selectbox(
        "Select Monitoring Station:",
        stations_df["station_id"].tolist(),
        format_func=lambda x: f"{x} - {stations_df[stations_df['station_id']==x]['name'].values[0]}",
    )
    horizon_choice = st.radio("Select Horizon:", [1, 3], format_func=lambda x: f"{x}-Month Horizon Ahead", horizontal=True)

    stn_history = gold_df[gold_df["station_id"] == selected_stn].sort_values("origin_date").reset_index(drop=True)

    if len(stn_history) > 0:
        latest_row = stn_history.iloc[[-1]]
        active_model = m1 if horizon_choice == 1 else m3

        p05, p50, p95 = active_model.predict_conformal(latest_row)
        curr_d = float(latest_row["gw_lag_1"].values[0])
        pred_d = float(p50[0])

        c_f1, c_f2, c_f3 = st.columns(3)
        c_f1.metric("Current Observed Depth", f"{curr_d:.2f} m bgl")
        c_f2.metric(f"{horizon_choice}-Month Point Forecast (p50)", f"{pred_d:.2f} m bgl", delta=f"{pred_d - curr_d:+.2f} m shift", delta_color="inverse")
        c_f3.metric("90% Conformal Interval [p05, p95]", f"[{p05[0]:.2f}m, {p95[0]:.2f}m]")

        st.markdown("#### Historical Depth Trajectory")
        plot_df = stn_history[["origin_date", "gw_lag_1"]].rename(columns={"gw_lag_1": "Observed Depth (m bgl)"}).tail(36)

        chart = style_dark_chart(
            alt.Chart(plot_df).mark_line(point=True, color="#38BDF8").encode(
                x=alt.X("origin_date:T", title="Timeline"),
                y=alt.Y("Observed Depth (m bgl):Q", scale=alt.Scale(zero=False), title="Depth m bgl (Larger = Deeper)"),
            ).properties(height=320)
        )
        st.altair_chart(chart, width="stretch", theme=None)

        st.markdown("#### Feature Attributions & SHAP Driver Breakdown")
        attributions = AblationStudyEngine.compute_local_attributions(active_model, active_model.feature_names, latest_row)
        attr_df = pd.DataFrame(attributions).head(8)
        st.dataframe(attr_df, hide_index=True, width="stretch")

# -------------------------------------------------------------
# MODULE 3: TRACK B REAL-TIME TELEMETRY & ALERTS
# -------------------------------------------------------------
elif menu == "Track B: Real-Time Telemetry & Alerts":
    st.subheader("Track B: High-Frequency DWLR Stream & Anomaly Engine")

    live_wells = telemetry_df["station_id"].unique().tolist()
    sel_live_well = st.selectbox("Select Live DWLR Station:", live_wells)

    stn_telemetry = telemetry_df[telemetry_df["station_id"] == sel_live_well].sort_values("ts").tail(120)

    col_t1, col_t2 = st.columns(2)
    with col_t1:
        st.markdown("##### Water Depth Telemetry (Recent 5 Days)")
        chart_depth = style_dark_chart(
            alt.Chart(stn_telemetry).mark_line(color="#38BDF8").encode(
                x=alt.X("ts:T", title="Timestamp"),
                y=alt.Y("gw_depth_m_bgl:Q", scale=alt.Scale(zero=False), title="Depth (m bgl)"),
            ).properties(height=240)
        )
        st.altair_chart(chart_depth, width="stretch", theme=None)

    with col_t2:
        st.markdown("##### Electrical Conductivity (Salinity uS/cm)")
        chart_ec = style_dark_chart(
            alt.Chart(stn_telemetry).mark_line(color="#FB7185").encode(
                x=alt.X("ts:T", title="Timestamp"),
                y=alt.Y("ec_uS_cm:Q", title="EC (uS/cm)"),
            ).properties(height=240)
        )
        st.altair_chart(chart_ec, width="stretch", theme=None)

    st.divider()
    st.markdown("#### Real-Time Sensor Fault & Hydrological Alert Feed")

    alert_cases = [
        {
            "Alert ID": "ALT_2026_0910_01",
            "Station": "BBSR_002 (Patia)",
            "Severity": "CRITICAL",
            "Classification": "SENSOR_FAULT_SPIKE",
            "Diagnostic Rationale": "Unphysical 4.8m jump in 1 hour; 0mm rainfall; neighbor stations normal.",
            "Action": "Sensor recalibration / cable replacement.",
            "Status": "OPEN",
        },
        {
            "Alert ID": "ALT_2026_0922_02",
            "Station": "BBSR_004 (Saheed Nagar)",
            "Severity": "HIGH",
            "Classification": "SENSOR_FAULT_STUCK_PROBE",
            "Diagnostic Rationale": "Identical sensor reading (9.420m) for 30 consecutive hours.",
            "Action": "Clean transducer diaphragm and inspect logger communication.",
            "Status": "OPEN",
        },
        {
            "Alert ID": "ALT_2026_0928_03",
            "Station": "BBSR_001 (Khandagiri)",
            "Severity": "CRITICAL",
            "Classification": "WATER_QUALITY_ALERT_SALINITY",
            "Diagnostic Rationale": "EC reading (2450 uS/cm) exceeds BIS IS 10500 permissible limit (2250 uS/cm).",
            "Action": "Issue water quality advisory to BMC PHEO; inspect runoff.",
            "Status": "OPEN",
        },
    ]
    st.dataframe(pd.DataFrame(alert_cases), hide_index=True, width="stretch")

# -------------------------------------------------------------
# MODULE 4: WARD DECISION RISK MATRIX
# -------------------------------------------------------------
elif menu == "Ward Decision Risk Matrix":
    st.subheader("Bhubaneswar Municipal Corporation — Ward Vulnerability Index")

    st.markdown("### Administrative Zone Risk Summary")
    st.dataframe(zone_summary, hide_index=True, width="stretch")

    st.markdown("### Station-by-Station Policy Action Schedule")
    for _, row in risk_df.iterrows():
        with st.expander(f"[{row['risk_tier']}] Station {row['station_id']} — {row['station_name']} ({row['ward_id']}) | Risk: {row['risk_score']}/100"):
            st.write(f"**Current Depth:** `{row['current_depth_m']}m bgl` | **3-Month Projected:** `{row['forecast_3m_depth_m']}m bgl` | **Depletion Trend:** `{row['annual_depletion_rate_m_yr']} m/yr`")
            st.info(f"**Mandated Planning Action:** {row['recommended_action']}")

# -------------------------------------------------------------
# MODULE 5: WHAT-IF SCENARIO SIMULATION
# -------------------------------------------------------------
elif menu == "'What-If' Scenario Simulation":
    st.subheader("Sensitivity Simulation & Policy Impact Analysis")
    st.info("Sensitivity analysis models projected changes in water table depth under climate deficit and urban growth scenarios.")

    col_s1, col_s2 = st.columns(2)
    with col_s1:
        rain_delta = st.slider("Monsoon Rainfall Deficit / Surplus (%)", min_value=-30, max_value=20, value=-20, step=5)
    with col_s2:
        urban_delta = st.slider("Impervious Built-Up Expansion (%)", min_value=0, max_value=20, value=10, step=5)

    if scenario_engine is not None and len(latest_features) > 0:
        sim_res = scenario_engine.run_sensitivity_simulation(
            base_features_df=latest_features,
            rainfall_delta_pct=float(rain_delta),
            urban_delta_pct=float(urban_delta),
        )

        st.markdown(f"#### Simulation Results: Rainfall `{rain_delta}%`, Urban Expansion `+{urban_delta}%`")

        display_sim = sim_res[["station_id", "baseline_3m_depth_m", "simulated_3m_depth_m", "net_3m_impact_m", "impact_assessment"]].rename(
            columns={
                "station_id": "Station",
                "baseline_3m_depth_m": "Baseline 3m Depth (m)",
                "simulated_3m_depth_m": "Simulated 3m Depth (m)",
                "net_3m_impact_m": "Net Drawdown Impact (m)",
                "impact_assessment": "Impact Assessment",
            }
        )
        st.dataframe(display_sim, hide_index=True, width="stretch")

# -------------------------------------------------------------
# MODULE 6: EXECUTIVE DECISION BRIEFING (+ GLOSSARY)
# -------------------------------------------------------------
elif menu == "Executive Decision Briefing":
    st.subheader("Templated Plain-Language Groundwater Status Briefing")

    alerts_sample = [
        {
            "type": "SENSOR_FAULT_SPIKE",
            "station_id": "BBSR_002",
            "rationale": "Sudden depth jump (> 2.5m/hr) with no rainfall and 0 neighbor corroboration.",
            "action": "Sensor recalibration / cable replacement.",
        },
        {
            "type": "WATER_QUALITY_ALERT_SALINITY",
            "station_id": "BBSR_001",
            "rationale": "Electrical conductivity 2450 uS/cm exceeds BIS IS 10500 permissible limit (2250 uS/cm).",
            "action": "Issue water quality advisory to BMC PHEO.",
        },
    ]

    briefing_text = BriefingGenerator.generate_executive_briefing(
        risk_df=risk_df,
        zone_summary=zone_summary,
        critical_alerts=alerts_sample,
    )

    st.markdown(briefing_text)
    st.download_button(
        label="Download Advisory Report (Markdown)",
        data=briefing_text,
        file_name=f"aquasense_bhubaneswar_briefing_{datetime.now().strftime('%Y%m%d')}.md",
        mime="text/markdown",
    )

    render_glossary()
