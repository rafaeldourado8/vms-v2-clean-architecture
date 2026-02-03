import pytest
from src.modules.clips.domain.analysis import LPRAnalysis


def test_create_analysis():
    """Testa criação de análise"""
    analysis = LPRAnalysis.create(clip_id="clip-123")
    
    assert analysis.id is not None
    assert analysis.clip_id == "clip-123"
    assert analysis.status == "pending"
    assert analysis.plates_detected == []
    assert analysis.total_frames_analyzed == 0
    assert not analysis.is_completed


def test_start_analysis():
    """Testa início de análise"""
    analysis = LPRAnalysis.create(clip_id="clip-123")
    analysis.start()
    
    assert analysis.status == "analyzing"
    assert analysis.started_at is not None


def test_complete_analysis():
    """Testa conclusão de análise"""
    analysis = LPRAnalysis.create(clip_id="clip-123")
    analysis.start()
    
    plates = [
        {"plate": "ABC1234", "confidence": 0.95},
        {"plate": "XYZ5678", "confidence": 0.87}
    ]
    
    analysis.complete(plates=plates, frames_analyzed=120)
    
    assert analysis.status == "completed"
    assert analysis.is_completed
    assert analysis.completed_at is not None
    assert len(analysis.plates_detected) == 2
    assert analysis.total_frames_analyzed == 120


def test_mark_failed():
    """Testa marcação de falha"""
    analysis = LPRAnalysis.create(clip_id="clip-123")
    analysis.start()
    analysis.mark_failed("Video file not found")
    
    assert analysis.status == "failed"
    assert analysis.error_message == "Video file not found"
    assert not analysis.is_completed
