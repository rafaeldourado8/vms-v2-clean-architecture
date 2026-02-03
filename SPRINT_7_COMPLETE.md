# Sprint 7: Sistema de Clips ✅

## Status: COMPLETO

## Objetivos Alcançados
- ✅ Clips permanentes implementados
- ✅ Extração de trechos de vídeo com FFmpeg
- ✅ Armazenamento separado (bucket clips/)
- ✅ 16 testes (15 unit + 1 integration) - 100% passando

## Arquivos Criados

### Domain Layer (3 arquivos)
- `src/modules/clips/domain/clip.py` - Entity Clip com validação de duração
- `src/modules/clips/domain/repository.py` - ClipRepository interface
- `src/modules/clips/domain/__init__.py`

### Application Layer (4 arquivos)
- `src/modules/clips/application/create_clip.py` - CreateClipUseCase
- `src/modules/clips/application/list_clips.py` - ListClipsUseCase
- `src/modules/clips/application/delete_clip.py` - DeleteClipUseCase
- `src/modules/clips/application/__init__.py`

### Infrastructure Layer (3 arquivos)
- `src/modules/clips/infrastructure/clip_extractor.py` - FFmpeg extraction service
- `src/modules/clips/infrastructure/in_memory_repository.py` - Repository impl
- `src/modules/clips/infrastructure/__init__.py`

### API Layer (1 arquivo)
- `src/api/fastapi_app/routes/clips.py` - 4 endpoints REST

### Tests (8 arquivos)
- `tests/unit/clips/test_clip.py` - 4 testes
- `tests/unit/clips/test_create_clip.py` - 2 testes
- `tests/unit/clips/test_list_clips.py` - 3 testes
- `tests/unit/clips/test_delete_clip.py` - 2 testes
- `tests/unit/clips/test_repository.py` - 4 testes
- `tests/integration/clips/test_clip_workflow.py` - 1 teste

## Endpoints Implementados

### 1. POST /api/clips/
Cria novo clip
```json
{
  "camera_id": "cam-123",
  "title": "Evento Importante",
  "start_time": "2025-01-16T12:00:00Z",
  "end_time": "2025-01-16T12:10:00Z",
  "source_recording_path": "recordings/cam-123/20250116_120000.mp4"
}
```

### 2. GET /api/clips/
Lista todos os clips (opcional: filtrar por camera_id)

### 3. GET /api/clips/{clip_id}
Obtém clip específico por ID

### 4. DELETE /api/clips/{clip_id}
Deleta clip (arquivo + registro)

## Funcionalidades Implementadas

### 1. Clip Entity
```python
class Clip(Entity):
    - camera_id: str
    - title: str
    - start_time: datetime
    - end_time: datetime
    - file_path: str
    - is_permanent: bool = True (sempre permanente)
    - duration_seconds: int
    - file_size_bytes: int
    
    MAX_DURATION_MINUTES = 20  # Validação
```

### 2. Validações
- ✅ Duração máxima: 20 minutos
- ✅ End time deve ser após start time
- ✅ Duração mínima: > 0 segundos

### 3. ClipExtractor
Gerencia extração com FFmpeg:
1. Lê source recording (gravação cíclica)
2. Extrai trecho específico (start_time → end_time)
3. Salva no bucket `clips/`
4. Retorna tamanho do arquivo

### 4. Armazenamento Separado

#### Estrutura MinIO
```
clips/
├── {camera_id_1}/
│   ├── 20250116_120000.mp4
│   ├── 20250116_130000.mp4
│   └── 20250116_140000.mp4
└── {camera_id_2}/
    ├── 20250116_120000.mp4
    └── 20250116_130000.mp4
```

#### Path Format
```
clips/{camera_id}/{timestamp}.mp4
```

### 5. FFmpeg Command
```bash
ffmpeg \
  -ss 0 \
  -i recordings/cam-123/20250116_120000.mp4 \
  -t 600 \
  -c copy \
  -f mp4 \
  clips/cam-123/20250116_120000.mp4
```

## Diferenças: Recordings vs Clips

| Aspecto | Recordings | Clips |
|---------|-----------|-------|
| **Permanência** | Temporários (7/15/30 dias) | Permanentes (nunca deletados) |
| **Bucket** | `recordings/` | `clips/` |
| **Duração** | Segmentos de 1 hora | Máximo 20 minutos |
| **Criação** | Automática (24/7) | Manual (usuário seleciona) |
| **Cleanup** | Sim (diário) | Não |
| **Propósito** | Gravação contínua | Eventos importantes |

## Fluxo de Criação de Clip

```
1. Usuário seleciona trecho de gravação
   ├─> start_time: 2025-01-16 12:00:00
   ├─> end_time: 2025-01-16 12:10:00
   └─> source: recordings/cam-123/20250116_120000.mp4

2. CreateClipUseCase valida duração
   └─> Máximo 20 minutos ✓

3. Clip entity criada
   ├─> Gera file_path: clips/cam-123/20250116_120000.mp4
   └─> is_permanent = True

4. ClipExtractor extrai trecho
   ├─> FFmpeg -ss 0 -t 600 -c copy
   └─> Upload para MinIO bucket clips/

5. Clip salvo no repositório
   └─> Disponível permanentemente
```

## Casos de Uso

### Criar Clip
- Valida duração (máx 20 min)
- Extrai trecho com FFmpeg
- Salva no bucket clips/
- Retorna informações do clip

### Listar Clips
- Lista todos ou filtra por camera_id
- Retorna: id, title, duration, file_size, created_at

### Deletar Clip
- Busca clip por ID
- Deleta arquivo do MinIO
- Remove do repositório

## Cobertura de Testes
- **Clip entity**: 100%
- **Use cases**: 100%
- **Repository**: 100%
- **ClipExtractor**: 54% (FFmpeg mockado)

## Integração com Sprint 8 (LPR)

Clips são a base para análise LPR:
```
1. Usuário cria clip (máx 20 min)
2. Solicita análise LPR
3. Plugin LPR processa clip
4. Resultados salvos e associados ao clip
```

## Próximos Passos (Sprint 8)
- Plugin LPR (análise sob demanda)
- Detector de placas (OpenCV + Tesseract)
- Consumer RabbitMQ para eventos de análise
- Otimização: 1 frame/segundo
