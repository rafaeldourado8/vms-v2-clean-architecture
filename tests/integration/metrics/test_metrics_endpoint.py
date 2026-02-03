"""Integration tests for metrics endpoint."""
import pytest
from fastapi.testclient import TestClient
from src.api.fastapi_app.main import app


@pytest.fixture
def client():
    return TestClient(app)


def test_metrics_endpoint_returns_prometheus_format(client):
    """Test that /metrics endpoint returns Prometheus format."""
    response = client.get("/metrics")
    
    assert response.status_code == 200
    assert response.headers["content-type"] == "text/plain; charset=utf-8"
    
    content = response.text
    assert "vms_cameras_online" in content
    assert "vms_recordings_active" in content
    assert "vms_lpr_analyses_total" in content


def test_metrics_endpoint_includes_all_metrics(client):
    """Test that all defined metrics are present."""
    response = client.get("/metrics")
    content = response.text
    
    # Business metrics
    assert "vms_cameras_online" in content
    assert "vms_recordings_active" in content
    assert "vms_lpr_analyses_total" in content
    
    # Performance metrics
    assert "vms_stream_start_duration_seconds" in content
    assert "vms_recording_segment_duration_seconds" in content
    
    # Error metrics
    assert "vms_camera_connection_errors_total" in content
    assert "vms_recording_failures_total" in content
