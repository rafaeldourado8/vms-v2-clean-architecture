# Guia de Desenvolvimento

## Setup Inicial

```bash
# Clone e instale
git clone https://github.com/your-org/vms-system-hub.git
cd vms-system-hub/vms-v2
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

## Estrutura do Projeto

```
vms-v2/
├── src/
│   ├── core/                    # Domain + Infrastructure
│   │   ├── domain/              # Entidades, VOs, Repositories
│   │   └── infrastructure/      # DB, Auth, Metrics, etc
│   ├── modules/                 # Bounded Contexts
│   │   ├── cameras/             # Domínio de câmeras
│   │   ├── streaming/           # Streaming e gravação
│   │   ├── clips/               # Extração de clips
│   │   └── admin/               # Dashboards admin
│   ├── plugins/                 # Sistema de plugins
│   │   ├── base/                # Plugin base
│   │   └── lpr/                 # Plugin LPR
│   └── api/                     # FastAPI app
│       └── fastapi_app/
├── tests/                       # Testes
│   ├── unit/
│   ├── integration/
│   ├── e2e/
│   └── performance/
├── docs/                        # Documentação
├── monitoring/                  # Prometheus + Grafana
└── scripts/                     # Scripts utilitários
```

## Arquitetura

### Clean Architecture

```
API Layer (FastAPI)
    ↓
Application Layer (Use Cases)
    ↓
Domain Layer (Entities, VOs)
    ↓
Infrastructure Layer (DB, APIs)
```

### Bounded Contexts

- **Cameras**: Gerenciamento de câmeras
- **Streaming**: Streaming e gravação
- **Clips**: Extração de segmentos
- **Admin**: Dashboards e métricas

### Padrões

- **Repository Pattern**: Abstração de persistência
- **Use Cases**: Lógica de aplicação
- **Event Bus**: Comunicação entre módulos
- **Plugin System**: Extensibilidade

## Desenvolvimento

### Criando um Módulo

```python
# src/modules/meu_modulo/domain/entities.py
from dataclasses import dataclass
from src.core.domain.entity import Entity

@dataclass
class MinhaEntidade(Entity):
    nome: str
    ativo: bool
```

```python
# src/modules/meu_modulo/application/criar_entidade.py
from src.core.domain.use_case import UseCase

class CriarEntidadeUseCase(UseCase[dict, MinhaEntidade]):
    def __init__(self, repository: MinhaEntidadeRepository):
        self.repository = repository
    
    async def execute(self, data: dict) -> MinhaEntidade:
        entidade = MinhaEntidade(**data)
        await self.repository.save(entidade)
        return entidade
```

### Criando um Endpoint

```python
# src/api/fastapi_app/routes/meu_modulo.py
from fastapi import APIRouter, Depends

router = APIRouter(prefix="/meu-modulo", tags=["Meu Módulo"])

@router.post("/")
async def criar_entidade(
    data: dict,
    use_case: CriarEntidadeUseCase = Depends()
):
    return await use_case.execute(data)
```

### Testes

```bash
# Unit tests
pytest tests/unit/

# Integration tests
pytest tests/integration/

# E2E tests
pytest tests/e2e/

# Com cobertura
pytest --cov=src --cov-report=html
```

### Code Quality

```bash
# Formatar
black src/ tests/

# Lint
ruff check src/ tests/

# Type check
mypy src/

# Tudo de uma vez
./scripts/quality.sh
```

## Debugging

### VS Code

`.vscode/launch.json`:

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "FastAPI",
      "type": "python",
      "request": "launch",
      "module": "uvicorn",
      "args": [
        "src.api.fastapi_app.main:app",
        "--reload"
      ],
      "jinja": true
    }
  ]
}
```

### Logs

```python
import logging

logger = logging.getLogger(__name__)
logger.info("Mensagem de log")
```

## Banco de Dados

### Migrações

```bash
# Criar migração
alembic revision --autogenerate -m "descrição"

# Aplicar
alembic upgrade head

# Reverter
alembic downgrade -1
```

### Queries

```python
# Usando repository
entidades = await repository.find_all()

# SQL direto (evite)
result = await db.execute("SELECT * FROM entidades")
```

## Performance

### Profiling

```python
from src.core.infrastructure.profiling import profile

@profile
async def minha_funcao():
    # código
    pass
```

### Cache

```python
from src.core.infrastructure.cache import cache

@cache(ttl=300)
async def buscar_dados():
    # código pesado
    pass
```

## Monitoramento

### Métricas

```python
from src.core.infrastructure.metrics import metrics

metrics.cameras_online.set(10)
metrics.recordings_active.inc()
```

### Logs

```python
from src.core.infrastructure.audit_log import audit_log

await audit_log.log(
    user_id="user123",
    action="camera.created",
    resource_id="cam123"
)
```

## Próximos Passos

- [Arquitetura](03_ARCHITECTURE.md)
- [Criação de Plugins](04_PLUGIN_DEVELOPMENT.md)
- [API Reference](05_API_REFERENCE.md)
