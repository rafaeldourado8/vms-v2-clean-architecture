#!/bin/bash
set -e

echo "💾 VMS System Hub - Backup Script"
echo "=================================="

# Variáveis
BACKUP_DIR="./backups"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
RETENTION_DAYS=30

# Carrega variáveis
source .env.prod

# Cria diretório
mkdir -p $BACKUP_DIR

echo "📦 Backup PostgreSQL..."
docker-compose -f docker-compose.prod.yml exec -T postgres pg_dump -U $POSTGRES_USER $POSTGRES_DB | gzip > "$BACKUP_DIR/postgres_$TIMESTAMP.sql.gz"
echo "✅ PostgreSQL: $BACKUP_DIR/postgres_$TIMESTAMP.sql.gz"

echo "📦 Backup MinIO..."
docker-compose -f docker-compose.prod.yml exec -T minio mc mirror /data "$BACKUP_DIR/minio_$TIMESTAMP"
tar -czf "$BACKUP_DIR/minio_$TIMESTAMP.tar.gz" -C "$BACKUP_DIR" "minio_$TIMESTAMP"
rm -rf "$BACKUP_DIR/minio_$TIMESTAMP"
echo "✅ MinIO: $BACKUP_DIR/minio_$TIMESTAMP.tar.gz"

echo "🧹 Limpando backups antigos (>$RETENTION_DAYS dias)..."
find $BACKUP_DIR -name "*.sql.gz" -mtime +$RETENTION_DAYS -delete
find $BACKUP_DIR -name "*.tar.gz" -mtime +$RETENTION_DAYS -delete
echo "✅ Limpeza concluída"

# Upload para S3 (opcional)
if [ ! -z "$AWS_S3_BACKUP_BUCKET" ]; then
    echo "☁️  Upload para S3..."
    aws s3 cp "$BACKUP_DIR/postgres_$TIMESTAMP.sql.gz" "s3://$AWS_S3_BACKUP_BUCKET/postgres/"
    aws s3 cp "$BACKUP_DIR/minio_$TIMESTAMP.tar.gz" "s3://$AWS_S3_BACKUP_BUCKET/minio/"
    echo "✅ Upload concluído"
fi

echo "✅ Backup concluído com sucesso!"
