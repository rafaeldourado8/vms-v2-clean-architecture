# 🚀 Frontend Integration - Guia de Implementação

## ✅ O que foi criado

### 📁 Serviços API (100% integrados com backend)
- ✅ `services/camera.ts` - CRUD de câmeras + SmartURLGenerator
- ✅ `services/streaming.ts` - HLS, WebRTC, RTSP
- ✅ `services/recording.ts` - Gravações, timeline, playback
- ✅ `services/clip.ts` - Clips permanentes + análise LPR
- ✅ `services/lpr.ts` - Busca de placas, estatísticas, export
- ✅ `services/admin.ts` - Dashboards, health, logs

### 🎨 Componentes Live View
- ✅ `GridLayoutSelector` - Seletor de layout (1x1, 2x2, 3x3, 4x4)
- ✅ `CameraSidebar` - Lista de câmeras com drag-and-drop
- ✅ `VideoPlayer` - Player HLS com overlay de controles
- ✅ `LiveViewPage` - Página completa de monitoramento

### 📋 Documentação
- ✅ `SPRINT_FRONTEND_INTEGRATION.md` - Plano completo de integração

---

## 🔧 Próximos Passos

### 1. Instalar Dependências (5 min)
```bash
cd frontend
npm install react-hook-form zod date-fns recharts react-hot-toast
```

### 2. Atualizar Rotas (10 min)
Adicionar no `App.tsx`:
```tsx
import LiveViewPage from '@/pages/LiveViewPage'

// Adicionar rota
<Route path="/live" element={<LiveViewPage />} />
```

### 3. Testar Live View (15 min)
1. Adicionar câmera via API
2. Acessar `/live`
3. Arrastar câmera para o grid
4. Testar controles (screenshot, mute, recording)

### 4. Implementar Timeline (3 dias)
Componentes necessários:
- `Timeline.tsx` - Régua de tempo com zoom
- `Calendar.tsx` - Calendário com dias destacados
- `PlaybackControls.tsx` - Play/pause, velocidade
- `ClipExtractor.tsx` - Marca A→B para criar clip
- `TimelinePage.tsx` - Página completa

### 5. Implementar Gestão de Câmeras (2 dias)
Componentes necessários:
- `AddCameraModal.tsx` - Modal com SmartURLGenerator
- `ManufacturerSelector.tsx` - Dropdown (Hikvision, Intelbras, Dahua)
- `TestConnectionButton.tsx` - Testa conexão com feedback
- Atualizar `CamerasPage.tsx`

### 6. Implementar LPR (2 dias)
Componentes necessários:
- `LPRFilters.tsx` - Filtros de busca
- `LPRCard.tsx` - Card de resultado
- `EventContextModal.tsx` - Modal com vídeo do momento
- `EventsPage.tsx` - Página completa

### 7. Atualizar Dashboard (1 dia)
- Integrar com `adminService`
- Adicionar cards de estatísticas
- Adicionar gráficos (Recharts)

---

## 🎯 Features Implementadas

### Live View ✅
- [x] Grid dinâmico (1x1, 2x2, 3x3, 4x4)
- [x] Drag-and-drop de câmeras
- [x] Player HLS com overlay
- [x] Screenshot (download .jpg)
- [x] Gravação manual (botão)
- [x] Toggle de áudio
- [x] Status online/offline
- [x] Fullscreen mode

### Serviços API ✅
- [x] SmartURLGenerator integrado
- [x] Streaming (start, stop, URLs)
- [x] Gravações (busca, timeline, playback)
- [x] Clips (criar, listar, deletar, analisar)
- [x] LPR (busca, stats, export CSV/PDF)
- [x] Admin (dashboards, health, logs)

---

## 📊 Endpoints Backend Utilizados

### Câmeras
- `GET /cameras` - Lista câmeras
- `POST /cameras` - Cria câmera (SmartURLGenerator)
- `PUT /cameras/{id}` - Atualiza
- `DELETE /cameras/{id}` - Remove
- `POST /cameras/test` - Testa conexão
- `GET /cameras/{id}/snapshot` - Snapshot

### Streaming
- `POST /streaming/{id}/start` - Inicia stream
- `POST /streaming/{id}/stop` - Para stream
- `GET /streaming/{id}/urls` - URLs (HLS, WebRTC, RTSP)
- `GET /streaming/{id}/status` - Status do stream

