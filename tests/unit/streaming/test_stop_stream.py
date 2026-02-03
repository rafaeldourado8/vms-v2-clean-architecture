import pytest
from unittest.mock import AsyncMock
from src.modules.streaming.application.stop_stream import (
    StopStreamUseCase, StopStreamRequest
)
from src.modules.streaming.domain.stream import Stream
from src.modules.streaming.infrastructure import InMemoryStreamRepository, FFmpegService


@pytest.mark.asyncio
async def test_stop_stream():
    """Testa parada de stream"""
    repository = InMemoryStreamRepository()
    ffmpeg_service = FFmpegService()
    ffmpeg_service.stop_stream = AsyncMock()
    
    # Cria stream rodando
    stream = Stream.create(
        camera_id="cam-123",
        rtsp_source_url="rtsp://192.168.1.100:554/stream"
    )
    stream.start()
    await repository.save(stream)
    
    use_case = StopStreamUseCase(repository, ffmpeg_service)
    request = StopStreamRequest(camera_id="cam-123")
    
    response = await use_case.execute(request)
    
    assert response.success
    assert response.camera_id == "cam-123"
    ffmpeg_service.stop_stream.assert_called_once_with("cam-123")
    
    # Verifica se stream foi marcado como stopped
    updated_stream = await repository.find_by_camera_id("cam-123")
    assert not updated_stream.is_running


@pytest.mark.asyncio
async def test_stop_nonexistent_stream():
    """Testa parada de stream inexistente"""
    repository = InMemoryStreamRepository()
    ffmpeg_service = FFmpegService()
    
    use_case = StopStreamUseCase(repository, ffmpeg_service)
    request = StopStreamRequest(camera_id="cam-999")
    
    with pytest.raises(ValueError, match="Stream não encontrado"):
        await use_case.execute(request)
