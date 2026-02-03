from dataclasses import dataclass
from datetime import datetime
from typing import List
from src.core.application.use_case import UseCase
from ..domain.recording_repository import RecordingRepository


@dataclass
class SearchRecordingsRequest:
    """Request para buscar gravações"""
    camera_id: str
    start_date: datetime
    end_date: datetime


@dataclass
class RecordingInfo:
    """Informações da gravação"""
    recording_id: str
    camera_id: str
    segment_path: str
    created_at: str
    duration_minutes: int
    file_size_bytes: int


@dataclass
class SearchRecordingsResponse:
    """Response com gravações encontradas"""
    recordings: List[RecordingInfo]
    total: int


class SearchRecordingsUseCase(UseCase[SearchRecordingsRequest, SearchRecordingsResponse]):
    """Caso de uso: Buscar gravações por período"""
    
    def __init__(self, repository: RecordingRepository):
        self.repository = repository
    
    async def execute(self, request: SearchRecordingsRequest) -> SearchRecordingsResponse:
        """Executa busca de gravações"""
        recordings = await self.repository.find_by_date_range(
            camera_id=request.camera_id,
            start_date=request.start_date,
            end_date=request.end_date
        )
        
        recording_infos = [
            RecordingInfo(
                recording_id=rec.id,
                camera_id=rec.camera_id,
                segment_path=rec.segment_path,
                created_at=rec.created_at.isoformat(),
                duration_minutes=rec.segment_duration_minutes,
                file_size_bytes=rec.file_size_bytes
            )
            for rec in recordings
        ]
        
        return SearchRecordingsResponse(
            recordings=recording_infos,
            total=len(recording_infos)
        )
