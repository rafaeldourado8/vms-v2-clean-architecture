"""Prometheus metrics for VMS v2."""
from prometheus_client import Counter, Gauge, Histogram, CollectorRegistry, generate_latest

# Registry
registry = CollectorRegistry()

# Business metrics
cameras_online = Gauge(
    'vms_cameras_online',
    'Number of cameras currently online',
    registry=registry
)

recordings_active = Gauge(
    'vms_recordings_active',
    'Number of active recordings',
    registry=registry
)

lpr_analyses_total = Counter(
    'vms_lpr_analyses_total',
    'Total number of LPR analyses',
    ['status'],
    registry=registry
)

# Performance metrics
stream_start_duration = Histogram(
    'vms_stream_start_duration_seconds',
    'Time to start a stream',
    registry=registry
)

recording_segment_duration = Histogram(
    'vms_recording_segment_duration_seconds',
    'Time to create recording segment',
    registry=registry
)

# Error metrics
camera_connection_errors = Counter(
    'vms_camera_connection_errors_total',
    'Total camera connection errors',
    ['camera_id'],
    registry=registry
)

recording_failures = Counter(
    'vms_recording_failures_total',
    'Total recording failures',
    ['camera_id'],
    registry=registry
)


def get_metrics() -> bytes:
    """Get current metrics in Prometheus format."""
    return generate_latest(registry)
