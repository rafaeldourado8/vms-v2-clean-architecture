from fastapi import APIRouter, HTTPException
from typing import Dict, Any
from src.core.plugins.plugin_registry import PluginRegistry

router = APIRouter(prefix="/plugins", tags=["plugins"])

# Singleton registry
plugin_registry = PluginRegistry()


@router.post("/register")
async def register_plugin(data: Dict[str, Any]):
    """Plugin se auto-registra"""
    name = data.get("name")
    manifest = data.get("manifest")
    
    if not name or not manifest:
        raise HTTPException(400, "name and manifest required")
    
    await plugin_registry.register(name, manifest)
    return {"status": "registered", "name": name}


@router.get("/")
async def list_plugins():
    """Lista plugins ativos"""
    return {"plugins": plugin_registry.list_plugins()}


@router.get("/{plugin_name}")
async def get_plugin(plugin_name: str):
    """Busca plugin específico"""
    plugin = plugin_registry.get_plugin(plugin_name)
    if not plugin:
        raise HTTPException(404, "Plugin not found")
    return plugin


@router.delete("/{plugin_name}")
async def unregister_plugin(plugin_name: str):
    """Remove plugin"""
    await plugin_registry.unregister(plugin_name)
    return {"status": "unregistered"}
