import asyncio
from typing import Dict


class FFmpegService:
    """Serviço para gerenciar processos FFmpeg"""
    
    def __init__(self):
        self._processes: Dict[str, asyncio.subprocess.Process] = {}
    
    async def start_stream(self, source_url: str, output_path: str) -> None:
        """Inicia stream FFmpeg (publica no MediaMTX)"""
        if output_path in self._processes:
            return  # Já está rodando
        
        # FFmpeg command: lê RTSP source e publica no MediaMTX
        cmd = [
            "ffmpeg",
            "-rtsp_transport", "tcp",
            "-i", source_url,
            "-c", "copy",
            "-f", "rtsp",
            f"rtsp://localhost:8554/{output_path}"
        ]
        
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        
        self._processes[output_path] = process
    
    async def stop_stream(self, output_path: str) -> None:
        """Para stream FFmpeg"""
        process = self._processes.get(output_path)
        if not process:
            return
        
        process.terminate()
        try:
            await asyncio.wait_for(process.wait(), timeout=5.0)
        except asyncio.TimeoutError:
            process.kill()
            await process.wait()
        
        del self._processes[output_path]
    
    def is_running(self, output_path: str) -> bool:
        """Verifica se stream está rodando"""
        process = self._processes.get(output_path)
        return process is not None and process.returncode is None
