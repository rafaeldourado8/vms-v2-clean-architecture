import pytest
from src.core.plugins.plugin_registry import PluginRegistry


@pytest.mark.asyncio
async def test_register_plugin():
    registry = PluginRegistry()
    manifest = {"name": "test", "version": "1.0.0"}
    
    await registry.register("test-plugin", manifest)
    
    assert "test-plugin" in registry.plugins
    assert registry.plugins["test-plugin"]["status"] == "active"


@pytest.mark.asyncio
async def test_list_plugins():
    registry = PluginRegistry()
    
    await registry.register("plugin1", {"version": "1.0.0"})
    await registry.register("plugin2", {"version": "2.0.0"})
    
    plugins = registry.list_plugins()
    
    assert len(plugins) == 2
    assert plugins[0]["name"] == "plugin1"


@pytest.mark.asyncio
async def test_get_plugin():
    registry = PluginRegistry()
    manifest = {"version": "1.0.0"}
    
    await registry.register("test", manifest)
    plugin = registry.get_plugin("test")
    
    assert plugin is not None
    assert plugin["manifest"]["version"] == "1.0.0"


@pytest.mark.asyncio
async def test_unregister_plugin():
    registry = PluginRegistry()
    
    await registry.register("test", {"version": "1.0.0"})
    await registry.unregister("test")
    
    assert "test" not in registry.plugins
