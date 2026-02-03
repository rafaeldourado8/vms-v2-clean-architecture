"""Tests for performance metrics."""
import pytest
from src.core.infrastructure.metrics import (
    stream_start_duration,
    recording_segment_duration,
    get_metrics
)


def test_stream_start_duration_histogram():
    """Test stream_start_duration histogram."""
    stream_start_duration.observe(2.5)
    stream_start_duration.observe(3.0)
    
    metrics = get_metrics().decode('utf-8')
    
    assert 'vms_stream_start_duration_seconds_bucket' in metrics
    assert 'vms_stream_start_duration_seconds_count' in metrics
    assert 'vms_stream_start_duration_seconds_sum' in metrics


def test_recording_segment_duration_histogram():
    """Test recording_segment_duration histogram."""
    recording_segment_duration.observe(3600.0)
    recording_segment_duration.observe(3605.5)
    
    metrics = get_metrics().decode('utf-8')
    
    assert 'vms_recording_segment_duration_seconds_bucket' in metrics
    assert 'vms_recording_segment_duration_seconds_count' in metrics
    assert 'vms_recording_segment_duration_seconds_sum' in metrics
