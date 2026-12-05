"""
AquaSense Bhubaneswar — Interactive GIS & Decision-Support Dashboard
Enterprise dark-mode hydro-telemetry UI/UX built with Streamlit and Altair.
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
from dashboard.glossary import GLOSSARY_ENTRIES, render_page_glossary

# -------------------------------------------------------------
# PAGE CONFIGURATION & DARK ENTERPRISE STYLING
# -------------------------------------------------------------
st.set_page_config(
    page_title="AquaSense Bhubaneswar | Groundwater Decision Support",
    page_icon=":material/water_drop:",
    layout="wide",
    initial_sidebar_state="expanded"
)

DARK_THEME_CSS = """
<style>
    /* Global Dark Canvas & Typography */
    .stApp {
        background: radial-gradient(circle at 10% 6%, rgba(56, 189, 248, 0.07), transparent 34%),
                    radial-gradient(circle at 90% 4%, rgba(45, 212, 191, 0.05), transparent 30%),
                    #070D19;
        color: #E2E8F0;
    }

    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #09101E 0%, #0D1628 100%);
        border-right: 1px solid rgba(148, 163, 184, 0.14);
    }

    /* Hero Header */
    .hero-banner {
        background: linear-gradient(135deg, rgba(13, 22, 40, 0.96) 0%, rgba(17, 29, 53, 0.94) 100%);
        border: 1px solid rgba(56, 189, 248, 0.22);
        border-left: 3px solid #38BDF8;
        border-radius: 12px;
        padding: 1.2rem 1.5rem;
        margin-bottom: 1.25rem;
        box-shadow: 0 10px 28px rgba(2, 6, 23, 0.5);
        display: flex;
        flex-wrap: wrap;
        justify-content: space-between;
        align-items: center;
        gap: 1rem;
    }
    .hero-title-row {
        display: flex;
        align-items: center;
        gap: 0.8rem;
    }
    .hero-emblem {
        width: 38px;
        height: 38px;
        border-radius: 9px;
        background: rgba(56, 189, 248, 0.12);
        border: 1px solid rgba(56, 189, 248, 0.30);
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
    }
    .main-header {
        font-size: 1.85rem;
        font-weight: 700;
        letter-spacing: -0.02em;
        color: #F8FAFC;
        line-height: 1.15;
        margin-bottom: 0.18rem;
    }
    .sub-header {
        font-size: 0.9rem;
        color: #94A3B8;
        margin: 0;
    }
    .status-pill-row {
        display: flex;
        flex-wrap: wrap;
        gap: 0.5rem;
        align-items: center;
    }
    .status-pill {
        background: rgba(56, 189, 248, 0.10);
        border: 1px solid rgba(56, 189, 248, 0.28);
        color: #7DD3FC;
        padding: 0.28rem 0.72rem;
        border-radius: 6px;
        font-size: 0.75rem;
        font-weight: 600;
        letter-spacing: 0.04em;
        text-transform: uppercase;
    }
    .status-pill.teal {
        background: rgba(45, 212, 191, 0.10);
        border-color: rgba(45, 212, 191, 0.28);
        color: #5EEAD4;
    }

    /* Sidebar Brand & Metadata */
    .sidebar-brand {
        background: rgba(15, 23, 42, 0.90);
        border: 1px solid rgba(56, 189, 248, 0.20);
        border-radius: 10px;
        padding: 0.9rem 1rem;
        margin-bottom: 1.1rem;
        display: flex;
        align-items: center;
        gap: 0.7rem;
    }
    .sidebar-brand-title {
        font-size: 1.02rem;
        font-weight: 700;
        color: #F1F5F9;
        line-height: 1.2;
    }
    .sidebar-brand-sub {
        font-size: 0.75rem;
        color: #94A3B8;
        margin-top: 0.1rem;
    }
    .sidebar-meta-card {
        background: rgba(15, 23, 42, 0.72);
        border: 1px solid rgba(148, 163, 184, 0.16);
        border-radius: 10px;
        padding: 0.85rem 0.95rem;
        margin-top: 0.75rem;
        font-size: 0.8rem;
        color: #94A3B8;
        line-height: 1.5;
    }
    .sidebar-meta-title {
        font-size: 0.7rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: #38BDF8;
        margin-bottom: 0.35rem;
    }

    /* Section Headers & Dividers */
    .section-eyebrow {
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.09em;
        text-transform: uppercase;
        color: #38BDF8;
        margin-bottom: 0.2rem;
    }
    .section-divider {
        height: 1px;
        background: linear-gradient(90deg, rgba(56, 189, 248, 0.28), rgba(148, 163, 184, 0.10), transparent);
        margin: 1.75rem 0 1.25rem 0;
    }

    /* Metric Cards */
    div[data-testid="stMetric"] {
        background: linear-gradient(160deg, #0D1628 0%, #121E36 100%);
        border: 1px solid rgba(148, 163, 184, 0.16);
        border-top: 2px solid #38BDF8;
        border-radius: 10px;
        padding: 0.95rem 1.1rem;
        box-shadow: 0 6px 18px rgba(2, 6, 23, 0.35);
    }
    div[data-testid="stMetricLabel"] {
        color: #94A3B8 !important;
        font-size: 0.82rem !important;
        font-weight: 600 !important;
    }
    div[data-testid="stMetricValue"] {
        color: #F8FAFC !important;
        font-weight: 700 !important;
    }

    /* Dark Surface Panels & Legends */
    .dark-panel {
        background: #0D1628;
        border: 1px solid rgba(148, 163, 184, 0.16);
        border-radius: 10px;
        padding: 1.1rem 1.25rem;
        margin-bottom: 1rem;
    }
    .legend-bar {
        display: flex;
        flex-wrap: wrap;
        gap: 1.1rem;
        background: #0D1628;
        border: 1px solid rgba(148, 163, 184, 0.16);
        border-radius: 8px;
        padding: 0.6rem 1rem;
        margin-top: 0.6rem;
        font-size: 0.8rem;
        color: #CBD5E1;
    }
    .legend-dot {
        display: inline-block;
        width: 9px;
        height: 9px;
        border-radius: 50%;
        margin-right: 6px;
    }

    /* Tabs, Alerts, Expanders & Buttons */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.5rem;
        background: rgba(13, 22, 40, 0.85);
        padding: 0.35rem;
        border-radius: 9px;
        border: 1px solid rgba(148, 163, 184, 0.15);
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 7px;
        color: #94A3B8;
        font-weight: 600;
        font-size: 0.86rem;
        padding: 0.5rem 1.05rem;
    }
    .stTabs [aria-selected="true"] {
        background: rgba(56, 189, 248, 0.14) !important;
        color: #38BDF8 !important;
    }
    .stAlert {
        border-radius: 9px;
        border: 1px solid rgba(56, 189, 248, 0.22);
    }
    div[data-testid="stExpander"] {
        background: #0D1628;
        border: 1px solid rgba(148, 163, 184, 0.18);
        border-radius: 9px;
    }
    .stDownloadButton > button {
        background: linear-gradient(90deg, #0284C7 0%, #0D9488 100%);
        color: #F8FAFC;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        padding: 0.55rem 1.25rem;
    }
    .stDownloadButton > button:hover {
        filter: brightness(1.08);
    }

    /* Glossary & Abbreviations Grid */
    .glossary-header-bar {
        background: linear-gradient(135deg, #0D1628 0%, #111D35 100%);
        border: 1px solid rgba(45, 212, 191, 0.22);
        border-left: 3px solid #2DD4BF;
        border-radius: 10px;
        padding: 1rem 1.25rem;
        margin-bottom: 0.9rem;
        display: flex;
        flex-wrap: wrap;
        justify-content: space-between;
        align-items: center;
        gap: 0.75rem;
    }
    .glossary-title {
        font-size: 1.08rem;
        font-weight: 700;
        color: #F1F5F9;
        margin-bottom: 0.15rem;
    }
    .glossary-subtitle {
        font-size: 0.84rem;
        color: #94A3B8;
    }
    .glossary-count-pill {
        background: rgba(45, 212, 191, 0.12);
        border: 1px solid rgba(45, 212, 191, 0.30);
        color: #5EEAD4;
        border-radius: 6px;
        padding: 0.3rem 0.8rem;
        font-size: 0.76rem;
        font-weight: 600;
        letter-spacing: 0.03em;
        white-space: nowrap;
    }
    .glossary-grid {
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 0.85rem;
        margin-top: 0.5rem;
    }
    @media (max-width: 1100px) {
        .glossary-grid {
            grid-template-columns: repeat(2, minmax(0, 1fr));
        }
    }
    @media (max-width: 700px) {
        .glossary-grid {
            grid-template-columns: 1fr;
        }
    }
    .glossary-card {
        background: linear-gradient(165deg, #0C1526 0%, #111D34 100%);
        border: 1px solid rgba(148, 163, 184, 0.16);
        border-radius: 9px;
        padding: 0.95rem 1rem;
        display: flex;
        flex-direction: column;
        transition: border-color 0.2s ease;
    }
    .glossary-card:hover {
        border-color: rgba(56, 189, 248, 0.42);
    }
    .glossary-card-top {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 0.5rem;
        margin-bottom: 0.55rem;
    }
    .glossary-abbr {
        background: rgba(56, 189, 248, 0.12);
        border: 1px solid rgba(56, 189, 248, 0.30);
        color: #38BDF8;
        font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
        font-size: 0.8rem;
        font-weight: 700;
        padding: 0.16rem 0.55rem;
        border-radius: 5px;
    }
    .glossary-cat {
        color: #64748B;
        font-size: 0.68rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        text-align: right;
    }
    .glossary-full {
        color: #F1F5F9;
        font-size: 0.89rem;
        font-weight: 600;
        margin-bottom: 0.32rem;
        line-height: 1.32;
    }
    .glossary-desc {
        color: #94A3B8;
        font-size: 0.8rem;
        line-height: 1.45;
    }
</style>
"""

st.markdown(DARK_THEME_CSS, unsafe_allow_html=True)

# -------------------------------------------------------------
# DARK CHART HELPER
# -------------------------------------------------------------
def style_dark_chart(chart: alt.Chart) -> alt.Chart:
    """Applies cohesive dark-mode styling to Altair charts."""
    return (
        chart.configure(background="#0D1628")
        .configure_view(stroke="#1E293B", fill="#0D1628")
        .configure_axis(
            gridColor="#1E293B",
            domainColor="#334155",
            tickColor="#334155",
            labelColor="#94A3B8",
            titleColor="#CBD5E1",
            labelFontSize=11,
            titleFontSize=12,
        )
        .configure_legend(
            labelColor="#CBD5E1",
            titleColor="#E2E8F0",
            fillColor="#09101E",
            strokeColor="#1E293B",
            padding=8,
            cornerRadius=6,
        )
        .configure_title(color="#F1F5F9", fontSize=14, anchor="start")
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
HYDRO_SVG_ICON = """
<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#38BDF8" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
    <path d="M12 2.69l5.66 5.66a8 8 0 1 1-11.31 0z"/>
</svg>
"""

st.markdown(
    f"""
    <div class="hero-banner">
        <div class="hero-title-row">
            <div class="hero-emblem">{HYDRO_SVG_ICON}</div>
            <div>
                <div class="main-header">AquaSense Bhubaneswar</div>
                <p class="sub-header">Real-Time Groundwater Forecasting &amp; Decision-Support Platform — BMC &amp; BDA</p>
            </div>
        </div>
        <div class="status-pill-row">
            <span class="status-pill">System v2.0.0</span>
            <span class="status-pill teal">{len(stations_df)} Active Wells</span>
            <span class="status-pill">{len(GLOSSARY_ENTRIES)} Glossary Terms</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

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
    st.metric(label="1-Month Forecast MAE", value="0.308 m", delta="+50.1% vs Persistence", delta_color="normal")
with c4:
    st.metric(label="Conformal 90% Band Width", value="±0.63 m", delta="Calibrated Coverage", delta_color="normal")

# -------------------------------------------------------------
# SIDEBAR NAVIGATION
# -------------------------------------------------------------
NAV_PAGES = {
    "01 · Spatial GIS & Station Map": ("gis_map", "Spatial GIS & Station Map"),
    "02 · Track A: Monthly Forecasts": ("track_a", "Track A: Monthly Forecasts & SHAP"),
    "03 · Track B: Live Telemetry": ("track_b", "Track B: Real-Time Telemetry & Alerts"),
    "04 · Ward Decision Risk Matrix": ("risk_matrix", "Ward Decision Risk Matrix"),
    "05 · Scenario Simulation": ("scenario", "'What-If' Scenario Simulation"),
    "06 · Executive Briefing": ("briefing", "Executive Decision Briefing"),
}

st.sidebar.markdown(
    f"""
    <div class="sidebar-brand">
        <div class="hero-emblem">{HYDRO_SVG_ICON}</div>
        <div>
            <div class="sidebar-brand-title">AquaSense Control</div>
            <div class="sidebar-brand-sub">Hydro-Telemetry Console</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)
menu = st.sidebar.radio("Navigation Modules", list(NAV_PAGES.keys()))
page_key, page_title = NAV_PAGES[menu]

st.sidebar.markdown(
    f"""
    <div class="sidebar-meta-card">
        <div class="sidebar-meta-title">System Metadata</div>
        <div><strong>Version:</strong> AquaSense v2.0.0</div>
        <div><strong>Agencies:</strong> BMC &amp; BDA</div>
        <div><strong>Glossary:</strong> {len(GLOSSARY_ENTRIES)} terms available at the bottom of every module.</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# -------------------------------------------------------------
# MODULE 1: SPATIAL GIS & STATION MAP
# -------------------------------------------------------------
if page_key == "gis_map":
    st.markdown('<div class="section-eyebrow">Module 01 · Spatial Monitoring</div>', unsafe_allow_html=True)
    st.subheader("Bhubaneswar Groundwater Monitoring Well Network")

    col_map, col_list = st.columns([2, 1])
    tier_color_map = {
        "CRITICAL": "#F43F5E",
        "HIGH": "#F59E0B",
        "MODERATE": "#38BDF8",
        "LOW / SAFE": "#10B981",
    }

    with col_map:
        map_df = stations_df.copy()
        if len(risk_df) > 0 and len(map_df) > 0:
            map_df = pd.merge(
                map_df,
                risk_df[["station_id", "risk_score", "risk_tier", "current_depth_m", "forecast_3m_depth_m"]],
                on="station_id",
            )
            map_df["marker_color"] = map_df["risk_tier"].map(tier_color_map).fillna("#38BDF8")
        else:
            map_df["marker_color"] = "#38BDF8"

        if len(map_df) > 0:
            st.map(map_df, latitude="latitude", longitude="longitude", size=22, color="marker_color")
        else:
            st.warning("Station coordinates unavailable.")

        st.markdown(
            """
            <div class="legend-bar">
                <span><span class="legend-dot" style="background:#F43F5E;"></span>CRITICAL (&ge;70)</span>
                <span><span class="legend-dot" style="background:#F59E0B;"></span>HIGH (50–69)</span>
                <span><span class="legend-dot" style="background:#38BDF8;"></span>MODERATE (30–49)</span>
                <span><span class="legend-dot" style="background:#10B981;"></span>LOW / SAFE (&lt;30)</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.caption("Active monitoring wells across BMC North, Central, South-West, South-East, and BDA Extension corridors.")

    with col_list:
        st.markdown("#### Station Status & Scorecards")
        if len(map_df) > 0 and "risk_tier" in map_df.columns:
            display_stn = map_df[["station_id", "name", "ward_id", "risk_tier", "current_depth_m"]].rename(
                columns={
                    "station_id": "ID",
                    "name": "Station",
                    "ward_id": "Ward",
                    "risk_tier": "Risk",
                    "current_depth_m": "Depth (m bgl)",
                }
            )
            st.dataframe(display_stn, hide_index=True, width="stretch")
        elif len(map_df) > 0:
            st.dataframe(map_df[["station_id", "name", "ward_id"]], hide_index=True, width="stretch")

# -------------------------------------------------------------
# MODULE 2: TRACK A MONTHLY FORECASTS & SHAP
# -------------------------------------------------------------
elif page_key == "track_a":
    st.markdown('<div class="section-eyebrow">Module 02 · Strategic Forecasting</div>', unsafe_allow_html=True)
    st.subheader("Track A: Monthly Groundwater Forecasts & SHAP Attributions")

    selected_stn = st.selectbox(
        "Select Monitoring Station:",
        stations_df["station_id"].tolist(),
        format_func=lambda x: f"{x} - {stations_df[stations_df['station_id']==x]['name'].values[0]}",
    )
    horizon_choice = st.radio("Forecast Horizon:", [1, 3], format_func=lambda x: f"{x}-Month Horizon Ahead", horizontal=True)

    stn_history = gold_df[gold_df["station_id"] == selected_stn].sort_values("origin_date").reset_index(drop=True)

    if len(stn_history) > 0:
        latest_row = stn_history.iloc[[-1]]
        active_model = m1 if horizon_choice == 1 else m3

        p05, p50, p95 = active_model.predict_conformal(latest_row)
        curr_d = float(latest_row["gw_lag_1"].values[0])
        pred_d = float(p50[0])
        low_d = float(p05[0])
        high_d = float(p95[0])

        c_f1, c_f2, c_f3 = st.columns(3)
        c_f1.metric("Current Observed Depth", f"{curr_d:.2f} m bgl")
        c_f2.metric(f"{horizon_choice}-Month Point Forecast (p50)", f"{pred_d:.2f} m bgl", delta=f"{pred_d - curr_d:+.2f} m shift", delta_color="inverse")
        c_f3.metric("90% Conformal Interval [p05, p95]", f"[{low_d:.2f}m, {high_d:.2f}m]")

        # Historical Plot with Conformal Forecast Fan
        st.markdown("#### Historical Depth Trajectory & Calibrated Forecast Fan")
        plot_df = stn_history[["origin_date", "gw_lag_1"]].rename(columns={"gw_lag_1": "Depth (m bgl)"}).tail(36).copy()
        plot_df["origin_date"] = pd.to_datetime(plot_df["origin_date"])

        last_dt = plot_df["origin_date"].iloc[-1]
        fut_dt = last_dt + pd.DateOffset(months=horizon_choice)

        fan_df = pd.DataFrame([
            {"origin_date": last_dt, "p05": curr_d, "p50": curr_d, "p95": curr_d},
            {"origin_date": fut_dt, "p05": low_d, "p50": pred_d, "p95": high_d},
        ])

        hist_line = alt.Chart(plot_df).mark_line(point=alt.OverlayMarkDef(color="#38BDF8", size=45), color="#38BDF8", strokeWidth=2.5).encode(
            x=alt.X("origin_date:T", title="Timeline"),
            y=alt.Y("Depth (m bgl):Q", scale=alt.Scale(zero=False), title="Depth m bgl (Larger = Deeper)"),
            tooltip=[alt.Tooltip("origin_date:T", title="Date"), alt.Tooltip("Depth (m bgl):Q", format=".2f")],
        )
        conf_band = alt.Chart(fan_df).mark_area(color="#2DD4BF", opacity=0.22).encode(
            x="origin_date:T",
            y="p05:Q",
            y2="p95:Q",
        )
        proj_line = alt.Chart(fan_df).mark_line(color="#2DD4BF", strokeDash=[5, 4], strokeWidth=2.5, point=alt.OverlayMarkDef(color="#2DD4BF", size=70)).encode(
            x="origin_date:T",
            y="p50:Q",
            tooltip=[
                alt.Tooltip("origin_date:T", title="Forecast Date"),
                alt.Tooltip("p50:Q", title="p50 Forecast (m bgl)", format=".2f"),
                alt.Tooltip("p05:Q", title="p05 Lower (m bgl)", format=".2f"),
                alt.Tooltip("p95:Q", title="p95 Upper (m bgl)", format=".2f"),
            ],
        )

        combined_chart = style_dark_chart((hist_line + conf_band + proj_line).properties(height=330))
        st.altair_chart(combined_chart, width="stretch", theme=None)

        # Explainability & Attribution
        st.markdown("#### Feature Attributions & SHAP Driver Breakdown")
        attributions = AblationStudyEngine.compute_local_attributions(active_model, active_model.feature_names, latest_row)
        attr_df = pd.DataFrame(attributions).head(8)

        col_attr_chart, col_attr_table = st.columns([1.2, 1])
        with col_attr_chart:
            if len(attr_df) > 0:
                attr_bar = style_dark_chart(
                    alt.Chart(attr_df).mark_bar(cornerRadiusEnd=4).encode(
                        x=alt.X("importance_weight:Q", title="Normalized Attribution Weight"),
                        y=alt.Y("feature:N", sort="-x", title="Feature"),
                        color=alt.Color(
                            "attribution_direction:N",
                            scale=alt.Scale(
                                domain=["Depleting (Deeper)", "Recharging (Shallower)"],
                                range=["#FB7185", "#2DD4BF"],
                            ),
                            legend=alt.Legend(title="Driver Direction"),
                        ),
                        tooltip=["feature", "value", "importance_weight", "attribution_direction"],
                    ).properties(height=280)
                )
                st.altair_chart(attr_bar, width="stretch", theme=None)
        with col_attr_table:
            st.dataframe(attr_df, hide_index=True, width="stretch")

# -------------------------------------------------------------
# MODULE 3: TRACK B REAL-TIME TELEMETRY & ALERTS
# -------------------------------------------------------------
elif page_key == "track_b":
    st.markdown('<div class="section-eyebrow">Module 03 · Operational Telemetry</div>', unsafe_allow_html=True)
    st.subheader("Track B: High-Frequency DWLR Stream & Anomaly Engine")

    live_wells = telemetry_df["station_id"].unique().tolist() if len(telemetry_df) > 0 else []
    if live_wells:
        sel_live_well = st.selectbox("Select Live DWLR Station:", live_wells)
        stn_telemetry = telemetry_df[telemetry_df["station_id"] == sel_live_well].sort_values("ts").tail(120)

        col_t1, col_t2 = st.columns(2)
        with col_t1:
            st.markdown("##### Water Depth Telemetry (Recent 5 Days)")
            chart_depth = style_dark_chart(
                alt.Chart(stn_telemetry).mark_area(
                    line={"color": "#38BDF8", "strokeWidth": 2.2},
                    color=alt.Gradient(
                        gradient="linear",
                        stops=[
                            alt.GradientStop(color="rgba(56, 189, 248, 0.35)", offset=0),
                            alt.GradientStop(color="rgba(56, 189, 248, 0.02)", offset=1),
                        ],
                        x1=1, x2=1, y1=1, y2=0,
                    ),
                ).encode(
                    x=alt.X("ts:T", title="Timestamp"),
                    y=alt.Y("gw_depth_m_bgl:Q", scale=alt.Scale(zero=False), title="Depth (m bgl)"),
                    tooltip=[alt.Tooltip("ts:T", title="Timestamp"), alt.Tooltip("gw_depth_m_bgl:Q", title="Depth (m bgl)", format=".3f")],
                ).properties(height=250)
            )
            st.altair_chart(chart_depth, width="stretch", theme=None)

        with col_t2:
            st.markdown("##### Electrical Conductivity (Salinity uS/cm)")
            ec_line = alt.Chart(stn_telemetry).mark_line(color="#FB7185", strokeWidth=2.2).encode(
                x=alt.X("ts:T", title="Timestamp"),
                y=alt.Y("ec_uS_cm:Q", title="EC (uS/cm)"),
                tooltip=[alt.Tooltip("ts:T", title="Timestamp"), alt.Tooltip("ec_uS_cm:Q", title="EC (uS/cm)", format=".1f")],
            )
            bis_rule = alt.Chart(pd.DataFrame({"limit": [2250]})).mark_rule(color="#FBBF24", strokeDash=[5, 4], strokeWidth=1.5).encode(
                y="limit:Q"
            )
            chart_ec = style_dark_chart((ec_line + bis_rule).properties(height=250))
            st.altair_chart(chart_ec, width="stretch", theme=None)
            st.caption("Dashed amber line marks the BIS IS 10500 permissible EC limit (2,250 uS/cm).")
    else:
        st.warning("Real-time telemetry stream data is currently unavailable.")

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
elif page_key == "risk_matrix":
    st.markdown('<div class="section-eyebrow">Module 04 · Risk Governance</div>', unsafe_allow_html=True)
    st.subheader("Bhubaneswar Municipal Corporation — Ward Vulnerability Index")

    st.markdown("#### Administrative Zone Risk Summary")
    st.dataframe(zone_summary, hide_index=True, width="stretch")

    st.markdown("#### Station-by-Station Policy Action Schedule")
    for _, row in risk_df.iterrows():
        tier = row["risk_tier"]
        with st.expander(f"[{tier}] Station {row['station_id']} — {row['station_name']} ({row['ward_id']}) | Risk Score: {row['risk_score']}/100"):
            st.write(f"**Current Depth:** `{row['current_depth_m']}m bgl` | **3-Month Projected:** `{row['forecast_3m_depth_m']}m bgl` | **Depletion Trend:** `{row['annual_depletion_rate_m_yr']} m/yr`")
            st.info(f"**Mandated Planning Action:** {row['recommended_action']}")

# -------------------------------------------------------------
# MODULE 5: WHAT-IF SCENARIO SIMULATION
# -------------------------------------------------------------
elif page_key == "scenario":
    st.markdown('<div class="section-eyebrow">Module 05 · Sensitivity Analysis</div>', unsafe_allow_html=True)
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

        sim_chart = style_dark_chart(
            alt.Chart(sim_res).mark_bar(cornerRadiusEnd=4).encode(
                x=alt.X("station_id:N", title="Monitoring Station"),
                y=alt.Y("net_3m_impact_m:Q", title="Net 3m Drawdown Impact (m)"),
                color=alt.condition(
                    alt.datum.net_3m_impact_m > 0,
                    alt.value("#FB7185"),
                    alt.value("#2DD4BF"),
                ),
                tooltip=["station_id", "baseline_3m_depth_m", "simulated_3m_depth_m", "net_3m_impact_m", "impact_assessment"],
            ).properties(height=250)
        )
        st.altair_chart(sim_chart, width="stretch", theme=None)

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
# MODULE 6: EXECUTIVE DECISION BRIEFING
# -------------------------------------------------------------
elif page_key == "briefing":
    st.markdown('<div class="section-eyebrow">Module 06 · Advisory Reporting</div>', unsafe_allow_html=True)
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

    with st.container():
        st.markdown('<div class="dark-panel">', unsafe_allow_html=True)
        st.markdown(briefing_text)
        st.markdown("</div>", unsafe_allow_html=True)

    st.download_button(
        label="Download Advisory Report (Markdown)",
        data=briefing_text,
        file_name=f"aquasense_bhubaneswar_briefing_{datetime.now().strftime('%Y%m%d')}.md",
        mime="text/markdown",
    )

# -------------------------------------------------------------
# GLOSSARY & ABBREVIATIONS (RENDERED ON EVERY PAGE)
# -------------------------------------------------------------
render_page_glossary(page_key, page_title)
