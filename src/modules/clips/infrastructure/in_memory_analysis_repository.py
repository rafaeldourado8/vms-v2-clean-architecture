from typing import Dict, Optional, List
from ..domain.analysis import LPRAnalysis
from ..domain.analysis_repository import AnalysisRepository


class InMemoryAnalysisRepository(AnalysisRepository):
    """Implementação em memória do AnalysisRepository"""
    
    def __init__(self):
        self._analyses: Dict[str, LPRAnalysis] = {}
    
    async def save(self, analysis: LPRAnalysis) -> None:
        """Salva análise"""
        self._analyses[analysis.id] = analysis
    
    async def find_by_id(self, analysis_id: str) -> Optional[LPRAnalysis]:
        """Busca por ID"""
        return self._analyses.get(analysis_id)
    
    async def find_by_clip_id(self, clip_id: str) -> Optional[LPRAnalysis]:
        """Busca por clip_id"""
        for analysis in self._analyses.values():
            if analysis.clip_id == clip_id:
                return analysis
        return None
    
    async def list_all(self) -> List[LPRAnalysis]:
        """Lista todas"""
        return list(self._analyses.values())
