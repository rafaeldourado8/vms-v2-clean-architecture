#!/bin/bash
set -e

echo "🚀 VMS System Hub - Deploy Script"
echo "=================================="

# Variáveis
ENV_FILE=".env.prod"
BACKUP_DIR="./backups"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

# Verifica se .env.prod existe
if [ ! -f "$ENV_FILE" ]; then
    echo "❌ Erro: $ENV_FILE não encontrado"
    exit 1
fi

# Carrega variáveis de ambiente
source $ENV_FILE

echo "📋 Pré-deploy checks..."

# Verifica Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker não instalado"
    exit 1
fi

# Verifica Docker Compose
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose não instalado"
    exit 1
fi

echo "✅ Docker e Docker Compose OK"

# Cria diretório de backup
mkdir -p $BACKUP_DIR

echo "💾 Backup do banco de dados..."
docker-compose -f docker-compose.prod.yml exec -T postgres pg_dump -U $POSTGRES_USER $POSTGRES_DB > "$BACKUP_DIR/db_backup_$TIMESTAMP.sql"
echo "✅ Backup criado: $BACKUP_DIR/db_backup_$TIMESTAMP.sql"

echo "🏗️  Build das imagens..."
docker-compose -f docker-compose.prod.yml build --no-cache

echo "🔄 Parando serviços antigos..."
docker-compose -f docker-compose.prod.yml down

echo "🚀 Iniciando novos serviços..."
docker-compose -f docker-compose.prod.yml up -d

echo "⏳ Aguardando serviços ficarem prontos..."
sleep 30

echo "🔍 Verificando saúde dos serviços..."
if curl -f http://localhost/health > /dev/null 2>&1; then
    echo "✅ API está saudável"
else
    echo "❌ API não está respondendo"
    echo "🔄 Executando rollback..."
    ./scripts/rollback.sh
    exit 1
fi

echo "📊 Executando migrações..."
docker-compose -f docker-compose.prod.yml exec -T api alembic upgrade head

echo "🧹 Limpando imagens antigas..."
docker image prune -f

echo "✅ Deploy concluído com sucesso!"
echo "📊 Status dos serviços:"
docker-compose -f docker-compose.prod.yml ps

echo ""
echo "🔗 URLs:"
echo "  API: http://localhost"
echo "  Docs: http://localhost/docs"
echo "  Grafana: http://localhost:3000"
echo "  Prometheus: http://localhost:9090"
