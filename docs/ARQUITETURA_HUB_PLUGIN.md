# 🔌 Arquitetura Hub-Plugin (Zero Modificação no Core)

## 📌 Princípio Fundamental

**O HUB nunca muda. Plugins são adicionados/removidos sem tocar no core.**

```
┌─────────────────────────────────────────────────────────────┐
│                         VMS HUB                              │
│                    (NUNCA MODIFICADO)                        │
│                                                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │  RabbitMQ Event Bus                                │    │
│  │  - camera.events (fanout)                          │    │
│  │  - clip.events (fanout)                            │    │
│  │  - system.events (topic)                           │    │
│  └────────────────────────────────────────────────────┘    │
│                                                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │  Plugin Registry (Auto-discovery)                  │    │
│  │  - Plugins se auto-registram                       │    │
│  │  - Health check automático                         │    │
│  │  - Nenhuma configuração manual                     │    │
│  └────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────┘
                            ↓
        ┌───────────────────┴───────────────────┐
        ↓                   ↓                   ↓
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│  Plugin LPR  │    │ Plugin Rekog │    │ Plugin Toten │
│ (Container)  │    │ (Container)  │    │ (Container)  │
│              │    │              │    │              │
│ Auto-connect │    │ Auto-connect │    │ Auto-connect │
│ ao RabbitMQ  │    │ ao RabbitMQ  │    │ ao RabbitMQ  │
└──────────────┘    └──────────────┘    └──────────────┘
```

---

## 🎯 Contrato de Plugin (Imutável)

### Plugin Manifest (plugin.json)

Todo plugin deve ter um `plugin.json`:

```json
{
  "name": "lpr",
  "version": "1.0.0",
  "description": "License Plate Recognition",
  "author": "GT-Vision",
  "routing_keys": ["lpr.analyze.requested"],
  "publishes": ["lpr.analysis.completed"],
  "health_endpoint": "/health",
  "config_schema": {
    "confidence_threshold": {"type": "float", "default": 0.8}
  }
}
```

### Plugin Base (Nunca muda)

```python
# src/core/plugins/plugin_interface.py
from abc import ABC, abstractmethod
from typing import Dict, Any, List

class PluginInterface(ABC):
    """Interface imutável para plugins"""
    
    @abstractmethod
    def get_manifest(self) -> Dict[str, Any]:
        """Retorna plugin.json"""
        pass
    
    @abstractmethod
    async def process_event(self, event: Dict[str, Any]) -> Dict[str, Any]:
        """Processa evento"""
        pass
    
    @abstractmethod
    async def health_check(self) -> bool:
        """Health check"""
        pass
```

---

## 🚀 Como Adicionar Novo Plugin (Zero Modificação)

### Passo 1: Criar Container do Plugin

```dockerfile
# plugins/meu-plugin/Dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["python", "main.py"]
```

### Passo 2: Implementar Plugin

```python
# plugins/meu-plugin/main.py
import asyncio
import json
from plugin_sdk import PluginSDK

class MeuPlugin:
    def __init__(self):
        self.sdk = PluginSDK()
        self.load_manifest()
    
    def load_manifest(self):
        with open('plugin.json') as f:
            self.manifest = json.load(f)
    
    async def process_event(self, event: dict) -> dict:
        # Sua lógica aqui
        return {"status": "processed"}
    
    async def health_check(self) -> bool:
        return True

async def main():
    plugin = MeuPlugin()
    
    # SDK se conecta ao RabbitMQ automaticamente
    await plugin.sdk.connect()
    
    # SDK registra plugin automaticamente
    await plugin.sdk.register(plugin.manifest)
    
    # SDK cria consumer automaticamente
    await plugin.sdk.start_consuming(
        routing_keys=plugin.manifest['routing_keys'],
        callback=plugin.process_event
    )

if __name__ == "__main__":
    asyncio.run(main())
```

### Passo 3: Adicionar ao Docker Compose

```yaml
# docker-compose.yml (apenas adicionar serviço)
services:
  # ... serviços existentes ...
  
  plugin-meu-plugin:
    build: ./plugins/meu-plugin
    environment:
      RABBITMQ_URL: amqp://gtvision:gtvision_password@rabbitmq:5672/
      PLUGIN_NAME: meu-plugin
    depends_on:
      - rabbitmq
    networks:
      - gtvision-network
```

