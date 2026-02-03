from dataclasses import dataclass
from src.core.application.use_case import UseCase
from ..domain.recording_repository import RecordingRepository
from ..infrastructure.recording_service import RecordingService


@dataclass
class StopRecordingRequest:
    """Request para parar gravação"""
    camera_id: str


@dataclass
class StopRecordingResponse:
    """Response da gravação parada"""
    camera_id: str
    success: bool


class StopRecordingUseCase(UseCase[StopRecordingRequest, StopRecordingResponse]):
    """Caso de uso: Parar gravação"""
    
    def __init__(
        self,
        repository: RecordingRepository,
        recording_service: RecordingService
    ):
        self.repository = repository
        self.recording_service = recording_service
    
    async def execute(self, request: StopRecordingRequest) -> StopRecordingResponse:
        """Executa parada da gravação"""
        # Para gravação FFmpeg
        await self.recording_service.stop_recording(request.camera_id)
        
        # Busca recordings ativos e marca como completed
        recordings = await self.repository.find_by_camera_id(request.camera_id)
        for recording in recordings:
            if recording.status.value == "recording":
                recording.complete(file_size_bytes=0)  # Size será atualizado depois
                await self.repository.save(recording)
        
        return StopRecordingResponse(
            camera_id=request.camera_id,
            success=True
        )
