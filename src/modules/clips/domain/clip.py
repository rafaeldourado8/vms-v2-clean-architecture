from datetime import datetime, timedelta
from typing import Optional
from src.core.domain.entity import Entity


class Clip(Entity):
    """Entity: Clip de vídeo permanente"""
    
    MAX_DURATION_MINUTES = 20
    
    def __init__(
        self,
        camera_id: str,
        title: str,
        start_time: datetime,
        end_time: datetime,
        file_path: str,
        is_permanent: bool = True,
        id: Optional[str] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None,
        file_size_bytes: int = 0,
        duration_seconds: int = 0
    ):
        super().__init__(id, created_at, updated_at)
        self.camera_id = camera_id
        self.title = title
        self.start_time = start_time
        self.end_time = end_time
        self.file_path = file_path
        self.is_permanent = is_permanent
        self.file_size_bytes = file_size_bytes
        self.duration_seconds = duration_seconds
    
    @classmethod
    def create(
        cls,
        camera_id: str,
        title: str,
        start_time: datetime,
        end_time: datetime
    ) -> "Clip":
        """Factory method"""
        # Valida duração máxima
        duration = end_time - start_time
        if duration > timedelta(minutes=cls.MAX_DURATION_MINUTES):
            raise ValueError(f"Clip duration cannot exceed {cls.MAX_DURATION_MINUTES} minutes")
        
        if duration.total_seconds() <= 0:
            raise ValueError("End time must be after start time")
        
        # Gera file path
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        file_path = f"clips/{camera_id}/{timestamp}.mp4"
        
        return cls(
            camera_id=camera_id,
            title=title,
            start_time=start_time,
            end_time=end_time,
            file_path=file_path,
            is_permanent=True,
            duration_seconds=int(duration.total_seconds())
        )
    
    def update_file_info(self, file_size_bytes: int) -> None:
        """Atualiza informações do arquivo"""
        self.file_size_bytes = file_size_bytes
        self.updated_at = datetime.utcnow()
    
    @property
    def duration_minutes(self) -> float:
        """Duração em minutos"""
        return self.duration_seconds / 60.0
