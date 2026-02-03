# API Reference

Base URL: `http://localhost:8000`

## Autenticação

### POST /auth/login

Autentica usuário e retorna tokens JWT.

**Request:**
```json
{
  "username": "admin",
  "password": "senha123"
}
```

**Response:**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

### POST /auth/refresh

Renova access token usando refresh token.

**Headers:**
```
Authorization: Bearer <refresh_token>
```

**Response:**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

## Câmeras

### GET /cameras

Lista todas as câmeras.

**Query Params:**
- `skip` (int): Offset (default: 0)
- `limit` (int): Limit (default: 100)
- `status` (str): Filtrar por status (active, inactive, error)

**Response:**
```json
{
  "items": [
    {
      "id": "cam_123",
      "name": "Câmera Entrada",
      "rtsp_url": "rtsp://192.168.1.100:554/stream",
      "status": "active",
      "group_id": "group_1",
      "created_at": "2025-01-16T10:00:00Z",
      "updated_at": "2025-01-16T10:00:00Z"
    }
  ],
  "total": 1,
  "skip": 0,
  "limit": 100
}
```

### POST /cameras

Cria uma nova câmera.

**Request:**
```json
{
  "name": "Câmera Entrada",
  "rtsp_url": "rtsp://192.168.1.100:554/stream",
  "group_id": "group_1",
  "username": "admin",
  "password": "senha123"
}
```

**Response:**
```json
{
  "id": "cam_123",
  "name": "Câmera Entrada",
  "rtsp_url": "rtsp://192.168.1.100:554/stream",
  "status": "inactive",
  "group_id": "group_1",
  "created_at": "2025-01-16T10:00:00Z"
}
```

### GET /cameras/{id}

Busca câmera por ID.

**Response:**
```json
{
  "id": "cam_123",
  "name": "Câmera Entrada",
  "rtsp_url": "rtsp://192.168.1.100:554/stream",
  "status": "active",
  "group_id": "group_1",
  "created_at": "2025-01-16T10:00:00Z",
  "updated_at": "2025-01-16T10:00:00Z"
}
```

### PUT /cameras/{id}

Atualiza câmera.

**Request:**
```json
{
  "name": "Câmera Entrada Principal",
  "status": "active"
}
```

### DELETE /cameras/{id}

Remove câmera.

**Response:** `204 No Content`

### GET /cameras/{id}/urls

Gera URLs de streaming.

**Response:**
```json
{
  "rtsp": "rtsp://192.168.1.100:554/stream",
  "hls": "http://localhost:8000/stream/cam_123/index.m3u8",
  "webrtc": "ws://localhost:8000/webrtc/cam_123",
  "snapshot": "http://localhost:8000/cameras/cam_123/snapshot"
}
```

## Streaming

### POST /cameras/{id}/stream

Inicia streaming.

**Request:**
```json
{
  "protocol": "hls",
  "quality": "high"
}
```

**Response:**
```json
{
  "session_id": "session_123",
  "camera_id": "cam_123",
  "protocol": "hls",
  "url": "http://localhost:8000/stream/cam_123/index.m3u8",
  "status": "active",
  "started_at": "2025-01-16T10:00:00Z"
}
```

### DELETE /cameras/{id}/stream

Para streaming.

**Response:** `204 No Content`

### POST /cameras/{id}/recording

Inicia gravação.

**Request:**
```json
{
  "mode": "continuous",
  "duration": 3600,
  "quality": "high"
}
```

**Response:**
```json
{
  "id": "rec_123",
  "camera_id": "cam_123",
  "mode": "continuous",
  "status": "recording",
  "started_at": "2025-01-16T10:00:00Z",
  "storage_path": "s3://vms-recordings/cam_123/2025-01-16/rec_123.mp4"
}
```

### DELETE /cameras/{id}/recording

Para gravação.

**Response:** `204 No Content`

## Gravações

### GET /recordings

Lista gravações.

**Query Params:**
- `camera_id` (str): Filtrar por câmera
- `start_date` (datetime): Data início
- `end_date` (datetime): Data fim
- `skip` (int): Offset
- `limit` (int): Limit

**Response:**
```json
{
  "items": [
    {
      "id": "rec_123",
      "camera_id": "cam_123",
      "started_at": "2025-01-16T10:00:00Z",
      "ended_at": "2025-01-16T11:00:00Z",
      "duration": 3600,
      "size_bytes": 1073741824,
      "storage_path": "s3://vms-recordings/cam_123/2025-01-16/rec_123.mp4"
    }
  ],
  "total": 1
}
```

### GET /recordings/{id}

Busca gravação por ID.

### GET /recordings/{id}/playback

Gera URL de playback.

