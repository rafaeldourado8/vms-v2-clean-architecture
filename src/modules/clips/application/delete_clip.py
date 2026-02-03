from dataclasses import dataclass
from src.core.application.use_case import UseCase
from ..domain.repository import ClipRepository
from ..infrastructure.clip_extractor import ClipExtractor


@dataclass
class DeleteClipRequest:
    """Request para deletar clip"""
    clip_id: str


@dataclass
class DeleteClipResponse:
    """Response da deleção"""
    clip_id: str
    success: bool


class DeleteClipUseCase(UseCase[DeleteClipRequest, DeleteClipResponse]):
    """Caso de uso: Deletar clip"""
    
    def __init__(self, repository: ClipRepository, extractor: ClipExtractor):
        self.repository = repository
        self.extractor = extractor
    
    async def execute(self, request: DeleteClipRequest) -> DeleteClipResponse:
        """Executa deleção do clip"""
        clip = await self.repository.find_by_id(request.clip_id)
        
        if not clip:
            raise ValueError(f"Clip not found: {request.clip_id}")
        
        # Deleta arquivo do MinIO
        await self.extractor.delete_clip(clip.file_path)
        
        # Remove do repositório
        await self.repository.delete(request.clip_id)
        
        return DeleteClipResponse(
            clip_id=request.clip_id,
            success=True
        )
