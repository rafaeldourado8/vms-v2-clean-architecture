from dataclasses import dataclass
from src.core.application.use_case import UseCase
from ..domain.camera import Camera
from ..domain.url_generator import SmartURLGenerator, CameraCredentials


@dataclass
class ConnectCameraRequest:
    """Request para conectar câmera"""
    camera: Camera


@dataclass
class ConnectCameraResponse:
    """Response da conexão"""
    camera_id: str
    path_name: str
    rtsp_url: str
    hls_url: str
    webrtc_url: str
    success: bool


class ConnectCameraUseCase(UseCase[ConnectCameraRequest, ConnectCameraResponse]):
    """Caso de uso: Conectar câmera (MediaMTX cria path dinamicamente)"""
    
    async def execute(self, request: ConnectCameraRequest) -> ConnectCameraResponse:
        """Executa conexão da câmera"""
        camera = request.camera
        
        # Gera URLs
        credentials = CameraCredentials(
            ip=camera.ip,
            port=camera.port,
            username=camera.username,
            password=camera.password,
            marca=camera.marca,
            modelo=camera.modelo
        )
        
        urls = SmartURLGenerator.generate_urls(credentials)
        rtsp_url = urls.get("rtsp_main", "")
        
        # Path no MediaMTX = camera_id (UUID)
        path_name = camera.id
        
        # MediaMTX cria path automaticamente quando stream conecta
        # Não precisa chamar API!
        
        # Marca câmera como conectada
        camera.connect()
        
        # URLs de acesso (usando camera_id como path)
        hls_url = f"http://localhost:8888/{camera.id}/index.m3u8"
        webrtc_url = f"http://localhost:8889/{camera.id}"
        
        return ConnectCameraResponse(
            camera_id=camera.id,
            path_name=path_name,
            rtsp_url=rtsp_url,
            hls_url=hls_url,
            webrtc_url=webrtc_url,
            success=True
        )