### Passo 4: Deploy

```bash
docker-compose up -d plugin-meu-plugin
```

**Pronto! Plugin funcionando sem tocar no core.**

---

## 🔧 Plugin SDK (Fornecido pelo Hub)

```python
# src/core/plugins/plugin_sdk.py
import aio_pika
import httpx
from typing import Callable, List, Dict, Any

class PluginSDK:
    """SDK fornecido pelo Hub para plugins"""
    
    def __init__(self):
        self.rabbitmq_url = os.getenv("RABBITMQ_URL")
        self.hub_api_url = os.getenv("HUB_API_URL", "http://backend:8000")
        self.plugin_name = os.getenv("PLUGIN_NAME")
        self.connection = None
        self.channel = None
    
    async def connect(self):
        """Conecta ao RabbitMQ"""
        self.connection = await aio_pika.connect_robust(self.rabbitmq_url)
        self.channel = await self.connection.channel()
    
    async def register(self, manifest: Dict[str, Any]):
        """Registra plugin no Hub"""
        async with httpx.AsyncClient() as client:
            await client.post(
                f"{self.hub_api_url}/api/plugins/register",
                json={
                    "name": self.plugin_name,
                    "manifest": manifest
                }
            )
    
    async def start_consuming(
        self,
        routing_keys: List[str],
        callback: Callable
    ):
        """Inicia consumer RabbitMQ"""
        exchange = await self.channel.declare_exchange(
            "camera.events",
            aio_pika.ExchangeType.TOPIC
        )
        
        queue = await self.channel.declare_queue(
            f"plugin.{self.plugin_name}.queue",
            durable=True
        )
        
        for routing_key in routing_keys:
            await queue.bind(exchange, routing_key)
        
        async def on_message(message: aio_pika.IncomingMessage):
            async with message.process():
                event = json.loads(message.body)
                result = await callback(event)
                
                if result:
                    await self.publish(result)
        
        await queue.consume(on_message)
    
    async def publish(self, event: Dict[str, Any]):
        """Publica evento"""
        exchange = await self.channel.get_exchange("camera.events")
        
        await exchange.publish(
            aio_pika.Message(
                body=json.dumps(event).encode(),
                delivery_mode=aio_pika.DeliveryMode.PERSISTENT
            ),
            routing_key=event.get("event_type", "unknown")
        )
```

---

## 📦 Estrutura de Pastas (Hub + Plugins)

```
vms-v2/
├── src/                          # HUB (NUNCA MUDA)
│   ├── core/
│   │   ├── plugins/
│   │   │   ├── plugin_interface.py    # Interface imutável
│   │   │   ├── plugin_sdk.py          # SDK para plugins
│   │   │   └── plugin_registry.py     # Auto-discovery
│   │   └── events/
│   │       └── event_bus.py
│   └── modules/
│       ├── cameras/
│       ├── streaming/
│       └── clips/
│
├── plugins/                      # PLUGINS (ISOLADOS)
│   ├── lpr/
│   │   ├── Dockerfile
│   │   ├── plugin.json
│   │   ├── main.py
│   │   └── requirements.txt
│   │
│   ├── rekognition/
│   │   ├── Dockerfile
│   │   ├── plugin.json
│   │   ├── main.py
│   │   └── requirements.txt
│   │
│   └── toten/
│       ├── Dockerfile
│       ├── plugin.json
│       ├── main.py
│       └── requirements.txt
│
└── docker-compose.yml            # Apenas adicionar serviços
```

---

## 🔄 Plugin Registry (Auto-Discovery)

```python
# src/core/plugins/plugin_registry.py
from typing import Dict, List
from datetime import datetime

class PluginRegistry:
    """Registry que descobre plugins automaticamente"""
    
    def __init__(self):
        self.plugins: Dict[str, Dict] = {}
    
    async def register(self, name: str, manifest: Dict):
        """Plugin se auto-registra"""
        self.plugins[name] = {
            "manifest": manifest,
            "registered_at": datetime.now(),
            "status": "active"
        }
        
        logger.info(f"Plugin {name} v{manifest['version']} registered")
    
    async def unregister(self, name: str):
        """Plugin se auto-remove"""
        if name in self.plugins:
            del self.plugins[name]
            logger.info(f"Plugin {name} unregistered")
    
    def list_plugins(self) -> List[Dict]:
        """Lista plugins ativos"""
        return [
            {
                "name": name,
                "version": data["manifest"]["version"],
                "status": data["status"]
            }
            for name, data in self.plugins.items()
        ]
```

