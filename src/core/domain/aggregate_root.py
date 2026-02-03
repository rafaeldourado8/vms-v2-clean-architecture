from typing import List, Optional
from .entity import Entity
from .domain_event import DomainEvent


class AggregateRoot(Entity):
    """Base class para Aggregate Roots"""
    
    def __init__(self, id: Optional[str] = None) -> None:
        super().__init__(id)
        self._domain_events: List[DomainEvent] = []
    
    def add_domain_event(self, event: DomainEvent) -> None:
        """Adiciona evento de domínio"""
        self._domain_events.append(event)
    
    def clear_domain_events(self) -> None:
        """Limpa eventos de domínio"""
        self._domain_events.clear()
    
    def get_domain_events(self) -> List[DomainEvent]:
        """Retorna eventos de domínio"""
        return self._domain_events.copy()
