-- Limpar câmeras antigas
DELETE FROM cameras;

-- Adicionar TODAS as 20 câmeras como ONLINE
INSERT INTO cameras (id, name, rtsp_url, location, status, recording, lpr_enabled, created_at, updated_at) VALUES
(gen_random_uuid()::text, 'Cam RTSP 1 - Intelbras', 'rtsp://admin:Camerite123@45.236.226.75:6053/cam/realmonitor?channel=1&subtype=0', 'Entrada Principal', 'online', true, true, NOW(), NOW()),
(gen_random_uuid()::text, 'Cam RTSP 2 - Intelbras', 'rtsp://admin:Camerite123@45.236.226.75:6052/cam/realmonitor?channel=1&subtype=0', 'Estacionamento', 'online', true, true, NOW(), NOW()),
(gen_random_uuid()::text, 'Cam RTSP 3 - Intelbras', 'rtsp://admin:Camerite123@45.236.226.72:6049/cam/realmonitor?channel=1&subtype=0', 'Saída', 'online', true, true, NOW(), NOW()),
(gen_random_uuid()::text, 'Cam RTSP 4 - Intelbras', 'rtsp://admin:Camerite123@45.236.226.72:6048/cam/realmonitor?channel=1&subtype=0', 'Corredor A', 'online', true, true, NOW(), NOW()),
(gen_random_uuid()::text, 'Cam RTSP 5 - Intelbras', 'rtsp://admin:Camerite123@45.236.226.71:6047/cam/realmonitor?channel=1&subtype=0', 'Corredor B', 'online', true, true, NOW(), NOW()),
(gen_random_uuid()::text, 'Cam RTSP 6 - Intelbras', 'rtsp://admin:Camerite123@45.236.226.70:6045/cam/realmonitor?channel=1&subtype=0', 'Recepção', 'online', true, true, NOW(), NOW()),
(gen_random_uuid()::text, 'Cam RTSP 7 - Intelbras', 'rtsp://admin:Camerite123@45.236.226.70:6044/cam/realmonitor?channel=1&subtype=0', 'Garagem', 'online', true, true, NOW(), NOW()),
(gen_random_uuid()::text, 'Cam RTSP 8 - H264', 'rtsp://admin:Camerite@186.226.193.111:602/h264/ch1/main/av_stream', 'Área Externa 1', 'online', true, true, NOW(), NOW()),
(gen_random_uuid()::text, 'Cam RTSP 9 - H264', 'rtsp://admin:Camerite@186.226.193.111:601/h264/ch1/main/av_stream', 'Área Externa 2', 'online', true, true, NOW(), NOW()),
(gen_random_uuid()::text, 'Cam RTSP 10 - H264', 'rtsp://admin:Camerite@186.226.193.111:600/h264/ch1/main/av_stream', 'Área Externa 3', 'online', true, true, NOW(), NOW()),
(gen_random_uuid()::text, 'Cam RTSP 11 - H264', 'rtsp://admin:Camerite@170.84.217.84:603/h264/ch1/main/av_stream', 'Portaria', 'online', true, true, NOW(), NOW()),
(gen_random_uuid()::text, 'Cam RTSP 12 - H264', 'rtsp://admin:Camerite@170.84.217.83:608/h264/ch1/main/av_stream', 'Sala de Reunião', 'online', true, true, NOW(), NOW()),
(gen_random_uuid()::text, 'Cam RTSP 13 - H264', 'rtsp://admin:Camerite@170.84.217.71:608/h264/ch1/main/av_stream', 'Almoxarifado', 'online', true, true, NOW(), NOW()),
(gen_random_uuid()::text, 'Cam RTMP 1 - Intelbras', 'rtmp://inst-qbpq0-srs-rtmp-intelbras.camerite.services:1935/record/7KOM27158021H.stream', 'Câmera 1 - LPR', 'online', true, true, NOW(), NOW()),
(gen_random_uuid()::text, 'Cam RTMP 2 - Intelbras', 'rtmp://inst-iwvio-srs-rtmp-intelbras.camerite.services:1935/record/7KOM27157189T.stream', 'Câmera 2 - LPR', 'online', true, true, NOW(), NOW()),
(gen_random_uuid()::text, 'Cam RTMP 3 - Intelbras', 'rtmp://inst-3gmrv-srs-rtmp-intelbras.camerite.services:1935/record/7KOM2715805PF.stream', 'Câmera 3 - LPR', 'online', true, true, NOW(), NOW()),
(gen_random_uuid()::text, 'Cam RTMP 4 - Hikvision', 'rtmp://inst-czd17-srs-rtmp-hik-pro-connect.camerite.services:1935/record/FC2487237.stream', 'Câmera 4 - LPR', 'online', true, true, NOW(), NOW()),
(gen_random_uuid()::text, 'Cam RTMP 5 - Hikvision', 'rtmp://inst-czd17-srs-rtmp-hik-pro-connect.camerite.services:1935/record/FC2487866.stream', 'Câmera 5 - LPR', 'online', true, true, NOW(), NOW()),
(gen_random_uuid()::text, 'Cam RTMP 6 - Hikvision', 'rtmp://inst-czd17-srs-rtmp-hik-pro-connect.camerite.services:1935/record/FC2487959.stream', 'Câmera 6 - LPR', 'online', true, true, NOW(), NOW()),
(gen_random_uuid()::text, 'Cam RTMP 7 - Hikvision', 'rtmp://inst-czd17-srs-rtmp-hik-pro-connect.camerite.services:1935/record/FC2487324.stream', 'Câmera 7 - LPR', 'online', true, true, NOW(), NOW());

-- Verificar
SELECT COUNT(*) as total_cameras FROM cameras;
SELECT name, status FROM cameras;
