#!/bin/bash
# Setup inicial do VMS System Hub

echo "🚀 VMS System Hub - Setup Inicial"
echo "=================================="

# 1. Aguarda serviços
echo "⏳ Aguardando serviços..."
sleep 10

# 2. Executa migrações
echo "📦 Executando migrações..."
docker-compose exec -T api alembic upgrade head

# 3. Cria admin
echo "👤 Criando usuário admin..."
docker-compose exec -T api python scripts/create_admin.py

echo ""
echo "✅ Setup concluído!"
echo ""
echo "🔗 Acesse:"
echo "  API: http://localhost:8000"
echo "  Docs: http://localhost:8000/docs"
echo "  Login: admin / admin123"
