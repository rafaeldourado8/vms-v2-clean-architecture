from dataclasses import dataclass
from src.core.application.use_case import UseCase
from ..domain.recording import Recording
from ..domain.recording_repository import RecordingRepository
from ..domain.retention_policy import RetentionPolicy
from ..infrastructure.recording_service import RecordingService


@dataclass
class StartRecordingRequest:
    """Request para iniciar gravação"""
    camera_id: str
    source_url: str
    retention_policy: RetentionPolicy
    segment_duration_minutes: int = 60


@dataclass
class StartRecordingResponse:
    """Response da gravação iniciada"""
    recording_id: str
    camera_id: str
    segment_path: str
    success: bool


class StartRecordingUseCase(UseCase[StartRecordingRequest, StartRecordingResponse]):
    """Caso de uso: Iniciar gravação"""
    
    def __init__(
        self,
        repository: RecordingRepository,
        recording_service: RecordingService
    ):
        self.repository = repository
        self.recording_service = recording_service
    
    async def execute(self, request: StartRecordingRequest) -> StartRecordingResponse:
        """Executa início da gravação"""
        # Gera path do segmento
        segment_path = self.recording_service.generate_segment_path(request.camera_id)
        
        # Cria recording
        recording = Recording.create(
            camera_id=request.camera_id,
            segment_path=segment_path,
            retention_policy=request.retention_policy,
            segment_duration_minutes=request.segment_duration_minutes
        )
        
        # Inicia gravação FFmpeg
        await self.recording_service.start_recording(
            camera_id=request.camera_id,
            source_url=request.source_url,
            output_path=segment_path,
            segment_duration_minutes=request.segment_duration_minutes
        )
        
        # Marca como recording
        recording.start()
        await self.repository.save(recording)
        
        return StartRecordingResponse(
            recording_id=recording.id,
            camera_id=recording.camera_id,
            segment_path=segment_path,
            success=True
        )
