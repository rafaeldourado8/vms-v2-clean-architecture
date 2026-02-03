from dataclasses import dataclass
from src.core.application.use_case import UseCase
from ..domain.repository import StreamRepository


@dataclass
class GetStreamURLsRequest:
    """Request para obter URLs"""
    camera_id: str


@dataclass
class GetStreamURLsResponse:
    """Response com URLs do stream"""
    camera_id: str
    hls_url: str
    webrtc_url: str
    rtsp_url: str
    is_running: bool


class GetStreamURLsUseCase(UseCase[GetStreamURLsRequest, GetStreamURLsResponse]):
    """Caso de uso: Obter URLs do stream"""
    
    def __init__(self, repository: StreamRepository):
        self.repository = repository
    
    async def execute(self, request: GetStreamURLsRequest) -> GetStreamURLsResponse:
        """Executa obtenção de URLs"""
        stream = await self.repository.find_by_camera_id(request.camera_id)
        
        if not stream:
            raise ValueError(f"Stream não encontrado para camera_id: {request.camera_id}")
        
        return GetStreamURLsResponse(
            camera_id=request.camera_id,
            hls_url=f"http://localhost:8888/{request.camera_id}/index.m3u8",
            webrtc_url=f"http://localhost:8889/{request.camera_id}",
            rtsp_url=f"rtsp://localhost:8554/{request.camera_id}",
            is_running=stream.is_running
        )
