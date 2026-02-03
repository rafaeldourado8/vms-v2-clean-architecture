# Plugin Template

Template para criar novos plugins.

## Como Usar

1. Copie esta pasta:
```bash
cp -r plugins/_template plugins/meu-plugin
cd plugins/meu-plugin
```

2. Edite `plugin.json`:
```json
{
  "name": "meu-plugin",
  "routing_keys": ["meu.evento"]
}
```

3. Implemente lógica em `main.py`:
```python
async def process_event(self, event: dict) -> dict:
    # Sua lógica aqui
    return {"event_type": "meu.resultado"}
```

4. Build e run:
```bash
docker build -t plugin-meu-plugin .
docker run -e RABBITMQ_URL=... -e PLUGIN_NAME=meu-plugin plugin-meu-plugin
```

## Estrutura

- `plugin.json` - Manifest do plugin
- `main.py` - Entry point
- `Dockerfile` - Container
- `requirements.txt` - Dependências
