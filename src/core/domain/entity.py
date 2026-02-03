from abc import ABC
from datetime import datetime
from typing import Any, Optional
import uuid


class Entity(ABC):
    """Base class para todas as entidades do domínio"""
    
    def __init__(self, id: Optional[str] = None, created_at: Optional[datetime] = None, updated_at: Optional[datetime] = None) -> None:
        self.id = id or str(uuid.uuid4())
        self.created_at = created_at or datetime.utcnow()
        self.updated_at = updated_at or datetime.utcnow()
    
    @classmethod
    def generate_id(cls) -> str:
        """Gera novo ID"""
        return str(uuid.uuid4())
    
    def __eq__(self, other: Any) -> bool:
        if not isinstance(other, Entity):
            return False
        return self.id == other.id
    
    def __hash__(self) -> int:
        return hash(self.id)
