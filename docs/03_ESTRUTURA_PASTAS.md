# 📁 Estrutura de Pastas Completa

## 🎯 Visão Geral

```
vms-v2/
├── src/                          # Hub Core (Imutável)
├── plugins/                      # Plugins (Isolados)
├── docker/                       # Dockerfiles
├── docs/                         # Documentação
├── tests/                        # Testes
├── scripts/                      # Scripts utilitários
├── monitoring/                   # Prometheus/Grafana
├── docker-compose.yml
├── .env.example
├── pyproject.toml
└── README.md
```

---

## 📦 Estrutura Detalhada

### 1. `src/` - Hub Core (NUNCA MODIFICADO)

```
src/
├── core/                         # Kernel compartilhado
│   ├── domain/
│   │   ├── __init__.py
│   │   ├── entity.py             # Base Entity
│   │   ├── value_object.py       # Base ValueObject
│   │   ├── aggregate_root.py     # Base AggregateRoot
│   │   ├── domain_event.py       # Base DomainEvent
│   │   └── repository.py         # Repository interface
│   │
│   ├── application/
│   │   ├── __init__.py
│   │   ├── use_case.py           # Base UseCase
│   │   ├── dto.py                # Base DTO
│   │   └── event_handler.py      # Event handler base
│   │
│   ├── infrastructure/
│   │   ├── __init__.py
│   │   ├── database.py           # PostgreSQL connection
│   │   ├── cache.py              # Redis client
│   │   ├── storage.py            # MinIO client
│   │   └── message_broker.py     # RabbitMQ client
│   │
│   ├── events/
│   │   ├── __init__.py
│   │   ├── event_bus.py          # Event bus implementation
│   │   ├── event_dispatcher.py   # Event dispatcher
│   │   └── event_store.py        # Event store (opcional)
│   │
│   └── plugins/
│       ├── __init__.py
│       ├── plugin_interface.py   # Interface imutável
│       ├── plugin_sdk.py         # SDK para plugins
│       └── plugin_registry.py    # Auto-discovery
│
├── modules/                      # Módulos de negócio
│   ├── cameras/
│   │   ├── domain/
│   │   │   ├── __init__.py
│   │   │   ├── camera.py         # Camera entity
│   │   │   ├── camera_state.py   # CameraState value object
│   │   │   ├── protocol.py       # Protocol enum (RTSP, RTMP, etc)
│   │   │   ├── url_generator.py  # Smart URL Generator
│   │   │   └── events.py         # CameraCreated, CameraConnected
│   │   │
│   │   ├── application/
│   │   │   ├── __init__.py
│   │   │   ├── create_camera.py  # CreateCameraUseCase
│   │   │   ├── generate_url.py   # GenerateURLUseCase
│   │   │   ├── connect_camera.py # ConnectCameraUseCase
│   │   │   └── dtos.py           # DTOs
│   │   │
│   │   └── infrastructure/
│   │       ├── __init__.py
│   │       ├── repository.py     # CameraRepositoryImpl
│   │       ├── mediamtx_client.py # MediaMTX API client
│   │       └── api.py            # FastAPI routes
│   │
│   ├── streaming/
│   │   ├── domain/
│   │   │   ├── __init__.py
│   │   │   ├── stream.py         # Stream entity
│   │   │   ├── recording.py      # Recording entity
│   │   │   ├── retention_policy.py # RetentionPolicy value object
│   │   │   └── events.py         # StreamStarted, RecordingCompleted
│   │   │
│   │   ├── application/
│   │   │   ├── __init__.py
│   │   │   ├── start_stream.py   # StartStreamUseCase
│   │   │   ├── start_recording.py # StartRecordingUseCase
│   │   │   ├── cleanup_recordings.py # CleanupRecordingsUseCase
│   │   │   └── dtos.py
│   │   │
│   │   └── infrastructure/
│   │       ├── __init__.py
│   │       ├── repository.py     # RecordingRepositoryImpl
│   │       ├── ffmpeg_service.py # FFmpeg wrapper
│   │       ├── recording_worker.py # RabbitMQ consumer
│   │       └── api.py            # FastAPI routes
│   │
│   ├── clips/
│   │   ├── domain/
│   │   │   ├── __init__.py
│   │   │   ├── clip.py           # Clip entity (permanente)
│   │   │   ├── analysis.py       # Analysis entity
│   │   │   └── events.py         # ClipCreated, AnalysisRequested
│   │   │
│   │   ├── application/
│   │   │   ├── __init__.py
│   │   │   ├── create_clip.py    # CreateClipUseCase
│   │   │   ├── analyze_clip.py   # AnalyzeClipUseCase
│   │   │   └── dtos.py
│   │   │
│   │   └── infrastructure/
│   │       ├── __init__.py
│   │       ├── repository.py     # ClipRepositoryImpl
│   │       └── api.py            # FastAPI routes
│   │
│   └── admin/                    # Django Admin
│       ├── __init__.py
│       ├── models.py             # Django models
│       ├── admin.py              # Django admin customization
│       ├── views.py              # Django views
│       ├── serializers.py        # DRF serializers
│       └── urls.py               # Django URLs
│
├── api/                          # APIs
│   ├── django_app/               # Django (CRUD/Admin)
│   │   ├── __init__.py
│   │   ├── settings.py
│   │   ├── urls.py
│   │   ├── wsgi.py
│   │   └── asgi.py
│   │
│   └── fastapi_app/              # FastAPI (Streaming)
│       ├── __init__.py
│       ├── main.py               # FastAPI app
│       ├── routes/
│       │   ├── __init__.py
│       │   ├── cameras.py
│       │   ├── streaming.py
│       │   ├── clips.py
│       │   └── plugins.py
│       ├── middleware/
│       │   ├── __init__.py
│       │   ├── cors.py
│       │   ├── logging.py
│       │   └── auth.py
│       └── dependencies.py
│
├── workers/                      # Background workers
│   ├── __init__.py
│   ├── recording_worker.py       # Gravação contínua
│   ├── cleanup_worker.py         # Cleanup cíclico
│   └── event_dispatcher.py       # Event dispatcher
│
└── __init__.py
```

