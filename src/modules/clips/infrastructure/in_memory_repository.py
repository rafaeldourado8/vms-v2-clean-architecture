from typing import Dict, Optional, List
from ..domain.clip import Clip
from ..domain.repository import ClipRepository


class InMemoryClipRepository(ClipRepository):
    """Implementação em memória do ClipRepository"""
    
    def __init__(self):
        self._clips: Dict[str, Clip] = {}
    
    async def save(self, clip: Clip) -> None:
        """Salva clip"""
        self._clips[clip.id] = clip
    
    async def find_by_id(self, clip_id: str) -> Optional[Clip]:
        """Busca por ID"""
        return self._clips.get(clip_id)
    
    async def find_by_camera_id(self, camera_id: str) -> List[Clip]:
        """Busca por camera_id"""
        return [
            clip for clip in self._clips.values()
            if clip.camera_id == camera_id
        ]
    
    async def list_all(self) -> List[Clip]:
        """Lista todos"""
        return list(self._clips.values())
    
    async def delete(self, clip_id: str) -> None:
        """Deleta clip"""
        if clip_id in self._clips:
            del self._clips[clip_id]
