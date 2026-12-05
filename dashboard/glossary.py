"""
Glossary & Abbreviation Reference Module for AquaSense Bhubaneswar.
Provides page-specific and searchable full-system abbreviation glossaries
for groundwater hydrogeology, telemetry, AI/ML forecasting, and municipal governance.
"""

from html import escape
from typing import Dict, List
import streamlit as st

GLOSSARY_ENTRIES: List[Dict[str, str]] = [
    # --- Municipal & Institutional ---
    {
        "abbr": "BMC",
        "full_form": "Bhubaneswar Municipal Corporation",
        "category": "Municipal & Standards",
        "description": "Primary urban local body governing municipal wards, drainage, and water-supply planning in Bhubaneswar."
    },
    {
        "abbr": "BDA",
        "full_form": "Bhubaneswar Development Authority",
        "category": "Municipal & Standards",
        "description": "Statutory planning authority overseeing zoning, land-use regulation, and peripheral urban growth corridors."
    },
    {
        "abbr": "PHEO",
        "full_form": "Public Health Engineering Organisation",
        "category": "Municipal & Standards",
        "description": "Odisha state engineering agency responsible for urban drinking-water distribution and water-quality advisories."
    },
    {
        "abbr": "CGWB",
        "full_form": "Central Ground Water Board",
        "category": "Municipal & Standards",
        "description": "Apex national agency operating regional groundwater observation wells and aquifer assessments across Odisha."
    },
    {
        "abbr": "BBSR",
        "full_form": "Bhubaneswar",
        "category": "Municipal & Standards",
        "description": "City prefix used across monitoring station identifiers (e.g., BBSR_001 through BBSR_010)."
    },
    {
        "abbr": "WRIS",
        "full_form": "Water Resources Information System (India-WRIS)",
        "category": "Municipal & Standards",
        "description": "National portal aggregating hydrological observation records and groundwater monitoring data."
    },
    {
        "abbr": "BIS IS 10500",
        "full_form": "Bureau of Indian Standards — Drinking Water Specification",
        "category": "Municipal & Standards",
        "description": "National drinking-water safety standard; defines the 2,250 uS/cm permissible electrical conductivity limit."
    },
    {
        "abbr": "NWDP",
        "full_form": "National Water Development / Hydrology Telemetry Network",
        "category": "Municipal & Standards",
        "description": "Telemetry data source tag identifying automated real-time groundwater sensor streams."
    },

    # --- Hydrology & Water Quality ---
    {
        "abbr": "GW",
        "full_form": "Groundwater",
        "category": "Hydrology & Water Quality",
        "description": "Subsurface water stored within saturated soil, alluvial sediments, laterite, and fractured rock aquifers."
    },
    {
        "abbr": "m bgl",
        "full_form": "Meters Below Ground Level",
        "category": "Hydrology & Water Quality",
        "description": "Standard vertical depth to the water table from the land surface; larger values indicate a deeper, more depleted aquifer."
    },
    {
        "abbr": "m/yr",
        "full_form": "Meters per Year",
        "category": "Hydrology & Water Quality",
        "description": "Annualized groundwater depletion or recovery trend rate used in ward vulnerability scoring."
    },
    {
        "abbr": "m/hr",
        "full_form": "Meters per Hour",
        "category": "Hydrology & Water Quality",
        "description": "Hourly rate of water-level change; jumps exceeding 2.5 m/hr without rainfall trigger spike-fault flags."
    },
    {
        "abbr": "DWLR",
        "full_form": "Digital Water Level Recorder",
        "category": "Hydrology & Water Quality",
        "description": "Automated pressure-transducer logger installed in observation wells to stream high-frequency depth & temperature data."
    },
    {
        "abbr": "EC",
        "full_form": "Electrical Conductivity",
        "category": "Hydrology & Water Quality",
        "description": "Measure of water's ability to conduct electrical current, serving as a real-time proxy for salinity and dissolved solids."
    },
    {
        "abbr": "uS/cm",
        "full_form": "Microsiemens per Centimeter",
        "category": "Hydrology & Water Quality",
        "description": "Standard unit for electrical conductivity (EC) in groundwater quality monitoring."
    },
    {
        "abbr": "pH",
        "full_form": "Potential of Hydrogen",
        "category": "Hydrology & Water Quality",
        "description": "Logarithmic scale (0–14) measuring acidity or alkalinity of groundwater samples."
    },
    {
        "abbr": "mg/L",
        "full_form": "Milligrams per Liter",
        "category": "Hydrology & Water Quality",
        "description": "Mass concentration unit used for dissolved chemical constituents such as nitrate in telemetry streams."
    },
    {
        "abbr": "V",
        "full_form": "Volts (Logger Battery Voltage)",
        "category": "Hydrology & Water Quality",
        "description": "Power supply potential of solar/lithium DWLR field units; readings below 3.2 V trigger low-battery maintenance alerts."
    },

    # --- Telemetry & Quality Control ---
    {
        "abbr": "QC",
        "full_form": "Quality Control",
        "category": "Telemetry & QC",
        "description": "Automated stream-validation pipeline screening telemetry for range violations, spikes, and flatline stuck probes."
    },
    {
        "abbr": "DQ",
        "full_form": "Data Quality",
        "category": "Telemetry & QC",
        "description": "Station-level scorecard evaluating record completeness, outlier frequency, and reporting latency (Tiers A–C)."
    },
    {
        "abbr": "CUSUM",
        "full_form": "Cumulative Sum Control Chart",
        "category": "Telemetry & QC",
        "description": "Sequential change-point detection method used in Track B to identify sustained shifts in groundwater telemetry."
    },
    {
        "abbr": "MAD",
        "full_form": "Median Absolute Deviation",
        "category": "Telemetry & QC",
        "description": "Robust statistical dispersion metric used to detect anomalous first-difference spikes in groundwater depth series."
    },
    {
        "abbr": "ALT",
        "full_form": "Alert Identifier",
        "category": "Telemetry & QC",
        "description": "Prefix for structured telemetry and water-quality incident tickets (e.g., ALT_2026_0910_01)."
    },

    # --- Geospatial & Climate ---
    {
        "abbr": "GIS",
        "full_form": "Geographic Information System",
        "category": "Geospatial & Climate",
        "description": "Spatial mapping framework linking monitoring wells, ward boundaries, terrain, and BDA planning zones."
    },
    {
        "abbr": "API (Hydro)",
        "full_form": "Antecedent Precipitation Index",
        "category": "Geospatial & Climate",
        "description": "Exponentially decayed rainfall memory metric (API_t = P_t + 0.85 * API_{t-1}) capturing soil moisture & recharge lag."
    },
    {
        "abbr": "mm",
        "full_form": "Millimeters",
        "category": "Geospatial & Climate",
        "description": "Standard meteorological unit for rainfall accumulation and monsoon deficit/surplus sensitivity inputs."
    },
    {
        "abbr": "RH",
        "full_form": "Relative Humidity (%)",
        "category": "Geospatial & Climate",
        "description": "Atmospheric moisture percentage feature used in Track A meteorological forcing (rh_pct)."
    },
    {
        "abbr": "DEM",
        "full_form": "Digital Elevation Model",
        "category": "Geospatial & Climate",
        "description": "Gridded terrain elevation surface used to derive station altitude (elevation_m) and slope (slope_deg)."
    },
    {
        "abbr": "SRTM",
        "full_form": "Shuttle Radar Topography Mission",
        "category": "Geospatial & Climate",
        "description": "Satellite radar dataset providing terrain elevation and slope static features."
    },
    {
        "abbr": "GHSL",
        "full_form": "Global Human Settlement Layer",
        "category": "Geospatial & Climate",
        "description": "Multi-scale built-up density product quantifying impervious urban cover (250m to 2km buffers)."
    },
    {
        "abbr": "NDBI",
        "full_form": "Normalized Difference Built-up Index",
        "category": "Geospatial & Climate",
        "description": "Satellite remote-sensing index measuring urban impervious surface intensity around monitoring wells."
    },
    {
        "abbr": "NDVI",
        "full_form": "Normalized Difference Vegetation Index",
        "category": "Geospatial & Climate",
        "description": "Satellite vegetation greenness index inversely related to sealed urban cover and runoff."
    },
    {
        "abbr": "CRS",
        "full_form": "Coordinate Reference System",
        "category": "Geospatial & Climate",
        "description": "Spatial projection standard (EPSG:4326 geographic lat/lon and EPSG:32645 UTM Zone 45N for Bhubaneswar)."
    },

    # --- AI / ML & Forecasting ---
    {
        "abbr": "AI / ML",
        "full_form": "Artificial Intelligence / Machine Learning",
        "category": "AI/ML & Statistics",
        "description": "Data-driven forecasting and anomaly-detection algorithms powering Track A and Track B."
    },
    {
        "abbr": "GBM / LightGBM",
        "full_form": "Gradient Boosting Machine / Light Gradient-Boosting Machine",
        "category": "AI/ML & Statistics",
        "description": "Tree-ensemble champion model used for 1-month and 3-month groundwater depth forecasting."
    },
    {
        "abbr": "SHAP",
        "full_form": "SHapley Additive exPlanations",
        "category": "AI/ML & Statistics",
        "description": "Game-theoretic explainability method attributing each forecast to individual lag, rainfall, and urban drivers."
    },
    {
        "abbr": "MAE",
        "full_form": "Mean Absolute Error",
        "category": "AI/ML & Statistics",
        "description": "Average absolute forecast error in meters; champion achieves 0.308 m (1-month) and 0.353 m (3-month)."
    },
    {
        "abbr": "RMSE",
        "full_form": "Root Mean Squared Error",
        "category": "AI/ML & Statistics",
        "description": "Error metric emphasizing larger forecast deviations during seasonal monsoon transitions."
    },
    {
        "abbr": "R2",
        "full_form": "Coefficient of Determination",
        "category": "AI/ML & Statistics",
        "description": "Proportion of groundwater depth variance explained by the forecasting model (0.989 at 1-month horizon)."
    },
    {
        "abbr": "NSE",
        "full_form": "Nash-Sutcliffe Efficiency",
        "category": "AI/ML & Statistics",
        "description": "Hydrological goodness-of-fit skill score comparing model predictions against observed mean (target >= 0.65)."
    },
    {
        "abbr": "KGE",
        "full_form": "Kling-Gupta Efficiency",
        "category": "AI/ML & Statistics",
        "description": "Balanced hydrological metric combining correlation, bias, and variability ratios (target >= 0.70)."
    },
    {
        "abbr": "p05 / p50 / p95",
        "full_form": "5th, 50th (Median), and 95th Percentile Forecast Quantiles",
        "category": "AI/ML & Statistics",
        "description": "Point forecast (p50) bounded by a calibrated 90% Split Conformal Prediction Interval [p05, p95]."
    },
    {
        "abbr": "CV",
        "full_form": "Cross-Validation",
        "category": "AI/ML & Statistics",
        "description": "Temporal expanding-window evaluation confirming forecast stability across multi-year folds."
    },
    {
        "abbr": "LOWO",
        "full_form": "Leave-One-Well-Out Validation",
        "category": "AI/ML & Statistics",
        "description": "Spatial generalization check holding out an entire monitoring station during validation."
    },
    {
        "abbr": "ID",
        "full_form": "Identifier",
        "category": "Municipal & Standards",
        "description": "Unique code identifying a monitoring well (station_id), municipal ward (ward_id), or telemetry alert (alert_id)."
    },
]

