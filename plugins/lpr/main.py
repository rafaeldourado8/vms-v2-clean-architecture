import asyncio
import json
from detector import LPRDetector


class LPRPlugin:
    """Plugin LPR - Análise sob demanda"""
    
    def __init__(self):
        self.detector = LPRDetector(confidence_threshold=0.7)
        self.running = False
    
    async def handle_analyze_requested(self, message: dict) -> None:
        """Handler: lpr.analyze.requested"""
        analysis_id = message.get("analysis_id")
        clip_id = message.get("clip_id")
        clip_path = message.get("clip_path")
        
        print(f"[LPR] Analyzing clip {clip_id}...")
        
        try:
            # Analisa vídeo (1 frame/segundo)
            result = self.detector.analyze_video(clip_path, fps=1)
            
            # Publica resultado
            event = {
                "analysis_id": analysis_id,
                "clip_id": clip_id,
                "status": "completed",
                "plates_detected": result["plates"],
                "total_frames_analyzed": result["total_frames"]
            }
            
            await self.publish_event("lpr.analysis.completed", event)
            print(f"[LPR] Analysis completed: {len(result['plates'])} plates detected")
            
        except Exception as e:
            # Publica erro
            error_event = {
                "analysis_id": analysis_id,
                "clip_id": clip_id,
                "status": "failed",
                "error": str(e)
            }
            await self.publish_event("lpr.analysis.completed", error_event)
            print(f"[LPR] Analysis failed: {e}")
    
    async def publish_event(self, routing_key: str, event: dict) -> None:
        """Publica evento no RabbitMQ"""
        # TODO: Implementar publicação real via RabbitMQ
        print(f"[LPR] Publishing event: {routing_key}")
        print(f"[LPR] Event data: {json.dumps(event, indent=2)}")
    
    async def consume_events(self) -> None:
        """Consome eventos do RabbitMQ"""
        self.running = True
        print("[LPR] Plugin started - waiting for events...")
        
        while self.running:
            # TODO: Implementar consumo real via RabbitMQ
            await asyncio.sleep(1)
    
    async def start(self) -> None:
        """Inicia plugin"""
        await self.consume_events()
    
    def stop(self) -> None:
        """Para plugin"""
        self.running = False
        print("[LPR] Plugin stopped")


if __name__ == "__main__":
    plugin = LPRPlugin()
    try:
        asyncio.run(plugin.start())
    except KeyboardInterrupt:
        plugin.stop()
