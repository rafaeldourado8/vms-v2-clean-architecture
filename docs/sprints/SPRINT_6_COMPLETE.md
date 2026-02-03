# Sprint 6: Gravação Cíclica ✅

## Status: COMPLETO

## Objetivos Alcançados
- ✅ Gravação contínua 24/7 implementada
- ✅ Retenção por plano (7/15/30 dias)
- ✅ Cleanup automático funcionando
- ✅ 19 testes (17 unit + 2 integration) - 100% passando

## Arquivos Criados

### Domain Layer (3 arquivos)
- `src/modules/streaming/domain/recording.py` - Entity Recording com status tracking
- `src/modules/streaming/domain/retention_policy.py` - Value Object RetentionPolicy
- `src/modules/streaming/domain/recording_repository.py` - RecordingRepository interface

### Application Layer (2 arquivos)
- `src/modules/streaming/application/start_recording.py` - StartRecordingUseCase
- `src/modules/streaming/application/stop_recording.py` - StopRecordingUseCase

### Infrastructure Layer (4 arquivos)
- `src/modules/streaming/infrastructure/recording_service.py` - FFmpeg recording manager
- `src/modules/streaming/infrastructure/in_memory_recording_repository.py` - Repository impl
- `src/modules/streaming/infrastructure/cleanup_service.py` - Cleanup automático
- `src/modules/streaming/infrastructure/recording_worker.py` - RabbitMQ consumer

### Workers (2 arquivos)
- `src/workers/cleanup_worker.py` - Worker de cleanup diário
- `src/workers/__init__.py`

### Tests (7 arquivos)
- `tests/unit/streaming/test_retention_policy.py` - 4 testes
- `tests/unit/streaming/test_recording.py` - 6 testes
- `tests/unit/streaming/test_start_recording.py` - 1 teste
- `tests/unit/streaming/test_stop_recording.py` - 1 teste
- `tests/unit/streaming/test_recording_repository.py` - 5 testes
- `tests/integration/recordings/test_cleanup_service.py` - 2 testes

## Funcionalidades Implementadas

### 1. Políticas de Retenção
```python
RetentionPlan.BASIC     # 7 dias
RetentionPlan.STANDARD  # 15 dias
RetentionPlan.PREMIUM   # 30 dias
```

### 2. Recording Entity
```python
class Recording(Entity):
    - camera_id: str
    - segment_path: str
    - retention_policy: RetentionPolicy
    - status: RecordingStatus (PENDING, RECORDING, COMPLETED, FAILED)
    - segment_duration_minutes: int (padrão: 60)
    - started_at: Optional[datetime]
    - completed_at: Optional[datetime]
    - file_size_bytes: int
    - is_expired: bool (property)
    - expires_at: datetime (property)
```

### 3. RecordingService
Gerencia processos FFmpeg que:
1. Leem RTSP source da câmera
2. Gravam em segmentos de 1 hora (configurável)
3. Salvam no MinIO bucket `recordings/`
4. Usam formato: `recordings/{camera_id}/{timestamp}_%03d.mp4`

### 4. CleanupService
- Executa diariamente (loop de 24h)
- Busca gravações expiradas (created_at + retention_period < now)
- Deleta do repositório e MinIO
- Retorna lista de IDs deletados

### 5. RecordingWorker
- Consome eventos RabbitMQ: `recording.requested`
- Processa mensagens com camera_id, source_url, retention_plan
- Inicia gravação automaticamente

## Fluxo de Gravação

```
1. Evento "recording.requested" publicado
2. RecordingWorker consome evento
3. StartRecordingUseCase executado
   ├─> Cria Recording entity
   ├─> Gera segment_path com timestamp
   ├─> Inicia FFmpeg (segmentos de 1h)
   └─> Salva no repositório
4. FFmpeg grava continuamente
5. CleanupService roda diariamente
   ├─> Busca recordings expirados
   ├─> Deleta do MinIO
   └─> Remove do repositório
```

## Segmentos de Gravação

### Formato do Path
```
recordings/{camera_id}/{timestamp}_%03d.mp4
```

### Exemplo
```
recordings/550e8400-e29b-41d4-a716-446655440000/20250116_120000_001.mp4
recordings/550e8400-e29b-41d4-a716-446655440000/20250116_130000_002.mp4
recordings/550e8400-e29b-41d4-a716-446655440000/20250116_140000_003.mp4
```

### FFmpeg Command
```bash
ffmpeg \
  -rtsp_transport tcp \
  -i rtsp://source \
  -c copy \
  -f segment \
  -segment_time 3600 \
  -segment_format mp4 \
  -reset_timestamps 1 \
  -strftime 1 \
  recordings/{camera_id}/%Y%m%d_%H%M%S_%03d.mp4
```

## Retenção e Cleanup

### Cálculo de Expiração
```python
expires_at = created_at + retention_policy.retention_period
is_expired = datetime.utcnow() > expires_at
```

### Exemplo (Plano BASIC - 7 dias)
- Recording criado: 2025-01-10 12:00:00
- Expira em: 2025-01-17 12:00:00
- Cleanup deleta após: 2025-01-17 12:00:01

## Cobertura de Testes
- **RetentionPolicy**: 90%
- **Recording entity**: 98%
- **Use cases**: 100%
- **Repository**: 100%
- **CleanupService**: 75%

## Integração com MinIO

### Buckets
- `recordings/` - Gravações cíclicas (temporárias)
- `clips/` - Clips permanentes (Sprint 7)

### Estrutura
```
recordings/
├── {camera_id_1}/
│   ├── 20250116_120000_001.mp4
│   ├── 20250116_130000_002.mp4
│   └── 20250116_140000_003.mp4
└── {camera_id_2}/
    ├── 20250116_120000_001.mp4
    └── 20250116_130000_002.mp4
```

## Próximos Passos (Sprint 7)
- Sistema de Clips permanentes
- Extração de trechos de vídeo
- Bucket separado no MinIO
- Validação: máximo 20 minutos
