from datetime import datetime
from enum import Enum
from typing import Optional
from src.core.domain.entity import Entity


class StreamStatus(Enum):
    """Status do stream"""
    STOPPED = "stopped"
    STARTING = "starting"
    RUNNING = "running"
    ERROR = "error"


class Stream(Entity):
    """Entity: Stream de câmera"""
    
    def __init__(
        self,
        camera_id: str,
        rtsp_source_url: str,
        status: StreamStatus,
        id: Optional[str] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None,
        started_at: Optional[datetime] = None,
        stopped_at: Optional[datetime] = None,
        error_message: Optional[str] = None
    ):
        super().__init__(id, created_at, updated_at)
        self.camera_id = camera_id
        self.rtsp_source_url = rtsp_source_url
        self.status = status
        self.started_at = started_at
        self.stopped_at = stopped_at
        self.error_message = error_message
    
    @classmethod
    def create(cls, camera_id: str, rtsp_source_url: str) -> "Stream":
        """Factory method"""
        return cls(
            camera_id=camera_id,
            rtsp_source_url=rtsp_source_url,
            status=StreamStatus.STOPPED
        )
    
    def start(self) -> None:
        """Inicia stream"""
        self.status = StreamStatus.RUNNING
        self.started_at = datetime.utcnow()
        self.error_message = None
        self.updated_at = datetime.utcnow()
    
    def stop(self) -> None:
        """Para stream"""
        self.status = StreamStatus.STOPPED
        self.stopped_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()
    
    def mark_error(self, error: str) -> None:
        """Marca erro"""
        self.status = StreamStatus.ERROR
        self.error_message = error
        self.updated_at = datetime.utcnow()
    
    @property
    def is_running(self) -> bool:
        """Verifica se está rodando"""
        return self.status == StreamStatus.RUNNING
