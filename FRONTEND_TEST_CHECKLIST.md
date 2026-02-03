# ✅ CHECKLIST COMPLETO - TESTE FRONTEND VMS v2

## 🔐 1. LOGIN (http://localhost)

### Teste 1.1: Login com credenciais corretas
- [ ] Abrir http://localhost
- [ ] Inserir username: `admin`
- [ ] Inserir password: `admin123`
- [ ] Clicar em "Entrar"
- [ ] ✅ Deve redirecionar para Dashboard

### Teste 1.2: Login com credenciais incorretas
- [ ] Tentar login com senha errada
- [ ] ✅ Deve mostrar erro

---

## 📊 2. DASHBOARD

### Teste 2.1: Visualizar estatísticas
- [ ] Verificar card "Total de Câmeras" (deve mostrar número)
- [ ] Verificar card "Câmeras Online" (deve mostrar número)
- [ ] Verificar card "Gravando" (deve mostrar número)
- [ ] Verificar card "Análises LPR" (deve mostrar número)
- [ ] ✅ Todos os cards devem ter números

### Teste 2.2: Status do sistema
- [ ] Verificar "Status do Sistema"
- [ ] Deve mostrar "Serviço de Streaming: Online"
- [ ] Deve mostrar "Serviço de Gravação: Online"
- [ ] Deve mostrar "Serviço LPR: Online"
- [ ] ✅ Todos com indicador verde

### Teste 2.3: Eventos recentes
- [ ] Verificar seção "Eventos Recentes"
- [ ] Deve listar últimos 5 eventos
- [ ] ✅ Eventos devem ter timestamp

---

## 📹 3. CÂMERAS

### Teste 3.1: Listar câmeras
- [ ] Clicar em "Câmeras" no menu
- [ ] ✅ Deve mostrar grid com câmeras cadastradas
- [ ] Cada card deve ter: nome, localização, status (verde/vermelho)

### Teste 3.2: Criar nova câmera
- [ ] Clicar em "Nova Câmera"
- [ ] Preencher:
  - Nome: `Teste Câmera 1`
  - URL RTSP: `rtsp://admin:Camerite123@45.236.226.75:6053/cam/realmonitor?channel=1&subtype=0`
  - Localização: `Teste`
  - Marcar "Gravação"
  - Marcar "LPR"
- [ ] Clicar em "Salvar"
- [ ] ✅ Câmera deve aparecer na lista

### Teste 3.3: Editar câmera
- [ ] Clicar em "Editar" em uma câmera
- [ ] Alterar nome para `Câmera Editada`
- [ ] Clicar em "Salvar"
- [ ] ✅ Nome deve ser atualizado

### Teste 3.4: Deletar câmera
- [ ] Clicar em "Excluir" em uma câmera
- [ ] Confirmar exclusão
- [ ] ✅ Câmera deve sumir da lista

---

## 🎥 4. AO VIVO

### Teste 4.1: Visualizar grid 2x2
- [ ] Clicar em "Ao Vivo" no menu
- [ ] Verificar grid 2x2 (padrão)
- [ ] ✅ Deve mostrar 4 slots

### Teste 4.2: Selecionar câmera
- [ ] No primeiro slot, selecionar uma câmera
- [ ] ✅ Player HLS deve aparecer (ou mensagem de erro se stream não existir)

### Teste 4.3: Mudar layout
- [ ] Clicar em "1x1"
- [ ] ✅ Deve mostrar 1 slot grande
- [ ] Clicar em "3x3"
- [ ] ✅ Deve mostrar 9 slots
- [ ] Clicar em "4x4"
- [ ] ✅ Deve mostrar 16 slots

### Teste 4.4: Status da câmera
- [ ] Verificar indicador de status (verde/vermelho)
- [ ] ✅ Deve corresponder ao status da câmera

---

## 📼 5. GRAVAÇÕES

### Teste 5.1: Listar gravações
- [ ] Clicar em "Gravações" no menu
- [ ] ✅ Deve mostrar tabela (pode estar vazia)

### Teste 5.2: Buscar por câmera
- [ ] Selecionar uma câmera no filtro
- [ ] Clicar em "Buscar"
- [ ] ✅ Deve filtrar resultados

### Teste 5.3: Buscar por período
- [ ] Selecionar data início
- [ ] Selecionar data fim
- [ ] Clicar em "Buscar"
- [ ] ✅ Deve filtrar por período

### Teste 5.4: Reproduzir gravação
- [ ] Se houver gravações, clicar em "Reproduzir"
- [ ] ✅ Player HLS deve abrir
- [ ] ✅ Vídeo deve reproduzir

---

## 🚗 6. LPR (Reconhecimento de Placas)

### Teste 6.1: Listar análises
- [ ] Clicar em "LPR" no menu
- [ ] ✅ Deve mostrar grid de análises (pode estar vazio)

### Teste 6.2: Buscar por placa
- [ ] Digitar placa: `ABC1234`
- [ ] Clicar em "Buscar"
- [ ] ✅ Deve filtrar por placa

### Teste 6.3: Buscar por câmera
- [ ] Selecionar câmera
- [ ] Clicar em "Buscar"
- [ ] ✅ Deve filtrar por câmera

### Teste 6.4: Visualizar imagem
- [ ] Se houver análises, clicar na imagem
- [ ] ✅ Modal com imagem ampliada deve abrir
- [ ] Clicar fora do modal
- [ ] ✅ Modal deve fechar

### Teste 6.5: Badge de confiança
- [ ] Verificar badge de confiança (%)
- [ ] ✅ Verde (>90%), Amarelo (70-90%), Vermelho (<70%)

---

## 📋 7. EVENTOS

