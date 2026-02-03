import pytest
from unittest.mock import AsyncMock
from src.modules.streaming.application.start_recording import (
    StartRecordingUseCase, StartRecordingRequest
)
from src.modules.streaming.domain.retention_policy import RetentionPolicy, RetentionPlan
from src.modules.streaming.infrastructure.in_memory_recording_repository import InMemoryRecordingRepository
from src.modules.streaming.infrastructure.recording_service import RecordingService


@pytest.mark.asyncio
async def test_start_recording():
    """Testa início de gravação"""
    repository = InMemoryRecordingRepository()
    recording_service = RecordingService()
    recording_service.start_recording = AsyncMock()
    
    use_case = StartRecordingUseCase(repository, recording_service)
    policy = RetentionPolicy(RetentionPlan.BASIC)
    
    request = StartRecordingRequest(
        camera_id="cam-123",
        source_url="rtsp://192.168.1.100:554/stream",
        retention_policy=policy
    )
    
    response = await use_case.execute(request)
    
    assert response.success
    assert response.camera_id == "cam-123"
    assert "cam-123" in response.segment_path
    recording_service.start_recording.assert_called_once()
    
    # Verifica se recording foi salvo
    recordings = await repository.find_by_camera_id("cam-123")
    assert len(recordings) == 1
    assert recordings[0].status.value == "recording"
