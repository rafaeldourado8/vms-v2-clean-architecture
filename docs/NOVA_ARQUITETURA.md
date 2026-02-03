# 🚀 Nova Arquitetura VMS - Inspirada no Frigate

## 📌 Visão Geral

Sistema VMS moderno com arquitetura orientada a eventos, sistema de plugins desacoplado e inspiração no Frigate.

### Stack Tecnológica

```
┌─────────────────────────────────────────────────────────────┐
│                    CAMADA DE APRESENTAÇÃO                    │
├─────────────────────────────────────────────────────────────┤
│  Frontend (React/Vue) + Player HLS/WebRTC                   │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                    CAMADA DE APLICAÇÃO                       │
├─────────────────────────────────────────────────────────────┤
│  Django (CRUD/Governança)  │  FastAPI (Streaming/Async)     │
│  - Gestão de usuários      │  - Ingestão RTSP/RTMP          │
│  - CRUD câmeras            │  - Streaming HLS/WebRTC        │
│  - Configurações           │  - Gravação cíclica            │
│  - Relatórios              │  - Eventos em tempo real       │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                    CAMADA DE EVENTOS                         │
├─────────────────────────────────────────────────────────────┤
│              RabbitMQ (Message Broker)                       │
│  - Eventos de câmeras      - Eventos de detecção            │
│  - Comandos de gravação    - Notificações                   │
│  - Eventos de sistema      - Dead Letter Queue              │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                    CAMADA DE PLUGINS                         │
├─────────────────────────────────────────────────────────────┤
│  Plugin LPR    │  Plugin Rekognition  │  Plugin Toten       │
│  (Desacoplado) │  (Desacoplado)       │  (Desacoplado)      │
│                │                      │                     │
│  Consome:      │  Consome:            │  Consome:           │
│  - camera.*    │  - camera.*          │  - camera.*         │
│  Publica:      │  Publica:            │  Publica:           │
│  - lpr.*       │  - rekognition.*     │  - toten.*          │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                    CAMADA DE DADOS                           │
├─────────────────────────────────────────────────────────────┤
│  PostgreSQL  │  Redis Cache  │  MinIO (S3)  │  MediaMTX     │
│  - Metadados │  - Sessions   │  - Gravações │  - Streaming  │
│  - Eventos   │  - Rate limit │  - Clipes    │  - RTSP/HLS   │
└─────────────────────────────────────────────────────────────┘
```

---

## 🎯 Conceitos Chave do Frigate (Adaptados)

### 1. **Arquitetura de Processos** (Frigate)
O Frigate usa multiprocessing para separar responsabilidades:
- `camera/` - Gerenciamento de câmeras
- `record/` - Gravação contínua
- `events/` - Detecção e eventos
- `output/` - Streaming e preview

**Nossa Adaptação**:
```python
# Processos principais
- CameraManager (FastAPI) - Gerencia conexões RTSP/RTMP
- RecordingWorker (RabbitMQ) - Gravação cíclica
- EventDispatcher (RabbitMQ) - Distribui eventos para plugins
- StreamingService (MediaMTX) - HLS/WebRTC
```

### 2. **Sistema de Configuração** (Frigate)
Frigate usa YAML centralizado para configurar câmeras:
```yaml
cameras:
  front_door:
    ffmpeg:
      inputs:
        - path: rtsp://camera/stream
    record:
      enabled: true
      retain:
        days: 7
```

**Nossa Adaptação**:
- Django Admin para CRUD de câmeras
- Configuração dinâmica via API
- Geração automática de URLs RTMP/RTSP

### 3. **Event-Driven Architecture** (Frigate)
Frigate usa `comms/` para comunicação entre processos:
- `dispatcher.py` - Distribui eventos
- `inter_process.py` - Comunicação IPC
- `mqtt.py` - Integração MQTT

**Nossa Adaptação**:
```python
# RabbitMQ como backbone de eventos
Exchanges:
  - camera.events (fanout) - Eventos de câmeras
  - detection.events (topic) - Eventos de detecção
  - system.events (topic) - Eventos de sistema

Queues:
  - plugin.lpr.queue
  - plugin.rekognition.queue
  - plugin.toten.queue
  - recording.queue
  - notification.queue
```

