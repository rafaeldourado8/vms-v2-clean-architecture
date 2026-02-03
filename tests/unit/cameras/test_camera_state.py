import pytest
from datetime import datetime
from src.modules.cameras.domain.camera_state import CameraState


def test_camera_state_creation():
    state = CameraState(
        status="online",
        fps=30.0,
        bitrate=2048,
        last_frame=datetime.now(),
        error_count=0
    )
    
    assert state.status == "online"
    assert state.fps == 30.0
    assert state.bitrate == 2048


def test_camera_state_is_healthy():
    state = CameraState(
        status="online",
        fps=30.0,
        bitrate=2048,
        last_frame=datetime.now(),
        error_count=0
    )
    
    assert state.is_healthy() is True


def test_camera_state_unhealthy_offline():
    state = CameraState(
        status="offline",
        fps=0.0,
        bitrate=0,
        last_frame=datetime.now(),
        error_count=0
    )
    
    assert state.is_healthy() is False


def test_camera_state_unhealthy_too_many_errors():
    state = CameraState(
        status="online",
        fps=30.0,
        bitrate=2048,
        last_frame=datetime.now(),
        error_count=10
    )
    
    assert state.is_healthy() is False


def test_camera_state_immutable():
    state = CameraState(
        status="online",
        fps=30.0,
        bitrate=2048,
        last_frame=datetime.now(),
        error_count=0
    )
    
    with pytest.raises(Exception):
        state.fps = 60.0  # Deve falhar (frozen=True)
