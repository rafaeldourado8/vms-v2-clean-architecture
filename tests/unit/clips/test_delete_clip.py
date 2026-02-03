import pytest
from datetime import datetime, timedelta
from unittest.mock import AsyncMock
from src.modules.clips.application.delete_clip import DeleteClipUseCase, DeleteClipRequest
from src.modules.clips.domain.clip import Clip
from src.modules.clips.infrastructure import InMemoryClipRepository, ClipExtractor


@pytest.mark.asyncio
async def test_delete_clip():
    """Testa deleção de clip"""
    repository = InMemoryClipRepository()
    extractor = ClipExtractor()
    extractor.delete_clip = AsyncMock()
    
    # Cria clip
    start = datetime.utcnow()
    clip = Clip.create("cam-123", "Clip", start, start + timedelta(minutes=5))
    await repository.save(clip)
    
    use_case = DeleteClipUseCase(repository, extractor)
    request = DeleteClipRequest(clip_id=clip.id)
    
    response = await use_case.execute(request)
    
    assert response.success
    assert response.clip_id == clip.id
    
    # Verifica se foi deletado
    deleted = await repository.find_by_id(clip.id)
    assert deleted is None
    
    # Verifica se extractor foi chamado
    extractor.delete_clip.assert_called_once_with(clip.file_path)


@pytest.mark.asyncio
async def test_delete_nonexistent_clip():
    """Testa deleção de clip inexistente"""
    repository = InMemoryClipRepository()
    extractor = ClipExtractor()
    
    use_case = DeleteClipUseCase(repository, extractor)
    request = DeleteClipRequest(clip_id="nonexistent")
    
    with pytest.raises(ValueError, match="Clip not found"):
        await use_case.execute(request)
