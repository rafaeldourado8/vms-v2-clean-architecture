import pytest
from src.modules.cameras.domain.protocol import Protocol


def test_protocol_rtsp():
    assert Protocol.RTSP.value == "rtsp"


def test_protocol_rtmp():
    assert Protocol.RTMP.value == "rtmp"


def test_protocol_http():
    assert Protocol.HTTP.value == "http"


def test_protocol_p2p():
    assert Protocol.P2P.value == "p2p"


def test_protocol_from_string():
    protocol = Protocol("rtsp")
    assert protocol == Protocol.RTSP
