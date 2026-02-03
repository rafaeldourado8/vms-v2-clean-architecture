# 🔄 O que Usar: Frigate vs VMS Atual

## 📊 Comparação e Decisões

### Do Frigate (Referência) 🟢

#### 1. **Conceitos Arquiteturais**
```python
# ✅ USAR: Separação de responsabilidades
frigate/
├── camera/      → Gerenciamento de câmeras
├── record/      → Gravação
├── events/      → Sistema de eventos
└── comms/       → Comunicação

# Nossa adaptação:
src/modules/
├── cameras/     → Gerenciamento de câmeras
├── streaming/   → Gravação + Streaming
├── clips/       → Eventos + Clips
└── core/events/ → Event Bus
```

#### 2. **Recording Strategy**
```python
# ✅ USAR: Segmentação + Cleanup
# frigate/record/record.py
- Gravação em segmentos (Frigate: 1 min, Nós: 1 hora)
- Retention policy configurável
- Cleanup automático

# ✅ USAR: FFmpeg presets otimizados
# frigate/ffmpeg_presets.py
- Codec copy (sem re-encode)
- Segmentação eficiente
```

#### 3. **Camera State Management**
```python
# ✅ USAR: Health checks e reconnection
# frigate/camera/state.py
class CameraState:
    fps: float
    detection_fps: float
    status: str
    error_count: int

# ✅ USAR: Maintainer pattern
# frigate/camera/maintainer.py
- Loop de health check
- Reconnect automático
```

#### 4. **Event System**
```python
# ✅ USAR: Event dispatcher pattern
# frigate/comms/dispatcher.py
- Pub/Sub pattern
- Event routing

# ❌ NÃO USAR: IPC/MQTT
# Motivo: Vamos usar RabbitMQ (mais robusto)
```

#### 5. **Metrics/Stats**
```python
# ✅ USAR: Prometheus metrics
# frigate/stats/emitter.py
- Métricas de câmeras (fps, bitrate)
- Métricas de sistema
- Exportação Prometheus
```

---

### Do VMS Atual (Projeto em andamento) 🔵

#### 1. **Infraestrutura Configurada**
```yaml
# ✅ USAR: Docker Compose completo
docker-compose.yml:
  - PostgreSQL 15
  - Redis 7
  - RabbitMQ 3
  - MinIO (S3)
  - MediaMTX (já configurado!)
  - Prometheus + Grafana
```

#### 2. **MediaMTX Configuration**
```yaml
# ✅ USAR: mediamtx.yml (já otimizado)
- HLS configurado
- WebRTC configurado
- RTSP/RTMP suportado
- API habilitada (:9997)
- Metrics habilitadas (:9998)
```

#### 3. **DDD Structure**
```python
# ✅ USAR: Estrutura DDD bem definida
src/modules/
├── domain/
│   ├── entities/
│   ├── value_objects/
│   └── repositories/
├── application/
│   └── use_cases/
└── infrastructure/
    └── persistence/

# ✅ USAR: Shared Kernel
src/shared_kernel/
├── domain/
├── application/
└── infrastructure/
```

#### 4. **RabbitMQ Integration**
```python
# ✅ USAR: Message broker já configurado
# src/shared_kernel/infrastructure/message_broker.py
- Connection pooling
- Retry logic
- Dead Letter Queue
- Persistent messages
```

#### 5. **Observabilidade**
```python
# ✅ USAR: Stack completa
- Prometheus (métricas)
- Grafana (dashboards)
- ELK Stack (logs)
- Correlation ID tracking
```

#### 6. **Segurança**
```python
# ✅ USAR: Implementação completa
- JWT authentication
- RBAC (3 roles)
- Rate limiting
- Audit log
- LGPD compliance
```

---

## 🎯 Decisões Finais

### ✅ DO FRIGATE - Vamos Usar

| Componente | O que Pegar | Adaptação |
|------------|-------------|-----------|
| **Recording** | Segmentação + Cleanup | Segmentos de 1h (não 1min) |
| **FFmpeg** | Presets otimizados | Codec copy, sem re-encode |
| **Camera State** | Health checks | Adicionar métricas Prometheus |
| **Event System** | Dispatcher pattern | RabbitMQ (não IPC/MQTT) |
| **Metrics** | Prometheus integration | Manter estrutura |

### ✅ DO VMS ATUAL - Vamos Usar

| Componente | O que Pegar | Motivo |
|------------|-------------|--------|
| **Docker Compose** | Completo | Já configurado e testado |
| **MediaMTX** | Config otimizado | HLS/WebRTC funcionando |
| **DDD Structure** | Completa | Clean Architecture |
| **RabbitMQ** | Integration | Retry + DLQ |
| **PostgreSQL** | Migrations | Schema pronto |
| **Observabilidade** | Stack completa | Prometheus + Grafana + ELK |
| **Segurança** | JWT + RBAC | Compliance LGPD |

### ❌ NÃO Vamos Usar

#### Do Frigate:
- ❌ **IPC/Multiprocessing** → Usar RabbitMQ + async/await
- ❌ **MQTT** → Usar RabbitMQ
- ❌ **SQLite** → Usar PostgreSQL
- ❌ **Filesystem storage** → Usar MinIO (S3)
- ❌ **go2rtc** → Usar MediaMTX (já temos)
- ❌ **YAML config** → Usar Django Admin
- ❌ **Detecção integrada** → Usar plugins desacoplados

#### Do VMS Atual:
- ❌ **Arquitetura monolítica** → Usar Hub-Plugin
- ❌ **Sem sistema de plugins** → Implementar do zero
- ❌ **URLs fixas** → Implementar Smart URL Generator
- ❌ **LPR realtime** → LPR sob demanda