### 4. **Sistema de Gravação** (Frigate)
Frigate tem gravação inteligente:
- `record/record.py` - Gravação contínua
- `record/cleanup.py` - Limpeza automática
- `record/maintainer.py` - Manutenção de segmentos

**Nossa Adaptação**:
```python
# Gravação cíclica com retenção por plano
RecordingService:
  - Gravação 24/7 em segmentos de 1 hora
  - Retenção: 7, 15 ou 30 dias (plano do usuário)
  - Cleanup automático via cron
  - Storage em MinIO (S3-compatible)
```

---

## 🔌 Sistema de Plugins (Desacoplado)

### Arquitetura de Plugins

```
┌─────────────────────────────────────────────────────────────┐
│                    PLUGIN CONTROLLER                         │
│  - Registra plugins                                          │
│  - Monitora health                                           │
│  - Gerencia lifecycle                                        │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                    RABBITMQ EXCHANGES                        │
│  camera.events (fanout) → Todos os plugins recebem          │
│  detection.events (topic) → Roteamento por tipo             │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌──────────────────┬──────────────────┬──────────────────────┐
│   Plugin LPR     │  Plugin Rekog    │  Plugin Toten        │
│                  │                  │                      │
│  Consumer:       │  Consumer:       │  Consumer:           │
│  - camera.*      │  - camera.*      │  - camera.*          │
│                  │                  │                      │
│  Processa:       │  Processa:       │  Processa:           │
│  - Frame JPEG    │  - Frame JPEG    │  - Frame JPEG        │
│  - Detecta placa │  - Detecta face  │  - Detecta aluno     │
│                  │                  │                      │
│  Publica:        │  Publica:        │  Publica:            │
│  - lpr.detected  │  - face.detected │  - student.detected  │
└──────────────────┴──────────────────┴──────────────────────┘
```

### Contrato de Plugin

Todos os plugins devem implementar:

```python
# plugin_base.py
from abc import ABC, abstractmethod
from typing import Dict, Any

class PluginBase(ABC):
    """Base para todos os plugins"""
    
    @abstractmethod
    def get_name(self) -> str:
        """Nome do plugin"""
        pass
    
    @abstractmethod
    def get_version(self) -> str:
        """Versão do plugin"""
        pass
    
    @abstractmethod
    def get_routing_keys(self) -> list[str]:
        """Routing keys que o plugin consome"""
        pass
    
    @abstractmethod
    async def process_event(self, event: Dict[str, Any]) -> Dict[str, Any]:
        """Processa evento e retorna resultado"""
        pass
    
    @abstractmethod
    async def health_check(self) -> bool:
        """Verifica saúde do plugin"""
        pass
```

### Exemplo: Plugin LPR (Sob Demanda)

**IMPORTANTE**: LPR não é realtime. Funciona sob demanda quando usuário seleciona trecho de vídeo.

```python
# plugins/lpr/plugin.py
import cv2
import numpy as np
from plugin_base import PluginBase

class LPRPlugin(PluginBase):
    def __init__(self):
        self.model = self.load_model()
    
    def get_name(self) -> str:
        return "lpr"
    
    def get_version(self) -> str:
        return "1.0.0"
    
    def get_routing_keys(self) -> list[str]:
        return ["lpr.analyze.requested"]  # Apenas sob demanda
    
    async def process_event(self, event: Dict[str, Any]) -> Dict[str, Any]:
        """
        Recebe (usuário solicitou análise):
        {
            "camera_id": "cam01",
            "start_time": "2025-01-16T10:00:00Z",
            "end_time": "2025-01-16T10:20:00Z",  # Máximo 20 minutos
            "recording_path": "s3://bucket/recordings/cam01/2025/01/16/10.mp4"
        }
        
        Retorna:
        {
            "event_type": "lpr.analysis.completed",
            "camera_id": "cam01",
            "detections": [
                {"plate": "ABC1D23", "timestamp": "10:05:32", "confidence": 0.95},
                {"plate": "XYZ9876", "timestamp": "10:12:18", "confidence": 0.89}
            ]
        }
        """
        # Download do vídeo do MinIO
        video_path = await self.storage.download(event["recording_path"])
        
        # Processa vídeo frame a frame
        detections = []
        cap = cv2.VideoCapture(video_path)
        
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            
            plate, confidence = self.detect_plate(frame)
            if confidence > 0.8:
                detections.append({
                    "plate": plate,
                    "timestamp": self.get_frame_timestamp(cap),
                    "confidence": confidence
                })
        
        cap.release()
        
        return {
            "event_type": "lpr.analysis.completed",
            "camera_id": event["camera_id"],
            "detections": detections
        }
    
    async def health_check(self) -> bool:
        return self.model is not None
```

