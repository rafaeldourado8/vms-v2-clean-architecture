from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import List, Dict
from src.core.application.use_case import UseCase
from ..domain.recording_repository import RecordingRepository


@dataclass
class GetRecordingSegmentsRequest:
    """Request para obter segmentos (timeline)"""
    camera_id: str
    date: datetime  # Data específica


@dataclass
class TimelineSegment:
    """Segmento da timeline"""
    start_time: str
    end_time: str
    recording_id: str
    has_recording: bool


@dataclass
class GetRecordingSegmentsResponse:
    """Response com timeline de segmentos"""
    camera_id: str
    date: str
    segments: List[TimelineSegment]
    total_segments: int


class GetRecordingSegmentsUseCase(UseCase[GetRecordingSegmentsRequest, GetRecordingSegmentsResponse]):
    """Caso de uso: Obter segmentos para timeline"""
    
    def __init__(self, repository: RecordingRepository):
        self.repository = repository
    
    async def execute(self, request: GetRecordingSegmentsRequest) -> GetRecordingSegmentsResponse:
        """Executa obtenção de segmentos"""
        # Define período do dia (00:00 - 23:59)
        start_of_day = request.date.replace(hour=0, minute=0, second=0, microsecond=0)
        end_of_day = start_of_day + timedelta(days=1) - timedelta(seconds=1)
        
        # Busca gravações do dia
        recordings = await self.repository.find_by_date_range(
            camera_id=request.camera_id,
            start_date=start_of_day,
            end_date=end_of_day
        )
        
        # Cria timeline de segmentos (1 hora cada)
        segments = []
        current_time = start_of_day
        
        for hour in range(24):
            segment_start = current_time + timedelta(hours=hour)
            segment_end = segment_start + timedelta(hours=1)
            
            # Verifica se há gravação neste segmento
            has_recording = any(
                rec.created_at >= segment_start and rec.created_at < segment_end
                for rec in recordings
            )
            
            recording_id = None
            if has_recording:
                # Pega primeira gravação do segmento
                for rec in recordings:
                    if rec.created_at >= segment_start and rec.created_at < segment_end:
                        recording_id = rec.id
                        break
            
            segments.append(TimelineSegment(
                start_time=segment_start.isoformat(),
                end_time=segment_end.isoformat(),
                recording_id=recording_id,
                has_recording=has_recording
            ))
        
        return GetRecordingSegmentsResponse(
            camera_id=request.camera_id,
            date=request.date.date().isoformat(),
            segments=segments,
            total_segments=len(segments)
        )
