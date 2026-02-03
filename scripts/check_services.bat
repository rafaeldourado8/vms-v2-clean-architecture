@echo off
REM Verifica status de todos os servicos

echo Verificando servicos...
echo.

REM API direto
curl -f -s http://localhost:8000/health >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] API (direto^)
) else (
    echo [FALHOU] API (direto^)
)

REM API via Nginx
curl -f -s http://localhost/health >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] API (via Nginx^)
) else (
    echo [FALHOU] API (via Nginx^)
)

REM MinIO
curl -f -s http://localhost:9000/minio/health/live >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] MinIO
) else (
    echo [FALHOU] MinIO
)

echo.
echo Status dos containers:
docker-compose ps

echo.
echo Logs recentes da API:
docker-compose logs --tail=10 api

echo.
echo Logs recentes do Worker:
docker-compose logs --tail=10 worker

echo.
echo Logs recentes do Nginx:
docker-compose logs --tail=10 nginx
