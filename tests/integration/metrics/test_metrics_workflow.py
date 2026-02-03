"""Integration test for complete metrics workflow."""
import pytest
from fastapi.testclient import TestClient
from src.api.fastapi_app.main import app
from src.core.infrastructure.metrics import (
    cameras_online,
    recordings_active,
    lpr_analyses_total,
    stream_start_duration,
    camera_connection_errors
)


@pytest.fixture
def client():
    return TestClient(app)


def test_complete_metrics_workflow(client):
    """Test complete metrics workflow: update metrics → scrape endpoint."""
    # Update business metrics
    cameras_online.set(10)
    recordings_active.set(8)
    lpr_analyses_total.labels(status='completed').inc(5)
    lpr_analyses_total.labels(status='failed').inc(1)
    
    # Update performance metrics
    stream_start_duration.observe(1.5)
    stream_start_duration.observe(2.0)
    
    # Update error metrics
    camera_connection_errors.labels(camera_id='cam-001').inc()
    
    # Scrape metrics
    response = client.get("/metrics")
    
    assert response.status_code == 200
    content = response.text
    
    # Verify all metrics present
    assert 'vms_cameras_online 10.0' in content
    assert 'vms_recordings_active 8.0' in content
    assert 'vms_lpr_analyses_total{status="completed"}' in content
    assert 'vms_stream_start_duration_seconds' in content
    assert 'vms_camera_connection_errors_total{camera_id="cam-001"}' in content


def test_metrics_persistence_across_requests(client):
    """Test that metrics persist across multiple scrapes."""
    cameras_online.set(7)
    
    # First scrape
    response1 = client.get("/metrics")
    assert 'vms_cameras_online 7.0' in response1.text
    
    # Second scrape (should have same value)
    response2 = client.get("/metrics")
    assert 'vms_cameras_online 7.0' in response2.text
