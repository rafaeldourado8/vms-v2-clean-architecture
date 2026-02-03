"""Exemplo de como publicar mensagens na API"""
from fastapi import APIRouter
from src.core.infrastructure.message_broker import broker

router = APIRouter(prefix="/example", tags=["Example"])

@router.post("/start-recording/{camera_id}")
async def start_recording_example(camera_id: str):
    """Exemplo: Publica mensagem para iniciar gravação"""
    
    # Publica mensagem no canal
    broker.publish("recording.start", {
        "camera_id": camera_id,
        "mode": "continuous",
        "duration": 3600
    })
    
    return {"message": "Recording job queued", "camera_id": camera_id}

@router.post("/create-clip")
async def create_clip_example(camera_id: str, clip_id: str):
    """Exemplo: Publica mensagem para criar clip"""
    
    broker.publish("clip.create", {
        "clip_id": clip_id,
        "camera_id": camera_id,
        "start_time": "2025-01-16T10:00:00Z",
        "end_time": "2025-01-16T10:05:00Z"
    })
    
    return {"message": "Clip job queued", "clip_id": clip_id}
