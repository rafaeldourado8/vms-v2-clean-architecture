# 🔍 Análise do Frigate - Referência para VMS v2

## 📌 Visão Geral do Frigate

Frigate é um VMS open-source focado em detecção de objetos em tempo real usando IA local.

**GitHub**: https://github.com/blakeblackshear/frigate
**Linguagem**: Python
**Arquitetura**: Multiprocessing + MQTT

---

## 🏗️ Estrutura do Frigate

### Módulos Principais

```
frigate/
├── api/                    # REST API (FastAPI)
├── camera/                 # Gerenciamento de câmeras
├── comms/                  # Comunicação entre processos
├── config/                 # Sistema de configuração
├── data_processing/        # Processamento de dados
├── detectors/              # Detecção de objetos (YOLO, etc)
├── embeddings/             # Embeddings para busca
├── events/                 # Sistema de eventos
├── motion/                 # Detecção de movimento
├── object_detection/       # Detecção de objetos
├── output/                 # Streaming e preview
├── ptz/                    # Controle PTZ
├── record/                 # Gravação de vídeo
├── review/                 # Revisão de eventos
├── stats/                  # Estatísticas e métricas
├── track/                  # Rastreamento de objetos
└── util/                   # Utilitários
```

---

## 🎯 Conceitos Chave (Aplicáveis ao nosso VMS)

### 1. **Camera Management** (`camera/`)

#### `camera/state.py`
```python
class CameraState:
    """Gerencia estado de uma câmera"""
    def __init__(self, name, config):
        self.name = name
        self.config = config
        self.fps = 0
        self.detection_fps = 0
        self.process_fps = 0
        self.skipped_fps = 0
```

**O que aproveitar**:
- Estado de câmera (fps, detecção, erros)
- Métricas em tempo real
- Health checks

**Nossa adaptação**:
```python
# src/modules/cameras/domain/camera_state.py
from dataclasses import dataclass
from datetime import datetime

@dataclass
class CameraState:
    camera_id: str
    status: str  # online, offline, error
    fps: float
    bitrate: int
    last_frame: datetime
    error_count: int
    
    def is_healthy(self) -> bool:
        return (
            self.status == "online" and
            self.fps > 0 and
            self.error_count < 5
        )
```

#### `camera/maintainer.py`
```python
class CameraMaintainer:
    """Mantém câmeras conectadas"""
    def check_camera_health(self):
        # Verifica se câmera está respondendo
        # Reconecta se necessário
```

**Nossa adaptação**:
```python
# src/modules/cameras/application/camera_maintainer.py
class CameraMaintainer:
    async def maintain_cameras(self):
        """Loop de manutenção de câmeras"""
        while True:
            cameras = await self.get_all_cameras()
            
            for camera in cameras:
                state = await self.get_state(camera.id)
                
                if not state.is_healthy():
                    await self.reconnect_camera(camera.id)
                    await self.publish_event({
                        "type": "camera.reconnected",
                        "camera_id": camera.id
                    })
            
            await asyncio.sleep(30)
```

---

### 2. **Recording System** (`record/`)

#### `record/record.py`
```python
class RecordingMaintainer:
    """Gerencia gravações"""
    def __init__(self, config):
        self.retain_days = config.retain.days
        self.segment_duration = 60  # segundos
    
    def start_recording(self, camera_name, stream):
        # Inicia gravação contínua
        # Cria segmentos de vídeo
        # Armazena em disco
```

**O que aproveitar**:
- Gravação em segmentos
- Retenção configurável
- Cleanup automático

**Nossa adaptação**:
```python
# src/modules/streaming/infrastructure/recording_worker.py
class RecordingWorker:
    async def record_camera(self, camera_id: str, rtsp_url: str):
        """Grava câmera continuamente"""
        policy = await self.get_retention_policy(camera_id)
        
        while True:
            timestamp = datetime.now()
            segment_path = self.get_segment_path(camera_id, timestamp)
            
            # FFmpeg para gravar segmento de 1 hora
            await self.ffmpeg.record_segment(
                input_url=rtsp_url,
                output_path=segment_path,
                duration=3600  # 1 hora
            )
            
            # Upload para MinIO
            await self.storage.upload(segment_path)
            
            # Publica evento
            await self.event_bus.publish({
                "type": "recording.segment.completed",
                "camera_id": camera_id,
                "path": segment_path
            })
```

