import json
import aio_pika
from typing import Optional
from ..domain.domain_event import DomainEvent


class EventDispatcher:
    """Dispatcher de eventos via RabbitMQ"""
    
    def __init__(self, rabbitmq_url: str) -> None:
        self.rabbitmq_url = rabbitmq_url
        self.connection: Optional[aio_pika.Connection] = None
        self.channel: Optional[aio_pika.Channel] = None
    
    async def connect(self) -> None:
        """Conecta ao RabbitMQ"""
        self.connection = await aio_pika.connect_robust(self.rabbitmq_url)
        self.channel = await self.connection.channel()
        
        # Declara exchange principal
        await self.channel.declare_exchange(
            "camera.events",
            aio_pika.ExchangeType.TOPIC,
            durable=True
        )
    
    async def publish(self, event: DomainEvent) -> None:
        """Publica evento no RabbitMQ"""
        if not self.channel:
            raise RuntimeError("EventDispatcher not connected")
        
        exchange = await self.channel.get_exchange("camera.events")
        
        message = aio_pika.Message(
            body=json.dumps(event.to_dict()).encode(),
            delivery_mode=aio_pika.DeliveryMode.PERSISTENT
        )
        
        await exchange.publish(message, routing_key=event.event_type)
    
    async def close(self) -> None:
        """Fecha conexão"""
        if self.connection:
            await self.connection.close()
