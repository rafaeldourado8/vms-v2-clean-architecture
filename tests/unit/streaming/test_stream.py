import pytest
from datetime import datetime
from src.modules.streaming.domain.stream import Stream, StreamStatus


def test_create_stream():
    """Testa criação de stream"""
    stream = Stream.create(
        camera_id="cam-123",
        rtsp_source_url="rtsp://192.168.1.100:554/stream"
    )
    
    assert stream.id is not None
    assert stream.camera_id == "cam-123"
    assert stream.rtsp_source_url == "rtsp://192.168.1.100:554/stream"
    assert stream.status == StreamStatus.STOPPED
    assert stream.started_at is None
    assert stream.stopped_at is None
    assert not stream.is_running


def test_start_stream():
    """Testa início de stream"""
    stream = Stream.create(
        camera_id="cam-123",
        rtsp_source_url="rtsp://192.168.1.100:554/stream"
    )
    
    stream.start()
    
    assert stream.status == StreamStatus.RUNNING
    assert stream.started_at is not None
    assert stream.error_message is None
    assert stream.is_running


def test_stop_stream():
    """Testa parada de stream"""
    stream = Stream.create(
        camera_id="cam-123",
        rtsp_source_url="rtsp://192.168.1.100:554/stream"
    )
    
    stream.start()
    stream.stop()
    
    assert stream.status == StreamStatus.STOPPED
    assert stream.stopped_at is not None
    assert not stream.is_running


def test_mark_error():
    """Testa marcação de erro"""
    stream = Stream.create(
        camera_id="cam-123",
        rtsp_source_url="rtsp://192.168.1.100:554/stream"
    )
    
    stream.start()
    stream.mark_error("Connection timeout")
    
    assert stream.status == StreamStatus.ERROR
    assert stream.error_message == "Connection timeout"
    assert not stream.is_running
