# 🚀 VMS System Hub v2 - Quick Start

## ⚡ Start em 3 Comandos

```bash
# 1. Levantar tudo
docker-compose up -d

# 2. Executar migrações
docker-compose exec api alembic upgrade head

# 3. Criar admin
docker-compose exec api python scripts/create_admin.py
```

## 🎯 Testar o Sistema

### Opção 1: REST Client (VS Code)

1. Instale extensão "REST Client"
2. Abra `requests.http`
3. Execute requests sequencialmente

### Opção 2: cURL

```bash
# Login
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'

# Criar câmera
curl -X POST http://localhost:8000/cameras \
  -H "Authorization: Bearer SEU_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name":"Cam1","rtsp_url":"rtsp://192.168.1.100:554/stream"}'

# Iniciar streaming
curl -X POST http://localhost:8000/cameras/CAM_ID/stream \
  -H "Authorization: Bearer SEU_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"protocol":"hls"}'

# Abrir no VLC
vlc http://localhost:8000/stream/CAM_ID/index.m3u8
```

### Opção 3: Swagger UI

Acesse: http://localhost:8000/docs

## 📊 Serviços Disponíveis

| Serviço | URL | Credenciais |
|---------|-----|-------------|
| API | http://localhost:8000 | admin/admin123 |
| Swagger | http://localhost:8000/docs | - |
| MinIO | http://localhost:9001 | minioadmin/minioadmin |
| Grafana | http://localhost:3000 | admin/admin |
| Prometheus | http://localhost:9090 | - |
| MediaMTX | rtsp://localhost:8554 | - |

## 🔍 Verificar Status

```bash
# Logs
docker-compose logs -f api
docker-compose logs -f worker

# Health
curl http://localhost:8000/health

# Métricas
curl http://localhost:8000/metrics
```

## 🛑 Parar Tudo

```bash
docker-compose down
```

## 🗑️ Reset Completo

```bash
docker-compose down -v
docker-compose up -d --build
```

## 📝 Credenciais Padrão

- **Admin**: admin / admin123
- **MinIO**: minioadmin / minioadmin
- **Grafana**: admin / admin
- **PostgreSQL**: vms_user / vms_password

## 🎬 Fluxo Completo

1. **Login** → Obter token
2. **Criar Câmera** → Obter camera_id
3. **Iniciar Stream** → Obter HLS URL
4. **Abrir no VLC** → Ver vídeo ao vivo
5. **Iniciar Gravação** → Gravar vídeo
6. **Criar Clip** → Extrair segmento
7. **Analisar LPR** → Detectar placas

## 🆘 Troubleshooting

**Erro: role "vms_user" does not exist**
```bash
docker-compose down -v
docker-compose up -d
```

**Erro: Connection refused**
```bash
docker-compose ps  # Verificar se tudo está UP
docker-compose logs postgres  # Ver logs
```

**Worker não processa**
```bash
docker-compose logs -f worker
docker-compose restart worker
```

## 📚 Documentação Completa

- [Instalação](docs/01_INSTALLATION.md)
- [Desenvolvimento](docs/02_DEVELOPMENT.md)
- [Arquitetura](docs/03_ARCHITECTURE.md)
- [API Reference](docs/05_API_REFERENCE.md)

---

**Sistema 100% Viável** ✅
