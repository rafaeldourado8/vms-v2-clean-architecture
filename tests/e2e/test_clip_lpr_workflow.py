"""E2E test: Clip → LPR Analysis workflow."""
import pytest
from datetime import datetime, timedelta
from unittest.mock import AsyncMock, MagicMock
from src.modules.clips.domain.clip import Clip
from src.modules.clips.domain.analysis import LPRAnalysis, AnalysisStatus
from src.modules.clips.application.create_clip import CreateClipUseCase
from src.modules.clips.application.analyze_clip import AnalyzeClipLPRUseCase
from src.modules.clips.infrastructure.in_memory_repository import InMemoryClipRepository
from src.modules.clips.infrastructure.in_memory_analysis_repository import InMemoryAnalysisRepository


@pytest.mark.asyncio
async def test_clip_lpr_analysis_workflow():
    """Test complete workflow: create clip → analyze LPR → get results."""
    # Setup
    camera_id = "cam-001"
    start_time = datetime.utcnow()
    end_time = start_time + timedelta(minutes=5)
    
    clip_repo = InMemoryClipRepository()
    analysis_repo = InMemoryAnalysisRepository()
    
    clip_extractor = MagicMock()
    clip_extractor.extract_clip = AsyncMock(return_value="clips/clip-001.mp4")
    
    event_bus = MagicMock()
    event_bus.publish = AsyncMock()
    
    create_clip_uc = CreateClipUseCase(clip_repo, clip_extractor)
    analyze_uc = AnalyzeClipLPRUseCase(analysis_repo, event_bus)
    
    # Step 1: Create clip
    clip = await create_clip_uc.execute(camera_id, start_time, end_time)
    
    assert clip.camera_id == camera_id
    assert clip.start_time == start_time
    assert clip.end_time == end_time
    assert clip.is_permanent
    
    # Step 2: Start LPR analysis
    analysis = await analyze_uc.execute(clip.id)
    
    assert analysis.clip_id == clip.id
    assert analysis.status == AnalysisStatus.PENDING
    
    # Verify event published
    event_bus.publish.assert_called_once()
    
    # Step 3: Simulate analysis completion
    analysis.mark_completed(["ABC1234", "XYZ5678"], 300)
    await analysis_repo.save(analysis)
    
    # Verify results
    saved_analysis = await analysis_repo.get_by_clip_id(clip.id)
    assert saved_analysis is not None
    assert saved_analysis.status == AnalysisStatus.COMPLETED
    assert len(saved_analysis.plates_detected) == 2
    assert "ABC1234" in saved_analysis.plates_detected


@pytest.mark.asyncio
async def test_multiple_clips_analysis():
    """Test analyzing multiple clips."""
    clip_repo = InMemoryClipRepository()
    analysis_repo = InMemoryAnalysisRepository()
    
    clip_extractor = MagicMock()
    clip_extractor.extract_clip = AsyncMock(return_value="clips/clip.mp4")
    
    event_bus = MagicMock()
    event_bus.publish = AsyncMock()
    
    create_clip_uc = CreateClipUseCase(clip_repo, clip_extractor)
    analyze_uc = AnalyzeClipLPRUseCase(analysis_repo, event_bus)
    
    # Create 3 clips
    clips = []
    for i in range(3):
        start_time = datetime.utcnow() + timedelta(hours=i)
        end_time = start_time + timedelta(minutes=10)
        clip = await create_clip_uc.execute(f"cam-00{i}", start_time, end_time)
        clips.append(clip)
    
    # Analyze all clips
    analyses = []
    for clip in clips:
        analysis = await analyze_uc.execute(clip.id)
        analyses.append(analysis)
    
    # Verify all analyses
    assert len(analyses) == 3
    for analysis in analyses:
        assert analysis.status == AnalysisStatus.PENDING
        saved = await analysis_repo.get_by_clip_id(analysis.clip_id)
        assert saved is not None
