# Guia de Criação de Plugins

## Visão Geral

O VMS System Hub possui um sistema de plugins extensível para adicionar funcionalidades customizadas.

## Estrutura de um Plugin

```python
# src/plugins/meu_plugin/plugin.py
from src.plugins.base.plugin import Plugin, PluginMetadata

class MeuPlugin(Plugin):
    def __init__(self):
        super().__init__(
            metadata=PluginMetadata(
                name="meu-plugin",
                version="1.0.0",
                description="Descrição do plugin",
                author="Seu Nome"
            )
        )
    
    async def initialize(self) -> None:
        """Inicialização do plugin"""
        self.logger.info("Plugin inicializado")
    
    async def process(self, data: dict) -> dict:
        """Processamento principal"""
        # Sua lógica aqui
        return {"result": "processado"}
    
    async def shutdown(self) -> None:
        """Limpeza de recursos"""
        self.logger.info("Plugin finalizado")
```

## Plugin Base

```python
class Plugin(ABC):
    def __init__(self, metadata: PluginMetadata):
        self.metadata = metadata
        self.logger = logging.getLogger(f"plugin.{metadata.name}")
        self.config: dict = {}
        self.event_bus: EventBus | None = None
    
    @abstractmethod
    async def initialize(self) -> None:
        """Inicialização do plugin"""
        pass
    
    @abstractmethod
    async def process(self, data: Any) -> Any:
        """Processamento principal"""
        pass
    
    @abstractmethod
    async def shutdown(self) -> None:
        """Limpeza de recursos"""
        pass
    
    async def health_check(self) -> PluginHealth:
        """Health check do plugin"""
        return PluginHealth(
            status="healthy",
            message="OK"
        )
```

## Exemplo: Plugin LPR

```python
# src/plugins/lpr/plugin.py
from src.plugins.base.plugin import Plugin, PluginMetadata
from .detector import LPRDetector

class LPRPlugin(Plugin):
    def __init__(self):
        super().__init__(
            metadata=PluginMetadata(
                name="lpr",
                version="1.0.0",
                description="License Plate Recognition",
                author="VMS Team"
            )
        )
        self.detector: LPRDetector | None = None
    
    async def initialize(self) -> None:
        """Carrega modelo de detecção"""
        model_path = self.config.get("model_path", "models/lpr.pt")
        self.detector = LPRDetector(model_path)
        await self.detector.load()
        self.logger.info("LPR model loaded")
    
    async def process(self, data: dict) -> dict:
        """
        Detecta placas em um vídeo/imagem
        
        Args:
            data: {
                "video_path": str,
                "start_time": float,
                "end_time": float
            }
        
        Returns:
            {
                "plates": [
                    {
                        "plate": "ABC1234",
                        "confidence": 0.95,
                        "timestamp": 1234567890.0,
                        "bbox": [x, y, w, h]
                    }
                ]
            }
        """
        video_path = data["video_path"]
        start_time = data.get("start_time", 0)
        end_time = data.get("end_time")
        
        plates = await self.detector.detect(
            video_path,
            start_time,
            end_time
        )
        
        # Publica evento
        if self.event_bus:
            await self.event_bus.publish(
                PlatesDetectedEvent(plates=plates)
            )
        
        return {"plates": plates}
    
    async def shutdown(self) -> None:
        """Libera recursos do modelo"""
        if self.detector:
            await self.detector.unload()
        self.logger.info("LPR plugin shutdown")
    
    async def health_check(self) -> PluginHealth:
        """Verifica se modelo está carregado"""
        if not self.detector or not self.detector.is_loaded():
            return PluginHealth(
                status="unhealthy",
                message="Model not loaded"
            )
        
        return PluginHealth(
            status="healthy",
            message="Model loaded and ready"
        )
```

## Registrando um Plugin

```python
# src/plugins/__init__.py
from .lpr.plugin import LPRPlugin
from .meu_plugin.plugin import MeuPlugin

def register_plugins(manager: PluginManager):
    manager.register(LPRPlugin())
    manager.register(MeuPlugin())
```

## Configuração

```yaml
# config/plugins.yml
plugins:
  lpr:
    enabled: true
    model_path: "models/lpr.pt"
    confidence_threshold: 0.8
  
  meu-plugin:
    enabled: true
    custom_setting: "valor"
```

## Eventos

### Publicando Eventos

