#!/bin/bash

echo "=========================================="
echo "🧪 TESTE COMPLETO VMS v2 - CÂMERAS REAIS"
echo "=========================================="
echo ""

API="http://localhost/api"
TOKEN=""

# Cores
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Função para testar endpoint
test_endpoint() {
    local method=$1
    local endpoint=$2
    local data=$3
    local desc=$4
    
    echo -n "Testing $desc... "
    
    if [ -z "$data" ]; then
        response=$(curl -s -w "\n%{http_code}" -X $method "$API$endpoint" \
            -H "Authorization: Bearer $TOKEN" \
            -H "Content-Type: application/json")
    else
        response=$(curl -s -w "\n%{http_code}" -X $method "$API$endpoint" \
            -H "Authorization: Bearer $TOKEN" \
            -H "Content-Type: application/json" \
            -d "$data")
    fi
    
    http_code=$(echo "$response" | tail -n1)
    body=$(echo "$response" | head -n-1)
    
    if [ "$http_code" -ge 200 ] && [ "$http_code" -lt 300 ]; then
        echo -e "${GREEN}✓ OK ($http_code)${NC}"
        return 0
    else
        echo -e "${RED}✗ FAIL ($http_code)${NC}"
        echo "Response: $body"
        return 1
    fi
}

# 1. LOGIN
echo "=========================================="
echo "1. AUTENTICAÇÃO"
echo "=========================================="

response=$(curl -s -X POST "$API/auth/login" \
    -H "Content-Type: application/json" \
    -d '{"username":"admin","password":"admin123"}')

TOKEN=$(echo $response | grep -o '"access_token":"[^"]*' | cut -d'"' -f4)

if [ -z "$TOKEN" ]; then
    echo -e "${RED}✗ Login falhou!${NC}"
    echo "Response: $response"
    exit 1
fi

echo -e "${GREEN}✓ Login OK${NC}"
echo "Token: ${TOKEN:0:20}..."
echo ""

# 2. ADICIONAR CÂMERAS REAIS
echo "=========================================="
echo "2. ADICIONANDO CÂMERAS REAIS"
echo "=========================================="

cameras=(
    '{"name":"Cam RTSP 1","rtsp_url":"rtsp://admin:Camerite123@45.236.226.75:6053/cam/realmonitor?channel=1&subtype=0","location":"Entrada","recording":true,"lpr_enabled":true}'
    '{"name":"Cam RTSP 2","rtsp_url":"rtsp://admin:Camerite123@45.236.226.75:6052/cam/realmonitor?channel=1&subtype=0","location":"Estacionamento","recording":true,"lpr_enabled":true}'
    '{"name":"Cam RTSP 3","rtsp_url":"rtsp://admin:Camerite123@45.236.226.72:6049/cam/realmonitor?channel=1&subtype=0","location":"Saída","recording":false,"lpr_enabled":false}'
    '{"name":"Cam RTSP 4","rtsp_url":"rtsp://admin:Camerite@186.226.193.111:602/h264/ch1/main/av_stream","location":"Corredor","recording":true,"lpr_enabled":false}'
    '{"name":"Cam RTSP 5","rtsp_url":"rtsp://admin:Camerite@170.84.217.84:603/h264/ch1/main/av_stream","location":"Recepção","recording":true,"lpr_enabled":true}'
    '{"name":"Cam RTMP 1","rtsp_url":"rtmp://inst-qbpq0-srs-rtmp-intelbras.camerite.services:1935/record/7KOM27158021H.stream","location":"Área Externa","recording":true,"lpr_enabled":false}'
    '{"name":"Cam RTMP 2","rtsp_url":"rtmp://inst-iwvio-srs-rtmp-intelbras.camerite.services:1935/record/7KOM27157189T.stream","location":"Garagem","recording":true,"lpr_enabled":true}'
)

for i in "${!cameras[@]}"; do
    test_endpoint "POST" "/admin/cameras" "${cameras[$i]}" "Adicionar Câmera $((i+1))"
done
echo ""

# 3. LISTAR CÂMERAS
echo "=========================================="
echo "3. LISTAR CÂMERAS"
echo "=========================================="
test_endpoint "GET" "/admin/cameras" "" "Listar todas as câmeras"
echo ""

# 4. DASHBOARD
echo "=========================================="
echo "4. DASHBOARD"
echo "=========================================="
test_endpoint "GET" "/admin/dashboard/cameras" "" "Dashboard de câmeras"
test_endpoint "GET" "/admin/dashboard/lpr" "" "Dashboard LPR"
test_endpoint "GET" "/admin/dashboard/plugins" "" "Dashboard de plugins"
echo ""

# 5. STREAMING
echo "=========================================="
echo "5. STREAMING"
echo "=========================================="

# Pegar ID da primeira câmera
camera_id=$(curl -s "$API/admin/cameras" -H "Authorization: Bearer $TOKEN" | grep -o '"id":"[^"]*' | head -1 | cut -d'"' -f4)

