from dataclasses import dataclass
from src.core.application.use_case import UseCase
from ..domain.stream import Stream
from ..domain.repository import StreamRepository
from ..infrastructure.ffmpeg_service import FFmpegService


@dataclass
class StartStreamRequest:
    """Request para iniciar stream"""
    camera_id: str
    rtsp_source_url: str


@dataclass
class StartStreamResponse:
    """Response do stream iniciado"""
    stream_id: str
    camera_id: str
    hls_url: str
    webrtc_url: str
    rtsp_url: str
    success: bool


class StartStreamUseCase(UseCase[StartStreamRequest, StartStreamResponse]):
    """Caso de uso: Iniciar stream"""
    
    def __init__(self, repository: StreamRepository, ffmpeg_service: FFmpegService):
        self.repository = repository
        self.ffmpeg_service = ffmpeg_service
    
    async def execute(self, request: StartStreamRequest) -> StartStreamResponse:
        """Executa início do stream"""
        # Verifica se já existe stream para essa câmera
        existing = await self.repository.find_by_camera_id(request.camera_id)
        if existing and existing.is_running:
            return StartStreamResponse(
                stream_id=existing.id,
                camera_id=existing.camera_id,
                hls_url=f"http://localhost:8888/{request.camera_id}/index.m3u8",
                webrtc_url=f"http://localhost:8889/{request.camera_id}",
                rtsp_url=f"rtsp://localhost:8554/{request.camera_id}",
                success=True
            )
        
        # Cria novo stream
        stream = Stream.create(
            camera_id=request.camera_id,
            rtsp_source_url=request.rtsp_source_url
        )
        
        # Inicia FFmpeg (publica no MediaMTX usando camera_id como path)
        await self.ffmpeg_service.start_stream(
            source_url=request.rtsp_source_url,
            output_path=request.camera_id
        )
        
        # Marca como running
        stream.start()
        await self.repository.save(stream)
        
        return StartStreamResponse(
            stream_id=stream.id,
            camera_id=stream.camera_id,
            hls_url=f"http://localhost:8888/{request.camera_id}/index.m3u8",
            webrtc_url=f"http://localhost:8889/{request.camera_id}",
            rtsp_url=f"rtsp://localhost:8554/{request.camera_id}",
            success=True
        )
