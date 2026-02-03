from dataclasses import dataclass
from typing import List, Optional
from src.core.application.use_case import UseCase
from ..domain.repository import ClipRepository


@dataclass
class ListClipsRequest:
    """Request para listar clips"""
    camera_id: Optional[str] = None


@dataclass
class ClipInfo:
    """Informações do clip"""
    clip_id: str
    camera_id: str
    title: str
    file_path: str
    duration_seconds: int
    file_size_bytes: int
    created_at: str


@dataclass
class ListClipsResponse:
    """Response com lista de clips"""
    clips: List[ClipInfo]
    total: int


class ListClipsUseCase(UseCase[ListClipsRequest, ListClipsResponse]):
    """Caso de uso: Listar clips"""
    
    def __init__(self, repository: ClipRepository):
        self.repository = repository
    
    async def execute(self, request: ListClipsRequest) -> ListClipsResponse:
        """Executa listagem de clips"""
        if request.camera_id:
            clips = await self.repository.find_by_camera_id(request.camera_id)
        else:
            clips = await self.repository.list_all()
        
        clip_infos = [
            ClipInfo(
                clip_id=clip.id,
                camera_id=clip.camera_id,
                title=clip.title,
                file_path=clip.file_path,
                duration_seconds=clip.duration_seconds,
                file_size_bytes=clip.file_size_bytes,
                created_at=clip.created_at.isoformat()
            )
            for clip in clips
        ]
        
        return ListClipsResponse(
            clips=clip_infos,
            total=len(clip_infos)
        )
