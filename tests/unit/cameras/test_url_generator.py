import pytest
from src.modules.cameras.domain.url_generator import SmartURLGenerator, CameraCredentials


def test_generate_urls_hikvision():
    credentials = CameraCredentials(
        ip="192.168.1.100",
        port=554,
        username="admin",
        password="admin123",
        marca="hikvision",
        modelo="DS-2CD2042WD-I"
    )
    
    urls = SmartURLGenerator.generate_urls(credentials)
    
    assert "rtsp_main" in urls
    assert "rtsp_sub" in urls
    assert "rtmp" in urls
    assert "admin:admin123@192.168.1.100:554" in urls["rtsp_main"]


def test_generate_urls_intelbras():
    credentials = CameraCredentials(
        ip="192.168.1.101",
        port=554,
        username="admin",
        password="admin123",
        marca="intelbras",
        modelo="VIP 1220 B"
    )
    
    urls = SmartURLGenerator.generate_urls(credentials)
    
    assert "rtsp_main" in urls
    assert "cam/realmonitor" in urls["rtsp_main"]


def test_generate_urls_dahua():
    credentials = CameraCredentials(
        ip="192.168.1.102",
        port=554,
        username="admin",
        password="admin123",
        marca="dahua",
        modelo="IPC-HFW1230S"
    )
    
    urls = SmartURLGenerator.generate_urls(credentials)
    
    assert "rtsp_main" in urls
    assert "rtsp_sub" in urls


def test_generate_urls_unsupported_brand():
    credentials = CameraCredentials(
        ip="192.168.1.100",
        port=554,
        username="admin",
        password="admin123",
        marca="unknown",
        modelo="test"
    )
    
    with pytest.raises(ValueError, match="não suportada"):
        SmartURLGenerator.generate_urls(credentials)


def test_get_supported_brands():
    brands = SmartURLGenerator.get_supported_brands()
    
    assert "hikvision" in brands
    assert "intelbras" in brands
    assert "dahua" in brands
    assert len(brands) == 3
