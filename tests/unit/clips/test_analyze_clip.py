import pytest
from datetime import datetime, timedelta
from unittest.mock import AsyncMock
from src.modules.clips.application.analyze_clip import (
    AnalyzeClipLPRUseCase, AnalyzeClipLPRRequest
)
from src.modules.clips.domain.clip import Clip
from src.modules.clips.infrastructure import InMemoryClipRepository
from src.modules.clips.infrastructure.in_memory_analysis_repository import InMemoryAnalysisRepository


@pytest.mark.asyncio
async def test_analyze_clip_lpr():
    """Testa solicitação de análise LPR"""
    clip_repository = InMemoryClipRepository()
    analysis_repository = InMemoryAnalysisRepository()
    
    # Mock event publisher
    event_publisher = AsyncMock()
    event_publisher.publish = AsyncMock()
    
    # Cria clip
    start = datetime.utcnow()
    clip = Clip.create("cam-123", "Evento", start, start + timedelta(minutes=5))
    await clip_repository.save(clip)
    
    use_case = AnalyzeClipLPRUseCase(
        clip_repository,
        analysis_repository,
        event_publisher
    )
    
    request = AnalyzeClipLPRRequest(clip_id=clip.id)
    response = await use_case.execute(request)
    
    assert response.success
    assert response.clip_id == clip.id
    assert response.status == "pending"
    
    # Verifica se análise foi criada
    analysis = await analysis_repository.find_by_id(response.analysis_id)
    assert analysis is not None
    assert analysis.clip_id == clip.id
    
    # Verifica se evento foi publicado
    event_publisher.publish.assert_called_once()
    call_args = event_publisher.publish.call_args
    assert call_args[0][0] == "lpr.analyze.requested"


@pytest.mark.asyncio
async def test_analyze_nonexistent_clip():
    """Testa análise de clip inexistente"""
    clip_repository = InMemoryClipRepository()
    analysis_repository = InMemoryAnalysisRepository()
    event_publisher = AsyncMock()
    
    use_case = AnalyzeClipLPRUseCase(
        clip_repository,
        analysis_repository,
        event_publisher
    )
    
    request = AnalyzeClipLPRRequest(clip_id="nonexistent")
    
    with pytest.raises(ValueError, match="Clip not found"):
        await use_case.execute(request)