#### `record/cleanup.py`
```python
class RecordingCleanup:
    """Remove gravações antigas"""
    def cleanup_old_recordings(self):
        cutoff = datetime.now() - timedelta(days=self.retain_days)
        # Remove arquivos antigos
```

**Nossa adaptação**:
```python
# src/modules/streaming/application/cleanup_service.py
class CleanupService:
    async def cleanup_old_recordings(self):
        """Remove gravações antigas baseado no plano"""
        cameras = await self.camera_repo.find_all()
        
        for camera in cameras:
            retention_days = camera.plan.retention_days  # 7, 15 ou 30
            cutoff = datetime.now() - timedelta(days=retention_days)
            
            recordings = await self.recording_repo.find_older_than(
                camera_id=camera.id,
                date=cutoff
            )
            
            for recording in recordings:
                await self.storage.delete(recording.path)
                await self.recording_repo.delete(recording.id)
                
                logger.info(f"Deleted recording: {recording.path}")
```

---

### 3. **Event System** (`events/`)

#### `events/types.py`
```python
class Event:
    """Evento de detecção"""
    id: str
    camera: str
    label: str  # person, car, etc
    start_time: float
    end_time: float
    thumbnail: str
    has_clip: bool
    has_snapshot: bool
```

**O que aproveitar**:
- Estrutura de eventos
- Thumbnails
- Clips

**Nossa adaptação**:
```python
# src/core/domain/domain_event.py
from dataclasses import dataclass
from datetime import datetime
from typing import Dict, Any

@dataclass
class DomainEvent:
    event_id: str
    event_type: str
    aggregate_id: str
    timestamp: datetime
    payload: Dict[str, Any]
    metadata: Dict[str, Any]

# Exemplo de evento
@dataclass
class LPRDetectedEvent(DomainEvent):
    camera_id: str
    plate: str
    confidence: float
    image_url: str
```

#### `events/maintainer.py`
```python
class EventMaintainer:
    """Mantém eventos"""
    def cleanup_old_events(self):
        # Remove eventos antigos
        # Mantém apenas eventos importantes
```

**Nossa adaptação**:
```python
# src/modules/plugins/application/event_maintainer.py
class EventMaintainer:
    async def cleanup_old_events(self):
        """Remove eventos antigos"""
        retention_days = 90  # 3 meses
        cutoff = datetime.now() - timedelta(days=retention_days)
        
        await self.event_repo.delete_older_than(cutoff)
```

---

### 4. **Communication** (`comms/`)

#### `comms/dispatcher.py`
```python
class Dispatcher:
    """Distribui eventos entre processos"""
    def __init__(self):
        self.subscribers = {}
    
    def subscribe(self, event_type, callback):
        self.subscribers[event_type] = callback
    
    def publish(self, event):
        for subscriber in self.subscribers.get(event.type, []):
            subscriber(event)
```

**O que aproveitar**:
- Padrão pub/sub
- Event routing

**Nossa adaptação**:
```python
# src/core/events/event_dispatcher.py
class EventDispatcher:
    """Distribui eventos via RabbitMQ"""
    
    def __init__(self, rabbitmq: RabbitMQClient):
        self.rabbitmq = rabbitmq
    
    async def publish(self, event: DomainEvent):
        """Publica evento no RabbitMQ"""
        routing_key = event.event_type.replace(".", "_")
        
        await self.rabbitmq.publish(
            exchange="camera.events",
            routing_key=routing_key,
            message=event.to_dict()
        )
    
    async def subscribe(self, routing_keys: list[str], callback):
        """Inscreve callback para eventos"""
        await self.rabbitmq.consume(
            queue=f"consumer_{uuid.uuid4()}",
            routing_keys=routing_keys,
            callback=callback
        )
```

#### `comms/mqtt.py`
```python
class MqttClient:
    """Cliente MQTT para integração"""
    def publish_event(self, topic, payload):
        self.client.publish(topic, json.dumps(payload))
```

