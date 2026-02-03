import pytest
from datetime import datetime, timedelta
from src.modules.streaming.application.search_recordings import (
    SearchRecordingsUseCase, SearchRecordingsRequest
)
from src.modules.streaming.application.get_recording_segments import (
    GetRecordingSegmentsUseCase, GetRecordingSegmentsRequest
)
from src.modules.streaming.application.generate_playback_url import (
    GeneratePlaybackURLUseCase, GeneratePlaybackURLRequest
)
from src.modules.streaming.domain.recording import Recording
from src.modules.streaming.domain.retention_policy import RetentionPolicy, RetentionPlan
from src.modules.streaming.infrastructure.in_memory_recording_repository import InMemoryRecordingRepository


@pytest.mark.asyncio
async def test_complete_timeline_workflow():
    """Teste integração: Buscar → Timeline → Playback"""
    repository = InMemoryRecordingRepository()
    policy = RetentionPolicy(RetentionPlan.BASIC)
    
    # 1. Criar gravações
    date = datetime(2025, 1, 16, 0, 0, 0)
    
    recordings = []
    for hour in [10, 11, 14, 15, 16]:
        rec = Recording.create("cam-123", f"recordings/cam-123/2025011{hour}_000000.mp4", policy)
        rec.created_at = date.replace(hour=hour, minute=0)
        rec.complete(file_size_bytes=1024000)
        await repository.save(rec)
        recordings.append(rec)
    
    # 2. Buscar gravações por período
    search_use_case = SearchRecordingsUseCase(repository)
    search_request = SearchRecordingsRequest(
        camera_id="cam-123",
        start_date=date,
        end_date=date + timedelta(days=1)
    )
    
    search_response = await search_use_case.execute(search_request)
    
    assert search_response.total == 5
    assert all(r.camera_id == "cam-123" for r in search_response.recordings)
    
    # 3. Obter timeline
    timeline_use_case = GetRecordingSegmentsUseCase(repository)
    timeline_request = GetRecordingSegmentsRequest(
        camera_id="cam-123",
        date=date
    )
    
    timeline_response = await timeline_use_case.execute(timeline_request)
    
    assert timeline_response.total_segments == 24
    segments_with_recording = [s for s in timeline_response.segments if s.has_recording]
    assert len(segments_with_recording) >= 5
    
    # 4. Gerar URL de playback
    playback_use_case = GeneratePlaybackURLUseCase(repository)
    playback_request = GeneratePlaybackURLRequest(
        recording_id=recordings[0].id,
        expiration_minutes=60
    )
    
    playback_response = await playback_use_case.execute(playback_request)
    
    assert playback_response.success
    assert "minio" in playback_response.playback_url
    assert playback_response.recording_id == recordings[0].id
