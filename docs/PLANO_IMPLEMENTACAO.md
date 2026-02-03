# 📋 Plano de Implementação - VMS v2 (Inspirado no Frigate)

## 🎯 Objetivo

Reconstruir o VMS do zero com arquitetura moderna orientada a eventos, sistema de plugins e inspiração no Frigate.

---

## 📊 Análise do Código Existente

### O que temos (pasta `vms/`)
- ✅ Infraestrutura configurada (Docker, PostgreSQL, RabbitMQ, Redis, MinIO, MediaMTX)
- ✅ 13 sprints completas (68% do projeto)
- ✅ Código DDD bem estruturado
- ✅ Testes com >90% cobertura
- ✅ Observabilidade (Prometheus, Grafana)
- ✅ Segurança (JWT, RBAC, LGPD)

### O que vamos aproveitar
- ✅ Configuração do MediaMTX
- ✅ Docker Compose
- ✅ Estrutura de banco de dados
- ✅ Conceitos de DDD e Clean Architecture
- ✅ Sistema de eventos (RabbitMQ)

### O que vamos mudar
- ❌ Arquitetura monolítica → Orientada a eventos
- ❌ Sem plugins → Sistema de plugins desacoplado
- ❌ URLs fixas → Smart URL Generator (Hikvision, Intelbras)
- ❌ Detecção integrada → Plugins independentes

---

## 🏗️ Nova Estrutura de Pastas

```
vms-v2/
├── src/
│   ├── core/                      # Núcleo do sistema
│   │   ├── domain/                # Domain primitives
│   │   │   ├── entity.py
│   │   │   ├── value_object.py
│   │   │   └── domain_event.py
│   │   ├── infra/                 # Infraestrutura compartilhada
│   │   │   ├── database.py
│   │   │   ├── cache.py
│   │   │   ├── message_broker.py
│   │   │   └── storage.py
│   │   └── events/                # Sistema de eventos
│   │       ├── event_bus.py
│   │       ├── event_dispatcher.py
│   │       └── event_store.py
│   │
│   ├── modules/                   # Módulos de negócio
│   │   ├── cameras/               # Gestão de câmeras
│   │   │   ├── domain/
│   │   │   │   ├── camera.py
│   │   │   │   ├── url_generator.py  # Smart URLs
│   │   │   │   └── protocols.py      # RTSP, RTMP, IP, P2P
│   │   │   ├── application/
│   │   │   │   ├── create_camera.py
│   │   │   │   ├── generate_url.py
│   │   │   │   └── connect_camera.py
│   │   │   └── infrastructure/
│   │   │       ├── repository.py
│   │   │       └── api.py (FastAPI)
│   │   │
│   │   ├── streaming/             # Streaming e gravação
│   │   │   ├── domain/
│   │   │   │   ├── stream.py
│   │   │   │   ├── recording.py
│   │   │   │   └── retention_policy.py
│   │   │   ├── application/
│   │   │   │   ├── start_stream.py
│   │   │   │   ├── start_recording.py
│   │   │   │   └── cleanup_recordings.py
│   │   │   └── infrastructure/
│   │   │       ├── mediamtx_client.py
│   │   │       ├── ffmpeg_service.py
│   │   │       └── recording_worker.py
│   │   │
│   │   ├── admin/                 # Django Admin
│   │   │   ├── models.py
│   │   │   ├── admin.py
│   │   │   ├── views.py
│   │   │   └── serializers.py
│   │   │
│   │   └── plugins/               # Sistema de plugins
│   │       ├── base/
│   │       │   ├── plugin_base.py
│   │       │   └── plugin_controller.py
│   │       ├── lpr/               # Plugin LPR
│   │       │   ├── plugin.py
│   │       │   ├── detector.py
│   │       │   └── config.py
│   │       ├── rekognition/       # Plugin AWS Rekognition
│   │       │   └── plugin.py
│   │       └── toten/             # Plugin Toten Escolar
│   │           └── plugin.py
│   │
│   ├── api/                       # APIs
│   │   ├── django_app/            # Django (CRUD/Admin)
│   │   │   ├── settings.py
│   │   │   ├── urls.py
│   │   │   └── wsgi.py
│   │   └── fastapi_app/           # FastAPI (Streaming)
│   │       ├── main.py
│   │       ├── routes/
│   │       └── middleware/
│   │
│   └── workers/                   # Background workers
│       ├── recording_worker.py
│       ├── cleanup_worker.py
│       └── event_dispatcher.py
│
├── plugins/                       # Plugins externos (deploy separado)
│   ├── lpr/
│   ├── rekognition/
│   └── toten/
│
├── docker/
│   ├── django/
│   ├── fastapi/
│   ├── workers/
│   └── plugins/
│
├── docs/
│   ├── NOVA_ARQUITETURA.md
│   ├── PLANO_IMPLEMENTACAO.md
│   └── FRIGATE_ANALYSIS.md
│
├── tests/
├── docker-compose.yml
├── mediamtx.yml
└── README.md
```

