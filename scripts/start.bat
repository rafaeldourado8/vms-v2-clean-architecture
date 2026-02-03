@echo off
REM Script all-in-one para iniciar VMS System Hub

echo ========================================
echo VMS System Hub - Inicializacao Completa
echo ========================================
echo.

REM 1. Down anterior
echo Limpando ambiente anterior...
docker-compose down -v

REM 2. Build
echo Building imagens...
docker-compose build

REM 3. Start
echo Iniciando servicos...
docker-compose up -d

REM 4. Aguarda
echo Aguardando servicos ficarem prontos (30s)...
timeout /t 30 /nobreak >nul

REM 5. Migracoes
echo Executando migracoes...
docker-compose exec -T api alembic upgrade head

REM 6. Admin
echo Criando usuario admin...
docker-compose exec -T api python scripts/create_admin.py

REM 7. Status
echo.
echo Sistema iniciado com sucesso!
echo.
echo Status dos servicos:
docker-compose ps
echo.
echo URLs:
echo   API: http://localhost:8000
echo   Docs: http://localhost:8000/docs
echo   MinIO: http://localhost:9001
echo   Grafana: http://localhost:3000
echo.
echo Credenciais:
echo   Admin: admin / admin123
echo   MinIO: minioadmin / minioadmin
echo   Grafana: admin / admin
echo.
echo Proximos passos:
echo   1. Abra requests.http no VS Code
echo   2. Execute request #2 (Login)
echo   3. Execute request #3 (Criar Camera)
echo   4. Execute request #6 (Iniciar Stream)
echo   5. Abra URL no VLC
echo.
echo Logs: docker-compose logs -f api