### Gravações
- `GET /recordings` - Busca por período
- `GET /recordings/timeline` - Timeline do dia
- `GET /recordings/{id}/playback` - Presigned URL
- `POST /recordings/{id}/start` - Inicia gravação
- `POST /recordings/{id}/stop` - Para gravação

### Clips
- `GET /clips` - Lista clips
- `POST /clips` - Cria clip
- `DELETE /clips/{id}` - Remove clip
- `POST /clips/{id}/analyze/lpr` - Analisa LPR
- `GET /clips/{id}/analysis` - Resultado análise

### LPR
- `GET /lpr/analyses` - Busca análises
- `GET /lpr/stats` - Estatísticas
- `GET /lpr/export` - Export CSV/PDF

### Admin
- `GET /admin/dashboard/cameras` - Dashboard câmeras
- `GET /admin/dashboard/plugins` - Dashboard plugins
- `GET /admin/dashboard/lpr` - Dashboard LPR
- `GET /admin/storage/stats` - Estatísticas storage
- `GET /health` - Health check

---

## 🎨 Telas Faltantes

### 1. Timeline & Playback (Prioridade Alta)
- Busca de gravações por período
- Régua de timeline com zoom
- Playback com controles de velocidade
- Extração de clips (marca A→B)

### 2. Gestão de Câmeras (Prioridade Alta)
- Modal com SmartURLGenerator
- Dropdown de fabricantes
- Teste de conexão
- Toggle de gravação

### 3. Eventos LPR (Prioridade Média)
- Filtros de busca
- Grid de resultados
- Ver contexto (vídeo do momento)
- Export CSV/PDF

### 4. Dashboard (Prioridade Média)
- Cards de estatísticas
- Gráficos de uso
- Logs do sistema

### 5. LGPD (Prioridade Baixa)
- Gestão de usuários
- Logs de auditoria
- Anonimização de áreas

---

## 💡 Dicas de Implementação

### Performance
- Use `React.memo` nos componentes de vídeo
- Implemente lazy loading para o grid
- Use Web Workers para processamento pesado
- Cache de dados com React Query

### UX
- Feedback visual em todas as ações
- Loading states consistentes
- Error boundaries
- Toast notifications

### Segurança
- Validação de formulários com Zod
- Sanitização de inputs
- HTTPS obrigatório
- Tokens JWT com refresh

---

## 📝 Checklist de Integração

### Fase 1: Live View ✅
- [x] Serviços API criados
- [x] Componentes de grid
- [x] Drag-and-drop
- [x] Player HLS
- [x] Controles de overlay

### Fase 2: Timeline (Próximo)
- [ ] Componente Timeline
- [ ] Calendário
- [ ] Playback controls
- [ ] Clip extractor
- [ ] Integração com backend

### Fase 3: Câmeras (Próximo)
- [ ] Modal de adicionar
- [ ] SmartURLGenerator UI
- [ ] Teste de conexão
- [ ] CRUD completo

### Fase 4: LPR (Próximo)
- [ ] Filtros de busca
- [ ] Grid de resultados
- [ ] Modal de contexto
- [ ] Export CSV/PDF

### Fase 5: Dashboard (Próximo)
- [ ] Cards de stats
- [ ] Gráficos
- [ ] Health checks
- [ ] Logs

---

## 🚀 Como Testar

### 1. Subir o Backend
```bash
docker-compose up -d
```

### 2. Subir o Frontend
```bash
cd frontend
npm run dev
```

### 3. Adicionar Câmera (via API)
```bash
curl -X POST http://localhost:8000/cameras \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Câmera 1",
    "manufacturer": "hikvision",
    "ip_address": "192.168.1.100",
    "port": 554,
    "username": "admin",
    "password": "admin123"
  }'
```

### 4. Testar Live View
1. Acessar `http://localhost:5173/live`
2. Arrastar câmera da sidebar para o grid
3. Testar controles (screenshot, mute, recording)
4. Mudar layout (1x1, 2x2, 3x3, 4x4)
5. Testar fullscreen

---

## 📚 Recursos

- [HLS.js Docs](https://github.com/video-dev/hls.js/)
- [React Hook Form](https://react-hook-form.com/)
- [Recharts](https://recharts.org/)
- [TailwindCSS](https://tailwindcss.com/)
