import pytest
from src.modules.streaming.application.generate_playback_url import (
    GeneratePlaybackURLUseCase, GeneratePlaybackURLRequest
)
from src.modules.streaming.domain.recording import Recording
from src.modules.streaming.domain.retention_policy import RetentionPolicy, RetentionPlan
from src.modules.streaming.infrastructure.in_memory_recording_repository import InMemoryRecordingRepository


@pytest.mark.asyncio
async def test_generate_playback_url():
    """Testa geração de URL de playback"""
    repository = InMemoryRecordingRepository()
    policy = RetentionPolicy(RetentionPlan.BASIC)
    
    recording = Recording.create("cam-123", "recordings/cam-123/20250116_120000.mp4", policy)
    await repository.save(recording)
    
    use_case = GeneratePlaybackURLUseCase(repository)
    request = GeneratePlaybackURLRequest(
        recording_id=recording.id,
        expiration_minutes=60
    )
    
    response = await use_case.execute(request)
    
    assert response.success
    assert response.recording_id == recording.id
    assert "minio" in response.playback_url
    assert "X-Amz-Expires" in response.playback_url
    assert response.expires_at is not None


@pytest.mark.asyncio
async def test_generate_playback_url_custom_expiration():
    """Testa geração com expiração customizada"""
    repository = InMemoryRecordingRepository()
    policy = RetentionPolicy(RetentionPlan.BASIC)
    
    recording = Recording.create("cam-123", "path.mp4", policy)
    await repository.save(recording)
    
    use_case = GeneratePlaybackURLUseCase(repository)
    request = GeneratePlaybackURLRequest(
        recording_id=recording.id,
        expiration_minutes=120
    )
    
    response = await use_case.execute(request)
    
    assert response.success
    assert "7200" in response.playback_url  # 120 min * 60 sec


@pytest.mark.asyncio
async def test_generate_playback_url_not_found():
    """Testa geração para gravação inexistente"""
    repository = InMemoryRecordingRepository()
    
    use_case = GeneratePlaybackURLUseCase(repository)
    request = GeneratePlaybackURLRequest(
        recording_id="nonexistent",
        expiration_minutes=60
    )
    
    with pytest.raises(ValueError, match="Recording not found"):
        await use_case.execute(request)
