import pytest
from datetime import datetime, timedelta
from src.modules.streaming.domain.recording import Recording
from src.modules.streaming.domain.retention_policy import RetentionPolicy, RetentionPlan
from src.modules.streaming.infrastructure.in_memory_recording_repository import InMemoryRecordingRepository


@pytest.mark.asyncio
async def test_save_and_find_by_id():
    """Testa salvar e buscar por ID"""
    repository = InMemoryRecordingRepository()
    policy = RetentionPolicy(RetentionPlan.BASIC)
    
    recording = Recording.create(
        camera_id="cam-123",
        segment_path="recordings/cam-123/20250116_120000.mp4",
        retention_policy=policy
    )
    
    await repository.save(recording)
    found = await repository.find_by_id(recording.id)
    
    assert found is not None
    assert found.id == recording.id


@pytest.mark.asyncio
async def test_find_by_camera_id():
    """Testa buscar por camera_id"""
    repository = InMemoryRecordingRepository()
    policy = RetentionPolicy(RetentionPlan.BASIC)
    
    rec1 = Recording.create("cam-123", "path1.mp4", policy)
    rec2 = Recording.create("cam-123", "path2.mp4", policy)
    rec3 = Recording.create("cam-456", "path3.mp4", policy)
    
    await repository.save(rec1)
    await repository.save(rec2)
    await repository.save(rec3)
    
    found = await repository.find_by_camera_id("cam-123")
    
    assert len(found) == 2
    assert all(r.camera_id == "cam-123" for r in found)


@pytest.mark.asyncio
async def test_find_expired():
    """Testa buscar gravações expiradas"""
    repository = InMemoryRecordingRepository()
    policy = RetentionPolicy(RetentionPlan.BASIC)  # 7 dias
    
    # Recording expirado
    old_rec = Recording.create("cam-123", "old.mp4", policy)
    old_rec.created_at = datetime.utcnow() - timedelta(days=8)
    
    # Recording válido
    new_rec = Recording.create("cam-456", "new.mp4", policy)
    
    await repository.save(old_rec)
    await repository.save(new_rec)
    
    expired = await repository.find_expired()
    
    assert len(expired) == 1
    assert expired[0].id == old_rec.id


@pytest.mark.asyncio
async def test_find_by_date_range():
    """Testa buscar por período"""
    repository = InMemoryRecordingRepository()
    policy = RetentionPolicy(RetentionPlan.BASIC)
    
    now = datetime.utcnow()
    
    rec1 = Recording.create("cam-123", "path1.mp4", policy)
    rec1.created_at = now - timedelta(days=5)
    
    rec2 = Recording.create("cam-123", "path2.mp4", policy)
    rec2.created_at = now - timedelta(days=2)
    
    rec3 = Recording.create("cam-123", "path3.mp4", policy)
    rec3.created_at = now - timedelta(days=10)
    
    await repository.save(rec1)
    await repository.save(rec2)
    await repository.save(rec3)
    
    start = now - timedelta(days=6)
    end = now
    
    found = await repository.find_by_date_range("cam-123", start, end)
    
    assert len(found) == 2
    assert rec1 in found
    assert rec2 in found
    assert rec3 not in found


@pytest.mark.asyncio
async def test_delete():
    """Testa deletar recording"""
    repository = InMemoryRecordingRepository()
    policy = RetentionPolicy(RetentionPlan.BASIC)
    
    recording = Recording.create("cam-123", "path.mp4", policy)
    await repository.save(recording)
    
    await repository.delete(recording.id)
    
    found = await repository.find_by_id(recording.id)
    assert found is None
