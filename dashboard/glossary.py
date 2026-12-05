"""
Simple Glossary & Abbreviation Reference for AquaSense Bhubaneswar.
Displayed on the final module (Executive Decision Briefing).
"""

from typing import Dict, List
import pandas as pd
import streamlit as st

GLOSSARY_ENTRIES: List[Dict[str, str]] = [
    {"Abbreviation": "BMC", "Full Form": "Bhubaneswar Municipal Corporation", "Meaning": "Urban local body governing municipal wards and water planning."},
    {"Abbreviation": "BDA", "Full Form": "Bhubaneswar Development Authority", "Meaning": "Planning authority overseeing zoning and urban growth corridors."},
    {"Abbreviation": "PHEO", "Full Form": "Public Health Engineering Organisation", "Meaning": "State agency managing urban drinking-water supply and advisories."},
    {"Abbreviation": "CGWB", "Full Form": "Central Ground Water Board", "Meaning": "National agency operating observation wells and aquifer assessments."},
    {"Abbreviation": "BBSR", "Full Form": "Bhubaneswar", "Meaning": "City prefix used in station IDs (e.g., BBSR_001)."},
    {"Abbreviation": "WRIS", "Full Form": "Water Resources Information System", "Meaning": "National hydrological and groundwater observation portal."},
    {"Abbreviation": "BIS IS 10500", "Full Form": "Bureau of Indian Standards Drinking Water Spec", "Meaning": "Defines the 2,250 uS/cm permissible electrical conductivity limit."},
    {"Abbreviation": "NWDP", "Full Form": "National Water Development Telemetry Network", "Meaning": "Source identifier for real-time groundwater telemetry streams."},
    {"Abbreviation": "GW", "Full Form": "Groundwater", "Meaning": "Subsurface water stored in saturated soil and rock aquifers."},
    {"Abbreviation": "m bgl", "Full Form": "Meters Below Ground Level", "Meaning": "Depth to water table from land surface; larger means deeper."},
    {"Abbreviation": "m/yr", "Full Form": "Meters per Year", "Meaning": "Annualized groundwater depletion or recharge trend rate."},
    {"Abbreviation": "m/hr", "Full Form": "Meters per Hour", "Meaning": "Hourly rate of water-level change used for spike detection."},
    {"Abbreviation": "DWLR", "Full Form": "Digital Water Level Recorder", "Meaning": "Automated logger streaming high-frequency well depth readings."},
    {"Abbreviation": "EC", "Full Form": "Electrical Conductivity", "Meaning": "Proxy for water salinity and total dissolved solids."},
    {"Abbreviation": "uS/cm", "Full Form": "Microsiemens per Centimeter", "Meaning": "Standard measurement unit for electrical conductivity."},
    {"Abbreviation": "pH", "Full Form": "Potential of Hydrogen", "Meaning": "Acidity or alkalinity scale (0-14) of groundwater."},
    {"Abbreviation": "mg/L", "Full Form": "Milligrams per Liter", "Meaning": "Concentration unit for dissolved constituents such as nitrate."},
    {"Abbreviation": "V", "Full Form": "Volts", "Meaning": "Logger battery voltage; below 3.2 V triggers maintenance alert."},
    {"Abbreviation": "QC", "Full Form": "Quality Control", "Meaning": "Automated telemetry checks for range, spikes, and flatlines."},
    {"Abbreviation": "DQ", "Full Form": "Data Quality", "Meaning": "Station completeness, outlier, and latency scorecard (Tiers A-C)."},
    {"Abbreviation": "CUSUM", "Full Form": "Cumulative Sum Control Chart", "Meaning": "Change-point detection method for telemetry shifts."},
    {"Abbreviation": "MAD", "Full Form": "Median Absolute Deviation", "Meaning": "Robust dispersion statistic used in outlier detection."},
    {"Abbreviation": "GIS", "Full Form": "Geographic Information System", "Meaning": "Spatial mapping system for wells, wards, and planning zones."},
    {"Abbreviation": "API", "Full Form": "Antecedent Precipitation Index", "Meaning": "Decayed rainfall memory metric capturing recharge lag."},
    {"Abbreviation": "RH", "Full Form": "Relative Humidity", "Meaning": "Atmospheric moisture percentage used in meteorological features."},
    {"Abbreviation": "DEM", "Full Form": "Digital Elevation Model", "Meaning": "Gridded terrain elevation surface (from SRTM)."},
    {"Abbreviation": "SRTM", "Full Form": "Shuttle Radar Topography Mission", "Meaning": "Satellite dataset providing terrain elevation and slope."},
    {"Abbreviation": "GHSL", "Full Form": "Global Human Settlement Layer", "Meaning": "Built-up density dataset across 250m-2km urban buffers."},
    {"Abbreviation": "NDBI", "Full Form": "Normalized Difference Built-up Index", "Meaning": "Remote-sensing index measuring built-up imperviousness."},
    {"Abbreviation": "NDVI", "Full Form": "Normalized Difference Vegetation Index", "Meaning": "Remote-sensing index measuring vegetation cover."},
    {"Abbreviation": "CRS", "Full Form": "Coordinate Reference System", "Meaning": "Spatial projection (EPSG:4326 and EPSG:32645 UTM Zone 45N)."},
    {"Abbreviation": "GBM / LightGBM", "Full Form": "Gradient Boosting Machine / LightGBM", "Meaning": "Champion tree-ensemble model for 1m and 3m forecasting."},
    {"Abbreviation": "SHAP", "Full Form": "SHapley Additive exPlanations", "Meaning": "Feature attribution method explaining forecast drivers."},
    {"Abbreviation": "MAE", "Full Form": "Mean Absolute Error", "Meaning": "Average absolute forecast error in meters."},
    {"Abbreviation": "RMSE", "Full Form": "Root Mean Squared Error", "Meaning": "Forecast error metric emphasizing larger deviations."},
    {"Abbreviation": "R2", "Full Form": "Coefficient of Determination", "Meaning": "Proportion of groundwater depth variance explained by model."},
    {"Abbreviation": "NSE", "Full Form": "Nash-Sutcliffe Efficiency", "Meaning": "Hydrological forecast skill score (target >= 0.65)."},
    {"Abbreviation": "KGE", "Full Form": "Kling-Gupta Efficiency", "Meaning": "Hydrological metric combining correlation, bias, and spread."},
    {"Abbreviation": "p05 / p50 / p95", "Full Form": "5th, 50th, and 95th Forecast Percentiles", "Meaning": "Median forecast (p50) with 90% conformal interval [p05, p95]."},
    {"Abbreviation": "CV", "Full Form": "Cross-Validation", "Meaning": "Temporal expanding-window model evaluation across years."},
    {"Abbreviation": "LOWO", "Full Form": "Leave-One-Well-Out Validation", "Meaning": "Spatial validation holding out an entire monitoring well."},
]


def render_glossary() -> None:
    """Renders a simple glossary table of abbreviations."""
    st.divider()
    st.subheader("Glossary & Abbreviations")
    st.caption("Standard abbreviations and definitions used across AquaSense Bhubaneswar.")
    st.dataframe(pd.DataFrame(GLOSSARY_ENTRIES), hide_index=True, width="stretch")
