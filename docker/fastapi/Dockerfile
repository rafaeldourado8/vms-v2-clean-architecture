# Multi-stage build para otimização
FROM python:3.11-slim AS builder

WORKDIR /app

# Instala dependências de build
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copia requirements e instala dependências
COPY requirements.txt .
RUN pip wheel --no-cache-dir --no-deps --wheel-dir /app/wheels -r requirements.txt

# Stage final
FROM python:3.11-slim

WORKDIR /app

# Instala FFmpeg, netcat e dependências runtime
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    libpq5 \
    netcat-openbsd \
    && rm -rf /var/lib/apt/lists/*

# Copia wheels do builder
COPY --from=builder /app/wheels /wheels
COPY --from=builder /app/requirements.txt .

# Instala dependências
RUN pip install --no-cache /wheels/*

# Copia código da aplicação
COPY src/ ./src/
COPY scripts/ ./scripts/
COPY alembic/ ./alembic/
COPY alembic.ini .
COPY docker/fastapi/entrypoint.sh /entrypoint.sh

# Torna entrypoint executável
RUN chmod +x /entrypoint.sh

# Cria usuário não-root
RUN useradd -m -u 1000 vms && chown -R vms:vms /app
USER vms

# Expõe porta
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/health')"

# Entrypoint
ENTRYPOINT ["/entrypoint.sh"]

# Comando padrão
CMD ["uvicorn", "src.api.fastapi_app.main:app", "--host", "0.0.0.0", "--port", "8000"]
