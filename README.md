# VMS v2 - Hub-Plugin Architecture

Sistema VMS moderno com arquitetura orientada a eventos e sistema de plugins desacoplado.

## 🚀 Quick Start

```bash
# 1. Copiar .env
cp .env.example .env

# 2. Instalar dependências
poetry install

# 3. Iniciar infraestrutura
docker-compose up -d postgres redis rabbitmq minio mediamtx

# 4. Rodar testes
poetry run pytest

# 5. Iniciar FastAPI
poetry run uvicorn src.api.fastapi_app.main:app --reload --port 8001
```

## 📚 Documentação

Ver pasta `docs/` para documentação completa.

## 🏗️ Estrutura

```
src/
├── core/           # Kernel compartilhado (imutável)
├── modules/        # Módulos de negócio
├── api/            # FastAPI
└── workers/        # Background workers

plugins/            # Plugins isolados
```

## 🎯 Status

**Sprint Atual**: Sprint 1 - Fundação + Event Bus  
**Progresso**: 0/16 sprints (0%)

## 📊 Sprints

1. ✅ Sprint 1: Fundação + Event Bus (3 dias)
2. 🔜 Sprint 2: Plugin SDK + Registry (3 dias)
3. 🔜 Sprint 3-16: Ver docs/10_SPRINTS.md

## 🧪 Testes

```bash
# Todos os testes
poetry run pytest

# Com cobertura
poetry run pytest --cov=src --cov-report=html

# Apenas unitários
poetry run pytest tests/unit

# Apenas integração
poetry run pytest tests/integration
```

## 📝 Licença

Proprietário - GT-Vision Team
