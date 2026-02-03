from datetime import datetime, timedelta
from enum import Enum
from typing import Optional
from src.core.domain.entity import Entity
from .retention_policy import RetentionPolicy


class RecordingStatus(Enum):
    """Status da gravação"""
    PENDING = "pending"
    RECORDING = "recording"
    COMPLETED = "completed"
    FAILED = "failed"


class Recording(Entity):
    """Entity: Gravação de vídeo"""
    
    def __init__(
        self,
        camera_id: str,
        segment_path: str,
        retention_policy: RetentionPolicy,
        status: RecordingStatus,
        segment_duration_minutes: int = 60,
        id: Optional[str] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None,
        started_at: Optional[datetime] = None,
        completed_at: Optional[datetime] = None,
        file_size_bytes: int = 0,
        error_message: Optional[str] = None
    ):
        super().__init__(id, created_at, updated_at)
        self.camera_id = camera_id
        self.segment_path = segment_path
        self.retention_policy = retention_policy
        self.status = status
        self.segment_duration_minutes = segment_duration_minutes
        self.started_at = started_at
        self.completed_at = completed_at
        self.file_size_bytes = file_size_bytes
        self.error_message = error_message
    
    @classmethod
    def create(
        cls,
        camera_id: str,
        segment_path: str,
        retention_policy: RetentionPolicy,
        segment_duration_minutes: int = 60
    ) -> "Recording":
        """Factory method"""
        return cls(
            camera_id=camera_id,
            segment_path=segment_path,
            retention_policy=retention_policy,
            status=RecordingStatus.PENDING,
            segment_duration_minutes=segment_duration_minutes
        )
    
    def start(self) -> None:
        """Inicia gravação"""
        self.status = RecordingStatus.RECORDING
        self.started_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()
    
    def complete(self, file_size_bytes: int) -> None:
        """Completa gravação"""
        self.status = RecordingStatus.COMPLETED
        self.completed_at = datetime.utcnow()
        self.file_size_bytes = file_size_bytes
        self.updated_at = datetime.utcnow()
    
    def mark_failed(self, error: str) -> None:
        """Marca como falha"""
        self.status = RecordingStatus.FAILED
        self.error_message = error
        self.updated_at = datetime.utcnow()
    
    @property
    def is_expired(self) -> bool:
        """Verifica se gravação expirou"""
        if not self.created_at:
            return False
        expiration_date = self.created_at + self.retention_policy.retention_period
        return datetime.utcnow() > expiration_date
    
    @property
    def expires_at(self) -> datetime:
        """Data de expiração"""
        return self.created_at + self.retention_policy.retention_period
