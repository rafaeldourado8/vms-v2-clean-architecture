# 📊 Diagramas do Sistema VMS v2

## 1. Arquitetura Geral

```mermaid
graph TB
    subgraph "Frontend Layer"
        UI[React/Vue UI]
        Player[Video Player<br/>HLS/WebRTC]
    end
    
    subgraph "API Gateway"
        Nginx[Nginx<br/>Reverse Proxy]
    end
    
    subgraph "Hub Core (Imutável)"
        Django[Django<br/>CRUD/Admin<br/>:8000]
        FastAPI[FastAPI<br/>Streaming/Async<br/>:8001]
        EventBus[RabbitMQ<br/>Event Bus]
        Registry[Plugin Registry<br/>Auto-discovery]
    end
    
    subgraph "Plugins (Isolados)"
        LPR[Plugin LPR<br/>Análise sob demanda]
        Rekog[Plugin Rekognition<br/>AWS Face Detection]
        Toten[Plugin Toten<br/>Controle Escolar]
    end
    
    subgraph "Data Layer"
        PG[(PostgreSQL<br/>Metadados)]
        Redis[(Redis<br/>Cache/Sessions)]
        MinIO[(MinIO S3<br/>Gravações/Clips)]
        MediaMTX[MediaMTX<br/>RTSP/HLS/WebRTC]
    end
    
    subgraph "Observability"
        Prometheus[Prometheus<br/>Métricas]
        Grafana[Grafana<br/>Dashboards]
    end
    
    UI --> Nginx
    Player --> Nginx
    Nginx --> Django
    Nginx --> FastAPI
    Nginx --> MediaMTX
    
    Django --> PG
    Django --> Redis
    
    FastAPI --> EventBus
    FastAPI --> PG
    FastAPI --> MinIO
    FastAPI --> MediaMTX
    
    EventBus --> LPR
    EventBus --> Rekog
    EventBus --> Toten
    
    LPR --> MinIO
    Rekog --> MinIO
    Toten --> PG
    
    FastAPI --> Prometheus
    Prometheus --> Grafana
    
    Registry -.-> LPR
    Registry -.-> Rekog
    Registry -.-> Toten
```

---

## 2. Fluxo de Eventos (Event-Driven)

```mermaid
sequenceDiagram
    participant User
    participant FastAPI
    participant RabbitMQ
    participant PluginLPR
    participant MinIO
    participant PostgreSQL
    
    User->>FastAPI: POST /clips (criar clip)
    FastAPI->>MinIO: Download gravação cíclica
    FastAPI->>MinIO: Upload clip permanente
    FastAPI->>PostgreSQL: Salvar clip
    FastAPI-->>User: clip_id
    
    User->>FastAPI: POST /clips/{id}/analyze/lpr
    FastAPI->>PostgreSQL: Criar análise (status: pending)
    FastAPI->>RabbitMQ: Publish "lpr.analyze.requested"
    FastAPI-->>User: analysis_id
    
    RabbitMQ->>PluginLPR: Consume evento
    PluginLPR->>MinIO: Download clip
    PluginLPR->>PluginLPR: Processar vídeo<br/>(1 frame/seg)
    PluginLPR->>PostgreSQL: Update análise (status: completed)
    PluginLPR->>RabbitMQ: Publish "lpr.analysis.completed"
    
    User->>FastAPI: GET /clips/{id}/analyze/lpr/{analysis_id}
    FastAPI->>PostgreSQL: Buscar resultados
    FastAPI-->>User: detections[]
```

---

## 3. Arquitetura Hub-Plugin

```mermaid
graph LR
    subgraph "Hub (Nunca Muda)"
        Core[Core<br/>Event Bus<br/>Plugin SDK<br/>Registry]
    end
    
    subgraph "Plugin Ecosystem"
        P1[Plugin 1<br/>Auto-register]
        P2[Plugin 2<br/>Auto-register]
        P3[Plugin 3<br/>Auto-register]
        PN[Plugin N<br/>Auto-register]
    end
    
    Core -->|Events| P1
    Core -->|Events| P2
    Core -->|Events| P3
    Core -->|Events| PN
    
    P1 -.->|Register| Core
    P2 -.->|Register| Core
    P3 -.->|Register| Core
    PN -.->|Register| Core
    
    style Core fill:#90EE90
    style P1 fill:#87CEEB
    style P2 fill:#87CEEB
    style P3 fill:#87CEEB
    style PN fill:#87CEEB
```

---

## 4. Ciclo de Vida de Plugin

```mermaid
stateDiagram-v2
    [*] --> Created: docker-compose up
    Created --> Connecting: SDK.connect()
    Connecting --> Registering: Connect RabbitMQ
    Registering --> Active: SDK.register()
    Active --> Processing: Consume events
    Processing --> Active: Publish results
    Active --> Unhealthy: Health check fail
    Unhealthy --> Active: Recover
    Active --> Stopped: docker-compose down
    Stopped --> [*]
```

---

## 5. Fluxo de Gravação Cíclica

