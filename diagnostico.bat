@echo off
echo ========================================
echo DIAGNOSTICO VMS v2
echo ========================================
echo.

echo [1] Verificando containers...
docker-compose ps
echo.

echo [2] Verificando frontend...
curl -I http://localhost 2>nul
if %errorlevel% neq 0 (
    echo ERRO: Frontend nao acessivel em http://localhost
) else (
    echo OK: Frontend acessivel
)
echo.

echo [3] Verificando API...
curl -I http://localhost/api/health 2>nul
if %errorlevel% neq 0 (
    echo ERRO: API nao acessivel
) else (
    echo OK: API acessivel
)
echo.

echo [4] Verificando banco de dados...
docker-compose exec -T postgres psql -U postgres -d vms_hub -c "SELECT 1" >nul 2>&1
if %errorlevel% neq 0 (
    echo ERRO: Banco de dados nao acessivel
) else (
    echo OK: Banco de dados acessivel
)
echo.

echo [5] Logs do frontend...
echo Ultimas 20 linhas:
docker-compose logs --tail=20 frontend
echo.

echo [6] Logs da API...
echo Ultimas 20 linhas:
docker-compose logs --tail=20 api
echo.

echo ========================================
echo DIAGNOSTICO COMPLETO
echo ========================================
pause
