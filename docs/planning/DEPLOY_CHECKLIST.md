# Checklist de Deploy - Sprint 16

## 📋 Pré-Deploy

### Ambiente
- [ ] Servidor provisionado (CPU: 4+ cores, RAM: 16GB+, Disco: 500GB+ SSD)
- [ ] Sistema operacional atualizado (Ubuntu 22.04 LTS recomendado)
- [ ] Docker e Docker Compose instalados
- [ ] Domínio configurado (ex: vms.example.com)
- [ ] DNS apontando para servidor

### Segurança
- [ ] Firewall configurado (portas 80, 443, 22)
- [ ] SSH com chave pública (desabilitar senha)
- [ ] Usuário não-root criado
- [ ] Fail2ban instalado e configurado
- [ ] Certificado SSL (Let's Encrypt)

### Backup
- [ ] Estratégia de backup definida
- [ ] Bucket S3 para backups criado
- [ ] Credenciais AWS configuradas
- [ ] Script de backup testado
- [ ] Restore testado

## 🐳 Docker

### Imagens
- [ ] Dockerfile.prod criado para API
- [ ] Dockerfile otimizado (multi-stage build)
- [ ] Imagens buildadas e testadas
- [ ] Registry configurado (Docker Hub, ECR, etc)
- [ ] Imagens enviadas para registry

### Docker Compose
- [ ] docker-compose.prod.yml criado
- [ ] Volumes persistentes configurados
- [ ] Networks isoladas
- [ ] Health checks configurados
- [ ] Resource limits definidos (CPU, RAM)
- [ ] Restart policies configuradas

## 🔐 Secrets Management

### Variáveis de Ambiente
- [ ] .env.prod criado (NÃO commitar)
- [ ] Secrets fortes gerados (JWT_SECRET_KEY, etc)
- [ ] Database credentials seguros
- [ ] MinIO/S3 credentials configurados
- [ ] Redis password configurado

### AWS Secrets Manager (opcional)
- [ ] Secrets criados no AWS Secrets Manager
- [ ] IAM role configurada
- [ ] Script para buscar secrets criado
- [ ] Integração testada

## 🌐 HTTPS

### Let's Encrypt
- [ ] Certbot instalado
- [ ] Certificado gerado
- [ ] Auto-renewal configurado
- [ ] Nginx configurado para HTTPS
- [ ] Redirect HTTP → HTTPS
- [ ] HSTS header configurado

### Nginx
- [ ] nginx.conf criado
- [ ] Proxy reverso configurado
- [ ] Rate limiting configurado
- [ ] Gzip compression habilitado
- [ ] Security headers configurados
- [ ] Logs configurados

## 💾 Banco de Dados

### PostgreSQL
- [ ] PostgreSQL 15+ instalado
- [ ] Database criada
- [ ] Usuário com permissões mínimas
- [ ] Backup automático configurado
- [ ] Retenção de backups definida (30 dias)
- [ ] Restore testado
- [ ] Conexões máximas configuradas
- [ ] Índices criados

### Migrações
- [ ] Alembic configurado
- [ ] Migrações testadas em staging
- [ ] Rollback testado
- [ ] Backup antes de migração

## 📦 Storage

### MinIO / S3
- [ ] Bucket criado
- [ ] Lifecycle policy configurada (retenção)
- [ ] Versioning habilitado
- [ ] Backup configurado
- [ ] Credenciais seguras
- [ ] Testes de upload/download

## 📊 Monitoramento

### Prometheus
- [ ] Prometheus instalado
- [ ] Scrape configs configurados
- [ ] Retenção de dados configurada (30 dias)
- [ ] Alertmanager configurado
- [ ] Alertas testados

### Grafana
- [ ] Grafana instalado
- [ ] Datasource Prometheus configurado
- [ ] 3 dashboards importados
- [ ] Usuário admin configurado
- [ ] Alertas configurados

### Logs
- [ ] Log rotation configurado (logrotate)
- [ ] Logs centralizados (opcional: ELK, CloudWatch)
- [ ] Retenção de logs definida (30 dias)
- [ ] Alertas de erro configurados

## 🚀 Deploy

### Primeira Vez
```bash
# 1. Clone repositório
git clone https://github.com/your-org/vms-system-hub.git
cd vms-system-hub/vms-v2

# 2. Configure .env.prod
cp .env.example .env.prod
nano .env.prod

# 3. Build imagens
docker-compose -f docker-compose.prod.yml build

# 4. Inicie serviços
docker-compose -f docker-compose.prod.yml up -d

# 5. Execute migrações
docker-compose -f docker-compose.prod.yml exec api alembic upgrade head

# 6. Verifique saúde
curl https://vms.example.com/health
```

### Checklist Deploy
- [ ] Código na branch main
- [ ] Testes passando (CI/CD)
- [ ] Versão taggeada (git tag v2.0.0)
- [ ] CHANGELOG.md atualizado
- [ ] Backup do banco antes do deploy
- [ ] Deploy em horário de baixo tráfego
- [ ] Monitoramento ativo durante deploy

### Pós-Deploy
- [ ] Health check passou
- [ ] Métricas sendo coletadas
- [ ] Logs sem erros
- [ ] Teste de smoke (criar câmera, stream, etc)
- [ ] Notificar equipe
- [ ] Documentar issues encontradas

## 🔄 Rollback

### Preparação
- [ ] Script de rollback criado
- [ ] Backup do banco disponível
- [ ] Versão anterior das imagens disponível
- [ ] Procedimento de rollback documentado

### Procedimento
```bash
# 1. Para serviços
docker-compose -f docker-compose.prod.yml down

# 2. Restaura banco (se necessário)
./scripts/restore_db.sh backup_2025-01-16.sql

# 3. Checkout versão anterior
git checkout v1.9.0

# 4. Rebuild e restart
docker-compose -f docker-compose.prod.yml up -d --build

# 5. Verifica saúde
curl https://vms.example.com/health
```

## 📝 Scripts

### deploy.sh
- [ ] Script criado
- [ ] Validações de pré-deploy
- [ ] Build de imagens
- [ ] Deploy com zero-downtime
- [ ] Health checks
- [ ] Rollback automático em caso de falha

### backup.sh
- [ ] Backup PostgreSQL
- [ ] Backup MinIO/S3
- [ ] Upload para S3
- [ ] Limpeza de backups antigos
- [ ] Notificação em caso de falha

### rollback.sh
- [ ] Para serviços
- [ ] Restaura banco
- [ ] Checkout versão anterior
- [ ] Restart serviços
- [ ] Verifica saúde

## 🧪 Testes

### Staging
- [ ] Ambiente de staging configurado
- [ ] Deploy testado em staging
- [ ] Testes E2E executados
- [ ] Performance testada
- [ ] Rollback testado

### Produção
- [ ] Smoke tests após deploy
- [ ] Teste de carga (opcional)
- [ ] Monitoramento por 24h
- [ ] Feedback de usuários

## 📞 Comunicação

### Antes do Deploy
- [ ] Notificar equipe (data/hora)
- [ ] Notificar usuários (se downtime)
- [ ] Preparar mensagem de status

### Durante o Deploy
- [ ] Status updates a cada 15min
- [ ] Canal de comunicação aberto (Slack, etc)

### Após o Deploy
- [ ] Notificar sucesso
- [ ] Documentar issues
- [ ] Post-mortem (se problemas)

## 📊 Métricas de Sucesso

- [ ] Uptime > 99.9%
- [ ] Latência API < 200ms (p95)
- [ ] Latência streaming < 2s
- [ ] Zero data loss
- [ ] Rollback < 5min (se necessário)

## 🎯 Definition of Done

Deploy é considerado completo quando:
- [ ] Todos os itens do checklist marcados
- [ ] Aplicação rodando em produção
- [ ] HTTPS funcionando
- [ ] Monitoramento ativo
- [ ] Backups automáticos configurados
- [ ] Documentação atualizada
- [ ] Equipe treinada
- [ ] Runbook de operações criado

---

**Última atualização**: 2025-01-16  
**Próximo Sprint**: Sprint 16 - Deploy