---

## 📅 Cronograma de Implementação

### **Fase 1: Fundação (3 dias)**

#### Dia 1: Estrutura Base
- [ ] Criar estrutura de pastas
- [ ] Configurar pyproject.toml
- [ ] Criar domain primitives (Entity, ValueObject, DomainEvent)
- [ ] Implementar EventBus básico

**Entregáveis**:
- Estrutura de pastas completa
- Domain primitives funcionando
- EventBus com testes

#### Dia 2: Infraestrutura
- [ ] Implementar MessageBroker (RabbitMQ)
- [ ] Configurar exchanges e queues
- [ ] Criar EventDispatcher
- [ ] Implementar Storage (MinIO)

**Entregáveis**:
- RabbitMQ configurado com exchanges
- EventDispatcher funcionando
- Storage integrado

#### Dia 3: Sistema de Plugins
- [ ] Criar PluginBase (interface)
- [ ] Implementar PluginController
- [ ] Sistema de registro de plugins
- [ ] Health check de plugins

**Entregáveis**:
- PluginBase e PluginController
- Sistema de registro funcionando
- Testes de health check

---

### **Fase 2: Módulo de Câmeras (5 dias)**

#### Dia 4: Smart URL Generator
- [ ] Implementar SmartURLGenerator
- [ ] Adicionar templates (Hikvision, Intelbras, Dahua)
- [ ] Suporte a RTSP, RTMP, HTTP
- [ ] Testes unitários

**Entregáveis**:
- SmartURLGenerator funcionando
- 3 marcas suportadas
- Testes com >90% cobertura

#### Dia 5: Domain Layer
- [ ] Criar Camera entity
- [ ] Criar Protocol value objects
- [ ] Criar CameraRepository interface
- [ ] Eventos de domínio (CameraCreated, CameraConnected)

**Entregáveis**:
- Camera entity completa
- Eventos de domínio
- Testes unitários

#### Dia 6: Application Layer
- [ ] CreateCameraUseCase
- [ ] GenerateURLUseCase
- [ ] ConnectCameraUseCase
- [ ] DTOs

**Entregáveis**:
- 3 use cases funcionando
- DTOs criados
- Testes unitários

#### Dia 7: Infrastructure Layer
- [ ] CameraRepositoryImpl (PostgreSQL)
- [ ] MediaMTX client
- [ ] FastAPI endpoints (CRUD)

**Entregáveis**:
- Repository PostgreSQL
- 5 endpoints REST
- Integração com MediaMTX

#### Dia 8: Integração e Testes
- [ ] Testes de integração
- [ ] Testes E2E (criar câmera → gerar URL → conectar)
- [ ] Documentação

**Entregáveis**:
- Testes E2E passando
- Documentação completa

---

### **Fase 3: Módulo de Streaming (5 dias)**

#### Dia 9: Domain Layer
- [ ] Stream entity
- [ ] Recording entity
- [ ] RetentionPolicy value object
- [ ] Eventos de domínio

**Entregáveis**:
- Entities e value objects
- Eventos de domínio
- Testes unitários

#### Dia 10: Recording Worker
- [ ] RecordingWorker (RabbitMQ consumer)
- [ ] FFmpeg integration
- [ ] Segmentação de vídeo (1 hora)
- [ ] Upload para MinIO