```mermaid
graph TB
    Camera[Câmera IP<br/>RTSP/RTMP]
    
    subgraph "Streaming Service"
        MediaMTX[MediaMTX<br/>Ingestão]
        RecordWorker[Recording Worker<br/>RabbitMQ Consumer]
    end
    
    subgraph "Storage"
        MinIO[(MinIO S3<br/>Gravações Cíclicas)]
    end
    
    subgraph "Cleanup Service"
        Cron[Cron Job<br/>Diário 03:00]
        CleanupLogic{Retention<br/>7/15/30 dias?}
    end
    
    Camera -->|RTSP| MediaMTX
    MediaMTX -->|Stream| RecordWorker
    RecordWorker -->|Segmentos 1h| MinIO
    
    Cron --> CleanupLogic
    CleanupLogic -->|Delete old| MinIO
    CleanupLogic -->|Keep recent| MinIO
```

---

## 6. Sistema de Clips (Permanentes)

```mermaid
graph TB
    User[Usuário]
    
    subgraph "Timeline UI"
        Timeline[Timeline<br/>Últimos 7/15/30 dias]
        SelectRange[Selecionar Trecho<br/>Máx 20 min]
    end
    
    subgraph "Clip Service"
        CreateClip[Create Clip UseCase]
        FFmpeg[FFmpeg<br/>Extract Segment]
    end
    
    subgraph "Storage"
        CyclicBucket[(Bucket: recordings<br/>Temporário)]
        ClipBucket[(Bucket: clips<br/>Permanente)]
    end
    
    User --> Timeline
    Timeline --> SelectRange
    SelectRange --> CreateClip
    CreateClip --> CyclicBucket
    CyclicBucket --> FFmpeg
    FFmpeg --> ClipBucket
    
    style ClipBucket fill:#90EE90
    style CyclicBucket fill:#FFB6C1
```

---

## 7. Análise LPR (Sob Demanda)

```mermaid
graph TB
    User[Usuário]
    Clip[Clip Criado<br/>20 minutos]
    
    subgraph "FastAPI"
        Endpoint[POST /clips/{id}/analyze/lpr]
        CreateAnalysis[Criar Análise<br/>status: pending]
    end
    
    subgraph "RabbitMQ"
        Event[lpr.analyze.requested]
    end
    
    subgraph "Plugin LPR"
        Consumer[Consumer]
        Download[Download Clip<br/>do MinIO]
        Process[Processar Vídeo<br/>1 frame/segundo]
        Detect[Detectar Placas<br/>OpenCV + OCR]
        Save[Salvar Resultados<br/>PostgreSQL]
    end
    
    User --> Clip
    Clip --> Endpoint
    Endpoint --> CreateAnalysis
    CreateAnalysis --> Event
    Event --> Consumer
    Consumer --> Download
    Download --> Process
    Process --> Detect
    Detect --> Save
    Save -.->|Notify| User
```

---

## 8. Smart URL Generator

```mermaid
graph LR
    Input[Entrada:<br/>IP, Marca, Modelo<br/>User, Pass]
    
    subgraph "Smart URL Generator"
        Templates[Templates<br/>Hikvision<br/>Intelbras<br/>Dahua]
        Generate[Gerar URLs]
    end
    
    Output[Saída:<br/>rtsp_main<br/>rtsp_sub<br/>rtmp]
    
    Input --> Templates
    Templates --> Generate
    Generate --> Output
    
    Output --> MediaMTX[MediaMTX<br/>Conectar Câmera]
```

---

## 9. Estrutura de Módulos (DDD)

```mermaid
graph TB
    subgraph "Core (Shared Kernel)"
        Domain[Domain<br/>Entity, ValueObject<br/>DomainEvent]
        Infra[Infrastructure<br/>Database, Cache<br/>MessageBroker]
        Events[Events<br/>EventBus<br/>EventDispatcher]
        Plugins[Plugins<br/>PluginSDK<br/>PluginRegistry]
    end
    
    subgraph "Modules"
        Cameras[Cameras<br/>Smart URLs<br/>Protocols]
        Streaming[Streaming<br/>Recording<br/>Retention]
        Clips[Clips<br/>Permanent Storage<br/>Analysis]
        Admin[Admin<br/>Django Models<br/>REST API]
    end
    
    Cameras --> Domain
    Streaming --> Domain
    Clips --> Domain
    Admin --> Domain
    
    Cameras --> Infra
    Streaming --> Infra
    Clips --> Infra
    
    Streaming --> Events
    Clips --> Events
```

---

## 10. Deploy Architecture

