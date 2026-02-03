# Sistema de Mensageria

## Arquitetura

```
API (FastAPI)
    ↓ publish
Redis Streams
    ↓ consume
Workers (Threads)
```

## Canais

### 1. recording.start
**Publicado por**: API (POST /cameras/{id}/recording)  
**Consumido por**: RecordingWorker  
**Payload**:
```json
{
  "camera_id": "cam_123",
  "mode": "continuous",
  "duration": 3600
}
```

### 2. clip.create
**Publicado por**: API (POST /clips)  
**Consumido por**: ClipWorker  
**Payload**:
```json
{
  "clip_id": "clip_123",
  "camera_id": "cam_123",
  "start_time": "2025-01-16T10:00:00Z",
  "end_time": "2025-01-16T10:05:00Z"
}
```

## Como Usar

### Na API (Publicar)

```python
from src.core.infrastructure.message_broker import broker

# Publicar mensagem
broker.publish("recording.start", {
    "camera_id": "cam_123",
    "mode": "continuous"
})
```

### No Worker (Consumir)

```python
from src.core.infrastructure.message_broker import broker

def handle_message(data: dict):
    camera_id = data["camera_id"]
    # Processar...

# Consumir mensagens
broker.consume("recording.start", handle_message)
```

## Vantagens do Redis Streams

✅ **Simples**: Sem RabbitMQ/Celery  
✅ **Persistente**: Mensagens não se perdem  
✅ **Consumer Groups**: Múltiplos workers  
✅ **ACK**: Garante processamento  
✅ **Já temos Redis**: Sem dependência extra  

## Monitorar Filas

```bash
# Ver mensagens pendentes
redis-cli XPENDING recording.start workers

# Ver mensagens no canal
redis-cli XLEN recording.start

# Ver consumer groups
redis-cli XINFO GROUPS recording.start
```

## Escalar Workers

```yaml
# docker-compose.yml
worker:
  deploy:
    replicas: 3  # 3 workers processando em paralelo
```

## Alternativas Futuras

Se precisar de mais features:
- **Celery**: Tasks complexas, retry, scheduling
- **RabbitMQ**: Routing avançado, exchanges
- **Kafka**: High throughput, streaming

Mas para MVP, **Redis Streams é suficiente**! 🚀
