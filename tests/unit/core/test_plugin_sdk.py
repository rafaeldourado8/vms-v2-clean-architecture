import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from src.core.plugins.plugin_sdk import PluginSDK


@pytest.mark.asyncio
async def test_sdk_initialization():
    sdk = PluginSDK()
    
    assert sdk.plugin_name == "unknown"
    assert sdk.connection is None
    assert sdk.channel is None


@pytest.mark.asyncio
@patch('src.core.plugins.plugin_sdk.aio_pika.connect_robust')
async def test_sdk_connect(mock_connect):
    mock_connection = AsyncMock()
    mock_channel = AsyncMock()
    mock_connection.channel = AsyncMock(return_value=mock_channel)
    mock_connect.return_value = mock_connection
    
    sdk = PluginSDK()
    await sdk.connect()
    
    assert sdk.connection is not None
    assert sdk.channel is not None


@pytest.mark.asyncio
@patch('src.core.plugins.plugin_sdk.httpx.AsyncClient')
async def test_sdk_register(mock_client):
    mock_post = AsyncMock()
    mock_client.return_value.__aenter__.return_value.post = mock_post
    
    sdk = PluginSDK()
    manifest = {"name": "test", "version": "1.0.0"}
    
    await sdk.register(manifest)
    
    mock_post.assert_called_once()
