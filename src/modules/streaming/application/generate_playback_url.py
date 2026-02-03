from dataclasses import dataclass
from datetime import datetime, timedelta
from src.core.application.use_case import UseCase
from ..domain.recording_repository import RecordingRepository


@dataclass
class GeneratePlaybackURLRequest:
    """Request para gerar URL de playback"""
    recording_id: str
    expiration_minutes: int = 60


@dataclass
class GeneratePlaybackURLResponse:
    """Response com URL de playback"""
    recording_id: str
    playback_url: str
    expires_at: str
    success: bool


class GeneratePlaybackURLUseCase(UseCase[GeneratePlaybackURLRequest, GeneratePlaybackURLResponse]):
    """Caso de uso: Gerar URL de playback (presigned)"""
    
    def __init__(self, repository: RecordingRepository):
        self.repository = repository
    
    async def execute(self, request: GeneratePlaybackURLRequest) -> GeneratePlaybackURLResponse:
        """Executa geração de URL de playback"""
        recording = await self.repository.find_by_id(request.recording_id)
        
        if not recording:
            raise ValueError(f"Recording not found: {request.recording_id}")
        
        # Gera presigned URL (simulado - MinIO real geraria URL assinada)
        # TODO: Implementar geração real com MinIO client
        presigned_url = self._generate_presigned_url(
            recording.segment_path,
            expiration_minutes=request.expiration_minutes
        )
        
        expires_at = datetime.utcnow() + timedelta(minutes=request.expiration_minutes)
        
        return GeneratePlaybackURLResponse(
            recording_id=recording.id,
            playback_url=presigned_url,
            expires_at=expires_at.isoformat(),
            success=True
        )
    
    def _generate_presigned_url(self, path: str, expiration_minutes: int) -> str:
        """Gera presigned URL (simulado)"""
        # TODO: Usar MinIO client real
        # from minio import Minio
        # client = Minio(...)
        # url = client.presigned_get_object(bucket, path, expires=timedelta(minutes=expiration_minutes))
        
        # Por enquanto retorna URL simulada
        timestamp = int(datetime.utcnow().timestamp())
        return f"http://minio:9000/recordings/{path}?X-Amz-Expires={expiration_minutes*60}&X-Amz-Signature=simulated_{timestamp}"
