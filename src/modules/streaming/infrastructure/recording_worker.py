import asyncio
import json
from typing import Callable
from ..domain.recording_repository import RecordingRepository
from ..domain.retention_policy import RetentionPolicy, RetentionPlan
from ..infrastructure.recording_service import RecordingService
from ..application.start_recording import StartRecordingUseCase, StartRecordingRequest


class RecordingWorker:
    """Worker para processar eventos de gravação via RabbitMQ"""
    
    def __init__(
        self,
        repository: RecordingRepository,
        recording_service: RecordingService
    ):
        self.repository = repository
        self.recording_service = recording_service
        self.start_use_case = StartRecordingUseCase(repository, recording_service)
    
    async def handle_recording_requested(self, message: dict) -> None:
        """Handler: recording.requested"""
        camera_id = message.get("camera_id")
        source_url = message.get("source_url")
        plan = message.get("retention_plan", "basic")
        
        retention_policy = RetentionPolicy(RetentionPlan(plan))
        
        request = StartRecordingRequest(
            camera_id=camera_id,
            source_url=source_url,
            retention_policy=retention_policy
        )
        
        await self.start_use_case.execute(request)
    
    async def consume_events(self, get_message: Callable) -> None:
        """Consome eventos do RabbitMQ"""
        while True:
            try:
                message = await get_message()
                if message:
                    await self.handle_recording_requested(json.loads(message))
            except Exception as e:
                print(f"Error processing message: {e}")
            
            await asyncio.sleep(0.1)
