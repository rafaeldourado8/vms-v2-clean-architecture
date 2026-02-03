from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List
from src.modules.streaming.application import (
    StartStreamUseCase, StartStreamRequest,
    StopStreamUseCase, StopStreamRequest,
    GetStreamURLsUseCase, GetStreamURLsRequest
)
from src.modules.streaming.infrastructure import InMemoryStreamRepository, FFmpegService

router = APIRouter(prefix="/api/streams", tags=["streaming"])

# Dependências (singleton)
repository = InMemoryStreamRepository()
ffmpeg_service = FFmpegService()


class StartStreamBody(BaseModel):
    camera_id: str
    rtsp_source_url: str


class StreamURLsResponse(BaseModel):
    camera_id: str
    hls_url: str
    webrtc_url: str
    rtsp_url: str
    is_running: bool


class StreamStatusResponse(BaseModel):
    stream_id: str
    camera_id: str
    status: str
    is_running: bool


@router.post("/start", response_model=StreamURLsResponse)
async def start_stream(body: StartStreamBody):
    """Inicia stream de uma câmera"""
    use_case = StartStreamUseCase(repository, ffmpeg_service)
    request = StartStreamRequest(
        camera_id=body.camera_id,
        rtsp_source_url=body.rtsp_source_url
    )
    
    try:
        response = await use_case.execute(request)
        return StreamURLsResponse(
            camera_id=response.camera_id,
            hls_url=response.hls_url,
            webrtc_url=response.webrtc_url,
            rtsp_url=response.rtsp_url,
            is_running=True
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/stop/{camera_id}", response_model=dict)
async def stop_stream(camera_id: str):
    """Para stream de uma câmera"""
    use_case = StopStreamUseCase(repository, ffmpeg_service)
    request = StopStreamRequest(camera_id=camera_id)
    
    try:
        response = await use_case.execute(request)
        return {"success": response.success, "camera_id": response.camera_id}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{camera_id}/urls", response_model=StreamURLsResponse)
async def get_stream_urls(camera_id: str):
    """Obtém URLs do stream"""
    use_case = GetStreamURLsUseCase(repository)
    request = GetStreamURLsRequest(camera_id=camera_id)
    
    try:
        response = await use_case.execute(request)
        return StreamURLsResponse(
            camera_id=response.camera_id,
            hls_url=response.hls_url,
            webrtc_url=response.webrtc_url,
            rtsp_url=response.rtsp_url,
            is_running=response.is_running
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{camera_id}/status", response_model=StreamStatusResponse)
async def get_stream_status(camera_id: str):
    """Obtém status do stream"""
    stream = await repository.find_by_camera_id(camera_id)
    
    if not stream:
        raise HTTPException(status_code=404, detail="Stream não encontrado")
    
    return StreamStatusResponse(
        stream_id=stream.id,
        camera_id=stream.camera_id,
        status=stream.status.value,
        is_running=stream.is_running
    )


@router.get("/", response_model=List[StreamStatusResponse])
async def list_streams():
    """Lista todos os streams"""
    streams = await repository.list_all()
    
    return [
        StreamStatusResponse(
            stream_id=stream.id,
            camera_id=stream.camera_id,
            status=stream.status.value,
            is_running=stream.is_running
        )
        for stream in streams
    ]
