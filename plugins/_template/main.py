import asyncio
import json
import sys
import os

# Adiciona src ao path para importar PluginSDK
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../src'))

from core.plugins.plugin_sdk import PluginSDK


class MyPlugin:
    """Template de plugin"""
    
    def __init__(self):
        self.sdk = PluginSDK()
        self.manifest = self.load_manifest()
    
    def load_manifest(self) -> dict:
        """Carrega plugin.json"""
        with open('plugin.json') as f:
            return json.load(f)
    
    async def process_event(self, event: dict) -> dict:
        """Processa evento"""
        print(f"Processing event: {event}")
        
        # Sua lógica aqui
        result = {
            "event_type": "my.result.type",
            "data": "processed"
        }
        
        return result
    
    async def health_check(self) -> bool:
        """Health check"""
        return True


async def main():
    plugin = MyPlugin()
    
    # Conecta ao RabbitMQ
    await plugin.sdk.connect()
    print("Connected to RabbitMQ")
    
    # Registra no Hub
    await plugin.sdk.register(plugin.manifest)
    print(f"Plugin {plugin.manifest['name']} registered")
    
    # Inicia consumer
    await plugin.sdk.start_consuming(
        routing_keys=plugin.manifest['routing_keys'],
        callback=plugin.process_event
    )
    print("Consuming events...")
    
    # Mantém rodando
    await asyncio.Event().wait()


if __name__ == "__main__":
    asyncio.run(main())
