import pytest
from datetime import datetime, timedelta
from src.modules.streaming.application.search_recordings import (
    SearchRecordingsUseCase, SearchRecordingsRequest
)
from src.modules.streaming.domain.recording import Recording
from src.modules.streaming.domain.retention_policy import RetentionPolicy, RetentionPlan
from src.modules.streaming.infrastructure.in_memory_recording_repository import InMemoryRecordingRepository


@pytest.mark.asyncio
async def test_search_recordings():
    """Testa busca de gravações por período"""
    repository = InMemoryRecordingRepository()
    policy = RetentionPolicy(RetentionPlan.BASIC)
    
    # Cria gravações
    now = datetime.utcnow()
    rec1 = Recording.create("cam-123", "path1.mp4", policy)
    rec1.created_at = now - timedelta(hours=2)
    
    rec2 = Recording.create("cam-123", "path2.mp4", policy)
    rec2.created_at = now - timedelta(hours=1)
    
    rec3 = Recording.create("cam-456", "path3.mp4", policy)
    rec3.created_at = now - timedelta(hours=1)
    
    await repository.save(rec1)
    await repository.save(rec2)
    await repository.save(rec3)
    
    use_case = SearchRecordingsUseCase(repository)
    request = SearchRecordingsRequest(
        camera_id="cam-123",
        start_date=now - timedelta(hours=3),
        end_date=now
    )
    
    response = await use_case.execute(request)
    
    assert response.total == 2
    assert all(r.camera_id == "cam-123" for r in response.recordings)


@pytest.mark.asyncio
async def test_search_recordings_empty():
    """Testa busca sem resultados"""
    repository = InMemoryRecordingRepository()
    
    use_case = SearchRecordingsUseCase(repository)
    request = SearchRecordingsRequest(
        camera_id="cam-999",
        start_date=datetime.utcnow() - timedelta(days=1),
        end_date=datetime.utcnow()
    )
    
    response = await use_case.execute(request)
    
    assert response.total == 0
    assert len(response.recordings) == 0