**Entregáveis**:
- RecordingWorker funcionando
- Gravação em segmentos
- Upload para S3

#### Dia 11: Cleanup Service
- [ ] CleanupService (cron)
- [ ] Lógica de retenção (7/15/30 dias)
- [ ] Deleção automática
- [ ] Logs e métricas

**Entregáveis**:
- CleanupService funcionando
- Retenção por plano
- Métricas Prometheus

#### Dia 12: Application Layer
- [ ] StartStreamUseCase
- [ ] StartRecordingUseCase
- [ ] SearchRecordingsUseCase
- [ ] StopRecordingUseCase

**Entregáveis**:
- 4 use cases funcionando
- Testes unitários

#### Dia 13: Infrastructure e Testes
- [ ] FastAPI endpoints
- [ ] Testes de integração
- [ ] Testes E2E (stream → gravação → cleanup)
- [ ] Documentação

**Entregáveis**:
- Endpoints REST
- Testes E2E passando
- Documentação completa

---

### **Fase 4: Primeiro Plugin (LPR) (3 dias)**

#### Dia 14: Plugin Base
- [ ] Implementar LPRPlugin
- [ ] Detector de placas (OpenCV + OCR)
- [ ] Consumer RabbitMQ
- [ ] Health check

**Entregáveis**:
- LPRPlugin funcionando
- Detector básico
- Consumer RabbitMQ

#### Dia 15: Integração
- [ ] Registrar plugin no PluginController
- [ ] Processar eventos de câmeras
- [ ] Publicar eventos de detecção
- [ ] Armazenar resultados

**Entregáveis**:
- Plugin integrado
- Eventos publicados
- Resultados armazenados

#### Dia 16: Testes e Otimização
- [ ] Testes unitários
- [ ] Testes de integração
- [ ] Otimização de performance
- [ ] Documentação

**Entregáveis**:
- Testes completos
- Performance otimizada
- Documentação

---

### **Fase 5: Django Admin (3 dias)**

#### Dia 17: Models e Admin
- [ ] Django models (Camera, Stream, Recording, Plugin)
- [ ] Django Admin customizado
- [ ] Filtros e buscas
- [ ] Actions customizadas

**Entregáveis**:
- Django Admin funcionando
- CRUD completo
- Filtros e buscas

#### Dia 18: Dashboard
- [ ] Dashboard de câmeras
- [ ] Dashboard de eventos
- [ ] Dashboard de plugins
- [ ] Métricas em tempo real

**Entregáveis**:
- 3 dashboards funcionando
- Métricas em tempo real

#### Dia 19: Integração
- [ ] Integração Django ↔ FastAPI
- [ ] Sincronização de dados
- [ ] Testes E2E
- [ ] Documentação

**Entregáveis**:
- Integração completa
- Testes E2E passando

---

### **Fase 6: Finalização (2 dias)**

#### Dia 20: Testes Completos
- [ ] Testes E2E completos
- [ ] Testes de carga
- [ ] Testes de resiliência
- [ ] Correção de bugs

**Entregáveis**:
- Todos os testes passando
- Sistema estável

#### Dia 21: Documentação e Deploy
- [ ] Documentação completa
- [ ] Guia de instalação
- [ ] Guia de desenvolvimento de plugins
- [ ] Docker Compose final

**Entregáveis**:
- Documentação completa
- Sistema pronto para produção

---

## 🔍 Análise do Frigate (O que aproveitar)

### 1. **Camera Management** (`frigate/camera/`)
```python
# Aproveitar:
- Gerenciamento de estado de câmeras
- Reconnection logic
- Health checks

# Adaptar:
- Usar RabbitMQ em vez de IPC
- Configuração via Django Admin
```

### 2. **Recording** (`frigate/record/`)
```python
# Aproveitar:
- Estratégia de segmentação
- Cleanup automático
- Retention policy

# Adaptar:
- Storage em MinIO (S3)
- Retenção por plano do usuário
```

### 3. **Events** (`frigate/events/`)
```python
# Aproveitar:
- Sistema de eventos
- Event store
- Cleanup de eventos antigos

# Adaptar:
- RabbitMQ como event bus
- Plugins consomem eventos
```

