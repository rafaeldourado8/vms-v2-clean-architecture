from dataclasses import dataclass
from datetime import datetime
from src.core.application.use_case import UseCase
from ..domain.clip import Clip
from ..domain.repository import ClipRepository
from ..infrastructure.clip_extractor import ClipExtractor


@dataclass
class CreateClipRequest:
    """Request para criar clip"""
    camera_id: str
    title: str
    start_time: datetime
    end_time: datetime
    source_recording_path: str


@dataclass
class CreateClipResponse:
    """Response do clip criado"""
    clip_id: str
    camera_id: str
    title: str
    file_path: str
    duration_seconds: int
    success: bool


class CreateClipUseCase(UseCase[CreateClipRequest, CreateClipResponse]):
    """Caso de uso: Criar clip"""
    
    def __init__(self, repository: ClipRepository, extractor: ClipExtractor):
        self.repository = repository
        self.extractor = extractor
    
    async def execute(self, request: CreateClipRequest) -> CreateClipResponse:
        """Executa criação do clip"""
        # Cria clip entity
        clip = Clip.create(
            camera_id=request.camera_id,
            title=request.title,
            start_time=request.start_time,
            end_time=request.end_time
        )
        
        # Extrai trecho com FFmpeg
        file_size = await self.extractor.extract_clip(
            source_path=request.source_recording_path,
            output_path=clip.file_path,
            start_time=request.start_time,
            end_time=request.end_time
        )
        
        # Atualiza informações do arquivo
        clip.update_file_info(file_size_bytes=file_size)
        
        # Salva no repositório
        await self.repository.save(clip)
        
        return CreateClipResponse(
            clip_id=clip.id,
            camera_id=clip.camera_id,
            title=clip.title,
            file_path=clip.file_path,
            duration_seconds=clip.duration_seconds,
            success=True
        )
