from dataclasses import dataclass
from src.core.domain.domain_event import DomainEvent


@dataclass
class CameraCreated(DomainEvent):
    """Evento: Câmera criada"""
    pass


@dataclass
class CameraConnected(DomainEvent):
    """Evento: Câmera conectada"""
    pass


@dataclass
class CameraDisconnected(DomainEvent):
    """Evento: Câmera desconectada"""
    pass
