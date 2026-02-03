# 🎬 Sistema de Clips e Análise LPR Sob Demanda

## 📌 Conceito

O sistema possui dois tipos de armazenamento:

### 1. Gravações Cíclicas (Temporárias)
- Gravação contínua 24/7
- Retenção: 7, 15 ou 30 dias (conforme plano do usuário)
- Deletadas automaticamente após período
- Armazenadas em MinIO (S3)

### 2. Clips (Permanentes)
- Criados pelo usuário ao selecionar trecho de vídeo
- Armazenamento indefinido
- **NÃO são deletados** pelo cleanup automático
- Podem ter análise LPR aplicada

---

## 🔄 Fluxo de Uso

```
┌─────────────────────────────────────────────────────────────┐
│  1. Usuário visualiza timeline de gravações                 │
│     (últimos 7/15/30 dias conforme plano)                   │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│  2. Usuário identifica incidente                            │
│     Exemplo: 16/01/2025 10:05 - 10:25 (20 minutos)         │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│  3. Usuário cria CLIP do trecho                             │
│     POST /api/clips                                         │
│     {                                                       │
│       "camera_id": "cam01",                                 │
│       "start_time": "2025-01-16T10:05:00Z",                │
│       "end_time": "2025-01-16T10:25:00Z"                   │
│     }                                                       │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│  4. Sistema extrai trecho e salva permanentemente           │
│     - Busca gravação cíclica no MinIO                       │
│     - Extrai trecho com FFmpeg                              │
│     - Salva em bucket separado (clips/)                     │
│     - Retorna clip_id                                       │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│  5. Usuário solicita análise LPR                            │
│     POST /api/clips/{clip_id}/analyze/lpr                   │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│  6. Plugin LPR processa vídeo                               │
│     - Download do clip do MinIO                             │
│     - Processa frame a frame                                │
│     - Detecta placas                                        │
│     - Retorna lista de detecções                            │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│  7. Usuário visualiza resultados                            │
│     [                                                       │
│       {"plate": "ABC1D23", "time": "10:05:32", "conf": 0.95},│
│       {"plate": "XYZ9876", "time": "10:12:18", "conf": 0.89} │
│     ]                                                       │
└─────────────────────────────────────────────────────────────┘
```

---

## 🗂️ Estrutura de Armazenamento

### MinIO Buckets

```
gtvision-recordings/          # Gravações cíclicas (temporárias)
├── cam01/
│   └── 2025/
│       └── 01/
│           └── 16/
│               ├── 00.mp4    # 00:00 - 01:00
│               ├── 01.mp4    # 01:00 - 02:00
│               ├── 10.mp4    # 10:00 - 11:00 ← Contém incidente
│               └── ...
│
gtvision-clips/               # Clips permanentes
├── clip_abc123.mp4           # 10:05 - 10:25 (20 min)
├── clip_def456.mp4
└── ...
```

### PostgreSQL Tables

```sql
-- Gravações cíclicas
CREATE TABLE recordings (
    id UUID PRIMARY KEY,
    camera_id UUID NOT NULL,
    start_time TIMESTAMP NOT NULL,
    end_time TIMESTAMP NOT NULL,
    file_path TEXT NOT NULL,
    file_size BIGINT,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Clips permanentes
CREATE TABLE clips (
    id UUID PRIMARY KEY,
    camera_id UUID NOT NULL,
    recording_id UUID REFERENCES recordings(id),
    start_time TIMESTAMP NOT NULL,
    end_time TIMESTAMP NOT NULL,
    duration_seconds INT NOT NULL,
    file_path TEXT NOT NULL,
    file_size BIGINT,
    created_by UUID NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    is_permanent BOOLEAN DEFAULT TRUE  -- Nunca deletado
);

-- Análises LPR
CREATE TABLE lpr_analyses (
    id UUID PRIMARY KEY,
    clip_id UUID REFERENCES clips(id),
    status VARCHAR(20) NOT NULL,  -- pending, processing, completed, failed
    detections JSONB,  -- [{plate, timestamp, confidence}]
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW()
);
```

---

## 💻 Implementação

### 1. Criar Clip

