# 🎨 Sprint Frontend Integration - VMS v2

## 🎯 Objetivo
Integrar completamente o frontend React com todas as funcionalidades do backend implementadas nas Sprints 1-12.

---

## 📋 Análise: Backend vs Frontend Atual

### ✅ Backend Implementado (Sprints 1-12)
1. **Câmeras**: CRUD completo, SmartURLGenerator (Hikvision, Intelbras, Dahua)
2. **Streaming**: HLS, WebRTC, RTSP via MediaMTX
3. **Gravação**: 24/7 cíclica, retenção por plano, cleanup automático
4. **Clips**: Extração de trechos, armazenamento permanente
5. **LPR**: Análise sob demanda, detecção de placas
6. **Timeline**: Busca por período, playback, presigned URLs
7. **Admin**: Dashboards, estatísticas, health checks
8. **Plugins**: SDK, Registry, auto-discovery

### ❌ Frontend Atual (Incompleto)
- ❌ Não usa SmartURLGenerator
- ❌ Não implementa Timeline/Playback
- ❌ Não usa sistema de Clips
- ❌ LPR não integrado corretamente
- ❌ Falta gestão de gravações
- ❌ Falta seletor de layout (1x1, 2x2, 3x3, 4x4)
- ❌ Falta drag-and-drop de câmeras
- ❌ Falta controles de velocidade de playback
- ❌ Falta extração de clips da timeline

---

## 🎨 Telas a Implementar

### 1. Live View (Monitoramento em Tempo Real)
**Componentes**:
- Grid dinâmico (1x1, 2x2, 3x3, 4x4)
- Drag-and-drop de câmeras
- Overlay com controles (screenshot, gravação manual, áudio, stream quality)
- Sidebar com lista de câmeras (status online/offline)
- Fullscreen mode

**Endpoints Backend**:
- `GET /cameras` - Lista câmeras
- `GET /streaming/{camera_id}/urls` - URLs HLS/WebRTC
- `POST /streaming/{camera_id}/start` - Inicia stream
- `POST /streaming/{camera_id}/stop` - Para stream

### 2. Timeline & Playback
**Componentes**:
- Calendário lateral (dias com gravações destacados)
- Régua de timeline (zoom, cores por tipo)
- Controles de playback (play/pause, velocidade)
- Botão de extração de clip (marca A→B)

**Endpoints Backend**:
- `GET /recordings?camera_id={id}&start={ts}&end={ts}` - Busca gravações
- `GET /recordings/timeline?camera_id={id}&date={date}` - Timeline do dia
- `GET /recordings/{id}/playback` - Presigned URL
- `POST /clips` - Cria clip permanente

### 3. Gestão de Câmeras
**Componentes**:
- Modal "Adicionar Câmera" (SmartURLGenerator)
- Dropdown de fabricante (Hikvision, Intelbras, Dahua, Genérico)
- Botão "Testar Conexão"
- Tabela com editar/excluir
- Toggle "Gravação Ativa"

**Endpoints Backend**:
- `POST /cameras` - Cria câmera (usa SmartURLGenerator)
- `PUT /cameras/{id}` - Atualiza
- `DELETE /cameras/{id}` - Remove
- `POST /cameras/{id}/test` - Testa conexão
- `POST /recordings/{camera_id}/start` - Inicia gravação
- `POST /recordings/{camera_id}/stop` - Para gravação

### 4. Eventos e LPR
**Componentes**:
- Filtros (placa, câmera, data/hora)
- Grid de resultados (thumbnail, texto, confiança)
- Botão "Ver Contexto" (abre vídeo no momento exato)
- Botão "Exportar CSV"

**Endpoints Backend**:
- `GET /lpr/analyses?plate={plate}&camera_id={id}&start={ts}&end={ts}` - Busca análises
- `POST /clips/{id}/analyze/lpr` - Analisa clip
- `GET /lpr/export?format=csv` - Exporta CSV

### 5. Dashboard & Saúde
**Componentes**:
- Cards de status (câmeras online, storage, FPS)
- Gráficos (Prometheus/Grafana)
- Logs do sistema

**Endpoints Backend**:
- `GET /admin/dashboard/cameras` - Status câmeras
- `GET /admin/dashboard/plugins` - Status plugins
- `GET /admin/dashboard/lpr` - Estatísticas LPR
- `GET /health` - Health check

### 6. Configurações & LGPD
**Componentes**:
- Gestão de usuários (roles)
- Logs de auditoria
- Anonimização de áreas
- Relatório de dados

**Endpoints Backend**:
- `GET /users` - Lista usuários
- `POST /users` - Cria usuário
- `GET /audit-logs` - Logs de auditoria
- `POST /cameras/{id}/anonymize` - Aplica blur

---

## 📦 Tarefas de Implementação

### Fase 1: Serviços API (2 dias)
- [ ] Atualizar `api.ts` com todos os endpoints do backend
- [ ] Criar `streamingService` completo (HLS, WebRTC, RTSP)
- [ ] Criar `recordingService` (busca, timeline, playback)
- [ ] Criar `clipService` (criar, listar, deletar, analisar)
- [ ] Criar `lprService` (análises, filtros, export)
- [ ] Criar `adminService` (dashboards, health)