---

## 🎯 Exemplos de Plugins

### Plugin LPR (Análise Sob Demanda)

```python
# plugins/lpr/main.py
from plugin_sdk import PluginSDK
import cv2

class LPRPlugin:
    async def process_event(self, event: dict) -> dict:
        if event["event_type"] != "lpr.analyze.requested":
            return None
        
        # Download vídeo
        video_path = await self.download(event["recording_path"])
        
        # Processa
        detections = []
        cap = cv2.VideoCapture(video_path)
        
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            
            plate, conf = self.detect_plate(frame)
            if conf > 0.8:
                detections.append({"plate": plate, "confidence": conf})
        
        cap.release()
        
        return {
            "event_type": "lpr.analysis.completed",
            "analysis_id": event["analysis_id"],
            "detections": detections
        }
```

### Plugin Rekognition (Detecção de Faces)

```python
# plugins/rekognition/main.py
from plugin_sdk import PluginSDK
import boto3

class RekognitionPlugin:
    def __init__(self):
        self.rekognition = boto3.client('rekognition')
    
    async def process_event(self, event: dict) -> dict:
        if event["event_type"] != "face.analyze.requested":
            return None
        
        # Chama AWS Rekognition
        response = self.rekognition.detect_faces(
            Image={'S3Object': {'Bucket': 'clips', 'Name': event["clip_path"]}}
        )
        
        return {
            "event_type": "face.analysis.completed",
            "analysis_id": event["analysis_id"],
            "faces": response["FaceDetails"]
        }
```

### Plugin Toten Escolar

```python
# plugins/toten/main.py
from plugin_sdk import PluginSDK

class TotenPlugin:
    async def process_event(self, event: dict) -> dict:
        if event["event_type"] != "student.identify.requested":
            return None
        
        # Lógica de identificação de aluno
        student = await self.identify_student(event["frame_url"])
        
        return {
            "event_type": "student.identified",
            "student_id": student.id,
            "name": student.name,
            "timestamp": event["timestamp"]
        }
```

---

## 📊 Dashboard de Plugins (Hub)

```python
# src/api/fastapi_app/routes/plugins.py
from fastapi import APIRouter

router = APIRouter(prefix="/plugins", tags=["plugins"])

@router.get("/")
async def list_plugins():
    """Lista plugins ativos"""
    return plugin_registry.list_plugins()

@router.get("/{plugin_name}/health")
async def plugin_health(plugin_name: str):
    """Health check de plugin específico"""
    # Plugin expõe /health automaticamente
    async with httpx.AsyncClient() as client:
        response = await client.get(f"http://plugin-{plugin_name}:8000/health")
        return response.json()

@router.post("/register")
async def register_plugin(data: dict):
    """Endpoint para plugins se auto-registrarem"""
    await plugin_registry.register(data["name"], data["manifest"])
    return {"status": "registered"}
```

---

## ✅ Checklist: Adicionar Novo Plugin

- [ ] Criar pasta `plugins/meu-plugin/`
- [ ] Criar `plugin.json` (manifest)
- [ ] Criar `Dockerfile`
- [ ] Implementar `main.py` usando PluginSDK
- [ ] Adicionar serviço no `docker-compose.yml`
- [ ] `docker-compose up -d plugin-meu-plugin`

**Nenhuma linha de código do Hub foi modificada!**

---

## 🚫 O que NUNCA fazer

❌ Modificar `src/core/` para adicionar plugin  
❌ Adicionar routing keys manualmente no RabbitMQ  
❌ Modificar código do Hub para registrar plugin  
❌ Criar dependência entre plugins  
❌ Acessar banco de dados diretamente (usar eventos)  

---

## ✅ Princípios da Arquitetura Hub

1. **Hub é imutável**: Plugins não modificam o core
2. **Auto-discovery**: Plugins se auto-registram
3. **Loose coupling**: Comunicação apenas via eventos
4. **Zero configuration**: Plugin.json é suficiente
5. **Isolamento**: Cada plugin é um container
6. **Escalabilidade**: N plugins sem limite

---

**Última atualização**: 2025-01-16  
**Versão**: 1.0  
**Autor**: GT-Vision Team
