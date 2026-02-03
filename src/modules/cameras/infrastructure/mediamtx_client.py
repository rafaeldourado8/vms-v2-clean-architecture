import os
import httpx
from typing import Dict, Any, Optional


class MediaMTXClient:
    """Cliente para MediaMTX API"""
    
    def __init__(self, base_url: Optional[str] = None) -> None:
        self.base_url = base_url or os.getenv("MEDIAMTX_API_URL", "http://localhost:9997")
    
    async def create_path(self, path_name: str, source_url: str) -> Dict[str, Any]:
        """Cria path no MediaMTX"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/v3/config/paths/add/{path_name}",
                json={"source": source_url}
            )
            response.raise_for_status()
            return response.json()
    
    async def delete_path(self, path_name: str) -> None:
        """Remove path do MediaMTX"""
        async with httpx.AsyncClient() as client:
            response = await client.delete(
                f"{self.base_url}/v3/config/paths/remove/{path_name}"
            )
            response.raise_for_status()
    
    async def get_path(self, path_name: str) -> Dict[str, Any]:
        """Busca path no MediaMTX"""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/v3/config/paths/get/{path_name}"
            )
            response.raise_for_status()
            return response.json()
    
    async def list_paths(self) -> Dict[str, Any]:
        """Lista todos os paths"""
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{self.base_url}/v3/config/paths/list")
            response.raise_for_status()
            return response.json()
