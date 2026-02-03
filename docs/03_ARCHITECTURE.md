# Arquitetura

## Visão Geral

VMS System Hub v2 segue **Clean Architecture** com **Domain-Driven Design (DDD)**.

```
┌─────────────────────────────────────────┐
│         API Layer (FastAPI)             │
├─────────────────────────────────────────┤
│    Application Layer (Use Cases)        │
├─────────────────────────────────────────┤
│   Domain Layer (Entities, VOs, Rules)   │
├─────────────────────────────────────────┤
│  Infrastructure (DB, APIs, Plugins)     │
└─────────────────────────────────────────┘
```

## Camadas

### 1. Domain Layer

**Responsabilidade**: Lógica de negócio pura

```python
# Entidades
@dataclass
class Camera(Entity):
    id: str
    name: str
    rtsp_url: str
    status: CameraStatus
    
    def activate(self):
        self.status = CameraStatus.ACTIVE

# Value Objects
@dataclass(frozen=True)
class RTSPUrl:
    value: str
    
    def __post_init__(self):
        if not self.value.startswith("rtsp://"):
            raise ValueError("Invalid RTSP URL")

# Repositories (interface)
class CameraRepository(ABC):
    @abstractmethod
    async def save(self, camera: Camera) -> None: ...
    
    @abstractmethod
    async def find_by_id(self, id: str) -> Camera | None: ...
```

### 2. Application Layer

**Responsabilidade**: Orquestração de casos de uso

```python
class CreateCameraUseCase(UseCase[CreateCameraDTO, Camera]):
    def __init__(
        self,
        repository: CameraRepository,
        event_bus: EventBus
    ):
        self.repository = repository
        self.event_bus = event_bus
    
    async def execute(self, dto: CreateCameraDTO) -> Camera:
        camera = Camera(
            id=generate_id(),
            name=dto.name,
            rtsp_url=dto.rtsp_url,
            status=CameraStatus.INACTIVE
        )
        
        await self.repository.save(camera)
        await self.event_bus.publish(CameraCreatedEvent(camera.id))
        
        return camera
```

### 3. Infrastructure Layer

**Responsabilidade**: Implementações técnicas

```python
class PostgresCameraRepository(CameraRepository):
    def __init__(self, db: Database):
        self.db = db
    
    async def save(self, camera: Camera) -> None:
        await self.db.execute(
            "INSERT INTO cameras (...) VALUES (...)",
            camera.to_dict()
        )
    
    async def find_by_id(self, id: str) -> Camera | None:
        row = await self.db.fetch_one(
            "SELECT * FROM cameras WHERE id = $1",
            id
        )
        return Camera.from_dict(row) if row else None
```

### 4. API Layer

**Responsabilidade**: HTTP interface

```python
@router.post("/cameras")
async def create_camera(
    dto: CreateCameraDTO,
    use_case: CreateCameraUseCase = Depends()
):
    camera = await use_case.execute(dto)
    return camera.to_dict()
```

## Bounded Contexts

### Cameras

**Responsabilidade**: Gerenciamento de câmeras

- Entidades: Camera, CameraGroup
- Use Cases: CreateCamera, UpdateCamera, DeleteCamera
- Eventos: CameraCreated, CameraStatusChanged

### Streaming

**Responsabilidade**: Streaming e gravação

- Entidades: StreamSession, Recording
- Use Cases: StartStream, StopStream, StartRecording
- Eventos: StreamStarted, RecordingCreated

### Clips

**Responsabilidade**: Extração de segmentos

- Entidades: Clip, ClipRequest
- Use Cases: CreateClip, GetClip
- Eventos: ClipCreated, ClipReady

### Admin

**Responsabilidade**: Dashboards e métricas

- Use Cases: GetCameraDashboard, GetPluginDashboard
- Agregações: Estatísticas, Health checks

## Sistema de Plugins

```python
class Plugin(ABC):
    @abstractmethod
    async def initialize(self) -> None: ...
    
    @abstractmethod
    async def process(self, data: Any) -> Any: ...
    
    @abstractmethod
    async def shutdown(self) -> None: ...

class PluginManager:
    def register(self, plugin: Plugin) -> None: ...
    def get(self, name: str) -> Plugin: ...
    async def initialize_all(self) -> None: ...
```

## Event Bus

```python
class EventBus:
    def __init__(self):
        self._handlers: dict[str, list[Callable]] = {}
    
    def subscribe(self, event_type: str, handler: Callable):
        self._handlers.setdefault(event_type, []).append(handler)
    
    async def publish(self, event: Event):
        for handler in self._handlers.get(event.type, []):
            await handler(event)
```

## Fluxo de Dados

### Criar Câmera

```
1. POST /cameras
   ↓
2. CreateCameraUseCase.execute()
   ↓
3. Camera entity criada
   ↓
4. CameraRepository.save()
   ↓
5. EventBus.publish(CameraCreatedEvent)
   ↓
6. Handlers processam evento
   ↓
7. Response HTTP
```

### Iniciar Streaming

```
1. POST /cameras/{id}/stream
   ↓
2. StartStreamUseCase.execute()
   ↓
3. FFmpegService.start_stream()
   ↓
4. StreamSession criada
   ↓
5. EventBus.publish(StreamStartedEvent)
   ↓
6. Metrics.streams_active.inc()
   ↓
7. Response com HLS URL
```

## Padrões de Design

### Repository Pattern
Abstração de persistência

### Use Case Pattern
Encapsulamento de lógica de aplicação

### Event-Driven
Comunicação assíncrona entre módulos

### Dependency Injection
Inversão de controle via FastAPI Depends

### CQRS (parcial)
Separação de comandos e queries

## Segurança

### Autenticação
JWT (access + refresh tokens)

### Autorização
RBAC com 3 roles e 15 permissions

### Rate Limiting
Por IP e por usuário

### Audit Log
Todas as ações críticas

## Observabilidade

### Métricas (Prometheus)
- cameras_online
- streams_active
- recordings_total
- lpr_analyses_total

### Logs (Structured)
JSON logs com contexto

### Tracing (futuro)
OpenTelemetry

## Escalabilidade

### Horizontal
- API: Múltiplas instâncias (stateless)
- Workers: Celery para tarefas assíncronas

### Vertical
- PostgreSQL: Read replicas
- Redis: Cluster mode
- MinIO: Distributed mode

## Próximos Passos

- [Criação de Plugins](04_PLUGIN_DEVELOPMENT.md)
- [API Reference](05_API_REFERENCE.md)
