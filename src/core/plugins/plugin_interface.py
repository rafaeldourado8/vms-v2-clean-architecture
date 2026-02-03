from abc import ABC, abstractmethod
from typing import Dict, Any, List


class PluginInterface(ABC):
    """Interface imutável para plugins (NUNCA MUDA)"""
    
    @abstractmethod
    def get_manifest(self) -> Dict[str, Any]:
        """Retorna manifest do plugin (plugin.json)"""
        pass
    
    @abstractmethod
    async def process_event(self, event: Dict[str, Any]) -> Dict[str, Any]:
        """Processa evento recebido"""
        pass
    
    @abstractmethod
    async def health_check(self) -> bool:
        """Verifica saúde do plugin"""
        pass
