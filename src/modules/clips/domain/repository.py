from abc import ABC, abstractmethod
from typing import Optional, List
from .clip import Clip


class ClipRepository(ABC):
    """Repository interface para Clip"""
    
    @abstractmethod
    async def save(self, clip: Clip) -> None:
        """Salva clip"""
        pass
    
    @abstractmethod
    async def find_by_id(self, clip_id: str) -> Optional[Clip]:
        """Busca por ID"""
        pass
    
    @abstractmethod
    async def find_by_camera_id(self, camera_id: str) -> List[Clip]:
        """Busca por camera_id"""
        pass
    
    @abstractmethod
    async def list_all(self) -> List[Clip]:
        """Lista todos"""
        pass
    
    @abstractmethod
    async def delete(self, clip_id: str) -> None:
        """Deleta clip"""
        pass
