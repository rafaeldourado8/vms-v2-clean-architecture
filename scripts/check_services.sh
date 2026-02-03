#!/bin/bash
# Verifica status de todos os serviços

echo "🔍 Verificando serviços..."
echo ""

# Função para verificar serviço
check_service() {
    local name=$1
    local url=$2
    
    if curl -f -s "$url" > /dev/null 2>&1; then
        echo "✅ $name: OK"
    else
        echo "❌ $name: FALHOU"
    fi
}

# Verifica cada serviço
check_service "API (direto)" "http://localhost:8000/health"
check_service "API (via Nginx)" "http://localhost/health"
check_service "MinIO" "http://localhost:9000/minio/health/live"
check_service "Prometheus" "http://localhost:9090/-/healthy"
check_service "Grafana" "http://localhost:3000/api/health"

echo ""
echo "📊 Status dos containers:"
docker-compose ps

echo ""
echo "📋 Logs recentes da API:"
docker-compose logs --tail=10 api

echo ""
echo "📋 Logs recentes do Worker:"
docker-compose logs --tail=10 worker

echo ""
echo "📋 Logs recentes do Nginx:"
docker-compose logs --tail=10 nginx
