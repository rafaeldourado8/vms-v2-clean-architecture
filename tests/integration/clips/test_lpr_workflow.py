import pytest
from datetime import datetime, timedelta
from unittest.mock import AsyncMock
from src.modules.clips.domain.clip import Clip
from src.modules.clips.application.analyze_clip import (
    AnalyzeClipLPRUseCase, AnalyzeClipLPRRequest
)
from src.modules.clips.infrastructure import InMemoryClipRepository
from src.modules.clips.infrastructure.in_memory_analysis_repository import InMemoryAnalysisRepository


@pytest.mark.asyncio
async def test_lpr_analysis_workflow():
    """Teste integração: Criar clip → Solicitar análise → Simular resultado"""
    clip_repository = InMemoryClipRepository()
    analysis_repository = InMemoryAnalysisRepository()
    event_publisher = AsyncMock()
    
    # 1. Criar clip
    start = datetime.utcnow()
    clip = Clip.create("cam-123", "Veículo suspeito", start, start + timedelta(minutes=10))
    await clip_repository.save(clip)
    
    # 2. Solicitar análise LPR
    use_case = AnalyzeClipLPRUseCase(
        clip_repository,
        analysis_repository,
        event_publisher
    )
    
    request = AnalyzeClipLPRRequest(clip_id=clip.id)
    response = await use_case.execute(request)
    
    assert response.success
    assert response.status == "pending"
    
    # 3. Simular processamento do plugin
    analysis = await analysis_repository.find_by_id(response.analysis_id)
    analysis.start()
    
    # Simular detecção de placas
    plates = [
        {"plate": "ABC1234", "confidence": 0.95, "bbox": [100, 100, 200, 150]},
        {"plate": "XYZ5678", "confidence": 0.87, "bbox": [300, 200, 400, 250]}
    ]
    
    analysis.complete(plates=plates, frames_analyzed=600)  # 10 min * 60 fps
    await analysis_repository.save(analysis)
    
    # 4. Verificar resultado
    final_analysis = await analysis_repository.find_by_clip_id(clip.id)
    
    assert final_analysis.is_completed
    assert len(final_analysis.plates_detected) == 2
    assert final_analysis.total_frames_analyzed == 600
    assert final_analysis.plates_detected[0]["plate"] == "ABC1234"
