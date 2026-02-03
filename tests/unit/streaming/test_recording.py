import pytest
from datetime import datetime, timedelta
from src.modules.streaming.domain.recording import Recording, RecordingStatus
from src.modules.streaming.domain.retention_policy import RetentionPolicy, RetentionPlan


def test_create_recording():
    """Testa criação de recording"""
    policy = RetentionPolicy(RetentionPlan.BASIC)
    recording = Recording.create(
        camera_id="cam-123",
        segment_path="recordings/cam-123/20250116_120000.mp4",
        retention_policy=policy
    )
    
    assert recording.id is not None
    assert recording.camera_id == "cam-123"
    assert recording.status == RecordingStatus.PENDING
    assert recording.segment_duration_minutes == 60
    assert not recording.is_expired


def test_start_recording():
    """Testa início de recording"""
    policy = RetentionPolicy(RetentionPlan.BASIC)
    recording = Recording.create(
        camera_id="cam-123",
        segment_path="recordings/cam-123/20250116_120000.mp4",
        retention_policy=policy
    )
    
    recording.start()
    
    assert recording.status == RecordingStatus.RECORDING
    assert recording.started_at is not None


def test_complete_recording():
    """Testa conclusão de recording"""
    policy = RetentionPolicy(RetentionPlan.BASIC)
    recording = Recording.create(
        camera_id="cam-123",
        segment_path="recordings/cam-123/20250116_120000.mp4",
        retention_policy=policy
    )
    
    recording.start()
    recording.complete(file_size_bytes=1024000)
    
    assert recording.status == RecordingStatus.COMPLETED
    assert recording.completed_at is not None
    assert recording.file_size_bytes == 1024000


def test_mark_failed():
    """Testa marcação de falha"""
    policy = RetentionPolicy(RetentionPlan.BASIC)
    recording = Recording.create(
        camera_id="cam-123",
        segment_path="recordings/cam-123/20250116_120000.mp4",
        retention_policy=policy
    )
    
    recording.start()
    recording.mark_failed("Connection timeout")
    
    assert recording.status == RecordingStatus.FAILED
    assert recording.error_message == "Connection timeout"


def test_is_expired():
    """Testa verificação de expiração"""
    policy = RetentionPolicy(RetentionPlan.BASIC)  # 7 dias
    recording = Recording.create(
        camera_id="cam-123",
        segment_path="recordings/cam-123/20250116_120000.mp4",
        retention_policy=policy
    )
    
    # Simula recording antigo
    recording.created_at = datetime.utcnow() - timedelta(days=8)
    
    assert recording.is_expired


def test_expires_at():
    """Testa cálculo de data de expiração"""
    policy = RetentionPolicy(RetentionPlan.STANDARD)  # 15 dias
    recording = Recording.create(
        camera_id="cam-123",
        segment_path="recordings/cam-123/20250116_120000.mp4",
        retention_policy=policy
    )
    
    expected_expiration = recording.created_at + timedelta(days=15)
    assert recording.expires_at == expected_expiration
