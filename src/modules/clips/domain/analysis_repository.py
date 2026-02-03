from abc import ABC, abstractmethod
from typing import Optional, List
from .analysis import LPRAnalysis


class AnalysisRepository(ABC):
    """Repository interface para LPRAnalysis"""
    
    @abstractmethod
    async def save(self, analysis: LPRAnalysis) -> None:
        """Salva análise"""
        pass
    
    @abstractmethod
    async def find_by_id(self, analysis_id: str) -> Optional[LPRAnalysis]:
        """Busca por ID"""
        pass
    
    @abstractmethod
    async def find_by_clip_id(self, clip_id: str) -> Optional[LPRAnalysis]:
        """Busca por clip_id"""
        pass
    
    @abstractmethod
    async def list_all(self) -> List[LPRAnalysis]:
        """Lista todas"""
        pass
