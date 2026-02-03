import pytest
from unittest.mock import AsyncMock
from src.modules.cameras.domain.camera import Camera
from src.modules.cameras.domain.protocol import Protocol
from src.modules.cameras.domain.url_generator import SmartURLGenerator, CameraCredentials
from src.modules.streaming.application.start_stream import StartStreamUseCase, StartStreamRequest
from src.modules.streaming.application.get_stream_urls import GetStreamURLsUseCase, GetStreamURLsRequest
from src.modules.streaming.application.stop_stream import StopStreamUseCase, StopStreamRequest
from src.modules.streaming.infrastructure import InMemoryStreamRepository, FFmpegService


@pytest.mark.asyncio
async def test_e2e_camera_to_stream():
    """Teste E2E: Criar câmera → Gerar URL → Iniciar stream → Obter URLs → Parar stream"""
    
    # 1. Criar câmera
    camera = Camera.create(
        name="Câmera Portão",
        ip="192.168.1.100",
        port=554,
        username="admin",
        password="senha123",
        marca="hikvision",
        modelo="DS-2CD2042WD",
        protocol=Protocol.RTSP
    )
    
    # 2. Gerar URL RTSP
    credentials = CameraCredentials(
        ip=camera.ip,
        port=camera.port,
        username=camera.username,
        password=camera.password,
        marca=camera.marca,
        modelo=camera.modelo
    )
    urls = SmartURLGenerator.generate_urls(credentials)
    rtsp_url = urls["rtsp_main"]
    
    assert "rtsp://" in rtsp_url
    assert camera.ip in rtsp_url
    
    # 3. Iniciar stream
    repository = InMemoryStreamRepository()
    ffmpeg_service = FFmpegService()
    ffmpeg_service.start_stream = AsyncMock()
    
    start_use_case = StartStreamUseCase(repository, ffmpeg_service)
    start_request = StartStreamRequest(
        camera_id=camera.id,
        rtsp_source_url=rtsp_url
    )
    
    start_response = await start_use_case.execute(start_request)
    
    assert start_response.success
    assert start_response.camera_id == camera.id
    assert camera.id in start_response.hls_url
    
    # 4. Obter URLs
    get_urls_use_case = GetStreamURLsUseCase(repository)
    get_urls_request = GetStreamURLsRequest(camera_id=camera.id)
    
    urls_response = await get_urls_use_case.execute(get_urls_request)
    
    assert urls_response.camera_id == camera.id
    assert urls_response.is_running
    assert "8888" in urls_response.hls_url  # HLS port
    assert "8889" in urls_response.webrtc_url  # WebRTC port
    assert "8554" in urls_response.rtsp_url  # RTSP port
    
    # 5. Parar stream
    ffmpeg_service.stop_stream = AsyncMock()
    
    stop_use_case = StopStreamUseCase(repository, ffmpeg_service)
    stop_request = StopStreamRequest(camera_id=camera.id)
    
    stop_response = await stop_use_case.execute(stop_request)
    
    assert stop_response.success
    assert stop_response.camera_id == camera.id
    
    # Verifica se stream foi parado
    final_urls = await get_urls_use_case.execute(get_urls_request)
    assert not final_urls.is_running
