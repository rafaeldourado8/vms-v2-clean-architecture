from typing import Optional
from src.core.domain.aggregate_root import AggregateRoot
from .protocol import Protocol
from .camera_state import CameraState
from .events import CameraCreated, CameraConnected, CameraDisconnected


class Camera(AggregateRoot):
    """Entidade Camera"""
    
    def __init__(
        self,
        id: Optional[str] = None,
        name: str = "",
        ip: str = "",
        port: int = 554,
        username: str = "",
        password: str = "",
        marca: str = "",
        modelo: str = "",
        protocol: Protocol = Protocol.RTSP,
        state: Optional[CameraState] = None
    ) -> None:
        super().__init__(id)
        self.name = name
        self.ip = ip
        self.port = port
        self.username = username
        self.password = password
        self.marca = marca
        self.modelo = modelo
        self.protocol = protocol
        self.state = state
    
    @staticmethod
    def create(
        name: str,
        ip: str,
        marca: str,
        modelo: str,
        username: str,
        password: str,
        port: int = 554,
        protocol: Protocol = Protocol.RTSP
    ) -> "Camera":
        """Factory method para criar câmera"""
        camera = Camera(
            name=name,
            ip=ip,
            port=port,
            username=username,
            password=password,
            marca=marca,
            modelo=modelo,
            protocol=protocol
        )
        
        camera.add_domain_event(CameraCreated(
            event_type="camera.created",
            aggregate_id=camera.id,
            payload={
                "name": name,
                "ip": ip,
                "marca": marca,
                "modelo": modelo
            }
        ))
        
        return camera
    
    def connect(self) -> None:
        """Marca câmera como conectada"""
        self.add_domain_event(CameraConnected(
            event_type="camera.connected",
            aggregate_id=self.id,
            payload={"name": self.name, "ip": self.ip}
        ))
    
    def disconnect(self) -> None:
        """Marca câmera como desconectada"""
        self.add_domain_event(CameraDisconnected(
            event_type="camera.disconnected",
            aggregate_id=self.id,
            payload={"name": self.name}
        ))