---

## 📹 Geração de URLs RTMP/RTSP (Smart URLs)

### Inspiração: Frigate Camera Config

Frigate permite configurar câmeras com templates:
```yaml
cameras:
  front_door:
    ffmpeg:
      inputs:
        - path: rtsp://{FRIGATE_RTSP_USER}:{FRIGATE_RTSP_PASSWORD}@camera/stream
```

### Nossa Implementação: Smart URL Generator

```python
# src/modules/cameras/domain/url_generator.py
from dataclasses import dataclass
from typing import Optional

@dataclass
class CameraCredentials:
    ip: str
    port: int
    username: str
    password: str
    marca: str
    modelo: str

class SmartURLGenerator:
    """Gera URLs RTSP/RTMP baseado em marca/modelo"""
    
    TEMPLATES = {
        "hikvision": {
            "rtsp_main": "rtsp://{username}:{password}@{ip}:{port}/Streaming/Channels/101",
            "rtsp_sub": "rtsp://{username}:{password}@{ip}:{port}/Streaming/Channels/102",
            "rtmp": "rtmp://{username}:{password}@{ip}:{port}/live/main"
        },
        "intelbras": {
            "rtsp_main": "rtsp://{username}:{password}@{ip}:{port}/cam/realmonitor?channel=1&subtype=0",
            "rtsp_sub": "rtsp://{username}:{password}@{ip}:{port}/cam/realmonitor?channel=1&subtype=1",
            "rtmp": "rtmp://{username}:{password}@{ip}:{port}/bcs/channel0_main.bcs"
        },
        "dahua": {
            "rtsp_main": "rtsp://{username}:{password}@{ip}:{port}/cam/realmonitor?channel=1&subtype=0",
            "rtsp_sub": "rtsp://{username}:{password}@{ip}:{port}/cam/realmonitor?channel=1&subtype=1"
        }
    }
    
    @classmethod
    def generate_urls(cls, credentials: CameraCredentials) -> dict:
        """Gera URLs baseado na marca"""
        marca = credentials.marca.lower()
        
        if marca not in cls.TEMPLATES:
            raise ValueError(f"Marca {marca} não suportada")
        
        templates = cls.TEMPLATES[marca]
        urls = {}
        
        for key, template in templates.items():
            urls[key] = template.format(
                username=credentials.username,
                password=credentials.password,
                ip=credentials.ip,
                port=credentials.port or 554
            )
        
        return urls

# Uso:
credentials = CameraCredentials(
    ip="192.168.1.100",
    port=554,
    username="admin",
    password="admin123",
    marca="hikvision",
    modelo="DS-2CD2042WD-I"
)

urls = SmartURLGenerator.generate_urls(credentials)
# {
#   "rtsp_main": "rtsp://admin:admin123@192.168.1.100:554/Streaming/Channels/101",
#   "rtsp_sub": "rtsp://admin:admin123@192.168.1.100:554/Streaming/Channels/102",
#   "rtmp": "rtmp://admin:admin123@192.168.1.100:554/live/main"
# }
```

### Protocolos Suportados

1. **RTSP** (Real-Time Streaming Protocol)
   - Mais comum em câmeras IP
   - Suporta TCP/UDP
   - Baixa latência

2. **RTMP** (Real-Time Messaging Protocol)
   - Usado para streaming ao vivo
   - Suporta autenticação
   - Compatível com MediaMTX

3. **HTTP/ONVIF**
   - Câmeras IP modernas
   - Discovery automático
   - Configuração via SOAP

4. **P2P** (Peer-to-Peer)
   - Câmeras com cloud próprio
   - Requer SDK do fabricante
   - Exemplo: Ezviz, Imou

