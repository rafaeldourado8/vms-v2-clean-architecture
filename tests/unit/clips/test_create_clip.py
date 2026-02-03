import pytest
from datetime import datetime, timedelta
from unittest.mock import AsyncMock
from src.modules.clips.application.create_clip import CreateClipUseCase, CreateClipRequest
from src.modules.clips.infrastructure import InMemoryClipRepository, ClipExtractor


@pytest.mark.asyncio
async def test_create_clip():
    """Testa criação de clip"""
    repository = InMemoryClipRepository()
    extractor = ClipExtractor()
    extractor.extract_clip = AsyncMock(return_value=1024000)
    
    use_case = CreateClipUseCase(repository, extractor)
    
    start = datetime.utcnow()
    end = start + timedelta(minutes=5)
    
    request = CreateClipRequest(
        camera_id="cam-123",
        title="Evento Importante",
        start_time=start,
        end_time=end,
        source_recording_path="recordings/cam-123/20250116_120000.mp4"
    )
    
    response = await use_case.execute(request)
    
    assert response.success
    assert response.camera_id == "cam-123"
    assert response.title == "Evento Importante"
    assert response.duration_seconds == 300
    assert "clips/cam-123/" in response.file_path
    
    # Verifica se clip foi salvo
    clip = await repository.find_by_id(response.clip_id)
    assert clip is not None
    assert clip.file_size_bytes == 1024000
    
    # Verifica se extractor foi chamado
    extractor.extract_clip.assert_called_once()


@pytest.mark.asyncio
async def test_create_clip_exceeds_max_duration():
    """Testa criação de clip com duração excedida"""
    repository = InMemoryClipRepository()
    extractor = ClipExtractor()
    
    use_case = CreateClipUseCase(repository, extractor)
    
    start = datetime.utcnow()
    end = start + timedelta(minutes=25)  # Excede 20 minutos
    
    request = CreateClipRequest(
        camera_id="cam-123",
        title="Clip muito longo",
        start_time=start,
        end_time=end,
        source_recording_path="recordings/cam-123/20250116_120000.mp4"
    )
    
    with pytest.raises(ValueError, match="cannot exceed 20 minutes"):
        await use_case.execute(request)
