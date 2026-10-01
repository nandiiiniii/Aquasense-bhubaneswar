"""
Pydantic Schemas for AquaSense Bhubaneswar FastAPI Service.
Strict input/output data validation.
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

class HealthResponse(BaseModel):
    status: str
    version: str
    system: str
    active_wells: int
    models_loaded: bool

class ModelInfoResponse(BaseModel):
    model_name: str
    model_version: str
    training_cutoff_year: int
    horizons_months: List[int]
    conformal_coverage_level: float
    metrics: Dict[str, Any]

class StationInfo(BaseModel):
    station_id: str
    name: str
    ward_id: str
    bda_zone: str
    latitude: float
    longitude: float
    elevation_m: float
    aquifer_type: str
    latest_depth_m_bgl: Optional[float] = None
    quality_score: Optional[float] = None
    quality_tier: Optional[str] = None

class ForecastResponse(BaseModel):
    well_id: str
    forecast_date: str
    horizon_months: int
    groundwater_depth_m_bgl: float
    p05: float
    p50: float
    p95: float
    model_version: str
    conformal_band_width_m: float

class FeatureAttribution(BaseModel):
    feature: str
    value: float
    importance_weight: float
    attribution_direction: str

class ExplainResponse(BaseModel):
    well_id: str
    forecast_date: str
    horizon_months: int
    p50_depth_m_bgl: float
    attributions: List[FeatureAttribution]

class AlertItem(BaseModel):
    alert_id: str
    ts: str
    station_id: str
    type: str
    severity: str
    score: float
    classification: str
    rationale: str
    action: str
    status: str

class AlertAckRequest(BaseModel):
    acknowledged_by: str
    notes: Optional[str] = ""

class ScenarioRequest(BaseModel):
    rainfall_delta_pct: float = Field(default=-10.0, ge=-50.0, le=50.0)
    urban_delta_pct: float = Field(default=5.0, ge=0.0, le=50.0)

class ScenarioImpact(BaseModel):
    station_id: str
    baseline_1m_depth_m: float
    simulated_1m_depth_m: float
    net_1m_impact_m: float
    baseline_3m_depth_m: float
    simulated_3m_depth_m: float
    net_3m_impact_m: float
    impact_assessment: str

class ScenarioResponse(BaseModel):
    rainfall_delta_pct: float
    urban_delta_pct: float
    impacts: List[ScenarioImpact]
