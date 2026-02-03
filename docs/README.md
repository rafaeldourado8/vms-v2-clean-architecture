# 📘 VMS v2 - Documentação Master

## 🎯 Visão Geral

Sistema VMS moderno com arquitetura Hub-Plugin orientada a eventos, inspirado no Frigate.

**Stack**: Django + FastAPI + RabbitMQ + PostgreSQL + Redis + MinIO + MediaMTX

---

## 📚 Índice de Documentação

### 1. Arquitetura
- [Arquitetura Hub-Plugin](./01_ARQUITETURA_HUB.md) - Conceito central
- [Diagramas do Sistema](./02_DIAGRAMAS.md) - Mermaid diagrams
- [Estrutura de Pastas](./03_ESTRUTURA_PASTAS.md) - Organização completa

### 2. Funcionalidades
- [Sistema de Câmeras](./04_CAMERAS.md) - Smart URLs, protocolos
- [Gravação Cíclica](./05_GRAVACAO.md) - Retenção 7/15/30 dias
- [Sistema de Clips](./06_CLIPS.md) - Clips permanentes + LPR

### 3. Plugins
- [Guia de Plugins](./07_PLUGINS.md) - Como criar plugins
- [Plugin LPR](./08_PLUGIN_LPR.md) - Análise sob demanda
- [Plugin SDK](./09_PLUGIN_SDK.md) - SDK para desenvolvedores

### 4. Implementação
- [Sprints Completos](./10_SPRINTS.md) - 16 sprints detalhados
- [Guia de Setup](./11_SETUP.md) - Instalação e configuração
- [API Reference](./12_API.md) - Endpoints REST

### 5. Referências
- [Análise do Frigate](./13_FRIGATE.md) - O que aproveitamos
- [Decisões Arquiteturais](./14_ADR.md) - ADRs importantes

---

## 🚀 Quick Start

```bash
# 1. Clone
git clone <repo>
cd vms-v2

# 2. Configure
cp .env.example .env

# 3. Inicie infraestrutura
docker-compose up -d postgres redis rabbitmq minio mediamtx

# 4. Inicie Hub
docker-compose up -d django fastapi

# 5. Adicione plugins
docker-compose up -d plugin-lpr
```

---

## 🏗️ Arquitetura em 1 Minuto

```mermaid
graph TB
    subgraph "Frontend"
        UI[React/Vue]
    end
    
    subgraph "Hub (Imutável)"
        Django[Django<br/>CRUD/Admin]
        FastAPI[FastAPI<br/>Streaming]
        RabbitMQ[RabbitMQ<br/>Event Bus]
    end
    
    subgraph "Plugins (Isolados)"
        LPR[Plugin LPR]
        Rekog[Plugin Rekognition]
        Toten[Plugin Toten]
    end
    
    subgraph "Data Layer"
        PostgreSQL[(PostgreSQL)]
        Redis[(Redis)]
        MinIO[(MinIO S3)]
        MediaMTX[MediaMTX<br/>Streaming]
    end
    
    UI --> Django
    UI --> FastAPI
    Django --> PostgreSQL
    FastAPI --> RabbitMQ
    RabbitMQ --> LPR
    RabbitMQ --> Rekog
    RabbitMQ --> Toten
    FastAPI --> MediaMTX
    FastAPI --> MinIO
```

---

## 📋 Sprints Overview

| Sprint | Duração | Foco | Status |
|--------|---------|------|--------|
| Sprint 1 | 3 dias | Fundação + Event Bus | 🔜 |
| Sprint 2 | 3 dias | Plugin SDK + Registry | 🔜 |
| Sprint 3 | 4 dias | Módulo Câmeras | 🔜 |
| Sprint 4 | 4 dias | Smart URL Generator | 🔜 |
| Sprint 5 | 5 dias | Streaming + MediaMTX | 🔜 |
| Sprint 6 | 5 dias | Gravação Cíclica | 🔜 |
| Sprint 7 | 4 dias | Sistema de Clips | 🔜 |
| Sprint 8 | 5 dias | Plugin LPR | 🔜 |
| Sprint 9 | 3 dias | Django Admin | 🔜 |
| Sprint 10 | 3 dias | Timeline + Playback | 🔜 |
| Sprint 11 | 2 dias | Observabilidade | 🔜 |
| Sprint 12 | 2 dias | Segurança + LGPD | 🔜 |
| Sprint 13 | 3 dias | Testes E2E | 🔜 |
| Sprint 14 | 2 dias | Performance | 🔜 |
| Sprint 15 | 2 dias | Documentação | 🔜 |
| Sprint 16 | 2 dias | Deploy | 🔜 |

**Total**: 52 dias (~2.5 meses)

---

## 🎯 Princípios Fundamentais

### 1. Hub Imutável
- Core nunca muda ao adicionar plugins
- Plugins se auto-registram
- Zero configuração manual

### 2. Event-Driven
- Comunicação via RabbitMQ
- Loose coupling
- Escalabilidade horizontal

### 3. Clean Architecture
- DDD + SOLID
- Separação de responsabilidades
- Testabilidade

### 4. LPR Sob Demanda
- Não é realtime
- Usuário seleciona trecho (máx 20 min)
- Processa gravação do MinIO

### 5. Gravação Dual
- Cíclica: 7/15/30 dias (deletada)
- Clips: Permanentes (nunca deletados)

---

## 📊 Métricas de Sucesso

### Funcional
- ✅ Criar câmera via Django Admin
- ✅ Gerar URL automaticamente (Hikvision, Intelbras, Dahua)
- ✅ Streaming HLS < 2s latência
- ✅ Gravação cíclica funcionando
- ✅ Criar clip de 20 minutos
- ✅ Análise LPR em < 5 minutos
- ✅ Adicionar plugin sem modificar Hub

### Performance
- ✅ 50+ câmeras simultâneas
- ✅ Latência streaming < 2s
- ✅ API response < 200ms (p95)
- ✅ Plugin LPR: 1 frame/segundo

### Qualidade
- ✅ Cobertura testes > 85%
- ✅ Zero vulnerabilidades críticas
- ✅ Documentação completa

---

## 🔗 Links Rápidos

- **Repositório**: (adicionar)
- **Documentação**: `/docs`
- **API Docs**: http://localhost:8001/docs
- **Django Admin**: http://localhost:8000/admin
- **Grafana**: http://localhost:3000
- **RabbitMQ**: http://localhost:15672

---

**Última atualização**: 2025-01-16  
**Versão**: 2.0  
**Autor**: GT-Vision Team
