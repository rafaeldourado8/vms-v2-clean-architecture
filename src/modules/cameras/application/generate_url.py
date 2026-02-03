from dataclasses import dataclass
from typing import Dict
from src.core.application.use_case import UseCase
from ..domain.url_generator import SmartURLGenerator, CameraCredentials


@dataclass
class GenerateURLRequest:
    """Request para gerar URLs"""
    ip: str
    port: int
    username: str
    password: str
    marca: str
    modelo: str


@dataclass
class GenerateURLResponse:
    """Response com URLs geradas"""
    urls: Dict[str, str]
    marca: str


class GenerateURLUseCase(UseCase[GenerateURLRequest, GenerateURLResponse]):
    """Caso de uso: Gerar URLs da câmera"""
    
    async def execute(self, request: GenerateURLRequest) -> GenerateURLResponse:
        """Executa geração de URLs"""
        credentials = CameraCredentials(
            ip=request.ip,
            port=request.port,
            username=request.username,
            password=request.password,
            marca=request.marca,
            modelo=request.modelo
        )
        
        urls = SmartURLGenerator.generate_urls(credentials)
        
        return GenerateURLResponse(urls=urls, marca=request.marca)
