import redis
import json
import os
from typing import Any, Callable
import logging

logger = logging.getLogger(__name__)

class MessageBroker:
    def __init__(self):
        redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
        self.client = redis.from_url(redis_url, decode_responses=True)
        
    def publish(self, channel: str, message: dict):
        """Publica mensagem no canal"""
        self.client.xadd(channel, {"data": json.dumps(message)})
        logger.info(f"📤 Publicado em {channel}: {message}")
    
    def consume(self, channel: str, handler: Callable, group: str = "workers"):
        """Consome mensagens do canal"""
        try:
            self.client.xgroup_create(channel, group, id="0", mkstream=True)
        except redis.exceptions.ResponseError:
            pass  # Grupo já existe
        
        logger.info(f"👂 Consumindo {channel}...")
        
        while True:
            messages = self.client.xreadgroup(
                group, "consumer", {channel: ">"}, count=1, block=1000
            )
            
            for stream, msgs in messages:
                for msg_id, msg_data in msgs:
                    try:
                        data = json.loads(msg_data["data"])
                        handler(data)
                        self.client.xack(channel, group, msg_id)
                    except Exception as e:
                        logger.error(f"❌ Erro processando mensagem: {e}")

broker = MessageBroker()
