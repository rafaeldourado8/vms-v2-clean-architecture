"""Tests for error metrics."""
import pytest
from src.core.infrastructure.metrics import (
    camera_connection_errors,
    recording_failures,
    get_metrics
)


def test_camera_connection_errors_counter():
    """Test camera_connection_errors counter."""
    camera_connection_errors.labels(camera_id='cam-123').inc()
    camera_connection_errors.labels(camera_id='cam-456').inc(2)
    
    metrics = get_metrics().decode('utf-8')
    
    assert 'vms_camera_connection_errors_total{camera_id="cam-123"}' in metrics
    assert 'vms_camera_connection_errors_total{camera_id="cam-456"}' in metrics


def test_recording_failures_counter():
    """Test recording_failures counter."""
    recording_failures.labels(camera_id='cam-789').inc()
    
    metrics = get_metrics().decode('utf-8')
    
    assert 'vms_recording_failures_total{camera_id="cam-789"}' in metrics