**Nossa adaptação**:
- Usar RabbitMQ em vez de MQTT
- Exchanges e queues tipadas
- Dead Letter Queue para retry

---

### 5. **Detectors** (`detectors/`)

#### `detectors/detection_api.py`
```python
class DetectionApi:
    """Interface para detectores"""
    def detect(self, frame):
        # Retorna lista de detecções
        pass
```

**O que aproveitar**:
- Interface de detector
- Plugin architecture

**Nossa adaptação**:
```python
# src/modules/plugins/base/plugin_base.py
from abc import ABC, abstractmethod

class PluginBase(ABC):
    """Base para todos os plugins"""
    
    @abstractmethod
    def get_name(self) -> str:
        pass
    
    @abstractmethod
    def get_version(self) -> str:
        pass
    
    @abstractmethod
    def get_routing_keys(self) -> list[str]:
        """Eventos que o plugin consome"""
        pass
    
    @abstractmethod
    async def process_event(self, event: Dict) -> Dict:
        """Processa evento e retorna resultado"""
        pass
    
    @abstractmethod
    async def health_check(self) -> bool:
        """Verifica saúde do plugin"""
        pass
```

#### `detectors/plugins/`
Frigate suporta múltiplos detectores:
- CPU (OpenCV)
- EdgeTPU
- OpenVINO
- TensorRT

**Nossa adaptação**:
```python
# plugins/lpr/plugin.py
class LPRPlugin(PluginBase):
    def __init__(self):
        self.detector = self.load_detector()
    
    def get_name(self) -> str:
        return "lpr"
    
    def get_routing_keys(self) -> list[str]:
        return ["camera.frame.*", "camera.motion.*"]
    
    async def process_event(self, event: Dict) -> Dict:
        """Detecta placa em frame"""
        frame = await self.download_frame(event["frame_url"])
        plate, confidence = self.detector.detect(frame)
        
        if confidence > 0.8:
            return {
                "event_type": "lpr.detected",
                "camera_id": event["camera_id"],
                "plate": plate,
                "confidence": confidence
            }
        return None
```

---

### 6. **Configuration** (`config/`)

#### `config/config.py`
```python
class FrigateConfig:
    """Configuração centralizada"""
    def __init__(self, config_file):
        self.cameras = {}
        self.detectors = {}
        self.record = {}
        self.load_config(config_file)
```

**O que aproveitar**:
- Configuração tipada
- Validação de config

**Nossa adaptação**:
- Django Admin para configuração
- Configuração dinâmica (não YAML)
- API REST para alterar config

---

### 7. **Stats & Metrics** (`stats/`)

#### `stats/emitter.py`
```python
class StatsEmitter:
    """Emite estatísticas"""
    def emit_camera_stats(self, camera_name, stats):
        # Publica métricas
        pass
```

**Nossa adaptação**:
```python
# src/core/infra/metrics.py
from prometheus_client import Counter, Gauge, Histogram

class Metrics:
    # Câmeras
    cameras_online = Gauge("cameras_online", "Câmeras online")
    camera_fps = Gauge("camera_fps", "FPS da câmera", ["camera_id"])
    
    # Gravações
    recordings_active = Gauge("recordings_active", "Gravações ativas")
    recording_errors = Counter("recording_errors", "Erros de gravação")
    
    # Plugins
    plugin_events = Counter("plugin_events", "Eventos processados", ["plugin"])
    plugin_latency = Histogram("plugin_latency", "Latência do plugin", ["plugin"])
```

---

## 🔧 Utilitários do Frigate (Reutilizáveis)

### 1. **FFmpeg Presets** (`ffmpeg_presets.py`)

```python
# Frigate tem presets otimizados para diferentes cenários
PRESETS = {
    "record": "-f segment -segment_time 60 -segment_format mp4",
    "rtmp": "-c:v copy -c:a aac -f flv",
    "hls": "-c:v copy -f hls -hls_time 2 -hls_list_size 10"
}
```

