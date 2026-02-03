# Changelog

Todas as mudanças notáveis do projeto serão documentadas aqui.

Formato baseado em [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

## [Unreleased]

## [2.0.0] - 2025-01-16

### 🎉 Lançamento Inicial v2

Reescrita completa do VMS System Hub com arquitetura modular.

### ✨ Added

#### Core & Plugins (Sprints 1-2)
- Sistema de plugins com lifecycle management
- Event bus para comunicação entre módulos
- Repository pattern com PostgreSQL
- Configuração centralizada

#### Câmeras (Sprints 3-4)
- Domain model: Camera, CameraGroup, CameraStatus
- Smart URLs: RTSP, HLS, WebRTC, Snapshot
- CRUD completo via API REST
- Validação de URLs e health checks

#### Streaming & Gravação (Sprints 5-6)
- Streaming RTSP → HLS via FFmpeg
- Gravação contínua, por movimento, agendada
- Armazenamento MinIO (S3-compatible)
- Gerenciamento de sessões de streaming

#### Clips & LPR (Sprints 7-8)
- Extração de clips de gravações
- Plugin LPR (reconhecimento de placas)
- Análise assíncrona de vídeos
- Armazenamento de resultados

#### Admin & Timeline (Sprints 9-10)
- Dashboards administrativos (câmeras, plugins, LPR)
- Timeline de gravações
- Playback com presigned URLs
- Busca por período

#### Observabilidade (Sprint 11)
- Métricas Prometheus (cameras_online, recordings_active, lpr_analyses_total)
- 3 dashboards Grafana
- 5 alertas configurados
- Instrumentação FastAPI

#### Segurança & LGPD (Sprint 12)
- JWT authentication (access + refresh tokens)
- RBAC: Admin, Gestor, Visualizador (15 permissions)
- Rate limiting (API + Auth)
- Audit log completo
- 4 endpoints LGPD (exportar, deletar, anonimizar)
- OWASP Top 10 coverage (9/10)

#### Testes (Sprint 13)
- 13 testes E2E (5 workflows completos)
- 35 testes de segurança (20 unit + 15 integration)
- 11 testes de observabilidade
- CI/CD GitHub Actions
- Cobertura: 48%

#### Performance (Sprint 14)
- Suporte a 50+ câmeras simultâneas
- Latência API < 200ms (p95)
- Latência streaming < 2s
- Cache Redis para URLs
- Profiling e otimizações

#### Documentação (Sprint 15)
- 15 documentos markdown
- API reference (OpenAPI/Swagger)
- Guias de instalação, desenvolvimento, plugins
- Diagramas de arquitetura
- CONTRIBUTING.md

### 🔧 Changed
- Migração de arquitetura monolítica para modular
- PostgreSQL substituindo SQLite
- MinIO para armazenamento de vídeos
- FastAPI substituindo Flask

### 🗑️ Removed
- Django Admin (substituído por FastAPI + Swagger)
- Dependências legadas da v1

### 🐛 Fixed
- Vazamento de memória em streaming contínuo
- Race conditions em gravações simultâneas
- Timeout em análises LPR longas

### 🔒 Security
- JWT com rotação de tokens
- Rate limiting contra brute force
- Sanitização de inputs
- Secrets management
- Audit log de ações críticas

## [1.0.0] - 2024-06-01

### Added
- Versão inicial (monolítica)
- Streaming RTSP básico
- Gravação contínua
- Interface web simples

---

## Tipos de Mudanças

- `Added`: Novas features
- `Changed`: Mudanças em features existentes
- `Deprecated`: Features que serão removidas
- `Removed`: Features removidas
- `Fixed`: Correções de bugs
- `Security`: Correções de segurança

## Versionamento

Seguimos [Semantic Versioning](https://semver.org/):
- **MAJOR**: Mudanças incompatíveis na API
- **MINOR**: Novas features (compatíveis)
- **PATCH**: Correções de bugs

---

**Última atualização**: 2025-01-16