_ENTRY_BY_ABBR: Dict[str, Dict[str, str]] = {item["abbr"]: item for item in GLOSSARY_ENTRIES}

PAGE_GLOSSARY_KEYS: Dict[str, List[str]] = {
    "gis_map": [
        "GIS", "BMC", "BDA", "CGWB", "BBSR", "GW", "m bgl", "DQ", "CRS", "ID", "MAE", "p05 / p50 / p95"
    ],
    "track_a": [
        "m bgl", "p05 / p50 / p95", "SHAP", "GBM / LightGBM", "MAE", "RMSE", "R2", "NSE", "KGE",
        "API (Hydro)", "NDBI", "NDVI", "DEM", "SRTM", "GHSL", "CV", "LOWO"
    ],
    "track_b": [
        "DWLR", "m bgl", "m/hr", "EC", "uS/cm", "BIS IS 10500", "PHEO", "QC", "CUSUM", "MAD",
        "pH", "mg/L", "V", "NWDP", "ALT"
    ],
    "risk_matrix": [
        "BMC", "BDA", "m bgl", "m/yr", "GW", "BBSR", "NDBI", "ID", "DQ"
    ],
    "scenario": [
        "mm", "API (Hydro)", "m bgl", "GHSL", "NDBI", "NDVI", "GBM / LightGBM", "BMC", "BDA"
    ],
    "briefing": [
        "BMC", "BDA", "CGWB", "PHEO", "m bgl", "m/yr", "EC", "uS/cm", "BIS IS 10500",
        "p05 / p50 / p95", "DWLR", "WRIS", "AI / ML"
    ],
}


