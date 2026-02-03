import asyncio
from typing import List
from ..domain.recording import Recording
from ..domain.recording_repository import RecordingRepository


class CleanupService:
    """Serviço de limpeza de gravações expiradas"""
    
    def __init__(self, repository: RecordingRepository):
        self.repository = repository
    
    async def cleanup_expired_recordings(self) -> List[str]:
        """Remove gravações expiradas"""
        expired = await self.repository.find_expired()
        deleted_ids = []
        
        for recording in expired:
            # TODO: Deletar arquivo do MinIO
            await self.repository.delete(recording.id)
            deleted_ids.append(recording.id)
        
        return deleted_ids
    
    async def run_daily_cleanup(self) -> None:
        """Executa cleanup diário (loop infinito)"""
        while True:
            deleted = await self.cleanup_expired_recordings()
            if deleted:
                print(f"Cleanup: {len(deleted)} gravações deletadas")
            
            # Aguarda 24 horas
            await asyncio.sleep(86400)
