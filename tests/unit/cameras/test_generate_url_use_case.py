import pytest
from src.modules.cameras.application.generate_url import (
    GenerateURLUseCase,
    GenerateURLRequest
)


@pytest.mark.asyncio
async def test_generate_url_use_case():
    use_case = GenerateURLUseCase()
    
    request = GenerateURLRequest(
        ip="192.168.1.100",
        port=554,
        username="admin",
        password="admin123",
        marca="hikvision",
        modelo="DS-2CD2042WD-I"
    )
    
    response = await use_case.execute(request)
    
    assert response.marca == "hikvision"
    assert "rtsp_main" in response.urls
    assert "192.168.1.100" in response.urls["rtsp_main"]


@pytest.mark.asyncio
async def test_generate_url_intelbras():
    use_case = GenerateURLUseCase()
    
    request = GenerateURLRequest(
        ip="192.168.1.101",
        port=554,
        username="admin",
        password="admin123",
        marca="intelbras",
        modelo="VIP 1220 B"
    )
    
    response = await use_case.execute(request)
    
    assert response.marca == "intelbras"
    assert "cam/realmonitor" in response.urls["rtsp_main"]
