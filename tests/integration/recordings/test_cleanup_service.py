import pytest
from datetime import datetime, timedelta
from src.modules.streaming.domain.recording import Recording
from src.modules.streaming.domain.retention_policy import RetentionPolicy, RetentionPlan
from src.modules.streaming.infrastructure.in_memory_recording_repository import InMemoryRecordingRepository
from src.modules.streaming.infrastructure.cleanup_service import CleanupService


@pytest.mark.asyncio
async def test_cleanup_expired_recordings():
    """Testa limpeza de gravações expiradas"""
    repository = InMemoryRecordingRepository()
    cleanup_service = CleanupService(repository)
    
    policy = RetentionPolicy(RetentionPlan.BASIC)  # 7 dias
    
    # Cria recordings expirados
    old_rec1 = Recording.create("cam-123", "old1.mp4", policy)
    old_rec1.created_at = datetime.utcnow() - timedelta(days=8)
    
    old_rec2 = Recording.create("cam-456", "old2.mp4", policy)
    old_rec2.created_at = datetime.utcnow() - timedelta(days=10)
    
    # Cria recording válido
    new_rec = Recording.create("cam-789", "new.mp4", policy)
    
    await repository.save(old_rec1)
    await repository.save(old_rec2)
    await repository.save(new_rec)
    
    # Executa cleanup
    deleted_ids = await cleanup_service.cleanup_expired_recordings()
    
    assert len(deleted_ids) == 2
    assert old_rec1.id in deleted_ids
    assert old_rec2.id in deleted_ids
    
    # Verifica que apenas recording válido permanece
    all_recordings = await repository.find_by_camera_id("cam-789")
    assert len(all_recordings) == 1
    assert all_recordings[0].id == new_rec.id


@pytest.mark.asyncio
async def test_cleanup_no_expired_recordings():
    """Testa cleanup quando não há gravações expiradas"""
    repository = InMemoryRecordingRepository()
    cleanup_service = CleanupService(repository)
    
    policy = RetentionPolicy(RetentionPlan.BASIC)
    
    # Cria apenas recordings válidos
    rec1 = Recording.create("cam-123", "path1.mp4", policy)
    rec2 = Recording.create("cam-456", "path2.mp4", policy)
    
    await repository.save(rec1)
    await repository.save(rec2)
    
    # Executa cleanup
    deleted_ids = await cleanup_service.cleanup_expired_recordings()
    
    assert len(deleted_ids) == 0
    
    # Verifica que todos permanecem
    all_rec1 = await repository.find_by_camera_id("cam-123")
    all_rec2 = await repository.find_by_camera_id("cam-456")
    assert len(all_rec1) == 1
    assert len(all_rec2) == 1
