from abc import abstractmethod
from typing import List, Optional
from src.core.domain.repository import Repository
from .camera import Camera


class CameraRepository(Repository[Camera]):
    """Interface do repositório de câmeras"""
    
    @abstractmethod
    async def find_by_ip(self, ip: str) -> Optional[Camera]:
        """Busca câmera por IP"""
        pass
    
    @abstractmethod
    async def find_by_marca(self, marca: str) -> List[Camera]:
        """Busca câmeras por marca"""
        pass
