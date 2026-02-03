from abc import ABC, abstractmethod
from typing import Generic, TypeVar, List, Optional

T = TypeVar('T')


class Repository(ABC, Generic[T]):
    """Interface base para repositórios"""
    
    @abstractmethod
    async def save(self, entity: T) -> T:
        """Salva entidade"""
        pass
    
    @abstractmethod
    async def find_by_id(self, id: str) -> Optional[T]:
        """Busca entidade por ID"""
        pass
    
    @abstractmethod
    async def find_all(self) -> List[T]:
        """Busca todas as entidades"""
        pass
    
    @abstractmethod
    async def delete(self, id: str) -> None:
        """Deleta entidade"""
        pass