**Nossa adaptação**:
```python
# src/modules/streaming/infrastructure/ffmpeg_presets.py
class FFmpegPresets:
    @staticmethod
    def recording(input_url: str, output_path: str, duration: int) -> list[str]:
        """Preset para gravação"""
        return [
            "ffmpeg",
            "-i", input_url,
            "-c:v", "copy",
            "-c:a", "aac",
            "-f", "segment",
            "-segment_time", str(duration),
            "-segment_format", "mp4",
            "-reset_timestamps", "1",
            output_path
        ]
    
    @staticmethod
    def thumbnail(input_url: str, output_path: str, timestamp: int) -> list[str]:
        """Preset para thumbnail"""
        return [
            "ffmpeg",
            "-ss", str(timestamp),
            "-i", input_url,
            "-vframes", "1",
            "-vf", "scale=160:90",
            output_path
        ]
```

### 2. **Object Tracking** (`track/`)

Frigate tem tracking sofisticado de objetos.

**Nossa adaptação**:
- Não implementar tracking inicialmente
- Deixar para plugins (se necessário)

### 3. **PTZ Control** (`ptz/`)

Frigate suporta controle PTZ via ONVIF.

**Nossa adaptação**:
- Implementar em versão futura
- Usar biblioteca onvif-zeep

---

## 📊 Comparação Detalhada

| Componente | Frigate | Nossa Arquitetura |
|------------|---------|-------------------|
| **API** | FastAPI | Django + FastAPI |
| **Comunicação** | IPC + MQTT | RabbitMQ |
| **Configuração** | YAML | Django Admin |
| **Detecção** | Integrada (YOLO) | Plugins desacoplados |
| **Gravação** | SQLite + filesystem | PostgreSQL + MinIO |
| **Streaming** | go2rtc | MediaMTX |
| **Eventos** | In-memory | RabbitMQ + PostgreSQL |
| **Plugins** | Não suporta | Sistema de plugins |
| **Escalabilidade** | Single node | Multi-node |
| **Deploy** | Docker single container | Microservices |

---

## 🎯 O que NÃO aproveitar do Frigate

1. **Multiprocessing**: Usar async/await + RabbitMQ
2. **YAML Config**: Usar Django Admin
3. **SQLite**: Usar PostgreSQL
4. **Filesystem Storage**: Usar MinIO (S3)
5. **go2rtc**: Usar MediaMTX (já configurado)
6. **MQTT**: Usar RabbitMQ
7. **Detecção integrada**: Usar plugins desacoplados

---

## 🚀 O que DEFINITIVAMENTE aproveitar

1. ✅ **Estrutura de módulos** (camera, record, events)
2. ✅ **Sistema de eventos** (dispatcher pattern)
3. ✅ **Recording strategy** (segmentos + cleanup)
4. ✅ **Camera state management** (health checks)
5. ✅ **FFmpeg presets** (otimizações)
6. ✅ **Metrics/Stats** (Prometheus)
7. ✅ **Event cleanup** (retenção de dados)

---

## 📝 Lições Aprendidas do Frigate

### 1. **Separação de Responsabilidades**
Frigate separa bem:
- Camera management
- Recording
- Detection
- Events
- Output

**Aplicar**: Manter módulos bem separados

### 2. **Configuração Tipada**
Frigate valida toda configuração.

**Aplicar**: Usar Pydantic para validação

### 3. **Health Checks**
Frigate monitora saúde de tudo.

**Aplicar**: Health checks em todos os componentes

### 4. **Métricas Detalhadas**
Frigate expõe métricas de tudo.

**Aplicar**: Prometheus em todos os serviços

### 5. **Cleanup Automático**
Frigate limpa dados antigos automaticamente.

**Aplicar**: Cron jobs para cleanup

---

## 🔗 Links Úteis

- **Frigate GitHub**: https://github.com/blakeblackshear/frigate
- **Frigate Docs**: https://docs.frigate.video
- **go2rtc**: https://github.com/AlexxIT/go2rtc
- **MediaMTX**: https://github.com/bluenviron/mediamtx

---

**Última atualização**: 2025-01-16
**Versão**: 1.0
**Autor**: GT-Vision Team
