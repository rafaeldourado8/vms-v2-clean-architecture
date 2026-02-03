@echo off
REM Setup inicial do VMS System Hub

echo ================================
echo VMS System Hub - Setup Inicial
echo ================================
echo.

REM 1. Aguarda servicos
echo Aguardando servicos...
timeout /t 10 /nobreak >nul

REM 2. Executa migracoes
echo Executando migracoes...
docker-compose exec -T api alembic upgrade head

REM 3. Cria admin
echo Criando usuario admin...
docker-compose exec -T api python scripts/create_admin.py

echo.
echo Setup concluido!
echo.
echo Acesse:
echo   API: http://localhost:8000
echo   Docs: http://localhost:8000/docs
echo   Login: admin / admin123
