import pytest
from datetime import datetime, timedelta
from unittest.mock import AsyncMock
from src.modules.cameras.domain.camera import Camera
from src.modules.cameras.domain.protocol import Protocol
from src.modules.clips.domain.clip import Clip
from src.modules.clips.application.create_clip import CreateClipUseCase, CreateClipRequest
from src.modules.clips.application.analyze_clip import AnalyzeClipLPRUseCase, AnalyzeClipLPRRequest
from src.modules.clips.infrastructure import InMemoryClipRepository, ClipExtractor
from src.modules.clips.infrastructure.in_memory_analysis_repository import InMemoryAnalysisRepository


@pytest.mark.asyncio
async def test_e2e_camera_to_lpr_analysis():
    """Teste E2E: Câmera → Clip → Análise LPR → Resultados"""
    
    # 1. Criar câmera
    camera = Camera.create(
        name="Câmera Portão",
        ip="192.168.1.100",
        port=554,
        username="admin",
        password="senha123",
        marca="hikvision",
        modelo="DS-2CD2042WD",
        protocol=Protocol.RTSP
    )
    
    # 2. Criar clip
    clip_repository = InMemoryClipRepository()
    extractor = ClipExtractor()
    extractor.extract_clip = AsyncMock(return_value=1024000)
    
    create_clip_use_case = CreateClipUseCase(clip_repository, extractor)
    
    start = datetime.utcnow()
    end = start + timedelta(minutes=5)
    
    create_request = CreateClipRequest(
        camera_id=camera.id,
        title="Veículo suspeito",
        start_time=start,
        end_time=end,
        source_recording_path=f"recordings/{camera.id}/20250116_120000.mp4"
    )
    
    clip_response = await create_clip_use_case.execute(create_request)
    assert clip_response.success
    
    # 3. Solicitar análise LPR
    analysis_repository = InMemoryAnalysisRepository()
    event_publisher = AsyncMock()
    
    analyze_use_case = AnalyzeClipLPRUseCase(
        clip_repository,
        analysis_repository,
        event_publisher
    )
    
    analyze_request = AnalyzeClipLPRRequest(clip_id=clip_response.clip_id)
    analyze_response = await analyze_use_case.execute(analyze_request)
    
    assert analyze_response.success
    assert analyze_response.status == "pending"
    
    # 4. Simular processamento do plugin LPR
    analysis = await analysis_repository.find_by_id(analyze_response.analysis_id)
    analysis.start()
    
    plates_detected = [
        {"plate": "ABC1234", "confidence": 0.95},
        {"plate": "XYZ5678", "confidence": 0.87}
    ]
    
    analysis.complete(plates=plates_detected, frames_analyzed=300)
    await analysis_repository.save(analysis)
    
    # 5. Verificar resultados
    final_analysis = await analysis_repository.find_by_clip_id(clip_response.clip_id)
    
    assert final_analysis.is_completed
    assert len(final_analysis.plates_detected) == 2
    assert final_analysis.total_frames_analyzed == 300
    
    # Verifica placas detectadas
    plate_numbers = [p["plate"] for p in final_analysis.plates_detected]
    assert "ABC1234" in plate_numbers
    assert "XYZ5678" in plate_numbers
