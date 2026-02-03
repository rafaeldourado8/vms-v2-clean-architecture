import pytest
from datetime import datetime, timedelta
from src.modules.clips.domain.clip import Clip


def test_create_clip():
    """Testa criação de clip"""
    start = datetime.utcnow()
    end = start + timedelta(minutes=5)
    
    clip = Clip.create(
        camera_id="cam-123",
        title="Evento Importante",
        start_time=start,
        end_time=end
    )
    
    assert clip.id is not None
    assert clip.camera_id == "cam-123"
    assert clip.title == "Evento Importante"
    assert clip.is_permanent is True
    assert clip.duration_seconds == 300
    assert clip.duration_minutes == 5.0
    assert "clips/cam-123/" in clip.file_path


def test_create_clip_max_duration():
    """Testa validação de duração máxima (20 minutos)"""
    start = datetime.utcnow()
    end = start + timedelta(minutes=21)
    
    with pytest.raises(ValueError, match="cannot exceed 20 minutes"):
        Clip.create(
            camera_id="cam-123",
            title="Clip muito longo",
            start_time=start,
            end_time=end
        )


def test_create_clip_invalid_time_range():
    """Testa validação de intervalo de tempo inválido"""
    start = datetime.utcnow()
    end = start - timedelta(minutes=5)  # End antes de start
    
    with pytest.raises(ValueError, match="End time must be after start time"):
        Clip.create(
            camera_id="cam-123",
            title="Clip inválido",
            start_time=start,
            end_time=end
        )


def test_update_file_info():
    """Testa atualização de informações do arquivo"""
    start = datetime.utcnow()
    end = start + timedelta(minutes=5)
    
    clip = Clip.create(
        camera_id="cam-123",
        title="Evento",
        start_time=start,
        end_time=end
    )
    
    clip.update_file_info(file_size_bytes=1024000)
    
    assert clip.file_size_bytes == 1024000