```mermaid
graph TB
    subgraph "Docker Compose"
        subgraph "Infrastructure"
            PG[PostgreSQL<br/>:5432]
            Redis[Redis<br/>:6379]
            RabbitMQ[RabbitMQ<br/>:5672, :15672]
            MinIO[MinIO<br/>:9000, :9001]
            MediaMTX[MediaMTX<br/>:8554, :1935, :8888]
        end
        
        subgraph "Hub Services"
            Django[Django<br/>:8000]
            FastAPI[FastAPI<br/>:8001]
            Nginx[Nginx<br/>:80, :443]
        end
        
        subgraph "Plugins"
            PLPR[plugin-lpr]
            PRekog[plugin-rekognition]
            PToten[plugin-toten]
        end
        
        subgraph "Monitoring"
            Prometheus[Prometheus<br/>:9090]
            Grafana[Grafana<br/>:3000]
        end
    end
    
    Django --> PG
    Django --> Redis
    FastAPI --> PG
    FastAPI --> RabbitMQ
    FastAPI --> MinIO
    FastAPI --> MediaMTX
    
    RabbitMQ --> PLPR
    RabbitMQ --> PRekog
    RabbitMQ --> PToten
    
    FastAPI --> Prometheus
    Prometheus --> Grafana
    
    Nginx --> Django
    Nginx --> FastAPI
    Nginx --> MediaMTX
```

---

## 11. Fluxo Completo: Criar Câmera → Stream → Gravar

```mermaid
sequenceDiagram
    participant Admin as Django Admin
    participant FastAPI
    participant URLGen as Smart URL Generator
    participant MediaMTX
    participant RecordWorker
    participant MinIO
    
    Admin->>FastAPI: POST /cameras<br/>{ip, marca, modelo, user, pass}
    FastAPI->>URLGen: Generate URLs
    URLGen-->>FastAPI: rtsp_main, rtsp_sub, rtmp
    FastAPI->>MediaMTX: Create path via API
    MediaMTX->>MediaMTX: Connect to camera
    FastAPI-->>Admin: camera_id, urls
    
    MediaMTX->>RecordWorker: Stream available
    RecordWorker->>RecordWorker: Start recording<br/>(segmentos 1h)
    loop Every hour
        RecordWorker->>MinIO: Upload segment
    end
    
    Note over MinIO: Retention: 7/15/30 dias<br/>Cleanup automático
```

---

## 12. Fluxo Completo: Incidente → Clip → LPR

```mermaid
sequenceDiagram
    participant User
    participant UI as Timeline UI
    participant FastAPI
    participant MinIO
    participant RabbitMQ
    participant PluginLPR
    
    User->>UI: Visualiza timeline
    UI->>FastAPI: GET /recordings?camera_id=cam01
    FastAPI-->>UI: Lista gravações (7/15/30 dias)
    
    User->>UI: Seleciona trecho<br/>10:05 - 10:25 (20 min)
    UI->>FastAPI: POST /clips<br/>{start, end}
    FastAPI->>MinIO: Download gravação cíclica
    FastAPI->>MinIO: Upload clip permanente
    FastAPI-->>UI: clip_id
    
    User->>UI: Solicita análise LPR
    UI->>FastAPI: POST /clips/{id}/analyze/lpr
    FastAPI->>RabbitMQ: Publish evento
    FastAPI-->>UI: analysis_id (pending)
    
    RabbitMQ->>PluginLPR: Consume evento
    PluginLPR->>MinIO: Download clip
    PluginLPR->>PluginLPR: Processar<br/>(1 frame/seg)
    PluginLPR->>PluginLPR: Detectar placas
    PluginLPR->>FastAPI: Update status (completed)
    
    UI->>FastAPI: GET /clips/{id}/analyze/lpr/{analysis_id}
    FastAPI-->>UI: detections[]<br/>[{plate, timestamp, confidence}]
```

---

## 13. Protocolos de Câmeras Suportados

```mermaid
graph TB
    Camera[Câmera IP]
    
    subgraph "Protocolos"
        RTSP[RTSP<br/>Real-Time Streaming<br/>TCP/UDP]
        RTMP[RTMP<br/>Real-Time Messaging<br/>TCP]
        HTTP[HTTP/ONVIF<br/>Discovery<br/>SOAP]
        P2P[P2P<br/>Cloud Próprio<br/>SDK Fabricante]
    end
    
    subgraph "MediaMTX"
        Ingest[Ingestão]
        HLS[HLS Output]
        WebRTC[WebRTC Output]
    end
    
    Camera --> RTSP
    Camera --> RTMP
    Camera --> HTTP
    Camera --> P2P
    
    RTSP --> Ingest
    RTMP --> Ingest
    HTTP --> Ingest
    P2P --> Ingest
    
    Ingest --> HLS
    Ingest --> WebRTC
```

---

## 14. Retenção de Dados

```mermaid
graph TB
    subgraph "Gravações Cíclicas (Temporárias)"
        R7[Plano Basic<br/>7 dias]
        R15[Plano Standard<br/>15 dias]
        R30[Plano Premium<br/>30 dias]
    end
    
    subgraph "Clips (Permanentes)"
        Clip[Clips criados<br/>pelo usuário<br/>∞ dias]
    end
    
    subgraph "Cleanup Service"
        Cron[Cron Diário<br/>03:00 AM]
    end
    
    R7 -->|Delete após 7d| Cron
    R15 -->|Delete após 15d| Cron
    R30 -->|Delete após 30d| Cron
    
    Clip -.->|Nunca deletado| Cron
    
    style Clip fill:#90EE90
    style R7 fill:#FFB6C1
    style R15 fill:#FFB6C1
    style R30 fill:#FFB6C1
```

---

**Última atualização**: 2025-01-16  
**Versão**: 1.0
