from typing import Dict, List


class DashboardService:
    """Serviço para dashboards administrativos"""
    
    @staticmethod
    def get_cameras_stats() -> Dict:
        """Estatísticas de câmeras"""
        # TODO: Buscar dados reais dos repositórios
        return {
            "total": 10,
            "online": 8,
            "offline": 2,
            "cameras": [
                {
                    "id": "cam-1",
                    "name": "Câmera Portão",
                    "status": "online",
                    "fps": 30,
                    "bitrate": 2048
                },
                {
                    "id": "cam-2",
                    "name": "Câmera Garagem",
                    "status": "online",
                    "fps": 25,
                    "bitrate": 1536
                }
            ]
        }
    
    @staticmethod
    def get_plugins_stats() -> Dict:
        """Estatísticas de plugins"""
        return {
            "total": 3,
            "active": 2,
            "plugins": [
                {
                    "name": "lpr",
                    "version": "1.0.0",
                    "status": "active",
                    "health": "healthy"
                },
                {
                    "name": "motion-detection",
                    "version": "1.0.0",
                    "status": "active",
                    "health": "healthy"
                },
                {
                    "name": "face-recognition",
                    "version": "1.0.0",
                    "status": "inactive",
                    "health": "unknown"
                }
            ]
        }
    
    @staticmethod
    def get_lpr_stats() -> Dict:
        """Estatísticas de análises LPR"""
        return {
            "total_analyses": 150,
            "completed": 145,
            "pending": 3,
            "failed": 2,
            "plates_detected": 1234,
            "recent_analyses": [
                {
                    "id": "analysis-1",
                    "clip_id": "clip-1",
                    "status": "completed",
                    "plates_count": 3
                },
                {
                    "id": "analysis-2",
                    "clip_id": "clip-2",
                    "status": "completed",
                    "plates_count": 1
                }
            ]
        }
