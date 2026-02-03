# FAQ e Troubleshooting

## FAQ - Perguntas Frequentes

### Geral

**Q: Qual a diferença entre v1 e v2?**  
A: v2 é uma reescrita completa com arquitetura modular (Clean Architecture + DDD), suporte a plugins, melhor performance e segurança aprimorada.

**Q: Posso migrar da v1 para v2?**  
A: Sim, mas requer migração manual dos dados. Fornecemos scripts de migração em `scripts/migrate_v1_to_v2.py`.

**Q: Quantas câmeras o sistema suporta?**  
A: Testado com 50+ câmeras simultâneas. Com escalabilidade horizontal, pode suportar centenas.

**Q: Quais formatos de vídeo são suportados?**  
A: RTSP, HLS, WebRTC para streaming. MP4, MKV, AVI para gravações.

### Instalação

**Q: Preciso instalar todos os serviços (PostgreSQL, Redis, MinIO)?**  
A: Sim, são dependências obrigatórias. Use Docker Compose para facilitar.

**Q: Posso usar AWS S3 ao invés de MinIO?**  
A: Sim, basta configurar as credenciais AWS no `.env`.

**Q: Qual versão do Python é necessária?**  
A: Python 3.11 ou superior.

### Desenvolvimento

**Q: Como adicionar um novo módulo?**  
A: Siga a estrutura em `docs/02_DEVELOPMENT.md`. Use Clean Architecture com Domain, Application e Infrastructure layers.

**Q: Como criar um plugin customizado?**  
A: Veja `docs/04_PLUGIN_DEVELOPMENT.md` para guia completo.

**Q: Onde ficam os logs?**  
A: Por padrão em `logs/app.log`. Configure via `LOG_PATH` no `.env`.

### API

**Q: Como autenticar na API?**  
A: Use `POST /auth/login` para obter tokens JWT. Inclua `Authorization: Bearer <token>` nos requests.

**Q: Qual o rate limit da API?**  
A: 100 req/min por IP para API geral, 5 req/min para autenticação.

**Q: Como gerar URLs de streaming?**  
A: Use `GET /cameras/{id}/urls` para obter RTSP, HLS, WebRTC e snapshot URLs.

### Streaming

**Q: Qual a latência do streaming?**  
A: RTSP: ~1s, HLS: ~2-5s, WebRTC: <500ms.

**Q: Como gravar apenas quando houver movimento?**  
A: Use `mode: "motion"` ao iniciar gravação via `POST /cameras/{id}/recording`.

**Q: Onde ficam as gravações?**  
A: MinIO (ou S3) no bucket configurado em `MINIO_BUCKET`.

### Segurança

**Q: Como funciona o RBAC?**  
A: 3 roles: Admin (full access), Gestor (manage cameras), Visualizador (read-only).

**Q: Como exportar dados de um usuário (LGPD)?**  
A: Use `GET /lgpd/export/{user_id}`.

**Q: Como deletar dados de um usuário (LGPD)?**  
A: Use `DELETE /lgpd/delete/{user_id}`.

---

## Troubleshooting

### Erro: "Connection refused" ao iniciar API

**Sintoma**: API não inicia, erro de conexão com PostgreSQL/Redis.

**Solução**:
```bash
# Verifique se serviços estão rodando
pg_isready
redis-cli ping

# Inicie serviços
sudo systemctl start postgresql
sudo systemctl start redis

# Ou use Docker
docker-compose up -d postgres redis
```

### Erro: "FFmpeg not found"

**Sintoma**: Streaming falha com erro de FFmpeg.

**Solução**:
```bash
# Ubuntu/Debian
sudo apt install ffmpeg

# macOS
brew install ffmpeg

# Windows
# Baixe de https://ffmpeg.org/download.html
# Adicione ao PATH

# Verifique instalação
ffmpeg -version
```

### Erro: "MinIO bucket not found"

**Sintoma**: Gravações falham com erro de bucket.

**Solução**:
```bash
# Crie bucket manualmente
mc alias set local http://localhost:9000 minioadmin minioadmin
mc mb local/vms-recordings

# Ou via Python
from minio import Minio
client = Minio("localhost:9000", "minioadmin", "minioadmin", secure=False)
client.make_bucket("vms-recordings")
```

### Erro: "JWT token expired"

**Sintoma**: API retorna 401 Unauthorized.

**Solução**:
```bash
# Renove o token
curl -X POST http://localhost:8000/auth/refresh \
  -H "Authorization: Bearer <refresh_token>"

# Ou faça login novamente
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"senha123"}'
```

### Erro: "Rate limit exceeded"

**Sintoma**: API retorna 429 Too Many Requests.

