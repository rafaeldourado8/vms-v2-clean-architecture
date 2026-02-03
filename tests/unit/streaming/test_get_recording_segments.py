import pytest
from datetime import datetime, timedelta
from src.modules.streaming.application.get_recording_segments import (
    GetRecordingSegmentsUseCase, GetRecordingSegmentsRequest
)
from src.modules.streaming.domain.recording import Recording
from src.modules.streaming.domain.retention_policy import RetentionPolicy, RetentionPlan
from src.modules.streaming.infrastructure.in_memory_recording_repository import InMemoryRecordingRepository


@pytest.mark.asyncio
async def test_get_recording_segments():
    """Testa obtenção de segmentos da timeline"""
    repository = InMemoryRecordingRepository()
    policy = RetentionPolicy(RetentionPlan.BASIC)
    
    # Cria gravações em diferentes horas
    date = datetime(2025, 1, 16, 0, 0, 0)
    
    rec1 = Recording.create("cam-123", "path1.mp4", policy)
    rec1.created_at = date.replace(hour=10, minute=30)
    
    rec2 = Recording.create("cam-123", "path2.mp4", policy)
    rec2.created_at = date.replace(hour=14, minute=15)
    
    await repository.save(rec1)
    await repository.save(rec2)
    
    use_case = GetRecordingSegmentsUseCase(repository)
    request = GetRecordingSegmentsRequest(
        camera_id="cam-123",
        date=date
    )
    
    response = await use_case.execute(request)
    
    assert response.total_segments == 24  # 24 horas
    assert response.camera_id == "cam-123"
    
    # Verifica segmentos com gravação
    segments_with_recording = [s for s in response.segments if s.has_recording]
    assert len(segments_with_recording) >= 2


@pytest.mark.asyncio
async def test_get_recording_segments_no_recordings():
    """Testa timeline sem gravações"""
    repository = InMemoryRecordingRepository()
    
    use_case = GetRecordingSegmentsUseCase(repository)
    request = GetRecordingSegmentsRequest(
        camera_id="cam-999",
        date=datetime(2025, 1, 16, 0, 0, 0)
    )
    
    response = await use_case.execute(request)
    
    assert response.total_segments == 24
    assert all(not s.has_recording for s in response.segments)
