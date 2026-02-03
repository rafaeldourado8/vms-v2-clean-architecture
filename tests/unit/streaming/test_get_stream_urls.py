import pytest
from src.modules.streaming.application.get_stream_urls import (
    GetStreamURLsUseCase, GetStreamURLsRequest
)
from src.modules.streaming.domain.stream import Stream
from src.modules.streaming.infrastructure import InMemoryStreamRepository


@pytest.mark.asyncio
async def test_get_stream_urls():
    """Testa obtenção de URLs"""
    repository = InMemoryStreamRepository()
    
    # Cria stream
    stream = Stream.create(
        camera_id="cam-123",
        rtsp_source_url="rtsp://192.168.1.100:554/stream"
    )
    stream.start()
    await repository.save(stream)
    
    use_case = GetStreamURLsUseCase(repository)
    request = GetStreamURLsRequest(camera_id="cam-123")
    
    response = await use_case.execute(request)
    
    assert response.camera_id == "cam-123"
    assert "cam-123" in response.hls_url
    assert "cam-123" in response.webrtc_url
    assert "cam-123" in response.rtsp_url
    assert response.is_running


@pytest.mark.asyncio
async def test_get_urls_nonexistent_stream():
    """Testa obtenção de URLs de stream inexistente"""
    repository = InMemoryStreamRepository()
    
    use_case = GetStreamURLsUseCase(repository)
    request = GetStreamURLsRequest(camera_id="cam-999")
    
    with pytest.raises(ValueError, match="Stream não encontrado"):
        await use_case.execute(request)
