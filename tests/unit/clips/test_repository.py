import pytest
from datetime import datetime, timedelta
from src.modules.clips.domain.clip import Clip
from src.modules.clips.infrastructure import InMemoryClipRepository


@pytest.mark.asyncio
async def test_save_and_find_by_id():
    """Testa salvar e buscar por ID"""
    repository = InMemoryClipRepository()
    
    start = datetime.utcnow()
    clip = Clip.create("cam-123", "Clip", start, start + timedelta(minutes=5))
    
    await repository.save(clip)
    found = await repository.find_by_id(clip.id)
    
    assert found is not None
    assert found.id == clip.id


@pytest.mark.asyncio
async def test_find_by_camera_id():
    """Testa buscar por camera_id"""
    repository = InMemoryClipRepository()
    
    start = datetime.utcnow()
    clip1 = Clip.create("cam-123", "Clip 1", start, start + timedelta(minutes=5))
    clip2 = Clip.create("cam-123", "Clip 2", start, start + timedelta(minutes=10))
    clip3 = Clip.create("cam-456", "Clip 3", start, start + timedelta(minutes=5))
    
    await repository.save(clip1)
    await repository.save(clip2)
    await repository.save(clip3)
    
    found = await repository.find_by_camera_id("cam-123")
    
    assert len(found) == 2
    assert all(c.camera_id == "cam-123" for c in found)


@pytest.mark.asyncio
async def test_list_all():
    """Testa listar todos"""
    repository = InMemoryClipRepository()
    
    start = datetime.utcnow()
    clip1 = Clip.create("cam-1", "Clip 1", start, start + timedelta(minutes=5))
    clip2 = Clip.create("cam-2", "Clip 2", start, start + timedelta(minutes=5))
    
    await repository.save(clip1)
    await repository.save(clip2)
    
    clips = await repository.list_all()
    
    assert len(clips) == 2


@pytest.mark.asyncio
async def test_delete():
    """Testa deletar clip"""
    repository = InMemoryClipRepository()
    
    start = datetime.utcnow()
    clip = Clip.create("cam-123", "Clip", start, start + timedelta(minutes=5))
    
    await repository.save(clip)
    await repository.delete(clip.id)
    
    found = await repository.find_by_id(clip.id)
    assert found is None
