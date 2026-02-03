import pytest
from datetime import datetime, timedelta
from unittest.mock import AsyncMock
from src.modules.clips.application.create_clip import CreateClipUseCase, CreateClipRequest
from src.modules.clips.application.list_clips import ListClipsUseCase, ListClipsRequest
from src.modules.clips.application.delete_clip import DeleteClipUseCase, DeleteClipRequest
from src.modules.clips.infrastructure import InMemoryClipRepository, ClipExtractor


@pytest.mark.asyncio
async def test_complete_clip_workflow():
    """Teste integração: Criar → Listar → Deletar clip"""
    repository = InMemoryClipRepository()
    extractor = ClipExtractor()
    extractor.extract_clip = AsyncMock(return_value=1024000)
    extractor.delete_clip = AsyncMock()
    
    # 1. Criar clip
    create_use_case = CreateClipUseCase(repository, extractor)
    start = datetime.utcnow()
    end = start + timedelta(minutes=10)
    
    create_request = CreateClipRequest(
        camera_id="cam-123",
        title="Evento Importante",
        start_time=start,
        end_time=end,
        source_recording_path="recordings/cam-123/20250116_120000.mp4"
    )
    
    create_response = await create_use_case.execute(create_request)
    
    assert create_response.success
    assert create_response.duration_seconds == 600
    
    # 2. Listar clips
    list_use_case = ListClipsUseCase(repository)
    list_request = ListClipsRequest(camera_id="cam-123")
    
    list_response = await list_use_case.execute(list_request)
    
    assert list_response.total == 1
    assert list_response.clips[0].clip_id == create_response.clip_id
    assert list_response.clips[0].title == "Evento Importante"
    
    # 3. Deletar clip
    delete_use_case = DeleteClipUseCase(repository, extractor)
    delete_request = DeleteClipRequest(clip_id=create_response.clip_id)
    
    delete_response = await delete_use_case.execute(delete_request)
    
    assert delete_response.success
    
    # 4. Verificar que foi deletado
    final_list = await list_use_case.execute(ListClipsRequest())
    assert final_list.total == 0