---

## 🎬 Gravação Cíclica (Inspirada no Frigate)

### Frigate Recording Strategy

```python
# frigate/record/record.py
class RecordingMaintainer:
    def __init__(self, config):
        self.retention_days = config.retain.days
        self.segment_duration = 60  # 1 minuto
    
    def cleanup_old_recordings(self):
        cutoff = datetime.now() - timedelta(days=self.retention_days)
        # Remove arquivos antigos
```

### Nossa Implementação

```python
# src/modules/streaming/domain/recording_policy.py
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import Enum

class RetentionPlan(Enum):
    BASIC = 7      # 7 dias
    STANDARD = 15  # 15 dias
    PREMIUM = 30   # 30 dias

@dataclass
class RecordingPolicy:
    camera_id: str
    retention_plan: RetentionPlan
    segment_duration: int = 3600  # 1 hora em segundos
    
    def should_delete(self, recording_date: datetime) -> bool:
        """Verifica se gravação deve ser deletada"""
        cutoff = datetime.now() - timedelta(days=self.retention_plan.value)
        return recording_date < cutoff
    
    def get_storage_path(self, timestamp: datetime) -> str:
        """Gera path de armazenamento"""
        return f"recordings/{self.camera_id}/{timestamp.strftime('%Y/%m/%d/%H')}.mp4"

# Worker de gravação
class RecordingWorker:
    async def start_recording(self, camera_id: str, rtsp_url: str):
        """Inicia gravação contínua"""
        policy = await self.get_policy(camera_id)
        
        while True:
            timestamp = datetime.now()
            output_path = policy.get_storage_path(timestamp)
            
            # FFmpeg para gravar segmento
            await self.record_segment(
                rtsp_url=rtsp_url,
                output_path=output_path,
                duration=policy.segment_duration
            )
            
            # Publica evento
            await self.publish_event({
                "type": "recording.segment.completed",
                "camera_id": camera_id,
                "path": output_path,
                "timestamp": timestamp.isoformat()
            })

# Cleanup service (cron)
class CleanupService:
    async def cleanup_old_recordings(self):
        """Remove gravações antigas"""
        cameras = await self.get_all_cameras()
        
        for camera in cameras:
            policy = RecordingPolicy(
                camera_id=camera.id,
                retention_plan=camera.plan
            )
            
            recordings = await self.list_recordings(camera.id)
            
            for recording in recordings:
                if policy.should_delete(recording.created_at):
                    await self.delete_recording(recording.path)
                    logger.info(f"Deleted old recording: {recording.path}")
```

---

## 🔧 Plugin Controller (Garantir Funcionamento)

### Inspiração: Frigate Service Manager

```python
# frigate/service_manager/service.py
class ServiceManager:
    def __init__(self):
        self.services = {}
    
    def register_service(self, name, service):
        self.services[name] = service
    
    def start_all(self):
        for service in self.services.values():
            service.start()
```

### Nossa Implementação

