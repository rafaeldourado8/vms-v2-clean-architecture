import pytest
from src.modules.cameras.domain.camera import Camera
from src.modules.cameras.domain.protocol import Protocol


def test_camera_create():
    camera = Camera.create(
        name="Câmera 1",
        ip="192.168.1.100",
        marca="hikvision",
        modelo="DS-2CD2042WD-I",
        username="admin",
        password="admin123"
    )
    
    assert camera.id is not None
    assert camera.name == "Câmera 1"
    assert camera.ip == "192.168.1.100"
    assert camera.marca == "hikvision"


def test_camera_create_emits_event():
    camera = Camera.create(
        name="Câmera 1",
        ip="192.168.1.100",
        marca="hikvision",
        modelo="DS-2CD2042WD-I",
        username="admin",
        password="admin123"
    )
    
    events = camera.get_domain_events()
    assert len(events) == 1
    assert events[0].event_type == "camera.created"


def test_camera_connect():
    camera = Camera.create(
        name="Câmera 1",
        ip="192.168.1.100",
        marca="hikvision",
        modelo="DS-2CD2042WD-I",
        username="admin",
        password="admin123"
    )
    
    camera.connect()
    events = camera.get_domain_events()
    
    assert len(events) == 2
    assert events[1].event_type == "camera.connected"


def test_camera_disconnect():
    camera = Camera.create(
        name="Câmera 1",
        ip="192.168.1.100",
        marca="hikvision",
        modelo="DS-2CD2042WD-I",
        username="admin",
        password="admin123"
    )
    
    camera.disconnect()
    events = camera.get_domain_events()
    
    assert len(events) == 2
    assert events[1].event_type == "camera.disconnected"


def test_camera_with_custom_protocol():
    camera = Camera.create(
        name="Câmera RTMP",
        ip="192.168.1.101",
        marca="intelbras",
        modelo="VIP 1220 B",
        username="admin",
        password="admin123",
        protocol=Protocol.RTMP
    )
    
    assert camera.protocol == Protocol.RTMP
