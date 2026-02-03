import asyncio
from datetime import datetime


class ClipExtractor:
    """Serviço para extrair clips com FFmpeg"""
    
    def __init__(self, minio_bucket: str = "clips"):
        self.minio_bucket = minio_bucket
    
    async def extract_clip(
        self,
        source_path: str,
        output_path: str,
        start_time: datetime,
        end_time: datetime
    ) -> int:
        """Extrai trecho de vídeo com FFmpeg"""
        duration = (end_time - start_time).total_seconds()
        
        # FFmpeg command: extrai trecho específico
        cmd = [
            "ffmpeg",
            "-ss", str(0),  # Start offset (seria calculado do source)
            "-i", source_path,
            "-t", str(duration),
            "-c", "copy",
            "-f", "mp4",
            output_path
        ]
        
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        
        await process.wait()
        
        # TODO: Upload para MinIO e retornar tamanho real
        # Por enquanto retorna tamanho estimado
        return int(duration * 1024 * 100)  # ~100KB/s estimado
    
    async def delete_clip(self, file_path: str) -> None:
        """Deleta clip do MinIO"""
        # TODO: Implementar deleção do MinIO
        pass
