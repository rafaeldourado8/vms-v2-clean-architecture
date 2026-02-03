# Guia de Instalação

## Requisitos

### Software
- Python 3.11+
- PostgreSQL 15+
- Redis 7+
- MinIO (ou AWS S3)
- FFmpeg 6+

### Hardware (Produção)
- CPU: 4+ cores
- RAM: 8GB+ (16GB recomendado)
- Disco: 500GB+ SSD (para gravações)
- Rede: 1Gbps+

## Instalação Local

### 1. Clone o Repositório

```bash
git clone https://github.com/your-org/vms-system-hub.git
cd vms-system-hub/vms-v2
```

### 2. Ambiente Virtual

```bash
python -m venv venv

# Linux/macOS
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### 3. Dependências

```bash
pip install -r requirements.txt
```

### 4. Banco de Dados

```bash
# PostgreSQL
createdb vms_hub

# Redis (já deve estar rodando)
redis-cli ping  # Deve retornar PONG
```

### 5. MinIO

```bash
# Docker
docker run -d \
  -p 9000:9000 \
  -p 9001:9001 \
  --name minio \
  -e MINIO_ROOT_USER=minioadmin \
  -e MINIO_ROOT_PASSWORD=minioadmin \
  minio/minio server /data --console-address ":9001"

# Criar bucket
mc alias set local http://localhost:9000 minioadmin minioadmin
mc mb local/vms-recordings
```

### 6. Variáveis de Ambiente

```bash
cp .env.example .env
```

Edite `.env`:

```env
# Database
DATABASE_URL=postgresql://user:pass@localhost:5432/vms_hub

# Redis
REDIS_URL=redis://localhost:6379/0

# MinIO
MINIO_ENDPOINT=localhost:9000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin
MINIO_BUCKET=vms-recordings

# JWT
JWT_SECRET_KEY=your-secret-key-here
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# API
API_HOST=0.0.0.0
API_PORT=8000
```

### 7. Migrações

```bash
alembic upgrade head
```

### 8. Iniciar Servidor

```bash
uvicorn src.api.fastapi_app.main:app --reload
```

Acesse: http://localhost:8000/docs

## Instalação Docker

### Desenvolvimento

```bash
docker-compose up -d
```

Serviços:
- API: http://localhost:8000
- PostgreSQL: localhost:5432
- Redis: localhost:6379
- MinIO: http://localhost:9000
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000

### Produção

```bash
docker-compose -f docker-compose.prod.yml up -d
```

## Verificação

```bash
# Health check
curl http://localhost:8000/health

# Métricas
curl http://localhost:8000/metrics

# API docs
open http://localhost:8000/docs
```

## Troubleshooting

### Erro: "Connection refused" (PostgreSQL)
```bash
# Verifique se PostgreSQL está rodando
pg_isready

# Inicie o serviço
sudo systemctl start postgresql
```

### Erro: "Redis connection failed"
```bash
# Verifique Redis
redis-cli ping

# Inicie Redis
sudo systemctl start redis
```

### Erro: FFmpeg não encontrado
```bash
# Ubuntu/Debian
sudo apt install ffmpeg

# macOS
brew install ffmpeg

# Windows
# Baixe de https://ffmpeg.org/download.html
```

## Próximos Passos

- [Guia de Desenvolvimento](02_DEVELOPMENT.md)
- [Arquitetura](03_ARCHITECTURE.md)
- [API Reference](05_API_REFERENCE.md)
