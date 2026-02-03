from dataclasses import dataclass
from typing import Dict


@dataclass
class CameraCredentials:
    """Credenciais da câmera"""
    ip: str
    port: int
    username: str
    password: str
    marca: str
    modelo: str


class SmartURLGenerator:
    """Gera URLs RTSP/RTMP baseado em marca/modelo"""
    
    TEMPLATES = {
        "hikvision": {
            "rtsp_main": "rtsp://{username}:{password}@{ip}:{port}/Streaming/Channels/101",
            "rtsp_sub": "rtsp://{username}:{password}@{ip}:{port}/Streaming/Channels/102",
            "rtmp": "rtmp://{username}:{password}@{ip}:{port}/live/main"
        },
        "intelbras": {
            "rtsp_main": "rtsp://{username}:{password}@{ip}:{port}/cam/realmonitor?channel=1&subtype=0",
            "rtsp_sub": "rtsp://{username}:{password}@{ip}:{port}/cam/realmonitor?channel=1&subtype=1",
            "rtmp": "rtmp://{username}:{password}@{ip}:{port}/bcs/channel0_main.bcs"
        },
        "dahua": {
            "rtsp_main": "rtsp://{username}:{password}@{ip}:{port}/cam/realmonitor?channel=1&subtype=0",
            "rtsp_sub": "rtsp://{username}:{password}@{ip}:{port}/cam/realmonitor?channel=1&subtype=1"
        }
    }
    
    @classmethod
    def generate_urls(cls, credentials: CameraCredentials) -> Dict[str, str]:
        """Gera URLs baseado na marca"""
        marca = credentials.marca.lower()
        
        if marca not in cls.TEMPLATES:
            raise ValueError(f"Marca {marca} não suportada. Marcas disponíveis: {list(cls.TEMPLATES.keys())}")
        
        templates = cls.TEMPLATES[marca]
        urls = {}
        
        for key, template in templates.items():
            urls[key] = template.format(
                username=credentials.username,
                password=credentials.password,
                ip=credentials.ip,
                port=credentials.port
            )
        
        return urls
    
    @classmethod
    def get_supported_brands(cls) -> list:
        """Retorna marcas suportadas"""
        return list(cls.TEMPLATES.keys())
