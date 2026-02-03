"""Worker entrypoint - Consome mensagens da fila"""
import logging
import threading
from src.modules.streaming.infrastructure.recording_worker import RecordingWorker
from src.modules.clips.infrastructure.clip_worker import ClipWorker

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def main():
    logger.info("🚀 Iniciando workers...")
    
    # Inicia workers em threads separadas
    recording_thread = threading.Thread(target=RecordingWorker().start, daemon=True)
    clip_thread = threading.Thread(target=ClipWorker().start, daemon=True)
    
    recording_thread.start()
    clip_thread.start()
    
    logger.info("✅ Workers iniciados")
    
    # Mantém processo vivo
    recording_thread.join()
    clip_thread.join()

if __name__ == "__main__":
    main()