---

## 🔧 Implementação Prática

### 1. Recording (Frigate + VMS)

```python
# DO FRIGATE: Conceito de segmentação
class RecordingWorker:
    segment_duration = 3600  # 1 hora (Frigate usa 60s)
    
    async def record_segment(self, rtsp_url: str):
        # DO FRIGATE: FFmpeg preset otimizado
        cmd = [
            "ffmpeg",
            "-i", rtsp_url,
            "-c:v", "copy",  # Codec copy (Frigate)
            "-c:a", "aac",
            "-f", "segment",
            "-segment_time", str(self.segment_duration),
            output_path
        ]

# DO VMS: Storage em MinIO
await self.storage.upload(segment_path, bucket="recordings")

# DO FRIGATE: Cleanup automático
async def cleanup_old_recordings(self):
    cutoff = datetime.now() - timedelta(days=retention_days)
    # Delete arquivos antigos
```

### 2. Camera Management (Frigate + VMS)

```python
# DO FRIGATE: Camera state
class CameraState:
    fps: float
    bitrate: int
    status: str  # online, offline, error
    error_count: int

# DO FRIGATE: Health check loop
class CameraMaintainer:
    async def maintain_cameras(self):
        while True:
            for camera in cameras:
                if not camera.is_healthy():
                    await self.reconnect(camera)
            await asyncio.sleep(30)

# DO VMS: Smart URL Generator (NOVO)
class SmartURLGenerator:
    TEMPLATES = {
        "hikvision": "rtsp://{user}:{pass}@{ip}:{port}/Streaming/Channels/101",
        "intelbras": "rtsp://{user}:{pass}@{ip}:{port}/cam/realmonitor?channel=1&subtype=0"
    }
```

### 3. Event System (Frigate + VMS)

```python
# DO FRIGATE: Dispatcher pattern
class EventDispatcher:
    async def publish(self, event: DomainEvent):
        # DO VMS: RabbitMQ (não IPC)
        await self.rabbitmq.publish(
            exchange="camera.events",
            routing_key=event.event_type,
            message=event.to_dict()
        )

# DO VMS: Retry logic + DLQ
await self.rabbitmq.publish(
    message=event,
    retry_count=3,
    dlq_enabled=True
)
```

### 4. Metrics (Frigate + VMS)

```python
# DO FRIGATE: Métricas de câmeras
from prometheus_client import Gauge, Counter

camera_fps = Gauge("camera_fps", "FPS da câmera", ["camera_id"])
camera_bitrate = Gauge("camera_bitrate", "Bitrate", ["camera_id"])

# DO VMS: Métricas de negócio
recordings_active = Gauge("recordings_active", "Gravações ativas")
lpr_analyses_total = Counter("lpr_analyses_total", "Análises LPR")
```

---

## 📋 Checklist de Migração

### Do Frigate
- [ ] Copiar FFmpeg presets
- [ ] Adaptar recording strategy (1h segments)
- [ ] Implementar camera state management
- [ ] Adaptar event dispatcher (RabbitMQ)
- [ ] Copiar métricas Prometheus

### Do VMS Atual
- [ ] Copiar docker-compose.yml
- [ ] Copiar mediamtx.yml
- [ ] Copiar estrutura DDD
- [ ] Copiar RabbitMQ integration
- [ ] Copiar migrations PostgreSQL
- [ ] Copiar JWT + RBAC
- [ ] Copiar dashboards Grafana

### Novo (Implementar do Zero)
- [ ] Sistema de plugins (Hub-Plugin)
- [ ] Plugin SDK
- [ ] Plugin Registry
- [ ] Smart URL Generator
- [ ] Sistema de clips permanentes
- [ ] Plugin LPR (sob demanda)

---

## 🎯 Resumo Visual

```
┌─────────────────────────────────────────────────────────────┐
│                      VMS v2 (NOVO)                           │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │   FRIGATE    │  │  VMS ATUAL   │  │    NOVO      │     │
│  │  (Conceitos) │  │   (Infra)    │  │  (Plugins)   │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
│         │                 │                  │              │
│         ↓                 ↓                  ↓              │
│  ┌──────────────────────────────────────────────────┐     │
│  │  Recording      Docker Compose    Plugin SDK     │     │
│  │  Camera State   MediaMTX          Plugin Registry│     │
│  │  FFmpeg         PostgreSQL        Smart URLs     │     │
│  │  Metrics        RabbitMQ          LPR Sob Demanda│     │
│  │  Cleanup        JWT + RBAC        Clips          │     │
│  └──────────────────────────────────────────────────┘     │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## 🚀 Ordem de Implementação

### Sprint 1-2: Base (Frigate + VMS)
1. Copiar estrutura DDD do VMS
2. Copiar docker-compose.yml do VMS
3. Adaptar recording strategy do Frigate
4. Implementar event bus (RabbitMQ do VMS)

### Sprint 3-4: Câmeras (Novo + Frigate)
1. Implementar Smart URL Generator (NOVO)
2. Adaptar camera state do Frigate
3. Integrar com MediaMTX do VMS

### Sprint 5-8: Streaming + Clips (Frigate + VMS + Novo)
1. Recording worker (Frigate concept + VMS infra)
2. Sistema de clips (NOVO)
3. Plugin LPR (NOVO)

### Sprint 9-16: Finalização (VMS)
1. Django Admin (VMS)
2. Observabilidade (VMS)
3. Segurança (VMS)
4. Deploy (VMS)

---

**Última atualização**: 2025-01-16  
**Versão**: 1.0