### 4. **Communication** (`frigate/comms/`)
```python
# Aproveitar:
- Dispatcher pattern
- Event routing

# Adaptar:
- RabbitMQ exchanges/queues
- Topic-based routing
```

### 5. **Detectors** (`frigate/detectors/`)
```python
# Aproveitar:
- Plugin architecture concept
- Detector interface

# Adaptar:
- Plugins desacoplados
- Deploy independente
- RabbitMQ communication
```

---

## 🎯 Métricas de Sucesso

### Funcionalidades
- [ ] Criar câmera via Django Admin
- [ ] Gerar URL automaticamente (Hikvision, Intelbras)
- [ ] Conectar câmera ao MediaMTX
- [ ] Streaming HLS funcionando
- [ ] Gravação cíclica (7/15/30 dias)
- [ ] Plugin LPR detectando placas
- [ ] Cleanup automático de gravações

### Performance
- [ ] Latência streaming < 2s
- [ ] Suportar 50+ câmeras simultâneas
- [ ] Gravação sem perda de frames
- [ ] Plugin LPR < 500ms por frame

### Qualidade
- [ ] Cobertura de testes > 85%
- [ ] Complexidade ciclomática < 10
- [ ] Zero vulnerabilidades críticas
- [ ] Documentação completa

---

## 🚀 Como Começar

### 1. Backup do código atual
```bash
cd d:\vms-system-hub
mkdir vms-backup
xcopy vms vms-backup /E /I
```

### 2. Criar novo projeto
```bash
mkdir vms-v2
cd vms-v2
```

### 3. Copiar configurações úteis
```bash
# Copiar do vms/ para vms-v2/
- docker-compose.yml (adaptar)
- mediamtx.yml
- .env.example
- pyproject.toml (adaptar)
```

### 4. Iniciar Fase 1
```bash
# Criar estrutura de pastas
mkdir -p src/core/domain
mkdir -p src/core/infra
mkdir -p src/core/events
mkdir -p src/modules/cameras
mkdir -p src/modules/streaming
mkdir -p src/modules/plugins
```

---

## 📝 Checklist de Implementação

### Fase 1: Fundação ✅
- [ ] Estrutura de pastas
- [ ] Domain primitives
- [ ] EventBus
- [ ] MessageBroker
- [ ] PluginBase
- [ ] PluginController

### Fase 2: Câmeras ✅
- [ ] SmartURLGenerator
- [ ] Camera entity
- [ ] Use cases
- [ ] Repository PostgreSQL
- [ ] FastAPI endpoints
- [ ] Testes E2E

### Fase 3: Streaming ✅
- [ ] Stream/Recording entities
- [ ] RecordingWorker
- [ ] CleanupService
- [ ] Use cases
- [ ] FastAPI endpoints
- [ ] Testes E2E

### Fase 4: Plugin LPR ✅
- [ ] LPRPlugin
- [ ] Detector
- [ ] Consumer RabbitMQ
- [ ] Integração
- [ ] Testes

### Fase 5: Django Admin ✅
- [ ] Models
- [ ] Admin customizado
- [ ] Dashboards
- [ ] Integração

### Fase 6: Finalização ✅
- [ ] Testes completos
- [ ] Documentação
- [ ] Deploy

---

## 🤔 Decisões Pendentes

1. **Usar código existente ou começar do zero?**
   - Recomendação: Começar do zero, aproveitar apenas configurações
   - Motivo: Arquitetura muito diferente

2. **Manter DDD ou simplificar?**
   - Recomendação: Manter DDD, mas simplificado
   - Motivo: Código limpo e testável

3. **Quantos plugins iniciais?**
   - Recomendação: Apenas LPR na primeira versão
   - Motivo: Validar arquitetura antes de escalar

4. **Deploy de plugins separado?**
   - Recomendação: Sim, containers separados
   - Motivo: Escalabilidade e isolamento

---

## 📞 Próximos Passos

1. **Revisar este plano** ✅
2. **Decidir: novo projeto ou refactor?**
3. **Iniciar Fase 1 (Fundação)**
4. **Implementar passo a passo**

---

**Última atualização**: 2025-01-16
**Versão**: 1.0
**Autor**: GT-Vision Team
