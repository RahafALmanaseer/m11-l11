import pytest
from fastapi.testclient import TestClient
from api.main import app

client = TestClient(app)

def test_request_id_generation():
    """Verify that every request receives an X-Request-ID header."""
    response = client.get("/healthz")
    assert "x-request-id" in response.headers
    assert len(response.headers["x-request-id"]) > 0

def test_metrics_collection():
    """Verify that metrics are being registered and incremented."""
    # Trigger a request to increment metrics
    client.get("/healthz")
    
    # Scrape metrics
    response = client.get("/metrics")
    assert response.status_code == 200
    assert "requests_total" in response.text
    assert 'path="/healthz"' in response.text

def test_latency_histogram_exists():
    """Verify the histogram is initialized."""
    client.get("/healthz")
    response = client.get("/metrics")
    assert "request_latency_seconds_bucket" in response.text