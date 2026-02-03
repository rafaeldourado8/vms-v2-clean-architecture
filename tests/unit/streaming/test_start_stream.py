import pytest
from unittest.mock import AsyncMock
from src.modules.streaming.application.start_stream import (
    StartStreamUseCase, StartStreamRequest
)
from src.modules.streaming.domain.stream import Stream
from src.modules.streaming.infrastructure import InMemoryStreamRepository, FFmpegService


@pytest.mark.asyncio
async def test_start_new_stream():
    """Testa início de novo stream"""
    repository = InMemoryStreamRepository()
    ffmpeg_service = FFmpegService()
    ffmpeg_service.start_stream = AsyncMock()
    
    use_case = StartStreamUseCase(repository, ffmpeg_service)
    request = StartStreamRequest(
        camera_id="cam-123",
        rtsp_source_url="rtsp://192.168.1.100:554/stream"
    )
    
    response = await use_case.execute(request)
    
    assert response.success
    assert response.camera_id == "cam-123"
    assert "cam-123" in response.hls_url
    assert "cam-123" in response.webrtc_url
    assert "cam-123" in response.rtsp_url
    ffmpeg_service.start_stream.assert_called_once()


@pytest.mark.asyncio
async def test_start_existing_running_stream():
    """Testa início de stream já rodando"""
    repository = InMemoryStreamRepository()
    ffmpeg_service = FFmpegService()
    ffmpeg_service.start_stream = AsyncMock()
    
    # Cria stream existente
    stream = Stream.create(
        camera_id="cam-123",
        rtsp_source_url="rtsp://192.168.1.100:554/stream"
    )
    stream.start()
    await repository.save(stream)
    
    use_case = StartStreamUseCase(repository, ffmpeg_service)
    request = StartStreamRequest(
        camera_id="cam-123",
        rtsp_source_url="rtsp://192.168.1.100:554/stream"
    )
    
    response = await use_case.execute(request)
    
    assert response.success
    assert response.stream_id == stream.id
    # Não deve chamar FFmpeg novamente
    ffmpeg_service.start_stream.assert_not_called()
