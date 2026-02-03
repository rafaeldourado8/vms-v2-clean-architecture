from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Optional
from src.modules.clips.application.analyze_clip import (
    AnalyzeClipLPRUseCase, AnalyzeClipLPRRequest
)
from src.modules.clips.infrastructure import InMemoryClipRepository
from src.modules.clips.infrastructure.in_memory_analysis_repository import InMemoryAnalysisRepository

router = APIRouter(prefix="/api/clips", tags=["lpr"])

# Dependências (singleton)
clip_repository = InMemoryClipRepository()
analysis_repository = InMemoryAnalysisRepository()


class MockEventPublisher:
    """Mock publisher para testes"""
    async def publish(self, routing_key: str, event: dict):
        print(f"Event published: {routing_key}")


event_publisher = MockEventPublisher()


class AnalysisResponse(BaseModel):
    analysis_id: str
    clip_id: str
    status: str
    plates_detected: List[Dict] = []
    total_frames_analyzed: int = 0
    error_message: Optional[str] = None


@router.post("/{clip_id}/analyze/lpr", response_model=AnalysisResponse)
async def analyze_clip_lpr(clip_id: str):
    """Solicita análise LPR de um clip"""
    use_case = AnalyzeClipLPRUseCase(
        clip_repository,
        analysis_repository,
        event_publisher
    )
    
    request = AnalyzeClipLPRRequest(clip_id=clip_id)
    
    try:
        response = await use_case.execute(request)
        
        # Busca análise criada
        analysis = await analysis_repository.find_by_id(response.analysis_id)
        
        return AnalysisResponse(
            analysis_id=analysis.id,
            clip_id=analysis.clip_id,
            status=analysis.status,
            plates_detected=analysis.plates_detected,
            total_frames_analyzed=analysis.total_frames_analyzed,
            error_message=analysis.error_message
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{clip_id}/analyze/lpr", response_model=AnalysisResponse)
async def get_lpr_analysis(clip_id: str):
    """Obtém resultado da análise LPR"""
    analysis = await analysis_repository.find_by_clip_id(clip_id)
    
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    
    return AnalysisResponse(
        analysis_id=analysis.id,
        clip_id=analysis.clip_id,
        status=analysis.status,
        plates_detected=analysis.plates_detected,
        total_frames_analyzed=analysis.total_frames_analyzed,
        error_message=analysis.error_message
    )