if [ ! -z "$camera_id" ]; then
    test_endpoint "POST" "/streams/start" "{\"camera_id\":\"$camera_id\",\"rtsp_source_url\":\"rtsp://admin:Camerite123@45.236.226.75:6053/cam/realmonitor?channel=1&subtype=0\"}" "Iniciar stream"
    test_endpoint "GET" "/streams/$camera_id/urls" "" "Obter URLs do stream"
    test_endpoint "GET" "/streams/$camera_id/status" "" "Status do stream"
    test_endpoint "GET" "/streams/" "" "Listar todos os streams"
    test_endpoint "POST" "/streams/stop/$camera_id" "" "Parar stream"
fi
echo ""

# 6. GRAVAÇÕES
echo "=========================================="
echo "6. GRAVAÇÕES"
echo "=========================================="
test_endpoint "GET" "/admin/recordings" "" "Listar gravações"
test_endpoint "GET" "/admin/recordings?camera_id=1" "" "Buscar gravações por câmera"
echo ""

# 7. LPR
echo "=========================================="
echo "7. LPR (Reconhecimento de Placas)"
echo "=========================================="
test_endpoint "GET" "/admin/lpr" "" "Listar análises LPR"
test_endpoint "GET" "/admin/lpr?plate=ABC1234" "" "Buscar por placa"
test_endpoint "GET" "/admin/lpr?camera_id=1" "" "Buscar LPR por câmera"
echo ""

# 8. EVENTOS
echo "=========================================="
echo "8. EVENTOS"
echo "=========================================="
test_endpoint "GET" "/admin/events" "" "Listar eventos"
test_endpoint "GET" "/admin/events?severity=critical" "" "Filtrar eventos críticos"
test_endpoint "GET" "/admin/events?limit=5" "" "Limitar eventos"
echo ""

# 9. USUÁRIOS
echo "=========================================="
echo "9. USUÁRIOS"
echo "=========================================="
test_endpoint "GET" "/admin/users" "" "Listar usuários"
test_endpoint "POST" "/admin/users" '{"username":"operador","password":"op123","role":"operator"}' "Criar usuário"

# Pegar ID do usuário criado
user_id=$(curl -s "$API/admin/users" -H "Authorization: Bearer $TOKEN" | grep -o '"id":"[^"]*' | tail -1 | cut -d'"' -f4)

if [ ! -z "$user_id" ]; then
    test_endpoint "PUT" "/admin/users/$user_id" '{"role":"admin"}' "Atualizar usuário"
    test_endpoint "DELETE" "/admin/users/$user_id" "" "Deletar usuário"
fi
echo ""

# 10. CONFIGURAÇÕES
echo "=========================================="
echo "10. CONFIGURAÇÕES"
echo "=========================================="
test_endpoint "GET" "/admin/settings" "" "Obter configurações"
test_endpoint "PUT" "/admin/settings" '{"recording_retention_days":30,"lpr_confidence_threshold":0.8}' "Atualizar configurações"
echo ""

# 11. CLIPS
echo "=========================================="
echo "11. CLIPS"
echo "=========================================="
test_endpoint "GET" "/clips/" "" "Listar clips"
test_endpoint "POST" "/clips/" "{\"camera_id\":\"$camera_id\",\"title\":\"Teste\",\"start_time\":\"2024-01-01T10:00:00\",\"end_time\":\"2024-01-01T10:05:00\",\"source_recording_path\":\"/recordings/test.mp4\"}" "Criar clip"
echo ""

# 12. PLUGINS
echo "=========================================="
echo "12. PLUGINS"
echo "=========================================="
test_endpoint "GET" "/plugins/" "" "Listar plugins"
echo ""

# 13. ATUALIZAR CÂMERA
echo "=========================================="
echo "13. ATUALIZAR CÂMERA"
echo "=========================================="
if [ ! -z "$camera_id" ]; then
    test_endpoint "PUT" "/admin/cameras/$camera_id" '{"name":"Câmera Atualizada","location":"Nova Localização"}' "Atualizar câmera"
fi
echo ""

# 14. DELETAR CÂMERA
echo "=========================================="
echo "14. DELETAR CÂMERA (última adicionada)"
echo "=========================================="
last_camera_id=$(curl -s "$API/admin/cameras" -H "Authorization: Bearer $TOKEN" | grep -o '"id":"[^"]*' | tail -1 | cut -d'"' -f4)

if [ ! -z "$last_camera_id" ]; then
    test_endpoint "DELETE" "/admin/cameras/$last_camera_id" "" "Deletar câmera"
fi
echo ""

# RESUMO
echo "=========================================="
echo "📊 TESTE COMPLETO FINALIZADO"
echo "=========================================="
echo ""
echo "✅ Todas as funcionalidades foram testadas!"
echo ""
echo "Acesse o frontend em: http://localhost"
echo "Login: admin / admin123"
echo ""