---

### 2. `plugins/` - Plugins (ISOLADOS)

```
plugins/
├── lpr/                          # Plugin LPR
│   ├── Dockerfile
│   ├── plugin.json               # Manifest
│   ├── main.py                   # Entry point
│   ├── detector.py               # LPR detector (OpenCV + OCR)
│   ├── requirements.txt
│   ├── tests/
│   │   ├── test_detector.py
│   │   └── test_plugin.py
│   └── README.md
│
├── rekognition/                  # Plugin AWS Rekognition
│   ├── Dockerfile
│   ├── plugin.json
│   ├── main.py
│   ├── aws_client.py             # Boto3 wrapper
│   ├── requirements.txt
│   ├── tests/
│   └── README.md
│
├── toten/                        # Plugin Toten Escolar
│   ├── Dockerfile
│   ├── plugin.json
│   ├── main.py
│   ├── student_detector.py
│   ├── requirements.txt
│   ├── tests/
│   └── README.md
│
└── _template/                    # Template para novos plugins
    ├── Dockerfile
    ├── plugin.json
    ├── main.py
    ├── requirements.txt
    └── README.md
```

---

### 3. `docker/` - Dockerfiles

```
docker/
├── django/
│   ├── Dockerfile
│   └── entrypoint.sh
│
├── fastapi/
│   ├── Dockerfile
│   └── entrypoint.sh
│
├── workers/
│   ├── Dockerfile
│   └── entrypoint.sh
│
├── nginx/
│   ├── Dockerfile
│   └── nginx.conf
│
└── postgres/
    └── init.sql                  # Migrations iniciais
```

---

### 4. `docs/` - Documentação

```
docs/
├── README.md                     # Índice master
├── 01_ARQUITETURA_HUB.md         # Arquitetura Hub-Plugin
├── 02_DIAGRAMAS.md               # Diagramas Mermaid
├── 03_ESTRUTURA_PASTAS.md        # Este arquivo
├── 04_CAMERAS.md                 # Sistema de câmeras
├── 05_GRAVACAO.md                # Gravação cíclica
├── 06_CLIPS.md                   # Sistema de clips
├── 07_PLUGINS.md                 # Guia de plugins
├── 08_PLUGIN_LPR.md              # Plugin LPR específico
├── 09_PLUGIN_SDK.md              # SDK para desenvolvedores
├── 10_SPRINTS.md                 # Sprints completos
├── 11_SETUP.md                   # Guia de instalação
├── 12_API.md                     # API Reference
├── 13_FRIGATE.md                 # Análise do Frigate
├── 14_ADR.md                     # Decisões arquiteturais
│
├── images/                       # Imagens e diagramas
│   ├── architecture.png
│   ├── hub-plugin.png
│   └── flow-lpr.png
│
└── examples/                     # Exemplos de código
    ├── create_camera.py
    ├── create_clip.py
    ├── analyze_lpr.py
    └── create_plugin.py
```

---

### 5. `tests/` - Testes

```
tests/
├── unit/                         # Testes unitários
│   ├── core/
│   │   ├── test_entity.py
│   │   ├── test_value_object.py
│   │   └── test_event_bus.py
│   │
│   ├── cameras/
│   │   ├── test_camera.py
│   │   ├── test_url_generator.py
│   │   └── test_create_camera.py
│   │
│   ├── streaming/
│   │   ├── test_recording.py
│   │   └── test_retention_policy.py
│   │
│   └── clips/
│       ├── test_clip.py
│       └── test_create_clip.py
│
├── integration/                  # Testes de integração
│   ├── test_camera_api.py
│   ├── test_streaming_api.py
│   ├── test_clips_api.py
│   ├── test_rabbitmq.py
│   └── test_postgres.py
│
├── e2e/                          # Testes E2E
│   ├── test_create_camera_flow.py
│   ├── test_recording_flow.py
│   ├── test_clip_lpr_flow.py
│   └── test_plugin_lifecycle.py
│
├── performance/                  # Testes de performance
│   ├── test_streaming_load.py
│   ├── test_lpr_performance.py
│   └── locustfile.py
│
├── conftest.py                   # Pytest fixtures
└── pytest.ini
```