```python
# src/modules/clips/application/create_clip.py
from dataclasses import dataclass
from datetime import datetime

@dataclass
class CreateClipDTO:
    camera_id: str
    start_time: datetime
    end_time: datetime
    user_id: str

class CreateClipUseCase:
    def __init__(
        self,
        clip_repo: ClipRepository,
        recording_repo: RecordingRepository,
        storage: StorageService,
        ffmpeg: FFmpegService
    ):
        self.clip_repo = clip_repo
        self.recording_repo = recording_repo
        self.storage = storage
        self.ffmpeg = ffmpeg
    
    async def execute(self, dto: CreateClipDTO) -> Clip:
        # 1. Busca gravação cíclica que contém o trecho
        recording = await self.recording_repo.find_by_time_range(
            camera_id=dto.camera_id,
            start_time=dto.start_time,
            end_time=dto.end_time
        )
        
        if not recording:
            raise RecordingNotFoundError("Gravação não encontrada")
        
        # 2. Download da gravação do MinIO
        temp_path = await self.storage.download(recording.file_path)
        
        # 3. Extrai trecho com FFmpeg
        clip_path = f"clips/clip_{uuid.uuid4()}.mp4"
        await self.ffmpeg.extract_segment(
            input_path=temp_path,
            output_path=clip_path,
            start_time=dto.start_time,
            end_time=dto.end_time
        )
        
        # 4. Upload do clip para bucket permanente
        await self.storage.upload(clip_path, bucket="gtvision-clips")
        
        # 5. Salva no banco
        clip = Clip(
            id=str(uuid.uuid4()),
            camera_id=dto.camera_id,
            recording_id=recording.id,
            start_time=dto.start_time,
            end_time=dto.end_time,
            file_path=clip_path,
            created_by=dto.user_id,
            is_permanent=True
        )
        
        await self.clip_repo.save(clip)
        
        return clip
```

### 2. Solicitar Análise LPR

```python
# src/modules/clips/application/analyze_clip_lpr.py
class AnalyzeClipLPRUseCase:
    def __init__(
        self,
        clip_repo: ClipRepository,
        analysis_repo: LPRAnalysisRepository,
        event_bus: EventBus
    ):
        self.clip_repo = clip_repo
        self.analysis_repo = analysis_repo
        self.event_bus = event_bus
    
    async def execute(self, clip_id: str) -> LPRAnalysis:
        # 1. Busca clip
        clip = await self.clip_repo.find_by_id(clip_id)
        if not clip:
            raise ClipNotFoundError()
        
        # 2. Valida duração (máximo 20 minutos)
        duration = (clip.end_time - clip.start_time).seconds
        if duration > 1200:  # 20 minutos
            raise InvalidDurationError("Máximo 20 minutos")
        
        # 3. Cria registro de análise
        analysis = LPRAnalysis(
            id=str(uuid.uuid4()),
            clip_id=clip_id,
            status="pending"
        )
        await self.analysis_repo.save(analysis)
        
        # 4. Publica evento para Plugin LPR
        await self.event_bus.publish({
            "event_type": "lpr.analyze.requested",
            "analysis_id": analysis.id,
            "clip_id": clip_id,
            "camera_id": clip.camera_id,
            "start_time": clip.start_time.isoformat(),
            "end_time": clip.end_time.isoformat(),
            "recording_path": clip.file_path
        })
        
        return analysis
```

### 3. Plugin LPR (Consumer)

```python
# plugins/lpr/plugin.py
class LPRPlugin(PluginBase):
    def get_routing_keys(self) -> list[str]:
        return ["lpr.analyze.requested"]
    
    async def process_event(self, event: Dict) -> Dict:
        analysis_id = event["analysis_id"]
        
        # 1. Atualiza status
        await self.update_status(analysis_id, "processing")
        
        try:
            # 2. Download do clip
            video_path = await self.storage.download(event["recording_path"])
            
            # 3. Processa vídeo
            detections = []
            cap = cv2.VideoCapture(video_path)
            fps = cap.get(cv2.CAP_PROP_FPS)
            frame_count = 0
            
            while cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Processa 1 frame por segundo (otimização)
                if frame_count % int(fps) == 0:
                    plate, confidence = self.detect_plate(frame)
                    
                    if confidence > 0.8:
                        timestamp = frame_count / fps
                        detections.append({
                            "plate": plate,
                            "timestamp": str(timedelta(seconds=int(timestamp))),
                            "confidence": confidence,
                            "frame": frame_count
                        })
                
                frame_count += 1
            
            cap.release()
            
            # 4. Salva resultados
            await self.update_analysis(analysis_id, {
                "status": "completed",
                "detections": detections,
                "completed_at": datetime.now()
            })
            
            return {
                "event_type": "lpr.analysis.completed",
                "analysis_id": analysis_id,
                "detections_count": len(detections)
            }
            
        except Exception as e:
            await self.update_status(analysis_id, "failed")
            raise
```

### 4. FastAPI Endpoints

