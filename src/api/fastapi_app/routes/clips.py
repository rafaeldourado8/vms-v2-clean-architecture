from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional
from src.modules.clips.application import (
    CreateClipUseCase, CreateClipRequest,
    ListClipsUseCase, ListClipsRequest,
    DeleteClipUseCase, DeleteClipRequest
)
from src.modules.clips.infrastructure import InMemoryClipRepository, ClipExtractor

router = APIRouter(prefix="/api/clips", tags=["clips"])

# Dependências (singleton)
repository = InMemoryClipRepository()
extractor = ClipExtractor()


class CreateClipBody(BaseModel):
    camera_id: str
    title: str
    start_time: datetime
    end_time: datetime
    source_recording_path: str


class ClipResponse(BaseModel):
    clip_id: str
    camera_id: str
    title: str
    file_path: str
    duration_seconds: int
    file_size_bytes: int
    created_at: str


@router.post("/", response_model=ClipResponse)
async def create_clip(body: CreateClipBody):
    """Cria novo clip"""
    use_case = CreateClipUseCase(repository, extractor)
    request = CreateClipRequest(
        camera_id=body.camera_id,
        title=body.title,
        start_time=body.start_time,
        end_time=body.end_time,
        source_recording_path=body.source_recording_path
    )
    
    try:
        response = await use_case.execute(request)
        
        # Busca clip criado para retornar info completa
        clip = await repository.find_by_id(response.clip_id)
        
        return ClipResponse(
            clip_id=clip.id,
            camera_id=clip.camera_id,
            title=clip.title,
            file_path=clip.file_path,
            duration_seconds=clip.duration_seconds,
            file_size_bytes=clip.file_size_bytes,
            created_at=clip.created_at.isoformat()
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/", response_model=List[ClipResponse])
async def list_clips(camera_id: Optional[str] = None):
    """Lista clips"""
    use_case = ListClipsUseCase(repository)
    request = ListClipsRequest(camera_id=camera_id)
    
    try:
        response = await use_case.execute(request)
        
        return [
            ClipResponse(
                clip_id=clip.clip_id,
                camera_id=clip.camera_id,
                title=clip.title,
                file_path=clip.file_path,
                duration_seconds=clip.duration_seconds,
                file_size_bytes=clip.file_size_bytes,
                created_at=clip.created_at
            )
            for clip in response.clips
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{clip_id}", response_model=ClipResponse)
async def get_clip(clip_id: str):
    """Obtém clip por ID"""
    clip = await repository.find_by_id(clip_id)
    
    if not clip:
        raise HTTPException(status_code=404, detail="Clip not found")
    
    return ClipResponse(
        clip_id=clip.id,
        camera_id=clip.camera_id,
        title=clip.title,
        file_path=clip.file_path,
        duration_seconds=clip.duration_seconds,
        file_size_bytes=clip.file_size_bytes,
        created_at=clip.created_at.isoformat()
    )


@router.delete("/{clip_id}", response_model=dict)
async def delete_clip(clip_id: str):
    """Deleta clip"""
    use_case = DeleteClipUseCase(repository, extractor)
    request = DeleteClipRequest(clip_id=clip_id)
    
    try:
        response = await use_case.execute(request)
        return {"success": response.success, "clip_id": response.clip_id}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
