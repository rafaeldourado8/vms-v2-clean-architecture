import os
import json
import httpx
import aio_pika
from typing import Dict, Any, List, Callable, Optional


class PluginSDK:
    """SDK fornecido pelo Hub para plugins se conectarem"""
    
    def __init__(self) -> None:
        self.rabbitmq_url = os.getenv("RABBITMQ_URL", "amqp://gtvision:gtvision_password@localhost:5672/")
        self.hub_api_url = os.getenv("HUB_API_URL", "http://localhost:8001")
        self.plugin_name = os.getenv("PLUGIN_NAME", "unknown")
        self.connection: Optional[aio_pika.Connection] = None
        self.channel: Optional[aio_pika.Channel] = None
    
    async def connect(self) -> None:
        """Conecta ao RabbitMQ"""
        self.connection = await aio_pika.connect_robust(self.rabbitmq_url)
        self.channel = await self.connection.channel()
        
        await self.channel.declare_exchange(
            "camera.events",
            aio_pika.ExchangeType.TOPIC,
            durable=True
        )
    
    async def register(self, manifest: Dict[str, Any]) -> None:
        """Registra plugin no Hub via API"""
        async with httpx.AsyncClient() as client:
            await client.post(
                f"{self.hub_api_url}/api/plugins/register",
                json={"name": self.plugin_name, "manifest": manifest}
            )
    
    async def start_consuming(
        self,
        routing_keys: List[str],
        callback: Callable
    ) -> None:
        """Inicia consumer RabbitMQ"""
        if not self.channel:
            raise RuntimeError("SDK not connected")
        
        exchange = await self.channel.get_exchange("camera.events")
        queue = await self.channel.declare_queue(
            f"plugin.{self.plugin_name}.queue",
            durable=True
        )
        
        for routing_key in routing_keys:
            await queue.bind(exchange, routing_key)
        
        async def on_message(message: aio_pika.IncomingMessage) -> None:
            async with message.process():
                event = json.loads(message.body)
                result = await callback(event)
                if result:
                    await self.publish(result)
        
        await queue.consume(on_message)
    
    async def publish(self, event: Dict[str, Any]) -> None:
        """Publica evento no RabbitMQ"""
        if not self.channel:
            raise RuntimeError("SDK not connected")
        
        exchange = await self.channel.get_exchange("camera.events")
        message = aio_pika.Message(
            body=json.dumps(event).encode(),
            delivery_mode=aio_pika.DeliveryMode.PERSISTENT
        )
        
        await exchange.publish(message, routing_key=event.get("event_type", "unknown"))
    
    async def close(self) -> None:
        """Fecha conexão"""
        if self.connection:
            await self.connection.close()
