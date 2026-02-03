import logging
from src.core.infrastructure.message_broker import broker

logger = logging.getLogger(__name__)

class ClipWorker:
    def start(self):
        """Inicia consumo de mensagens de clips"""
        logger.info("📹 Clip Worker iniciado")
        broker.consume("clip.create", self.handle_create_clip)
    
    def handle_create_clip(self, data: dict):
        """Processa criação de clip"""
        clip_id = data.get("clip_id")
        camera_id = data.get("camera_id")
        
        logger.info(f"▶️  Criando clip: {clip_id} da camera {camera_id}")
        
        # TODO: Extrair clip com FFmpeg
        # clip_extractor.extract(clip_id, start_time, end_time)
        
        logger.info(f"✅ Clip criado: {clip_id}")
