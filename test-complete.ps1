$API = "http://localhost/api"
$TOKEN = ""

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "🧪 TESTE COMPLETO VMS v2 - CÂMERAS REAIS" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# 1. LOGIN
Write-Host "1. AUTENTICAÇÃO" -ForegroundColor Yellow
$response = Invoke-RestMethod -Uri "$API/auth/login" -Method Post -Body (@{username="admin";password="admin123"} | ConvertTo-Json) -ContentType "application/json"
$TOKEN = $response.access_token

if ($TOKEN) {
    Write-Host "✓ Login OK" -ForegroundColor Green
    Write-Host "Token: $($TOKEN.Substring(0,20))..."
} else {
    Write-Host "✗ Login falhou!" -ForegroundColor Red
    exit
}
Write-Host ""

# 2. ADICIONAR CÂMERAS
Write-Host "2. ADICIONANDO CÂMERAS REAIS" -ForegroundColor Yellow

$cameras = @(
    @{name="Cam RTSP 1";rtsp_url="rtsp://admin:Camerite123@45.236.226.75:6053/cam/realmonitor?channel=1&subtype=0";location="Entrada";recording=$true;lpr_enabled=$true},
    @{name="Cam RTSP 2";rtsp_url="rtsp://admin:Camerite123@45.236.226.75:6052/cam/realmonitor?channel=1&subtype=0";location="Estacionamento";recording=$true;lpr_enabled=$true},
    @{name="Cam RTSP 3";rtsp_url="rtsp://admin:Camerite@186.226.193.111:602/h264/ch1/main/av_stream";location="Corredor";recording=$true;lpr_enabled=$false},
    @{name="Cam RTMP 1";rtsp_url="rtmp://inst-qbpq0-srs-rtmp-intelbras.camerite.services:1935/record/7KOM27158021H.stream";location="Área Externa";recording=$true;lpr_enabled=$false}
)

foreach ($cam in $cameras) {
    try {
        Invoke-RestMethod -Uri "$API/admin/cameras" -Method Post -Headers @{Authorization="Bearer $TOKEN"} -Body ($cam | ConvertTo-Json) -ContentType "application/json" | Out-Null
        Write-Host "✓ Câmera $($cam.name) adicionada" -ForegroundColor Green
    } catch {
        Write-Host "✗ Erro ao adicionar $($cam.name)" -ForegroundColor Red
    }
}
Write-Host ""

# 3. LISTAR CÂMERAS
Write-Host "3. LISTAR CÂMERAS" -ForegroundColor Yellow
try {
    $cams = Invoke-RestMethod -Uri "$API/admin/cameras" -Headers @{Authorization="Bearer $TOKEN"}
    Write-Host "✓ Total de câmeras: $($cams.cameras.Count)" -ForegroundColor Green
    $cams.cameras | ForEach-Object { Write-Host "  - $($_.name) [$($_.status)]" }
} catch {
    Write-Host "✗ Erro ao listar câmeras" -ForegroundColor Red
}
Write-Host ""

# 4. DASHBOARD
Write-Host "4. DASHBOARD" -ForegroundColor Yellow
try {
    $dash = Invoke-RestMethod -Uri "$API/admin/dashboard/cameras" -Headers @{Authorization="Bearer $TOKEN"}
    Write-Host "✓ Dashboard: $($dash.total) total, $($dash.online) online" -ForegroundColor Green
} catch {
    Write-Host "✗ Erro no dashboard" -ForegroundColor Red
}
Write-Host ""

# 5. LPR
Write-Host "5. LPR" -ForegroundColor Yellow
try {
    $lpr = Invoke-RestMethod -Uri "$API/admin/lpr" -Headers @{Authorization="Bearer $TOKEN"}
    Write-Host "✓ Análises LPR: $($lpr.analyses.Count)" -ForegroundColor Green
} catch {
    Write-Host "✗ Erro ao buscar LPR" -ForegroundColor Red
}
Write-Host ""

# 6. EVENTOS
Write-Host "6. EVENTOS" -ForegroundColor Yellow
try {
    $events = Invoke-RestMethod -Uri "$API/admin/events" -Headers @{Authorization="Bearer $TOKEN"}
    Write-Host "✓ Eventos: $($events.events.Count)" -ForegroundColor Green
} catch {
    Write-Host "✗ Erro ao buscar eventos" -ForegroundColor Red
}
Write-Host ""

# 7. USUÁRIOS
Write-Host "7. USUÁRIOS" -ForegroundColor Yellow
try {
    $users = Invoke-RestMethod -Uri "$API/admin/users" -Headers @{Authorization="Bearer $TOKEN"}
    Write-Host "✓ Usuários: $($users.users.Count)" -ForegroundColor Green
} catch {
    Write-Host "✗ Erro ao buscar usuários" -ForegroundColor Red
}
Write-Host ""

# 8. CONFIGURAÇÕES
Write-Host "8. CONFIGURAÇÕES" -ForegroundColor Yellow
try {
    $settings = Invoke-RestMethod -Uri "$API/admin/settings" -Headers @{Authorization="Bearer $TOKEN"}
    Write-Host "✓ Retenção: $($settings.recording_retention_days) dias" -ForegroundColor Green
    Write-Host "✓ LPR Threshold: $($settings.lpr_confidence_threshold)" -ForegroundColor Green
} catch {
    Write-Host "✗ Erro ao buscar configurações" -ForegroundColor Red
}
Write-Host ""

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "✅ TESTE COMPLETO FINALIZADO!" -ForegroundColor Green
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Acesse: http://localhost" -ForegroundColor Cyan
Write-Host "Login: admin / admin123" -ForegroundColor Cyan
