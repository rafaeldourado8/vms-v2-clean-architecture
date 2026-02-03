import pytest
from httpx import AsyncClient
from src.api.fastapi_app.main import app


@pytest.mark.asyncio
async def test_cameras_dashboard():
    """Testa dashboard de câmeras"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/api/admin/dashboard/cameras")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "total" in data
        assert "online" in data
        assert "offline" in data
        assert "cameras" in data
        assert isinstance(data["cameras"], list)


@pytest.mark.asyncio
async def test_plugins_dashboard():
    """Testa dashboard de plugins"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/api/admin/dashboard/plugins")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "total" in data
        assert "active" in data
        assert "plugins" in data
        assert isinstance(data["plugins"], list)
        
        if data["plugins"]:
            plugin = data["plugins"][0]
            assert "name" in plugin
            assert "version" in plugin
            assert "status" in plugin
            assert "health" in plugin


@pytest.mark.asyncio
async def test_lpr_dashboard():
    """Testa dashboard de análises LPR"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/api/admin/dashboard/lpr")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "total_analyses" in data
        assert "completed" in data
        assert "pending" in data
        assert "failed" in data
        assert "plates_detected" in data
        assert "recent_analyses" in data
        assert isinstance(data["recent_analyses"], list)