**Response:**
```json
{
  "url": "https://minio.example.com/vms-recordings/cam_123/2025-01-16/rec_123.mp4?X-Amz-Signature=...",
  "expires_at": "2025-01-16T11:00:00Z"
}
```

### GET /recordings/timeline

Timeline de gravações.

**Query Params:**
- `camera_id` (str): ID da câmera
- `start_date` (datetime): Data início
- `end_date` (datetime): Data fim

**Response:**
```json
{
  "camera_id": "cam_123",
  "segments": [
    {
      "recording_id": "rec_123",
      "start_time": "2025-01-16T10:00:00Z",
      "end_time": "2025-01-16T11:00:00Z",
      "duration": 3600
    }
  ]
}
```

## Clips

### POST /clips

Cria um clip.

**Request:**
```json
{
  "camera_id": "cam_123",
  "start_time": "2025-01-16T10:30:00Z",
  "end_time": "2025-01-16T10:35:00Z",
  "name": "Evento Importante"
}
```

**Response:**
```json
{
  "id": "clip_123",
  "camera_id": "cam_123",
  "start_time": "2025-01-16T10:30:00Z",
  "end_time": "2025-01-16T10:35:00Z",
  "duration": 300,
  "status": "processing",
  "created_at": "2025-01-16T10:36:00Z"
}
```

### GET /clips/{id}

Busca clip por ID.

### GET /clips/{id}/download

Download do clip.

**Response:** Binary (video/mp4)

## Análise LPR

### POST /lpr/analyze

Analisa vídeo para detectar placas.

**Request:**
```json
{
  "clip_id": "clip_123",
  "confidence_threshold": 0.8
}
```

**Response:**
```json
{
  "id": "analysis_123",
  "clip_id": "clip_123",
  "status": "processing",
  "created_at": "2025-01-16T10:36:00Z"
}
```

### GET /lpr/analyses/{id}

Busca análise por ID.

**Response:**
```json
{
  "id": "analysis_123",
  "clip_id": "clip_123",
  "status": "completed",
  "results": {
    "plates": [
      {
        "plate": "ABC1234",
        "confidence": 0.95,
        "timestamp": 1234567890.0,
        "bbox": [100, 200, 150, 50]
      }
    ]
  },
  "created_at": "2025-01-16T10:36:00Z",
  "completed_at": "2025-01-16T10:37:00Z"
}
```

## Admin

### GET /admin/dashboard/cameras

Dashboard de câmeras.

**Response:**
```json
{
  "total": 10,
  "online": 8,
  "offline": 2,
  "streaming": 5,
  "recording": 3,
  "avg_fps": 25.5,
  "avg_bitrate": 2048000
}
```

### GET /admin/dashboard/plugins

Dashboard de plugins.

**Response:**
```json
{
  "plugins": [
    {
      "name": "lpr",
      "version": "1.0.0",
      "status": "healthy",
      "uptime": 3600
    }
  ]
}
```

### GET /admin/dashboard/lpr

Dashboard de análises LPR.

**Response:**
```json
{
  "total_analyses": 100,
  "completed": 95,
  "failed": 5,
  "avg_processing_time": 15.5,
  "plates_detected": 250
}
```

## LGPD

### GET /lgpd/export/{user_id}

Exporta dados do usuário.

**Response:**
```json
{
  "user_id": "user_123",
  "data": {
    "cameras": [...],
    "recordings": [...],
    "clips": [...]
  },
  "exported_at": "2025-01-16T10:00:00Z"
}
```

### DELETE /lgpd/delete/{user_id}

Remove dados do usuário.

**Response:** `204 No Content`

## Métricas

### GET /metrics

Métricas Prometheus.

**Response:** (text/plain)
```
# HELP cameras_online Number of online cameras
# TYPE cameras_online gauge
cameras_online 8

# HELP streams_active Number of active streams
# TYPE streams_active gauge
streams_active 5
```

## Health Check

### GET /health

Status da API.

**Response:**
```json
{
  "status": "healthy",
  "version": "2.0.0",
  "uptime": 3600,
  "checks": {
    "database": "healthy",
    "redis": "healthy",
    "minio": "healthy"
  }
}
```

## Erros

### Formato de Erro

```json
{
  "detail": "Mensagem de erro",
  "code": "ERROR_CODE",
  "timestamp": "2025-01-16T10:00:00Z"
}
```

### Códigos HTTP

- `200` OK
- `201` Created
- `204` No Content
- `400` Bad Request
- `401` Unauthorized
- `403` Forbidden
- `404` Not Found
- `422` Validation Error
- `429` Too Many Requests
- `500` Internal Server Error

## Rate Limiting

- **API**: 100 req/min por IP
- **Auth**: 5 req/min por IP

Headers de resposta:
```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1234567890
```

## Swagger UI

Documentação interativa: http://localhost:8000/docs
