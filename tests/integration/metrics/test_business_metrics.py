"""Tests for business metrics."""
import pytest
from src.core.infrastructure.metrics import (
    cameras_online,
    recordings_active,
    lpr_analyses_total,
    get_metrics
)


def test_cameras_online_metric():
    """Test cameras_online gauge."""
    cameras_online.set(5)
    metrics = get_metrics().decode('utf-8')
    
    assert 'vms_cameras_online 5.0' in metrics


def test_recordings_active_metric():
    """Test recordings_active gauge."""
    recordings_active.set(3)
    metrics = get_metrics().decode('utf-8')
    
    assert 'vms_recordings_active 3.0' in metrics


def test_lpr_analyses_counter():
    """Test lpr_analyses_total counter."""
    lpr_analyses_total.labels(status='completed').inc()
    lpr_analyses_total.labels(status='failed').inc()
    
    metrics = get_metrics().decode('utf-8')
    
    assert 'vms_lpr_analyses_total{status="completed"}' in metrics
    assert 'vms_lpr_analyses_total{status="failed"}' in metrics