```python
# src/modules/plugins/controller.py
from typing import Dict, List
import asyncio
from datetime import datetime

class PluginController:
    """Gerencia lifecycle e health de plugins"""
    
    def __init__(self):
        self.plugins: Dict[str, PluginBase] = {}
        self.health_status: Dict[str, bool] = {}
        self.last_heartbeat: Dict[str, datetime] = {}
    
    async def register_plugin(self, plugin: PluginBase):
        """Registra novo plugin"""
        name = plugin.get_name()
        self.plugins[name] = plugin
        self.health_status[name] = False
        
        # Inicia consumer RabbitMQ
        await self.start_consumer(plugin)
        
        logger.info(f"Plugin {name} v{plugin.get_version()} registered")
    
    async def start_consumer(self, plugin: PluginBase):
        """Inicia consumer RabbitMQ para o plugin"""
        routing_keys = plugin.get_routing_keys()
        
        async def callback(message):
            try:
                result = await plugin.process_event(message)
                if result:
                    await self.publish_result(result)
                
                # Atualiza heartbeat
                self.last_heartbeat[plugin.get_name()] = datetime.now()
                self.health_status[plugin.get_name()] = True
                
            except Exception as e:
                logger.error(f"Plugin {plugin.get_name()} error: {e}")
                self.health_status[plugin.get_name()] = False
        
        # Cria consumer
        await self.rabbitmq.consume(
            queue=f"plugin.{plugin.get_name()}.queue",
            routing_keys=routing_keys,
            callback=callback
        )
    
    async def health_check_loop(self):
        """Loop de health check"""
        while True:
            for name, plugin in self.plugins.items():
                try:
                    is_healthy = await plugin.health_check()
                    self.health_status[name] = is_healthy
                    
                    # Verifica heartbeat
                    last_beat = self.last_heartbeat.get(name)
                    if last_beat:
                        elapsed = (datetime.now() - last_beat).seconds
                        if elapsed > 60:  # 1 minuto sem heartbeat
                            logger.warning(f"Plugin {name} não responde há {elapsed}s")
                            self.health_status[name] = False
                
                except Exception as e:
                    logger.error(f"Health check failed for {name}: {e}")
                    self.health_status[name] = False
            
            await asyncio.sleep(30)  # Check a cada 30s
    
    def get_status(self) -> Dict:
        """Retorna status de todos os plugins"""
        return {
            "plugins": [
                {
                    "name": name,
                    "version": plugin.get_version(),
                    "healthy": self.health_status.get(name, False),
                    "last_heartbeat": self.last_heartbeat.get(name)
                }
                for name, plugin in self.plugins.items()
            ]
        }
```

---

## 📊 Comparação: Frigate vs Nossa Arquitetura

| Aspecto | Frigate | Nossa Arquitetura |
|---------|---------|-------------------|
| **Linguagem** | Python (multiprocessing) | Python (Django + FastAPI) |
| **Comunicação** | IPC + MQTT | RabbitMQ (AMQP) |
| **Configuração** | YAML estático | Django Admin (dinâmico) |
| **Detecção** | Integrado (YOLO) | Plugins desacoplados |
| **Gravação** | SQLite + filesystem | PostgreSQL + MinIO (S3) |
| **Streaming** | go2rtc | MediaMTX |
| **Escalabilidade** | Single node | Multi-node (RabbitMQ) |
| **Plugins** | Não suporta | Sistema de plugins |

---

## 🚀 Próximos Passos

### Fase 1: Estrutura Base (3 dias)
1. Criar estrutura de pastas
2. Implementar PluginBase e PluginController
3. Configurar RabbitMQ exchanges/queues
4. Criar SmartURLGenerator

### Fase 2: Core Services (5 dias)
1. CameraManager (FastAPI)
2. RecordingWorker (RabbitMQ)
3. EventDispatcher
4. CleanupService

### Fase 3: Primeiro Plugin (3 dias)
1. Plugin LPR básico
2. Integração com RabbitMQ
3. Testes E2E

### Fase 4: Django Admin (3 dias)
1. CRUD de câmeras
2. Gestão de plugins
3. Dashboard de eventos

### Fase 5: Integração (2 dias)
1. Testes completos
2. Documentação
3. Deploy

---

## 📝 Decisões Arquiteturais

### ADR 001: RabbitMQ como Message Broker
**Contexto**: Precisamos de comunicação assíncrona entre serviços e plugins.
**Decisão**: Usar RabbitMQ com exchanges fanout/topic.
**Consequências**: 
- ✅ Desacoplamento total
- ✅ Escalabilidade horizontal
- ✅ Dead Letter Queue para retry
- ❌ Complexidade adicional

### ADR 002: Sistema de Plugins
**Contexto**: Precisamos adicionar funcionalidades (LPR, Rekognition) sem modificar core.
**Decisão**: Plugins consomem eventos via RabbitMQ.
**Consequências**:
- ✅ Extensibilidade
- ✅ Isolamento de falhas
- ✅ Deploy independente
- ❌ Overhead de mensageria

### ADR 003: Django + FastAPI
**Contexto**: Precisamos de CRUD (Django) e performance (FastAPI).
**Decisão**: Separar responsabilidades.
**Consequências**:
- ✅ Django para admin/governança
- ✅ FastAPI para streaming/async
- ❌ Dois frameworks para manter

---

**Última atualização**: 2025-01-16
**Versão**: 1.0
**Autor**: GT-Vision Team
