"""
Integration tests for AquaSense FastAPI endpoints.
"""

import pytest
from fastapi.testclient import TestClient
from src.api.main import app

@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c

def test_health_endpoint(client):
    res = client.get("/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "healthy"
    assert data["active_wells"] == 10

def test_model_info_endpoint(client):
    res = client.get("/v1/model")
    assert res.status_code == 200
    data = res.json()
    assert "model_name" in data

def test_wells_endpoint(client):
    res = client.get("/v1/wells")
    assert res.status_code == 200
    wells = res.json()
    assert len(wells) == 10

def test_forecast_endpoint(client):
    res = client.get("/v1/forecast/BBSR_001?horizon=1")
    assert res.status_code == 200
    data = res.json()
    assert "groundwater_depth_m_bgl" in data
    assert "p05" in data
    assert "p95" in data

def test_explain_endpoint(client):
    res = client.get("/v1/explain/BBSR_001")
    assert res.status_code == 200
    data = res.json()
    assert "attributions" in data
    assert len(data["attributions"]) > 0

def test_scenario_endpoint(client):
    payload = {"rainfall_delta_pct": -20.0, "urban_delta_pct": 10.0}
    res = client.post("/v1/scenario", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert len(data["impacts"]) == 10

def test_briefing_endpoint(client):
    res = client.get("/v1/briefing")
    assert res.status_code == 200
    assert "briefing_markdown" in res.json()
