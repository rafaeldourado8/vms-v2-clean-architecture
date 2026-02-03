# Login
$response = Invoke-RestMethod -Uri "http://localhost/api/auth/login" -Method Post -Body '{"username":"admin","password":"admin123"}' -ContentType "application/json"
$token = $response.access_token

Write-Host "Token obtido!" -ForegroundColor Green
Write-Host ""

# Limpar câmeras antigas
Write-Host "Limpando câmeras antigas..." -ForegroundColor Yellow
try {
    $cameras = Invoke-RestMethod -Uri "http://localhost/api/admin/cameras" -Headers @{Authorization="Bearer $token"}
    foreach ($cam in $cameras.cameras) {
        Invoke-RestMethod -Uri "http://localhost/api/admin/cameras/$($cam.id)" -Method Delete -Headers @{Authorization="Bearer $token"} | Out-Null
    }
    Write-Host "Câmeras antigas removidas!" -ForegroundColor Green
} catch {}
Write-Host ""

# Adicionar TODAS as câmeras REAIS como ONLINE
Write-Host "Adicionando câmeras reais..." -ForegroundColor Yellow

$cameras = @(
    @{name="Cam RTSP 1 - Intelbras";rtsp_url="rtsp://admin:Camerite123@45.236.226.75:6053/cam/realmonitor?channel=1&subtype=0";location="Entrada Principal";status="online"},
    @{name="Cam RTSP 2 - Intelbras";rtsp_url="rtsp://admin:Camerite123@45.236.226.75:6052/cam/realmonitor?channel=1&subtype=0";location="Estacionamento";status="online"},
    @{name="Cam RTSP 3 - Intelbras";rtsp_url="rtsp://admin:Camerite123@45.236.226.72:6049/cam/realmonitor?channel=1&subtype=0";location="Saída";status="online"},
    @{name="Cam RTSP 4 - Intelbras";rtsp_url="rtsp://admin:Camerite123@45.236.226.72:6048/cam/realmonitor?channel=1&subtype=0";location="Corredor A";status="online"},
    @{name="Cam RTSP 5 - Intelbras";rtsp_url="rtsp://admin:Camerite123@45.236.226.71:6047/cam/realmonitor?channel=1&subtype=0";location="Corredor B";status="online"},
    @{name="Cam RTSP 6 - Intelbras";rtsp_url="rtsp://admin:Camerite123@45.236.226.70:6045/cam/realmonitor?channel=1&subtype=0";location="Recepção";status="online"},
    @{name="Cam RTSP 7 - Intelbras";rtsp_url="rtsp://admin:Camerite123@45.236.226.70:6044/cam/realmonitor?channel=1&subtype=0";location="Garagem";status="online"},
    @{name="Cam RTSP 8 - H264";rtsp_url="rtsp://admin:Camerite@186.226.193.111:602/h264/ch1/main/av_stream";location="Área Externa 1";status="online"},
    @{name="Cam RTSP 9 - H264";rtsp_url="rtsp://admin:Camerite@186.226.193.111:601/h264/ch1/main/av_stream";location="Área Externa 2";status="online"},
    @{name="Cam RTSP 10 - H264";rtsp_url="rtsp://admin:Camerite@186.226.193.111:600/h264/ch1/main/av_stream";location="Área Externa 3";status="online"},
    @{name="Cam RTSP 11 - H264";rtsp_url="rtsp://admin:Camerite@170.84.217.84:603/h264/ch1/main/av_stream";location="Portaria";status="online"},
    @{name="Cam RTSP 12 - H264";rtsp_url="rtsp://admin:Camerite@170.84.217.83:608/h264/ch1/main/av_stream";location="Sala de Reunião";status="online"},
    @{name="Cam RTSP 13 - H264";rtsp_url="rtsp://admin:Camerite@170.84.217.71:608/h264/ch1/main/av_stream";location="Almoxarifado";status="online"},
    @{name="Cam RTMP 1 - Intelbras";rtsp_url="rtmp://inst-qbpq0-srs-rtmp-intelbras.camerite.services:1935/record/7KOM27158021H.stream";location="Câmera 1 - LPR";status="online"},
    @{name="Cam RTMP 2 - Intelbras";rtsp_url="rtmp://inst-iwvio-srs-rtmp-intelbras.camerite.services:1935/record/7KOM27157189T.stream";location="Câmera 2 - LPR";status="online"},
    @{name="Cam RTMP 3 - Intelbras";rtsp_url="rtmp://inst-3gmrv-srs-rtmp-intelbras.camerite.services:1935/record/7KOM2715805PF.stream";location="Câmera 3 - LPR";status="online"},
    @{name="Cam RTMP 4 - Hikvision";rtsp_url="rtmp://inst-czd17-srs-rtmp-hik-pro-connect.camerite.services:1935/record/FC2487237.stream";location="Câmera 4 - LPR";status="online"},
    @{name="Cam RTMP 5 - Hikvision";rtsp_url="rtmp://inst-czd17-srs-rtmp-hik-pro-connect.camerite.services:1935/record/FC2487866.stream";location="Câmera 5 - LPR";status="online"},
    @{name="Cam RTMP 6 - Hikvision";rtsp_url="rtmp://inst-czd17-srs-rtmp-hik-pro-connect.camerite.services:1935/record/FC2487959.stream";location="Câmera 6 - LPR";status="online"},
    @{name="Cam RTMP 7 - Hikvision";rtsp_url="rtmp://inst-czd17-srs-rtmp-hik-pro-connect.camerite.services:1935/record/FC2487324.stream";location="Câmera 7 - LPR";status="online"}
)

$count = 0
foreach ($cam in $cameras) {
    try {
        $body = @{
            name = $cam.name
            rtsp_url = $cam.rtsp_url
            location = $cam.location
            recording = $true
            lpr_enabled = $true
        } | ConvertTo-Json
        
        $result = Invoke-RestMethod -Uri "http://localhost/api/admin/cameras" -Method Post -Headers @{Authorization="Bearer $token"} -Body $body -ContentType "application/json"
        
        # Atualizar status para ONLINE
        $updateBody = @{status = "online"} | ConvertTo-Json
        Invoke-RestMethod -Uri "http://localhost/api/admin/cameras/$($result.id)" -Method Put -Headers @{Authorization="Bearer $token"} -Body $updateBody -ContentType "application/json" | Out-Null
        
        $count++
        Write-Host "✓ $($cam.name) adicionada [ONLINE]" -ForegroundColor Green
    } catch {
        Write-Host "✗ Erro ao adicionar $($cam.name): $($_.Exception.Message)" -ForegroundColor Red
    }
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "✅ $count câmeras adicionadas como ONLINE!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Listar câmeras
Write-Host "Listando câmeras..." -ForegroundColor Yellow
$result = Invoke-RestMethod -Uri "http://localhost/api/admin/cameras" -Headers @{Authorization="Bearer $token"}
Write-Host "Total: $($result.cameras.Count) câmeras" -ForegroundColor Cyan
foreach ($cam in $result.cameras) {
    $statusColor = if ($cam.status -eq "online") { "Green" } else { "Red" }
    Write-Host "  [$($cam.status.ToUpper())] $($cam.name)" -ForegroundColor $statusColor
}

Write-Host ""
Write-Host "Acesse: http://localhost" -ForegroundColor Cyan
Write-Host "Login: admin / admin123" -ForegroundColor Cyan
