import pytest
from datetime import datetime, timedelta
from src.modules.clips.application.list_clips import ListClipsUseCase, ListClipsRequest
from src.modules.clips.domain.clip import Clip
from src.modules.clips.infrastructure import InMemoryClipRepository


@pytest.mark.asyncio
async def test_list_all_clips():
    """Testa listagem de todos os clips"""
    repository = InMemoryClipRepository()
    
    # Cria clips
    start = datetime.utcnow()
    clip1 = Clip.create("cam-123", "Clip 1", start, start + timedelta(minutes=5))
    clip2 = Clip.create("cam-456", "Clip 2", start, start + timedelta(minutes=10))
    
    await repository.save(clip1)
    await repository.save(clip2)
    
    use_case = ListClipsUseCase(repository)
    request = ListClipsRequest()
    
    response = await use_case.execute(request)
    
    assert response.total == 2
    assert len(response.clips) == 2


@pytest.mark.asyncio
async def test_list_clips_by_camera():
    """Testa listagem de clips por câmera"""
    repository = InMemoryClipRepository()
    
    start = datetime.utcnow()
    clip1 = Clip.create("cam-123", "Clip 1", start, start + timedelta(minutes=5))
    clip2 = Clip.create("cam-123", "Clip 2", start, start + timedelta(minutes=10))
    clip3 = Clip.create("cam-456", "Clip 3", start, start + timedelta(minutes=5))
    
    await repository.save(clip1)
    await repository.save(clip2)
    await repository.save(clip3)
    
    use_case = ListClipsUseCase(repository)
    request = ListClipsRequest(camera_id="cam-123")
    
    response = await use_case.execute(request)
    
    assert response.total == 2
    assert all(c.camera_id == "cam-123" for c in response.clips)


@pytest.mark.asyncio
async def test_list_clips_empty():
    """Testa listagem quando não há clips"""
    repository = InMemoryClipRepository()
    
    use_case = ListClipsUseCase(repository)
    request = ListClipsRequest()
    
    response = await use_case.execute(request)
    
    assert response.total == 0
    assert len(response.clips) == 0