```python
# src/api/fastapi_app/routes/clips.py
from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/clips", tags=["clips"])

@router.post("/")
async def create_clip(dto: CreateClipDTO):
    """Cria clip de trecho de vídeo"""
    use_case = CreateClipUseCase(...)
    clip = await use_case.execute(dto)
    return {"clip_id": clip.id, "file_path": clip.file_path}

@router.post("/{clip_id}/analyze/lpr")
async def analyze_lpr(clip_id: str):
    """Solicita análise LPR do clip"""
    use_case = AnalyzeClipLPRUseCase(...)
    analysis = await use_case.execute(clip_id)
    return {"analysis_id": analysis.id, "status": analysis.status}

@router.get("/{clip_id}/analyze/lpr/{analysis_id}")
async def get_lpr_results(clip_id: str, analysis_id: str):
    """Retorna resultados da análise LPR"""
    analysis = await analysis_repo.find_by_id(analysis_id)
    
    if not analysis:
        raise HTTPException(404, "Análise não encontrada")
    
    return {
        "status": analysis.status,
        "detections": analysis.detections,
        "completed_at": analysis.completed_at
    }
```

---

## ⚡ Otimizações

### 1. Processamento Paralelo
- Processar apenas 1 frame por segundo (não todos os frames)
- Reduz tempo de processamento em 30x (30 fps → 1 fps)

### 2. Cache de Clips
- Clips recém-criados ficam em cache (Redis)
- Evita download do MinIO para análises subsequentes

### 3. Fila de Prioridade
- Análises LPR em fila RabbitMQ
- Prioridade: clips menores primeiro

### 4. Timeout
- Análise com timeout de 5 minutos
- Se exceder, marca como "failed" e permite retry

---

## 📊 Métricas

```python
# Prometheus metrics
lpr_analyses_total = Counter("lpr_analyses_total", "Total de análises LPR")
lpr_analyses_duration = Histogram("lpr_analyses_duration", "Duração da análise")
lpr_detections_total = Counter("lpr_detections_total", "Total de placas detectadas")
```

---

## 🧪 Exemplo de Uso (Frontend)

```javascript
// 1. Criar clip
const clip = await fetch('/api/clips', {
  method: 'POST',
  body: JSON.stringify({
    camera_id: 'cam01',
    start_time: '2025-01-16T10:05:00Z',
    end_time: '2025-01-16T10:25:00Z'
  })
}).then(r => r.json());

// 2. Solicitar análise LPR
const analysis = await fetch(`/api/clips/${clip.clip_id}/analyze/lpr`, {
  method: 'POST'
}).then(r => r.json());

// 3. Polling de resultados
const checkResults = async () => {
  const result = await fetch(
    `/api/clips/${clip.clip_id}/analyze/lpr/${analysis.analysis_id}`
  ).then(r => r.json());
  
  if (result.status === 'completed') {
    console.log('Placas detectadas:', result.detections);
    // [
    //   {plate: "ABC1D23", timestamp: "00:00:32", confidence: 0.95},
    //   {plate: "XYZ9876", timestamp: "00:07:18", confidence: 0.89}
    // ]
  } else if (result.status === 'processing') {
    setTimeout(checkResults, 2000); // Check a cada 2s
  }
};

checkResults();
```

---

## ✅ Checklist de Implementação

### Fase 1: Sistema de Clips
- [ ] Clip entity
- [ ] CreateClipUseCase
- [ ] ClipRepository (PostgreSQL)
- [ ] FFmpeg extract segment
- [ ] Armazenamento permanente (MinIO)
- [ ] Endpoint POST /clips

### Fase 2: Análise LPR
- [ ] LPRAnalysis entity
- [ ] AnalyzeClipLPRUseCase
- [ ] LPRAnalysisRepository
- [ ] Evento lpr.analyze.requested
- [ ] Endpoint POST /clips/{id}/analyze/lpr
- [ ] Endpoint GET /clips/{id}/analyze/lpr/{analysis_id}

### Fase 3: Plugin LPR
- [ ] LPRPlugin consumer
- [ ] Detector de placas (OpenCV + OCR)
- [ ] Processamento de vídeo
- [ ] Atualização de status
- [ ] Health check

### Fase 4: Testes
- [ ] Testes unitários (use cases)
- [ ] Testes de integração (endpoints)
- [ ] Teste E2E (criar clip → analisar → resultados)
- [ ] Teste de performance (20 minutos de vídeo)

---

**Última atualização**: 2025-01-16
**Versão**: 1.0
**Autor**: GT-Vision Team
