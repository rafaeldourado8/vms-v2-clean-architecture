import asyncio
from typing import Dict, Optional
from datetime import datetime


class RecordingService:
    """Serviço para gerenciar gravações FFmpeg"""
    
    def __init__(self, minio_bucket: str = "recordings"):
        self._processes: Dict[str, asyncio.subprocess.Process] = {}
        self.minio_bucket = minio_bucket
    
    async def start_recording(
        self,
        camera_id: str,
        source_url: str,
        output_path: str,
        segment_duration_minutes: int = 60
    ) -> None:
        """Inicia gravação em segmentos"""
        if camera_id in self._processes:
            return  # Já está gravando
        
        # FFmpeg command: grava em segmentos de 1 hora
        segment_time = segment_duration_minutes * 60  # segundos
        
        cmd = [
            "ffmpeg",
            "-rtsp_transport", "tcp",
            "-i", source_url,
            "-c", "copy",
            "-f", "segment",
            "-segment_time", str(segment_time),
            "-segment_format", "mp4",
            "-reset_timestamps", "1",
            "-strftime", "1",
            output_path
        ]
        
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        
        self._processes[camera_id] = process
    
    async def stop_recording(self, camera_id: str) -> None:
        """Para gravação"""
        process = self._processes.get(camera_id)
        if not process:
            return
        
        process.terminate()
        try:
            await asyncio.wait_for(process.wait(), timeout=5.0)
        except asyncio.TimeoutError:
            process.kill()
            await process.wait()
        
        del self._processes[camera_id]
    
    def is_recording(self, camera_id: str) -> bool:
        """Verifica se está gravando"""
        process = self._processes.get(camera_id)
        return process is not None and process.returncode is None
    
    def generate_segment_path(self, camera_id: str) -> str:
        """Gera path do segmento com timestamp"""
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        return f"{self.minio_bucket}/{camera_id}/{timestamp}_%03d.mp4"
