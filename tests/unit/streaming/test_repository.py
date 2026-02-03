import pytest
from src.modules.streaming.domain.stream import Stream
from src.modules.streaming.infrastructure import InMemoryStreamRepository


@pytest.mark.asyncio
async def test_save_and_find_by_id():
    """Testa salvar e buscar por ID"""
    repository = InMemoryStreamRepository()
    
    stream = Stream.create(
        camera_id="cam-123",
        rtsp_source_url="rtsp://192.168.1.100:554/stream"
    )
    
    await repository.save(stream)
    found = await repository.find_by_id(stream.id)
    
    assert found is not None
    assert found.id == stream.id
    assert found.camera_id == "cam-123"


@pytest.mark.asyncio
async def test_find_by_camera_id():
    """Testa buscar por camera_id"""
    repository = InMemoryStreamRepository()
    
    stream = Stream.create(
        camera_id="cam-123",
        rtsp_source_url="rtsp://192.168.1.100:554/stream"
    )
    
    await repository.save(stream)
    found = await repository.find_by_camera_id("cam-123")
    
    assert found is not None
    assert found.camera_id == "cam-123"


@pytest.mark.asyncio
async def test_list_all():
    """Testa listar todos"""
    repository = InMemoryStreamRepository()
    
    stream1 = Stream.create(camera_id="cam-1", rtsp_source_url="rtsp://1")
    stream2 = Stream.create(camera_id="cam-2", rtsp_source_url="rtsp://2")
    
    await repository.save(stream1)
    await repository.save(stream2)
    
    streams = await repository.list_all()
    
    assert len(streams) == 2
    assert any(s.camera_id == "cam-1" for s in streams)
    assert any(s.camera_id == "cam-2" for s in streams)


@pytest.mark.asyncio
async def test_delete():
    """Testa deletar stream"""
    repository = InMemoryStreamRepository()
    
    stream = Stream.create(
        camera_id="cam-123",
        rtsp_source_url="rtsp://192.168.1.100:554/stream"
    )
    
    await repository.save(stream)
    await repository.delete(stream.id)
    
    found = await repository.find_by_id(stream.id)
    assert found is None
