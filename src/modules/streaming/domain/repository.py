from abc import ABC, abstractmethod
from typing import Optional, List
from .stream import Stream


class StreamRepository(ABC):
    """Repository interface para Stream"""
    
    @abstractmethod
    async def save(self, stream: Stream) -> None:
        """Salva stream"""
        pass
    
    @abstractmethod
    async def find_by_id(self, stream_id: str) -> Optional[Stream]:
        """Busca por ID"""
        pass
    
    @abstractmethod
    async def find_by_camera_id(self, camera_id: str) -> Optional[Stream]:
        """Busca por camera_id"""
        pass
    
    @abstractmethod
    async def list_all(self) -> List[Stream]:
        """Lista todos"""
        pass
    
    @abstractmethod
    async def delete(self, stream_id: str) -> None:
        """Deleta stream"""
        pass
