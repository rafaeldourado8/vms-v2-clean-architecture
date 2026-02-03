from abc import ABC, abstractmethod
from typing import Generic, TypeVar

TRequest = TypeVar('TRequest')
TResponse = TypeVar('TResponse')


class UseCase(ABC, Generic[TRequest, TResponse]):
    """Base class para casos de uso"""
    
    @abstractmethod
    async def execute(self, request: TRequest) -> TResponse:
        """Executa o caso de uso"""
        pass