def get_entries_for_page(page_key: str) -> List[Dict[str, str]]:
    """Returns ordered glossary entries relevant to a given dashboard page."""
    keys = PAGE_GLOSSARY_KEYS.get(page_key, [])
    entries = [_ENTRY_BY_ABBR[k] for k in keys if k in _ENTRY_BY_ABBR]
    return entries if entries else GLOSSARY_ENTRIES


def _render_glossary_grid(entries: List[Dict[str, str]], cols_per_row: int = 3) -> None:
    """Renders glossary entries in a responsive dark-themed card grid."""
    if not entries:
        st.info("No glossary entries match your filter criteria.")
        return

    for idx in range(0, len(entries), cols_per_row):
        row_items = entries[idx : idx + cols_per_row]
        cols = st.columns(cols_per_row)
        for col, item in zip(cols, row_items):
            abbr = escape(item["abbr"])
            full_form = escape(item["full_form"])
            category = escape(item["category"])
            description = escape(item["description"])
            with col:
                st.markdown(
                    f"""
                    <div class="glossary-card">
                        <div class="glossary-card-top">
                            <span class="glossary-abbr">{abbr}</span>
                            <span class="glossary-cat">{category}</span>
                        </div>
                        <div class="glossary-full">{full_form}</div>
                        <div class="glossary-desc">{description}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )


def render_page_glossary(page_key: str, page_title: str) -> None:
    """Renders a dark-themed page-specific + searchable full Glossary panel."""
    page_entries = get_entries_for_page(page_key)

    st.markdown("---")
    st.markdown(
        f"""
        <div class="glossary-header-bar">
            <div>
                <div class="glossary-title">📖 Glossary &amp; Abbreviations — {escape(page_title)}</div>
                <div class="glossary-subtitle">
                    Quick reference for domain, hydrology, telemetry, and AI/ML abbreviations used on this page and across AquaSense.
                </div>
            </div>
            <div class="glossary-count-pill">{len(page_entries)} Page Terms · {len(GLOSSARY_ENTRIES)} Total</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tab_page, tab_all = st.tabs([
        f"📌 This Page's Abbreviations ({len(page_entries)})",
        f"📚 Full System Glossary & Search ({len(GLOSSARY_ENTRIES)})",
    ])

    with tab_page:
        _render_glossary_grid(page_entries, cols_per_row=3)

    with tab_all:
        col_search, col_cat = st.columns([2, 1])
        categories = ["All Categories"] + sorted({e["category"] for e in GLOSSARY_ENTRIES})
        with col_search:
            query = st.text_input(
                "Search abbreviations or definitions",
                placeholder="Type e.g. DWLR, m bgl, SHAP, BIS, NDBI, CUSUM...",
                key=f"glossary_search_{page_key}",
            ).strip().lower()
        with col_cat:
            selected_cat = st.selectbox(
                "Filter by category",
                categories,
                key=f"glossary_cat_{page_key}",
            )

        filtered = [
            e for e in GLOSSARY_ENTRIES
            if (selected_cat == "All Categories" or e["category"] == selected_cat)
            and (
                not query
                or query in e["abbr"].lower()
                or query in e["full_form"].lower()
                or query in e["description"].lower()
            )
        ]
        _render_glossary_grid(filtered, cols_per_row=3)
