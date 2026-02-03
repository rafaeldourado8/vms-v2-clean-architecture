from typing import Dict, Optional, List
from datetime import datetime
from ..domain.recording import Recording
from ..domain.recording_repository import RecordingRepository


class InMemoryRecordingRepository(RecordingRepository):
    """Implementação em memória do RecordingRepository"""
    
    def __init__(self):
        self._recordings: Dict[str, Recording] = {}
    
    async def save(self, recording: Recording) -> None:
        """Salva gravação"""
        self._recordings[recording.id] = recording
    
    async def find_by_id(self, recording_id: str) -> Optional[Recording]:
        """Busca por ID"""
        return self._recordings.get(recording_id)
    
    async def find_by_camera_id(self, camera_id: str) -> List[Recording]:
        """Busca por camera_id"""
        return [
            rec for rec in self._recordings.values()
            if rec.camera_id == camera_id
        ]
    
    async def find_expired(self) -> List[Recording]:
        """Busca gravações expiradas"""
        return [
            rec for rec in self._recordings.values()
            if rec.is_expired
        ]
    
    async def find_by_date_range(
        self,
        camera_id: str,
        start_date: datetime,
        end_date: datetime
    ) -> List[Recording]:
        """Busca por período"""
        return [
            rec for rec in self._recordings.values()
            if rec.camera_id == camera_id
            and rec.created_at
            and start_date <= rec.created_at <= end_date
        ]
    
    async def delete(self, recording_id: str) -> None:
        """Deleta gravação"""
        if recording_id in self._recordings:
            del self._recordings[recording_id]
