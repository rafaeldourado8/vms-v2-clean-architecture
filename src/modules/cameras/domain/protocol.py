from enum import Enum


class Protocol(Enum):
    """Protocolos suportados para câmeras"""
    RTSP = "rtsp"
    RTMP = "rtmp"
    HTTP = "http"
    P2P = "p2p"