### Teste 7.1: Listar eventos
- [ ] Clicar em "Eventos" no menu
- [ ] ✅ Deve mostrar lista de eventos

### Teste 7.2: Filtrar por severidade
- [ ] Clicar em "critical"
- [ ] ✅ Deve mostrar apenas eventos críticos
- [ ] Clicar em "warning"
- [ ] ✅ Deve mostrar apenas avisos
- [ ] Clicar em "info"
- [ ] ✅ Deve mostrar apenas informativos
- [ ] Clicar em "Todos"
- [ ] ✅ Deve mostrar todos

### Teste 7.3: Auto-refresh
- [ ] Aguardar 5 segundos
- [ ] ✅ Lista deve atualizar automaticamente

---

## 👥 8. USUÁRIOS

### Teste 8.1: Listar usuários
- [ ] Clicar em "Usuários" no menu
- [ ] ✅ Deve mostrar tabela com usuários

### Teste 8.2: Criar usuário
- [ ] Clicar em "Novo Usuário"
- [ ] Preencher:
  - Username: `operador1`
  - Password: `op123`
  - Função: `Operador`
- [ ] Clicar em "Salvar"
- [ ] ✅ Usuário deve aparecer na tabela

### Teste 8.3: Editar usuário
- [ ] Clicar em "Editar" no usuário criado
- [ ] Alterar função para "Administrador"
- [ ] Clicar em "Salvar"
- [ ] ✅ Badge deve mudar para "admin"

### Teste 8.4: Deletar usuário
- [ ] Clicar em "Excluir" no usuário
- [ ] Confirmar exclusão
- [ ] ✅ Usuário deve sumir da tabela

---

## ⚙️ 9. CONFIGURAÇÕES

### Teste 9.1: Visualizar configurações
- [ ] Clicar em "Configurações" no menu
- [ ] ✅ Deve mostrar formulário com todas as opções

### Teste 9.2: Alterar retenção de gravações
- [ ] Alterar "Retenção de Gravações" para 60 dias
- [ ] Clicar em "Salvar Configurações"
- [ ] ✅ Deve mostrar "Salvo com sucesso!"

### Teste 9.3: Alterar threshold LPR
- [ ] Alterar "Confiança Mínima" para 0.85
- [ ] Clicar em "Salvar Configurações"
- [ ] ✅ Deve salvar

### Teste 9.4: Habilitar alertas
- [ ] Marcar "Habilitar Alertas por E-mail"
- [ ] Preencher e-mails
- [ ] Clicar em "Salvar Configurações"
- [ ] ✅ Deve salvar

---

## 🎨 10. UI/UX

### Teste 10.1: Navegação
- [ ] Clicar em cada item do menu
- [ ] ✅ Deve navegar sem erros
- [ ] Item ativo deve estar destacado (azul)

### Teste 10.2: Responsividade
- [ ] Redimensionar janela para mobile (< 768px)
- [ ] ✅ Layout deve adaptar
- [ ] ✅ Sidebar deve funcionar

### Teste 10.3: Loading states
- [ ] Ao carregar dados, deve mostrar loading
- [ ] ✅ Spinner ou skeleton loader

### Teste 10.4: Feedback de ações
- [ ] Ao criar/editar/deletar
- [ ] ✅ Deve mostrar feedback visual

---

## 🔄 11. LOGOUT

### Teste 11.1: Fazer logout
- [ ] Clicar em "Sair" no menu
- [ ] ✅ Deve voltar para tela de login
- [ ] ✅ Token deve ser removido

### Teste 11.2: Tentar acessar sem login
- [ ] Após logout, tentar acessar http://localhost
- [ ] ✅ Deve redirecionar para login

---

## 🐛 12. TESTES DE ERRO

### Teste 12.1: Erro de rede
- [ ] Desligar API: `docker-compose stop api`
- [ ] Tentar criar câmera
- [ ] ✅ Deve mostrar erro
- [ ] Religar API: `docker-compose start api`

### Teste 12.2: Dados inválidos
- [ ] Tentar criar câmera sem nome
- [ ] ✅ Deve mostrar erro de validação

### Teste 12.3: Timeout
- [ ] Aguardar muito tempo em uma página
- [ ] ✅ Não deve dar erro

---

## 📊 RESUMO

### Funcionalidades Testadas:
- [ ] Login/Logout
- [ ] Dashboard
- [ ] Câmeras (CRUD)
- [ ] Ao Vivo (Grid + Player)
- [ ] Gravações (Busca + Reprodução)
- [ ] LPR (Busca + Visualização)
- [ ] Eventos (Lista + Filtros)
- [ ] Usuários (CRUD)
- [ ] Configurações (Leitura + Escrita)
- [ ] Navegação
- [ ] UI/UX
- [ ] Tratamento de erros

### Resultado:
- ✅ Passou: ___/12
- ❌ Falhou: ___/12
- ⚠️ Parcial: ___/12

---

## 🚀 PRÓXIMOS PASSOS

Se todos os testes passarem:
1. ✅ Backend funcionando
2. ✅ Frontend funcionando
3. ✅ Integração OK

Se houver falhas:
1. Anotar quais testes falharam
2. Verificar logs: `docker-compose logs api`
3. Verificar console do navegador (F12)
4. Reportar erros específicos

---

## 📝 NOTAS

- Alguns testes podem falhar se não houver dados (gravações, LPR)
- Stream ao vivo só funciona com câmeras RTSP reais conectadas
- Teste em navegadores diferentes: Chrome, Firefox, Edge
- Teste em resoluções diferentes: Desktop, Tablet, Mobile

---

**Data do Teste**: ___________
**Testado por**: ___________
**Navegador**: ___________
**Resolução**: ___________
