from datetime import datetime
from typing import Optional, List, Dict
from enum import Enum
from src.core.domain.entity import Entity


class AnalysisStatus(str, Enum):
    """Analysis status enum."""
    PENDING = "pending"
    ANALYZING = "analyzing"
    COMPLETED = "completed"
    FAILED = "failed"


class LPRAnalysis(Entity):
    """Entity: Análise LPR de um clip"""
    
    def __init__(
        self,
        clip_id: str,
        status: str,
        id: Optional[str] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None,
        started_at: Optional[datetime] = None,
        completed_at: Optional[datetime] = None,
        plates_detected: List[Dict] = None,
        total_frames_analyzed: int = 0,
        error_message: Optional[str] = None
    ):
        super().__init__(id, created_at, updated_at)
        self.clip_id = clip_id
        self.status = AnalysisStatus(status) if isinstance(status, str) else status
        self.started_at = started_at
        self.completed_at = completed_at
        self.plates_detected = plates_detected or []
        self.total_frames_analyzed = total_frames_analyzed
        self.error_message = error_message
    
    @classmethod
    def create(cls, clip_id: str) -> "LPRAnalysis":
        """Factory method"""
        return cls(
            clip_id=clip_id,
            status=AnalysisStatus.PENDING
        )
    
    def start(self) -> None:
        """Inicia análise"""
        self.status = AnalysisStatus.ANALYZING
        self.started_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()
    
    def mark_completed(self, plates: List[str], frames_analyzed: int) -> None:
        """Completa análise"""
        self.status = AnalysisStatus.COMPLETED
        self.completed_at = datetime.utcnow()
        self.plates_detected = plates
        self.total_frames_analyzed = frames_analyzed
        self.updated_at = datetime.utcnow()
    
    def complete(self, plates: List[Dict], frames_analyzed: int) -> None:
        """Completa análise (legacy)"""
        self.mark_completed([p if isinstance(p, str) else p.get('plate', '') for p in plates], frames_analyzed)
    
    def mark_failed(self, error: str) -> None:
        """Marca como falha"""
        self.status = AnalysisStatus.FAILED
        self.error_message = error
        self.updated_at = datetime.utcnow()
    
    @property
    def is_completed(self) -> bool:
        """Verifica se está completo"""
        return self.status == AnalysisStatus.COMPLETED
