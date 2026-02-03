import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from src.modules.cameras.infrastructure.mediamtx_client import MediaMTXClient


@pytest.mark.asyncio
@patch('src.modules.cameras.infrastructure.mediamtx_client.httpx.AsyncClient')
async def test_create_path(mock_client):
    mock_response = MagicMock()
    mock_response.json = MagicMock(return_value={"status": "ok"})
    mock_response.raise_for_status = MagicMock()
    
    mock_post = AsyncMock(return_value=mock_response)
    mock_client.return_value.__aenter__.return_value.post = mock_post
    
    client = MediaMTXClient()
    result = await client.create_path("test_camera", "rtsp://test")
    
    assert result["status"] == "ok"
    mock_post.assert_called_once()


@pytest.mark.asyncio
@patch('src.modules.cameras.infrastructure.mediamtx_client.httpx.AsyncClient')
async def test_delete_path(mock_client):
    mock_response = MagicMock()
    mock_response.raise_for_status = MagicMock()
    
    mock_delete = AsyncMock(return_value=mock_response)
    mock_client.return_value.__aenter__.return_value.delete = mock_delete
    
    client = MediaMTXClient()
    await client.delete_path("test_camera")
    
    mock_delete.assert_called_once()


@pytest.mark.asyncio
@patch('src.modules.cameras.infrastructure.mediamtx_client.httpx.AsyncClient')
async def test_list_paths(mock_client):
    mock_response = MagicMock()
    mock_response.json = MagicMock(return_value={"paths": []})
    mock_response.raise_for_status = MagicMock()
    
    mock_get = AsyncMock(return_value=mock_response)
    mock_client.return_value.__aenter__.return_value.get = mock_get
    
    client = MediaMTXClient()
    result = await client.list_paths()
    
    assert "paths" in result