---

### 6. `scripts/` - Scripts Utilitários

```
scripts/
├── setup.sh                      # Setup inicial
├── start-dev.sh                  # Inicia ambiente dev
├── stop-dev.sh                   # Para ambiente dev
├── run-tests.sh                  # Executa testes
├── lint.sh                       # Linting
├── format.sh                     # Formatação
├── migrate.sh                    # Migrations
├── seed-data.py                  # Seed de dados
└── cleanup-storage.py            # Limpa storage
```

---

### 7. `monitoring/` - Observabilidade

```
monitoring/
├── prometheus/
│   ├── prometheus.yml            # Config Prometheus
│   ├── alerts.yml                # Alertas
│   └── rules.yml                 # Recording rules
│
├── grafana/
│   ├── dashboards/
│   │   ├── system.json           # Dashboard sistema
│   │   ├── cameras.json          # Dashboard câmeras
│   │   ├── plugins.json          # Dashboard plugins
│   │   └── lpr.json              # Dashboard LPR
│   │
│   └── provisioning/
│       ├── datasources.yml
│       └── dashboards.yml
│
└── alertmanager/
    └── alertmanager.yml          # Config alertas
```

---

### 8. Arquivos Raiz

```
vms-v2/
├── docker-compose.yml            # Compose principal
├── docker-compose.dev.yml        # Compose dev (override)
├── docker-compose.prod.yml       # Compose prod
│
├── .env.example                  # Variáveis de ambiente
├── .env                          # (gitignored)
│
├── pyproject.toml                # Poetry dependencies
├── poetry.lock
├── requirements.txt              # Pip fallback
│
├── pytest.ini                    # Pytest config
├── mypy.ini                      # MyPy config
├── .flake8                       # Flake8 config
├── .pre-commit-config.yaml       # Pre-commit hooks
│
├── .gitignore
├── .dockerignore
│
├── README.md                     # README principal
├── LICENSE
├── CHANGELOG.md
└── CONTRIBUTING.md
```

---

## 🎯 Convenções de Nomenclatura

### Arquivos Python
- **Entities**: `camera.py`, `recording.py`, `clip.py`
- **Use Cases**: `create_camera.py`, `start_recording.py`
- **Repositories**: `repository.py` (dentro de cada módulo)
- **APIs**: `api.py` (dentro de cada módulo)

### Testes
- **Unit**: `test_<nome>.py`
- **Integration**: `test_<nome>_api.py`
- **E2E**: `test_<fluxo>_flow.py`

### Docker
- **Services**: `gtvision-<service>` (ex: `gtvision-postgres`)
- **Networks**: `gtvision-network`
- **Volumes**: `gtvision-<volume>` (ex: `gtvision-postgres-data`)

### Plugins
- **Container**: `plugin-<nome>` (ex: `plugin-lpr`)
- **Queue**: `plugin.<nome>.queue` (ex: `plugin.lpr.queue`)
- **Routing Key**: `<nome>.<action>.<entity>` (ex: `lpr.analyze.requested`)

---

## 📊 Tamanho Estimado

| Diretório | Arquivos | Linhas de Código |
|-----------|----------|------------------|
| `src/core/` | ~15 | ~1.500 |
| `src/modules/` | ~50 | ~5.000 |
| `src/api/` | ~20 | ~2.000 |
| `plugins/` | ~30 | ~3.000 |
| `tests/` | ~60 | ~6.000 |
| `docs/` | ~20 | ~10.000 (markdown) |
| **Total** | **~195** | **~17.500** |

---

## ✅ Checklist de Criação

### Fase 1: Estrutura Base
- [ ] Criar `src/core/` completo
- [ ] Criar `src/modules/` (estrutura vazia)
- [ ] Criar `src/api/` (estrutura vazia)
- [ ] Criar `plugins/_template/`
- [ ] Criar `docker/` com Dockerfiles
- [ ] Criar `tests/` (estrutura vazia)
- [ ] Criar `scripts/` básicos
- [ ] Criar `monitoring/` configs

### Fase 2: Configurações
- [ ] `docker-compose.yml` completo
- [ ] `.env.example` com todas as variáveis
- [ ] `pyproject.toml` com dependências
- [ ] `pytest.ini`, `mypy.ini`, `.flake8`
- [ ] `.gitignore`, `.dockerignore`

### Fase 3: Documentação
- [ ] Criar todos os arquivos em `docs/`
- [ ] README.md principal
- [ ] CONTRIBUTING.md
- [ ] LICENSE

---

**Última atualização**: 2025-01-16  
**Versão**: 1.0
