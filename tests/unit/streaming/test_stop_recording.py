import pytest
from unittest.mock import AsyncMock
from src.modules.streaming.application.stop_recording import (
    StopRecordingUseCase, StopRecordingRequest
)
from src.modules.streaming.domain.recording import Recording
from src.modules.streaming.domain.retention_policy import RetentionPolicy, RetentionPlan
from src.modules.streaming.infrastructure.in_memory_recording_repository import InMemoryRecordingRepository
from src.modules.streaming.infrastructure.recording_service import RecordingService


@pytest.mark.asyncio
async def test_stop_recording():
    """Testa parada de gravação"""
    repository = InMemoryRecordingRepository()
    recording_service = RecordingService()
    recording_service.stop_recording = AsyncMock()
    
    # Cria recording ativo
    policy = RetentionPolicy(RetentionPlan.BASIC)
    recording = Recording.create(
        camera_id="cam-123",
        segment_path="recordings/cam-123/20250116_120000.mp4",
        retention_policy=policy
    )
    recording.start()
    await repository.save(recording)
    
    use_case = StopRecordingUseCase(repository, recording_service)
    request = StopRecordingRequest(camera_id="cam-123")
    
    response = await use_case.execute(request)
    
    assert response.success
    assert response.camera_id == "cam-123"
    recording_service.stop_recording.assert_called_once_with("cam-123")
    
    # Verifica se recording foi marcado como completed
    updated = await repository.find_by_id(recording.id)
    assert updated.status.value == "completed"