### Fase 2: Live View (3 dias)
- [ ] Componente `GridLayout` (1x1, 2x2, 3x3, 4x4)
- [ ] Componente `VideoPlayer` com overlay de controles
- [ ] Componente `CameraSidebar` com drag-and-drop
- [ ] Hook `useStreamManager` (gerencia múltiplos streams)
- [ ] Implementar screenshot (canvas capture)
- [ ] Implementar gravação manual (clip temporário)
- [ ] Seletor de qualidade (main/sub stream)

### Fase 3: Timeline & Playback (3 dias)
- [ ] Componente `Timeline` (régua com zoom)
- [ ] Componente `Calendar` (destaca dias com gravações)
- [ ] Componente `PlaybackControls` (play/pause, velocidade)
- [ ] Componente `ClipExtractor` (marca A→B)
- [ ] Hook `useRecordings` (busca e cache)
- [ ] Integração com presigned URLs do MinIO

### Fase 4: Gestão de Câmeras (2 dias)
- [ ] Modal `AddCameraModal` com SmartURLGenerator
- [ ] Dropdown de fabricantes
- [ ] Botão "Testar Conexão" com feedback visual
- [ ] Toggle "Gravação Ativa"
- [ ] Validação de formulário (Zod)

### Fase 5: LPR & Eventos (2 dias)
- [ ] Página `EventsPage` com filtros
- [ ] Componente `LPRCard` (thumbnail + texto)
- [ ] Modal `EventContextModal` (vídeo do momento)
- [ ] Função de export CSV
- [ ] Integração com análises LPR

### Fase 6: Dashboard (1 dia)
- [ ] Cards de estatísticas
- [ ] Gráficos (Chart.js ou Recharts)
- [ ] Integração com endpoints de admin

### Fase 7: LGPD & Segurança (2 dias)
- [ ] Gestão de usuários e roles
- [ ] Logs de auditoria
- [ ] Anonimização de áreas (canvas blur)
- [ ] Relatórios de dados

---

## 🛠️ Tecnologias Frontend

### Já Instaladas
- React 18 + TypeScript
- Vite
- TailwindCSS
- Zustand (state management)
- Axios
- HLS.js
- Lucide Icons

### A Instalar
- `react-grid-layout` - Grid drag-and-drop
- `react-player` - Player de vídeo avançado
- `date-fns` - Manipulação de datas
- `recharts` - Gráficos
- `react-hook-form` + `zod` - Formulários
- `react-hot-toast` - Notificações

---

## 📊 Estrutura de Pastas Proposta

```
frontend/src/
├── components/
│   ├── live/
│   │   ├── GridLayout.tsx
│   │   ├── VideoPlayer.tsx
│   │   ├── CameraSidebar.tsx
│   │   └── PlayerOverlay.tsx
│   ├── timeline/
│   │   ├── Timeline.tsx
│   │   ├── Calendar.tsx
│   │   ├── PlaybackControls.tsx
│   │   └── ClipExtractor.tsx
│   ├── cameras/
│   │   ├── AddCameraModal.tsx
│   │   ├── CameraTable.tsx
│   │   └── TestConnectionButton.tsx
│   ├── lpr/
│   │   ├── LPRCard.tsx
│   │   ├── LPRFilters.tsx
│   │   └── EventContextModal.tsx
│   └── dashboard/
│       ├── StatCard.tsx
│       └── Chart.tsx
├── hooks/
│   ├── useStreamManager.ts
│   ├── useRecordings.ts
│   ├── useLPR.ts
│   └── useWebSocket.ts
├── services/
│   ├── api.ts (atualizar)
│   ├── streaming.ts (novo)
│   ├── recording.ts (novo)
│   ├── clip.ts (novo)
│   ├── lpr.ts (novo)
│   └── admin.ts (novo)
├── pages/
│   ├── LiveViewPage.tsx (novo)
│   ├── TimelinePage.tsx (novo)
│   ├── CamerasPage.tsx (atualizar)
│   ├── EventsPage.tsx (novo)
│   ├── DashboardPage.tsx (atualizar)
│   └── SettingsPage.tsx (atualizar)
└── types/
    ├── camera.ts
    ├── stream.ts
    ├── recording.ts
    ├── clip.ts
    └── lpr.ts
```

---

## 🎯 Entregáveis

### Sprint Completo (15 dias)
1. ✅ Todos os serviços API integrados
2. ✅ Live View com grid dinâmico e drag-and-drop
3. ✅ Timeline & Playback funcionando
4. ✅ Gestão de câmeras com SmartURLGenerator
5. ✅ Sistema de LPR integrado
6. ✅ Dashboard com estatísticas
7. ✅ LGPD e segurança implementados

### Critérios de Aceitação
- [ ] Usuário consegue adicionar câmera usando SmartURLGenerator
- [ ] Usuário consegue visualizar múltiplas câmeras em grid
- [ ] Usuário consegue buscar gravações por período
- [ ] Usuário consegue extrair clips da timeline
- [ ] Usuário consegue buscar placas detectadas
- [ ] Usuário consegue ver estatísticas do sistema
- [ ] Todas as features do backend estão acessíveis no frontend

---

## 🚀 Próximos Passos

1. **Instalar dependências**
2. **Atualizar serviços API**
3. **Implementar Live View**
4. **Implementar Timeline**
5. **Integrar LPR**
6. **Polimento e testes**
