from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from datetime import datetime
from typing import List
from src.modules.streaming.application.search_recordings import (
    SearchRecordingsUseCase, SearchRecordingsRequest
)
from src.modules.streaming.application.get_recording_segments import (
    GetRecordingSegmentsUseCase, GetRecordingSegmentsRequest
)
from src.modules.streaming.application.generate_playback_url import (
    GeneratePlaybackURLUseCase, GeneratePlaybackURLRequest
)
from src.modules.streaming.infrastructure.in_memory_recording_repository import InMemoryRecordingRepository

router = APIRouter(prefix="/api/recordings", tags=["recordings"])

# Dependências (singleton)
repository = InMemoryRecordingRepository()


class RecordingResponse(BaseModel):
    recording_id: str
    camera_id: str
    segment_path: str
    created_at: str
    duration_minutes: int
    file_size_bytes: int


class TimelineSegmentResponse(BaseModel):
    start_time: str
    end_time: str
    recording_id: str | None
    has_recording: bool


class TimelineResponse(BaseModel):
    camera_id: str
    date: str
    segments: List[TimelineSegmentResponse]
    total_segments: int


class PlaybackURLResponse(BaseModel):
    recording_id: str
    playback_url: str
    expires_at: str


@router.get("/", response_model=List[RecordingResponse])
async def search_recordings(
    camera_id: str = Query(..., description="ID da câmera"),
    start_date: datetime = Query(..., description="Data inicial"),
    end_date: datetime = Query(..., description="Data final")
):
    """Busca gravações por período"""
    use_case = SearchRecordingsUseCase(repository)
    request = SearchRecordingsRequest(
        camera_id=camera_id,
        start_date=start_date,
        end_date=end_date
    )
    
    try:
        response = await use_case.execute(request)
        
        return [
            RecordingResponse(
                recording_id=rec.recording_id,
                camera_id=rec.camera_id,
                segment_path=rec.segment_path,
                created_at=rec.created_at,
                duration_minutes=rec.duration_minutes,
                file_size_bytes=rec.file_size_bytes
            )
            for rec in response.recordings
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/timeline", response_model=TimelineResponse)
async def get_timeline(
    camera_id: str = Query(..., description="ID da câmera"),
    date: datetime = Query(..., description="Data (YYYY-MM-DD)")
):
    """Obtém timeline de gravações (segmentos de 1 hora)"""
    use_case = GetRecordingSegmentsUseCase(repository)
    request = GetRecordingSegmentsRequest(
        camera_id=camera_id,
        date=date
    )
    
    try:
        response = await use_case.execute(request)
        
        return TimelineResponse(
            camera_id=response.camera_id,
            date=response.date,
            segments=[
                TimelineSegmentResponse(
                    start_time=seg.start_time,
                    end_time=seg.end_time,
                    recording_id=seg.recording_id,
                    has_recording=seg.has_recording
                )
                for seg in response.segments
            ],
            total_segments=response.total_segments
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{recording_id}/playback", response_model=PlaybackURLResponse)
async def get_playback_url(
    recording_id: str,
    expiration_minutes: int = Query(60, description="Tempo de expiração em minutos")
):
    """Gera URL de playback (presigned URL)"""
    use_case = GeneratePlaybackURLUseCase(repository)
    request = GeneratePlaybackURLRequest(
        recording_id=recording_id,
        expiration_minutes=expiration_minutes
    )
    
    try:
        response = await use_case.execute(request)
        
        return PlaybackURLResponse(
            recording_id=response.recording_id,
            playback_url=response.playback_url,
            expires_at=response.expires_at
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
