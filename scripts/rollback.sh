#!/bin/bash
set -e

echo "🔄 VMS System Hub - Rollback Script"
echo "===================================="

BACKUP_DIR="./backups"

# Lista backups disponíveis
echo "📋 Backups disponíveis:"
ls -lht $BACKUP_DIR/*.sql.gz | head -5

# Pega o backup mais recente
LATEST_BACKUP=$(ls -t $BACKUP_DIR/postgres_*.sql.gz | head -1)

if [ -z "$LATEST_BACKUP" ]; then
    echo "❌ Nenhum backup encontrado"
    exit 1
fi

echo "📦 Usando backup: $LATEST_BACKUP"
read -p "Confirma rollback? (y/n) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "❌ Rollback cancelado"
    exit 1
fi

# Carrega variáveis
source .env.prod

echo "🛑 Parando serviços..."
docker-compose -f docker-compose.prod.yml down

echo "💾 Restaurando banco de dados..."
gunzip < $LATEST_BACKUP | docker-compose -f docker-compose.prod.yml exec -T postgres psql -U $POSTGRES_USER $POSTGRES_DB

echo "🚀 Iniciando serviços..."
docker-compose -f docker-compose.prod.yml up -d

echo "⏳ Aguardando serviços..."
sleep 30

echo "🔍 Verificando saúde..."
if curl -f http://localhost/health > /dev/null 2>&1; then
    echo "✅ Rollback concluído com sucesso!"
else
    echo "❌ Serviços não estão saudáveis"
    exit 1
fi

docker-compose -f docker-compose.prod.yml ps
