from dataclasses import dataclass
from datetime import datetime
from src.core.domain.value_object import ValueObject


@dataclass(frozen=True)
class CameraState(ValueObject):
    """Estado da câmera"""
    status: str  # online, offline, error
    fps: float
    bitrate: int
    last_frame: datetime
    error_count: int
    
    def is_healthy(self) -> bool:
        """Verifica se câmera está saudável"""
        return self.status == "online" and self.fps > 0 and self.error_count < 5