```python
class MeuPlugin(Plugin):
    async def process(self, data: dict) -> dict:
        result = self._processar(data)
        
        # Publica evento
        if self.event_bus:
            await self.event_bus.publish(
                MeuEventoEvent(data=result)
            )
        
        return result
```

### Assinando Eventos

```python
class MeuPlugin(Plugin):
    async def initialize(self) -> None:
        # Assina eventos
        if self.event_bus:
            self.event_bus.subscribe(
                "camera.created",
                self._on_camera_created
            )
    
    async def _on_camera_created(self, event: Event):
        self.logger.info(f"Nova câmera: {event.data}")
```

## Testes

```python
# tests/unit/plugins/test_meu_plugin.py
import pytest
from src.plugins.meu_plugin.plugin import MeuPlugin

@pytest.fixture
async def plugin():
    plugin = MeuPlugin()
    await plugin.initialize()
    yield plugin
    await plugin.shutdown()

@pytest.mark.asyncio
async def test_process(plugin):
    result = await plugin.process({"input": "teste"})
    assert result["result"] == "processado"

@pytest.mark.asyncio
async def test_health_check(plugin):
    health = await plugin.health_check()
    assert health.status == "healthy"
```

## Boas Práticas

### 1. Isolamento
- Não dependa de outros plugins
- Use event bus para comunicação

### 2. Configuração
- Todas as configurações via config file
- Valores padrão sensatos

### 3. Logging
- Use self.logger
- Níveis apropriados (DEBUG, INFO, WARNING, ERROR)

### 4. Recursos
- Libere recursos em shutdown()
- Implemente health_check()

### 5. Erros
- Trate exceções adequadamente
- Retorne erros estruturados

### 6. Performance
- Operações assíncronas quando possível
- Cache quando apropriado

### 7. Testes
- Unit tests para lógica
- Integration tests para I/O
- Mock dependências externas

## Exemplo Completo: Plugin de Detecção de Movimento

```python
# src/plugins/motion_detection/plugin.py
import cv2
import numpy as np
from src.plugins.base.plugin import Plugin, PluginMetadata

class MotionDetectionPlugin(Plugin):
    def __init__(self):
        super().__init__(
            metadata=PluginMetadata(
                name="motion-detection",
                version="1.0.0",
                description="Detecção de movimento em vídeos",
                author="VMS Team"
            )
        )
        self.threshold = 25
        self.min_area = 500
    
    async def initialize(self) -> None:
        self.threshold = self.config.get("threshold", 25)
        self.min_area = self.config.get("min_area", 500)
        self.logger.info(
            f"Motion detection initialized "
            f"(threshold={self.threshold}, min_area={self.min_area})"
        )
    
    async def process(self, data: dict) -> dict:
        """
        Detecta movimento em um vídeo
        
        Args:
            data: {
                "video_path": str,
                "start_time": float,
                "end_time": float
            }
        
        Returns:
            {
                "motion_events": [
                    {
                        "timestamp": float,
                        "area": int,
                        "bbox": [x, y, w, h]
                    }
                ]
            }
        """
        video_path = data["video_path"]
        
        cap = cv2.VideoCapture(video_path)
        motion_events = []
        prev_frame = None
        
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            gray = cv2.GaussianBlur(gray, (21, 21), 0)
            
            if prev_frame is None:
                prev_frame = gray
                continue
            
            # Diferença entre frames
            frame_delta = cv2.absdiff(prev_frame, gray)
            thresh = cv2.threshold(
                frame_delta, self.threshold, 255, cv2.THRESH_BINARY
            )[1]
            
            # Encontra contornos
            contours, _ = cv2.findContours(
                thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
            )
            
            for contour in contours:
                area = cv2.contourArea(contour)
                if area < self.min_area:
                    continue
                
                x, y, w, h = cv2.boundingRect(contour)
                timestamp = cap.get(cv2.CAP_PROP_POS_MSEC) / 1000.0
                
                motion_events.append({
                    "timestamp": timestamp,
                    "area": int(area),
                    "bbox": [x, y, w, h]
                })
            
            prev_frame = gray
        
        cap.release()
        
        # Publica evento
        if self.event_bus and motion_events:
            await self.event_bus.publish(
                MotionDetectedEvent(events=motion_events)
            )
        
        return {"motion_events": motion_events}
    
    async def shutdown(self) -> None:
        self.logger.info("Motion detection plugin shutdown")
```

## Próximos Passos

- [API Reference](05_API_REFERENCE.md)
- [Exemplos de Plugins](06_PLUGIN_EXAMPLES.md)
