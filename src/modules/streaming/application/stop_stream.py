from dataclasses import dataclass
from src.core.application.use_case import UseCase
from ..domain.repository import StreamRepository
from ..infrastructure.ffmpeg_service import FFmpegService


@dataclass
class StopStreamRequest:
    """Request para parar stream"""
    camera_id: str


@dataclass
class StopStreamResponse:
    """Response do stream parado"""
    stream_id: str
    camera_id: str
    success: bool


class StopStreamUseCase(UseCase[StopStreamRequest, StopStreamResponse]):
    """Caso de uso: Parar stream"""
    
    def __init__(self, repository: StreamRepository, ffmpeg_service: FFmpegService):
        self.repository = repository
        self.ffmpeg_service = ffmpeg_service
    
    async def execute(self, request: StopStreamRequest) -> StopStreamResponse:
        """Executa parada do stream"""
        stream = await self.repository.find_by_camera_id(request.camera_id)
        
        if not stream:
            raise ValueError(f"Stream não encontrado para camera_id: {request.camera_id}")
        
        # Para FFmpeg
        await self.ffmpeg_service.stop_stream(request.camera_id)
        
        # Marca como stopped
        stream.stop()
        await self.repository.save(stream)
        
        return StopStreamResponse(
            stream_id=stream.id,
            camera_id=stream.camera_id,
            success=True
        )
