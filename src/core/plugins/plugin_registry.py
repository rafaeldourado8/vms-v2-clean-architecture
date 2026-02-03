from typing import Dict, List, Optional
from datetime import datetime


class PluginRegistry:
    """Registry para auto-discovery de plugins"""
    
    def __init__(self) -> None:
        self.plugins: Dict[str, Dict] = {}
    
    async def register(self, name: str, manifest: Dict) -> None:
        """Plugin se auto-registra"""
        self.plugins[name] = {
            "manifest": manifest,
            "registered_at": datetime.now(),
            "status": "active",
            "last_heartbeat": datetime.now()
        }
    
    async def unregister(self, name: str) -> None:
        """Remove plugin"""
        if name in self.plugins:
            del self.plugins[name]
    
    def get_plugin(self, name: str) -> Optional[Dict]:
        """Busca plugin por nome"""
        return self.plugins.get(name)
    
    def list_plugins(self) -> List[Dict]:
        """Lista todos os plugins"""
        return [
            {
                "name": name,
                "version": data["manifest"].get("version"),
                "status": data["status"],
                "registered_at": data["registered_at"].isoformat()
            }
            for name, data in self.plugins.items()
        ]
    
    async def update_heartbeat(self, name: str) -> None:
        """Atualiza heartbeat do plugin"""
        if name in self.plugins:
            self.plugins[name]["last_heartbeat"] = datetime.now()
