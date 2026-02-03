"""E2E test: Timeline + Playback workflow."""
import pytest
from datetime import datetime, timedelta
from unittest.mock import AsyncMock, MagicMock
from src.modules.streaming.domain.recording import Recording, RecordingStatus
from src.modules.streaming.domain.retention_policy import RetentionPolicy
from src.modules.streaming.application.search_recordings import SearchRecordingsUseCase
from src.modules.streaming.application.get_recording_segments import GetRecordingSegmentsUseCase
from src.modules.streaming.application.generate_playback_url import GeneratePlaybackURLUseCase
from src.modules.streaming.infrastructure.in_memory_recording_repository import InMemoryRecordingRepository


@pytest.mark.asyncio
async def test_timeline_playback_workflow():
    """Test complete workflow: search → timeline → playback URL."""
    # Setup
    camera_id = "cam-001"
    recording_repo = InMemoryRecordingRepository()
    
    search_uc = SearchRecordingsUseCase(recording_repo)
    timeline_uc = GetRecordingSegmentsUseCase(recording_repo)
    playback_uc = GeneratePlaybackURLUseCase(recording_repo)
    
    # Create recordings for today
    today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    
    for hour in [8, 10, 14, 16]:
        recording = Recording(
            camera_id=camera_id,
            start_time=today + timedelta(hours=hour),
            retention_policy=RetentionPolicy.STANDARD,
            storage_path=f"recordings/{camera_id}/{hour}.mp4"
        )
        recording.mark_completed()
        await recording_repo.save(recording)
    
    # Step 1: Search recordings
    start_date = today
    end_date = today + timedelta(days=1)
    
    recordings = await search_uc.execute(camera_id, start_date, end_date)
    
    assert len(recordings) == 4
    assert all(r.camera_id == camera_id for r in recordings)
    
    # Step 2: Get timeline (24-hour segments)
    date = today
    segments = await timeline_uc.execute(camera_id, date)
    
    assert len(segments) == 24  # 24 hours
    
    # Verify segments with recordings
    segments_with_recordings = [s for s in segments if s.has_recording]
    assert len(segments_with_recordings) == 4
    
    # Verify correct hours
    hours_with_recordings = [s.hour for s in segments_with_recordings]
    assert 8 in hours_with_recordings
    assert 10 in hours_with_recordings
    assert 14 in hours_with_recordings
    assert 16 in hours_with_recordings
    
    # Step 3: Generate playback URL
    recording_id = recordings[0].id
    playback_url = await playback_uc.execute(recording_id, expiration_minutes=60)
    
    assert playback_url is not None
    assert recording_id in playback_url
    assert "expires=" in playback_url


@pytest.mark.asyncio
async def test_timeline_empty_day():
    """Test timeline for day with no recordings."""
    camera_id = "cam-001"
    recording_repo = InMemoryRecordingRepository()
    
    timeline_uc = GetRecordingSegmentsUseCase(recording_repo)
    
    # Get timeline for today (no recordings)
    date = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    segments = await timeline_uc.execute(camera_id, date)
    
    # Should have 24 segments, all without recordings
    assert len(segments) == 24
    assert all(not s.has_recording for s in segments)
    assert all(s.recording_id is None for s in segments)


@pytest.mark.asyncio
async def test_playback_url_custom_expiration():
    """Test playback URL with custom expiration."""
    camera_id = "cam-001"
    recording_repo = InMemoryRecordingRepository()
    
    playback_uc = GeneratePlaybackURLUseCase(recording_repo)
    
    # Create recording
    recording = Recording(
        camera_id=camera_id,
        start_time=datetime.utcnow(),
        retention_policy=RetentionPolicy.STANDARD,
        storage_path="recordings/test.mp4"
    )
    recording.mark_completed()
    await recording_repo.save(recording)
    
    # Generate URL with 120 minutes expiration
    url = await playback_uc.execute(recording.id, expiration_minutes=120)
    
    assert url is not None
    assert "expires=120" in url
