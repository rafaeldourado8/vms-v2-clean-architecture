#!/bin/sh
set -e

echo "⏳ Aguardando dependências..."

# Aguarda PostgreSQL
until nc -z postgres 5432; do
  echo "🔄 Aguardando PostgreSQL..."
  sleep 2
done
echo "✅ PostgreSQL pronto"

# Aguarda Redis
until nc -z redis 6379; do
  echo "🔄 Aguardando Redis..."
  sleep 2
done
echo "✅ Redis pronto"

# Aguarda MinIO
until nc -z minio 9000; do
  echo "🔄 Aguardando MinIO..."
  sleep 2
done
echo "✅ MinIO pronto"

echo "🚀 Iniciando aplicação..."
exec "$@"
