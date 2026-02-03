# Sprint 5: Streaming + MediaMTX ✅

## Status: COMPLETO

## Objetivos Alcançados
- ✅ Módulo de streaming implementado
- ✅ Integração completa com MediaMTX
- ✅ Endpoints FastAPI funcionando
- ✅ 15 testes (13 unit + 1 E2E) - 100% passando

## Arquivos Criados

### Domain Layer (3 arquivos)
- `src/modules/streaming/domain/stream.py` - Entity Stream com status tracking
- `src/modules/streaming/domain/repository.py` - StreamRepository interface
- `src/modules/streaming/domain/__init__.py`

### Application Layer (4 arquivos)
- `src/modules/streaming/application/start_stream.py` - StartStreamUseCase
- `src/modules/streaming/application/stop_stream.py` - StopStreamUseCase
- `src/modules/streaming/application/get_stream_urls.py` - GetStreamURLsUseCase
- `src/modules/streaming/application/__init__.py`

### Infrastructure Layer (3 arquivos)
- `src/modules/streaming/infrastructure/ffmpeg_service.py` - FFmpeg process manager
- `src/modules/streaming/infrastructure/in_memory_repository.py` - Repository implementation
- `src/modules/streaming/infrastructure/__init__.py`

### API Layer (1 arquivo)
- `src/api/fastapi_app/routes/streaming.py` - 5 endpoints REST

### Tests (6 arquivos)
- `tests/unit/streaming/test_stream.py` - 4 testes
- `tests/unit/streaming/test_start_stream.py` - 2 testes
- `tests/unit/streaming/test_stop_stream.py` - 2 testes
- `tests/unit/streaming/test_get_stream_urls.py` - 2 testes
- `tests/unit/streaming/test_repository.py` - 4 testes
- `tests/e2e/test_camera_to_stream.py` - 1 teste E2E completo

## Endpoints Implementados

### 1. POST /api/streams/start
Inicia stream de uma câmera
```json
{
  "camera_id": "550e8400-e29b-41d4-a716-446655440000",
  "rtsp_source_url": "rtsp://admin:senha@192.168.1.100:554/stream"
}
```

### 2. POST /api/streams/stop/{camera_id}
Para stream de uma câmera

### 3. GET /api/streams/{camera_id}/urls
Obtém URLs do stream (HLS, WebRTC, RTSP)

### 4. GET /api/streams/{camera_id}/status
Obtém status do stream

### 5. GET /api/streams/
Lista todos os streams

## Arquitetura

### Stream Entity
```python
class Stream(Entity):
    - camera_id: str
    - rtsp_source_url: str
    - status: StreamStatus (STOPPED, STARTING, RUNNING, ERROR)
    - started_at: Optional[datetime]
    - stopped_at: Optional[datetime]
    - error_message: Optional[str]
```

### FFmpegService
Gerencia processos FFmpeg que:
1. Leem RTSP source da câmera
2. Publicam no MediaMTX usando `camera_id` como path
3. MediaMTX cria path dinamicamente (sem API call)

### URLs Geradas
- **HLS**: `http://localhost:8888/{camera_id}/index.m3u8`
- **WebRTC**: `http://localhost:8889/{camera_id}`
- **RTSP**: `rtsp://localhost:8554/{camera_id}`

## Fluxo E2E Testado

```
1. Criar câmera (Camera entity)
2. Gerar URL RTSP (SmartURLGenerator)
3. Iniciar stream (StartStreamUseCase)
   └─> FFmpeg publica no MediaMTX
4. Obter URLs (GetStreamURLsUseCase)
   └─> HLS, WebRTC, RTSP
5. Parar stream (StopStreamUseCase)
   └─> FFmpeg termina processo
```

## Cobertura de Testes
- **Stream entity**: 100%
- **Use cases**: 100%
- **Repository**: 100%
- **FFmpegService**: 32% (processos assíncronos mockados)

## Próximos Passos (Sprint 6)
- Gravação cíclica 24/7
- Retenção por plano (7/15/30 dias)
- Integração com MinIO
- Cleanup automático
