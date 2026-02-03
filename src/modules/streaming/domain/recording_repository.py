from abc import ABC, abstractmethod
from typing import Optional, List
from datetime import datetime
from .recording import Recording


class RecordingRepository(ABC):
    """Repository interface para Recording"""
    
    @abstractmethod
    async def save(self, recording: Recording) -> None:
        """Salva gravação"""
        pass
    
    @abstractmethod
    async def find_by_id(self, recording_id: str) -> Optional[Recording]:
        """Busca por ID"""
        pass
    
    @abstractmethod
    async def find_by_camera_id(self, camera_id: str) -> List[Recording]:
        """Busca por camera_id"""
        pass
    
    @abstractmethod
    async def find_expired(self) -> List[Recording]:
        """Busca gravações expiradas"""
        pass
    
    @abstractmethod
    async def find_by_date_range(
        self,
        camera_id: str,
        start_date: datetime,
        end_date: datetime
    ) -> List[Recording]:
        """Busca por período"""
        pass
    
    @abstractmethod
    async def delete(self, recording_id: str) -> None:
        """Deleta gravação"""
        pass
