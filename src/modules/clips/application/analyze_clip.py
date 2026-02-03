from dataclasses import dataclass
from typing import Dict, Any
from src.core.application.use_case import UseCase
from ..domain.analysis import LPRAnalysis
from ..domain.analysis_repository import AnalysisRepository
from ..domain.repository import ClipRepository


@dataclass
class AnalyzeClipLPRRequest:
    """Request para análise LPR"""
    clip_id: str


@dataclass
class AnalyzeClipLPRResponse:
    """Response da análise LPR"""
    analysis_id: str
    clip_id: str
    status: str
    success: bool


class AnalyzeClipLPRUseCase(UseCase[AnalyzeClipLPRRequest, AnalyzeClipLPRResponse]):
    """Caso de uso: Analisar clip com LPR"""
    
    def __init__(
        self,
        clip_repository: ClipRepository,
        analysis_repository: AnalysisRepository,
        event_publisher: Any  # RabbitMQ publisher
    ):
        self.clip_repository = clip_repository
        self.analysis_repository = analysis_repository
        self.event_publisher = event_publisher
    
    async def execute(self, request: AnalyzeClipLPRRequest) -> AnalyzeClipLPRResponse:
        """Executa solicitação de análise LPR"""
        # Verifica se clip existe
        clip = await self.clip_repository.find_by_id(request.clip_id)
        if not clip:
            raise ValueError(f"Clip not found: {request.clip_id}")
        
        # Cria análise
        analysis = LPRAnalysis.create(clip_id=request.clip_id)
        await self.analysis_repository.save(analysis)
        
        # Publica evento para plugin LPR processar
        event = {
            "analysis_id": analysis.id,
            "clip_id": clip.id,
            "clip_path": clip.file_path,
            "duration_seconds": clip.duration_seconds
        }
        
        await self.event_publisher.publish("lpr.analyze.requested", event)
        
        return AnalyzeClipLPRResponse(
            analysis_id=analysis.id,
            clip_id=clip.id,
            status=analysis.status,
            success=True
        )