**Solução**:
- Aguarde 1 minuto
- Reduza frequência de requests
- Use cache no cliente
- Configure rate limits maiores em produção

### Streaming com alta latência

**Sintoma**: Vídeo demora para carregar ou trava.

**Solução**:
```bash
# Verifique rede
ping <camera_ip>

# Teste RTSP diretamente
ffplay rtsp://camera_ip:554/stream

# Reduza qualidade
# Em POST /cameras/{id}/stream
{
  "quality": "medium"  # ou "low"
}

# Verifique recursos do servidor
htop
```

### Gravações ocupando muito espaço

**Sintoma**: Disco cheio.

**Solução**:
```bash
# Configure cleanup automático
# Em .env
CLEANUP_ENABLED=true
CLEANUP_RETENTION_DAYS=7

# Ou execute manualmente
python scripts/cleanup_old_recordings.py --days 7

# Verifique espaço
df -h
```

### Plugin LPR não detecta placas

**Sintoma**: Análise retorna 0 placas.

**Solução**:
- Verifique qualidade do vídeo (mínimo 720p)
- Ajuste threshold: `confidence_threshold: 0.6`
- Verifique iluminação das câmeras
- Teste com vídeo de exemplo
- Verifique logs: `tail -f logs/plugins/lpr.log`

### Testes falhando

**Sintoma**: `pytest` retorna erros.

**Solução**:
```bash
# Instale dependências de teste
pip install -r requirements-dev.txt

# Configure pytest-asyncio
# Em pytest.ini
[pytest]
asyncio_mode = auto

# Limpe cache
pytest --cache-clear

# Execute com verbose
pytest -v
```

### Migrações do Alembic falhando

**Sintoma**: `alembic upgrade head` falha.

**Solução**:
```bash
# Verifique conexão com DB
psql -U vms_user -d vms_hub -c "SELECT 1"

# Reverta última migração
alembic downgrade -1

# Recrie migração
alembic revision --autogenerate -m "fix migration"

# Aplique novamente
alembic upgrade head
```

### Docker Compose não inicia

**Sintoma**: `docker-compose up` falha.

**Solução**:
```bash
# Verifique logs
docker-compose logs

# Recrie containers
docker-compose down -v
docker-compose up -d --build

# Verifique portas em uso
netstat -tulpn | grep LISTEN

# Libere portas se necessário
sudo lsof -ti:8000 | xargs kill -9
```

### Prometheus não coleta métricas

**Sintoma**: Grafana sem dados.

**Solução**:
```bash
# Verifique endpoint de métricas
curl http://localhost:8000/metrics

# Verifique config do Prometheus
cat monitoring/prometheus/prometheus.yml

# Reinicie Prometheus
docker-compose restart prometheus

# Verifique targets no Prometheus UI
# http://localhost:9090/targets
```

### Performance degradada

**Sintoma**: API lenta, alta latência.

**Solução**:
```bash
# Profile da aplicação
python -m cProfile -o profile.stats src/api/fastapi_app/main.py

# Analise profile
python -m pstats profile.stats

# Verifique queries lentas (PostgreSQL)
SELECT * FROM pg_stat_statements 
ORDER BY total_time DESC 
LIMIT 10;

# Adicione índices se necessário
CREATE INDEX idx_cameras_status ON cameras(status);

# Aumente workers
# Em .env
API_WORKERS=8

# Use cache Redis
# Já implementado em src/core/infrastructure/cache.py
```

---

## Logs Úteis

### Localização
```bash
# Aplicação
tail -f logs/app.log

# Plugins
tail -f logs/plugins/*.log

# Nginx (se usar)
tail -f /var/log/nginx/access.log
tail -f /var/log/nginx/error.log

# PostgreSQL
tail -f /var/log/postgresql/postgresql-15-main.log

# Docker
docker-compose logs -f api
```

### Níveis de Log
- `DEBUG`: Detalhes de execução
- `INFO`: Eventos normais
- `WARNING`: Avisos
- `ERROR`: Erros recuperáveis
- `CRITICAL`: Erros críticos

---

## Suporte

### Documentação
- [Instalação](01_INSTALLATION.md)
- [Desenvolvimento](02_DEVELOPMENT.md)
- [Arquitetura](03_ARCHITECTURE.md)
- [API Reference](05_API_REFERENCE.md)

### Comunidade
- GitHub Issues: https://github.com/your-org/vms-system-hub/issues
- Discussions: https://github.com/your-org/vms-system-hub/discussions
- Email: support@vms-system-hub.com

### Reportar Bugs
Inclua:
- Versão do sistema
- Sistema operacional
- Steps to reproduce
- Logs relevantes
- Screenshots (se aplicável)
