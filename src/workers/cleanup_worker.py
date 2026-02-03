"""Worker de limpeza de gravações expiradas"""
import asyncio
from src.modules.streaming.infrastructure.in_memory_recording_repository import InMemoryRecordingRepository
from src.modules.streaming.infrastructure.cleanup_service import CleanupService


async def main():
    """Executa worker de cleanup"""
    repository = InMemoryRecordingRepository()
    cleanup_service = CleanupService(repository)
    
    print("Cleanup Worker iniciado - executando a cada 24h")
    await cleanup_service.run_daily_cleanup()


if __name__ == "__main__":
    asyncio.run(main())
