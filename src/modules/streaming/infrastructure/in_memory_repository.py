from typing import Dict, Optional, List
from ..domain.stream import Stream
from ..domain.repository import StreamRepository


class InMemoryStreamRepository(StreamRepository):
    """Implementação em memória do StreamRepository"""
    
    def __init__(self):
        self._streams: Dict[str, Stream] = {}
    
    async def save(self, stream: Stream) -> None:
        """Salva stream"""
        self._streams[stream.id] = stream
    
    async def find_by_id(self, stream_id: str) -> Optional[Stream]:
        """Busca por ID"""
        return self._streams.get(stream_id)
    
    async def find_by_camera_id(self, camera_id: str) -> Optional[Stream]:
        """Busca por camera_id"""
        for stream in self._streams.values():
            if stream.camera_id == camera_id:
                return stream
        return None
    
    async def list_all(self) -> List[Stream]:
        """Lista todos"""
        return list(self._streams.values())
    
    async def delete(self, stream_id: str) -> None:
        """Deleta stream"""
        if stream_id in self._streams:
            del self._streams[stream_id]
