"""E2E test: Camera → Stream → Record workflow."""
import pytest
from unittest.mock import AsyncMock, MagicMock
from src.modules.streaming.domain.stream import Stream, StreamStatus
from src.modules.streaming.domain.recording import Recording, RecordingStatus
from src.modules.streaming.application.start_stream import StartStreamUseCase
from src.modules.streaming.application.start_recording import StartRecordingUseCase
from src.modules.streaming.infrastructure.in_memory_repository import InMemoryStreamRepository
from src.modules.streaming.infrastructure.in_memory_recording_repository import InMemoryRecordingRepository


@pytest.mark.asyncio
async def test_camera_stream_record_workflow():
    """Test complete workflow: create camera → start stream → start recording."""
    # Setup
    camera_id = "cam-001"
    rtsp_url = "rtsp://admin:Camerite123@45.236.226.72:6048/cam/realmonitor?channel=1&subtype=0"
    
    stream_repo = InMemoryStreamRepository()
    recording_repo = InMemoryRecordingRepository()
    
    ffmpeg_service = MagicMock()
    ffmpeg_service.start_stream = AsyncMock(return_value=True)
    
    recording_service = MagicMock()
    recording_service.start_recording = AsyncMock(return_value=True)
    
    start_stream_uc = StartStreamUseCase(stream_repo, ffmpeg_service)
    start_recording_uc = StartRecordingUseCase(recording_repo, recording_service)
    
    # Step 1: Start stream
    stream = await start_stream_uc.execute(camera_id, rtsp_url)
    
    assert stream.camera_id == camera_id
    assert stream.status == StreamStatus.RUNNING
    assert stream.source_url == rtsp_url
    
    # Step 2: Start recording
    recording = await start_recording_uc.execute(camera_id, rtsp_url)
    
    assert recording.camera_id == camera_id
    assert recording.status == RecordingStatus.RECORDING
    
    # Verify stream exists
    saved_stream = await stream_repo.get_by_camera_id(camera_id)
    assert saved_stream is not None
    assert saved_stream.status == StreamStatus.RUNNING
    
    # Verify recording exists
    saved_recording = await recording_repo.get_by_camera_id(camera_id)
    assert saved_recording is not None
    assert saved_recording.status == RecordingStatus.RECORDING


@pytest.mark.asyncio
async def test_multiple_cameras_workflow():
    """Test workflow with multiple cameras simultaneously."""
    cameras = [
        ("cam-001", "rtsp://admin:Camerite123@45.236.226.72:6048/cam/realmonitor?channel=1&subtype=0"),
        ("cam-002", "rtsp://admin:Camerite123@45.236.226.72:6049/cam/realmonitor?channel=1&subtype=0"),
        ("cam-003", "rtsp://admin:Camerite@170.84.217.71:608/h264/ch1/main/av_stream"),
    ]
    
    stream_repo = InMemoryStreamRepository()
    ffmpeg_service = MagicMock()
    ffmpeg_service.start_stream = AsyncMock(return_value=True)
    
    start_stream_uc = StartStreamUseCase(stream_repo, ffmpeg_service)
    
    # Start all streams
    streams = []
    for camera_id, rtsp_url in cameras:
        stream = await start_stream_uc.execute(camera_id, rtsp_url)
        streams.append(stream)
    
    # Verify all streams
    assert len(streams) == 3
    for stream in streams:
        assert stream.status == StreamStatus.RUNNING
        saved = await stream_repo.get_by_camera_id(stream.camera_id)
        assert saved is not None
