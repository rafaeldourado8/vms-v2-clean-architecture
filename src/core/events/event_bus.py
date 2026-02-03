from typing import Callable, List, Dict
from ..domain.domain_event import DomainEvent


class EventBus:
    """Event Bus para publicar e subscrever eventos"""
    
    def __init__(self) -> None:
        self._subscribers: Dict[str, List[Callable]] = {}
    
    def subscribe(self, event_type: str, handler: Callable) -> None:
        """Subscreve handler para tipo de evento"""
        if event_type not in self._subscribers:
            self._subscribers[event_type] = []
        self._subscribers[event_type].append(handler)
    
    async def publish(self, event: DomainEvent) -> None:
        """Publica evento para todos os subscribers"""
        handlers = self._subscribers.get(event.event_type, [])
        for handler in handlers:
            await handler(event)
    
    def clear(self) -> None:
        """Limpa todos os subscribers"""
        self._subscribers.clear()
