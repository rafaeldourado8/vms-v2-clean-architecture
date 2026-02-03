#!/bin/bash
# Script all-in-one para iniciar VMS System Hub

echo "🚀 VMS System Hub - Inicialização Completa"
echo "=========================================="
echo ""

# 1. Down anterior
echo "🧹 Limpando ambiente anterior..."
docker-compose down -v

# 2. Build
echo "🏗️  Building imagens..."
docker-compose build

# 3. Start
echo "🚀 Iniciando serviços..."
docker-compose up -d

# 4. Aguarda
echo "⏳ Aguardando serviços ficarem prontos (30s)..."
sleep 30

# 5. Migrações
echo "📦 Executando migrações..."
docker-compose exec -T api alembic upgrade head

# 6. Admin
echo "👤 Criando usuário admin..."
docker-compose exec -T api python scripts/create_admin.py

# 7. Status
echo ""
echo "✅ Sistema iniciado com sucesso!"
echo ""
echo "📊 Status dos serviços:"
docker-compose ps
echo ""
echo "🔗 URLs:"
echo "  API: http://localhost:8000"
echo "  Docs: http://localhost:8000/docs"
echo "  MinIO: http://localhost:9001"
echo "  Grafana: http://localhost:3000"
echo ""
echo "🔑 Credenciais:"
echo "  Admin: admin / admin123"
echo "  MinIO: minioadmin / minioadmin"
echo "  Grafana: admin / admin"
echo ""
echo "📝 Próximos passos:"
echo "  1. Abra requests.http no VS Code"
echo "  2. Execute request #2 (Login)"
echo "  3. Execute request #3 (Criar Câmera)"
echo "  4. Execute request #6 (Iniciar Stream)"
echo "  5. Abra URL no VLC"
echo ""
echo "📋 Logs: docker-compose logs -f api"
