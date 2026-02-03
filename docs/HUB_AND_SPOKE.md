# 🔌 Arquitetura Hub-and-Spoke para Plugins

## 📌 Princípio Fundamental

**Plugins NUNCA interferem na arquitetura core do sistema.**

O sistema funciona como um **HUB central** e os plugins são **SPOKES** (raios) que se conectam ao hub, mas não entre si.

---

## 🏗️ Arquitetura Hub-and-Spoke

```
                    ┌─────────────────────┐
                    │                     │
                    │    CORE SYSTEM      │
                    │    (HUB)            │
                    │                     │
                    │  - Cameras          │
                    │  - Streaming        │
                    │  - Recording        │
                    │  - Clips            │
                    │                     │
                    └──────────┬──────────┘
                               │
                               │ RabbitMQ
                               │ (Event Bus)
                               │
        ┌──────────────────────┼──────────────────────┐
        │                      │                      │
        │                      │                      │
   ┌────▼────┐           ┌────▼────┐           ┌────▼────┐
   │ Plugin  │           │ Plugin  │           │ Plugin  │
   │  LPR    │           │ Rekog   │           │ Toten   │
   │ (Spoke) │           │ (Spoke) │           │ (Spoke) │
   └─────────┘           └─────────┘           └─────────┘
```

### Regras de Ouro

1. **Hub → Spoke**: Hub publica eventos, Spokes consomem
2. **Spoke → Hub**: Spokes publicam resultados, Hub armazena
3. **Spoke ↔ Spoke**: Plugins NUNCA se comunicam diretamente
4. **Spoke ⊄ Hub**: Plugins NUNCA acessam banco/código do Hub
5. **Hub ⊄ Spoke**: Hub NUNCA depende de plugins específicos

---

## 🔄 Fluxo de Comunicação

### 1. Hub Publica Evento

```python
# Core System (Hub)
class ClipService:
    async def request_lpr_analysis(self, clip_id: str):
        """Hub publica evento genérico"""
        await self.event_bus.publish({
            "event_type": "clip.analysis.requested",
            "clip_id": clip_id,
            "analysis_type": "lpr",  # Tipo de análise
            "file_path": "s3://clips/clip_123.mp4"
        })
```

### 2. Plugin Consome Evento

```python
# Plugin LPR (Spoke)
class LPRPlugin:
    def get_routing_keys(self) -> list[str]:
        # Plugin se inscreve apenas em eventos relevantes
        return ["clip.analysis.requested"]
    
    async def process_event(self, event: Dict) -> Dict:
        # Plugin decide se processa ou ignora
        if event.get("analysis_type") != "lpr":
            return None  # Ignora
        
        # Processa
        detections = await self.analyze_video(event["file_path"])
        
        # Retorna resultado genérico
        return {
            "event_type": "clip.analysis.completed",
            "clip_id": event["clip_id"],
            "analysis_type": "lpr",
            "results": detections
        }
```

### 3. Hub Recebe Resultado

```python
# Core System (Hub)
class AnalysisResultHandler:
    async def handle_result(self, event: Dict):
        """Hub recebe resultado de qualquer plugin"""
        clip_id = event["clip_id"]
        analysis_type = event["analysis_type"]
        results = event["results"]
        
        # Armazena resultado genérico
        await self.analysis_repo.save({
            "clip_id": clip_id,
            "type": analysis_type,
            "results": results,  # JSON genérico
            "completed_at": datetime.now()
        })
```

---

## 🚫 O que Plugins NÃO Podem Fazer

### ❌ Acessar Banco de Dados Diretamente

```python
# ERRADO ❌
class LPRPlugin:
    async def process_event(self, event):
        # Plugin acessando PostgreSQL do Hub
        clip = await db.query("SELECT * FROM clips WHERE id = ?", event["clip_id"])
        # NUNCA FAZER ISSO!
```

```python
# CORRETO ✅
class LPRPlugin:
    async def process_event(self, event):
        # Plugin recebe tudo que precisa no evento
        file_path = event["file_path"]
        # Processa sem acessar banco
```

### ❌ Importar Código do Core

```python
# ERRADO ❌
from src.modules.clips.domain.clip import Clip  # Dependência do Hub

class LPRPlugin:
    async def process_event(self, event):
        clip = Clip.from_dict(event)  # Acoplamento!
```

```python
# CORRETO ✅
class LPRPlugin:
    async def process_event(self, event: Dict):
        # Plugin trabalha apenas com dicionários/JSON
        clip_id = event["clip_id"]
        file_path = event["file_path"]
```

### ❌ Comunicar com Outros Plugins

```python
# ERRADO ❌
class TotenPlugin:
    async def process_event(self, event):
        # Chamando outro plugin diretamente
        lpr_result = await lpr_plugin.detect_plate(frame)
        # NUNCA FAZER ISSO!
```

```python
# CORRETO ✅
class TotenPlugin:
    async def process_event(self, event):
        # Se precisar de LPR, publica evento
        await self.event_bus.publish({
            "event_type": "lpr.analysis.requested",
            "source": "toten_plugin",
            "frame_url": frame_url
        })
        # LPR Plugin processa e publica resultado
```

### ❌ Modificar Configuração do Hub

```python
# ERRADO ❌
class LPRPlugin:
    async def on_start(self):
        # Plugin modificando config do Hub
        config.max_clip_duration = 3600
        # NUNCA FAZER ISSO!
```

```python
# CORRETO ✅
class LPRPlugin:
    def __init__(self, config: Dict):
        # Plugin tem sua própria config
        self.max_duration = config.get("max_duration", 1200)
```

---

## ✅ O que Plugins PODEM Fazer

### ✅ Consumir Eventos do Hub

```python
class LPRPlugin:
    def get_routing_keys(self) -> list[str]:
        return [
            "clip.analysis.requested",
            "recording.segment.completed"
        ]
```

### ✅ Publicar Resultados para o Hub

```python
class LPRPlugin:
    async def process_event(self, event):
        result = await self.analyze(event)
        
        await self.event_bus.publish({
            "event_type": "clip.analysis.completed",
            "clip_id": event["clip_id"],
            "results": result
        })
```

### ✅ Acessar Storage (MinIO) Diretamente

```python
class LPRPlugin:
    async def process_event(self, event):
        # Plugin baixa arquivo do MinIO
        video = await self.storage.download(event["file_path"])
        # Processa
```

### ✅ Ter Seu Próprio Banco de Dados

```python
# Plugin pode ter seu próprio PostgreSQL/MongoDB
class LPRPlugin:
    def __init__(self):
        self.db = PostgreSQL("lpr_plugin_db")  # Banco separado
    
    async def process_event(self, event):
        result = await self.analyze(event)
        # Salva em seu próprio banco
        await self.db.save_detection(result)
```

### ✅ Expor Sua Própria API

```python
# Plugin pode ter FastAPI próprio
from fastapi import FastAPI

app = FastAPI()

@app.get("/lpr/stats")
async def get_stats():
    """API do plugin LPR"""
    return {"total_detections": 1234}
```

---

## 🔧 Contrato de Plugin (Interface)

```python
# src/core/plugins/plugin_base.py
from abc import ABC, abstractmethod
from typing import Dict, List, Optional

class PluginBase(ABC):
    """
    Interface que todos os plugins devem implementar.
    Hub não conhece implementação, apenas interface.
    """
    
    @abstractmethod
    def get_name(self) -> str:
        """Nome único do plugin"""
        pass
    
    @abstractmethod
    def get_version(self) -> str:
        """Versão do plugin"""
        pass
    
    @abstractmethod
    def get_routing_keys(self) -> List[str]:
        """Eventos que o plugin consome"""
        pass
    
    @abstractmethod
    async def process_event(self, event: Dict) -> Optional[Dict]:
        """
        Processa evento e retorna resultado (ou None).
        
        Args:
            event: Dicionário com dados do evento
        
        Returns:
            Dicionário com resultado ou None se não processar
        """
        pass
    
    @abstractmethod
    async def health_check(self) -> bool:
        """Verifica se plugin está saudável"""
        pass
    
    @abstractmethod
    async def on_start(self) -> None:
        """Chamado quando plugin inicia"""
        pass
    
    @abstractmethod
    async def on_stop(self) -> None:
        """Chamado quando plugin para"""
        pass
```

---

## 📦 Deploy Independente

### Docker Compose

```yaml
# docker-compose.yml
services:
  # HUB (Core System)
  core-api:
    image: vms-core:latest
    depends_on:
      - postgres
      - rabbitmq
      - minio
  
  # SPOKE 1 (Plugin LPR)
  plugin-lpr:
    image: vms-plugin-lpr:latest
    depends_on:
      - rabbitmq  # Apenas RabbitMQ
    environment:
      RABBITMQ_URL: amqp://rabbitmq:5672
      PLUGIN_NAME: lpr
  
  # SPOKE 2 (Plugin Rekognition)
  plugin-rekognition:
    image: vms-plugin-rekognition:latest
    depends_on:
      - rabbitmq
    environment:
      RABBITMQ_URL: amqp://rabbitmq:5672
      PLUGIN_NAME: rekognition
      AWS_REGION: us-east-1
  
  # SPOKE 3 (Plugin Toten)
  plugin-toten:
    image: vms-plugin-toten:latest
    depends_on:
      - rabbitmq
    environment:
      RABBITMQ_URL: amqp://rabbitmq:5672
      PLUGIN_NAME: toten
```

### Escalabilidade

```bash
# Escalar apenas plugin LPR (sem afetar Hub)
docker-compose up -d --scale plugin-lpr=5

# Parar plugin sem afetar Hub
docker-compose stop plugin-rekognition

# Atualizar plugin sem downtime do Hub
docker-compose up -d --no-deps plugin-lpr
```

---

## 🔍 Plugin Discovery (Opcional)

### Hub descobre plugins automaticamente

```python
# src/core/plugins/plugin_registry.py
class PluginRegistry:
    """Hub registra plugins dinamicamente"""
    
    def __init__(self):
        self.plugins: Dict[str, PluginInfo] = {}
    
    async def register_plugin(self, plugin_info: Dict):
        """
        Plugin se registra no Hub via evento.
        Hub não precisa conhecer plugin antecipadamente.
        """
        name = plugin_info["name"]
        self.plugins[name] = PluginInfo(
            name=name,
            version=plugin_info["version"],
            routing_keys=plugin_info["routing_keys"],
            status="active"
        )
        
        logger.info(f"Plugin {name} v{plugin_info['version']} registered")
    
    async def unregister_plugin(self, name: str):
        """Plugin se desregistra ao parar"""
        if name in self.plugins:
            del self.plugins[name]
            logger.info(f"Plugin {name} unregistered")
```

### Plugin se registra ao iniciar

```python
# plugins/lpr/main.py
class LPRPlugin(PluginBase):
    async def on_start(self):
        """Plugin se anuncia ao Hub"""
        await self.event_bus.publish({
            "event_type": "plugin.registered",
            "name": self.get_name(),
            "version": self.get_version(),
            "routing_keys": self.get_routing_keys()
        })
```

---

## 📊 Monitoramento de Plugins

### Hub monitora plugins sem conhecê-los

```python
# src/core/plugins/plugin_monitor.py
class PluginMonitor:
    """Hub monitora saúde de plugins"""
    
    async def monitor_loop(self):
        while True:
            for plugin_name in self.registry.plugins:
                # Publica evento de health check
                await self.event_bus.publish({
                    "event_type": "plugin.health_check.requested",
                    "plugin_name": plugin_name
                })
            
            await asyncio.sleep(30)
    
    async def handle_health_response(self, event: Dict):
        """Recebe resposta de health check"""
        plugin_name = event["plugin_name"]
        is_healthy = event["is_healthy"]
        
        if not is_healthy:
            logger.warning(f"Plugin {plugin_name} unhealthy")
            # Pode tomar ações (restart, alertas, etc)
```

---

## 🎯 Benefícios da Arquitetura Hub-and-Spoke

### 1. Isolamento Total
- Plugin com bug não derruba Hub
- Plugin pode crashar e reiniciar sem afetar outros

### 2. Deploy Independente
- Atualizar plugin sem redeployar Hub
- Adicionar novo plugin sem modificar código existente

### 3. Escalabilidade Granular
- Escalar apenas plugins que precisam
- Hub e plugins têm recursos independentes

### 4. Tecnologias Diferentes
- Plugin LPR em Python
- Plugin Rekognition em Node.js
- Plugin Toten em Go
- Hub não se importa

### 5. Desenvolvimento Paralelo
- Times diferentes trabalham em plugins diferentes
- Sem conflitos de código

### 6. Testabilidade
- Testar Hub sem plugins
- Testar plugins sem Hub (mock de eventos)

---

## 📝 Checklist de Conformidade

Antes de adicionar um plugin, verificar:

- [ ] Plugin implementa `PluginBase`
- [ ] Plugin não importa código do Hub
- [ ] Plugin não acessa banco do Hub
- [ ] Plugin não chama outros plugins diretamente
- [ ] Plugin se comunica apenas via RabbitMQ
- [ ] Plugin tem Dockerfile próprio
- [ ] Plugin tem testes independentes
- [ ] Plugin tem documentação própria
- [ ] Plugin pode ser deployado separadamente
- [ ] Plugin pode ser escalado independentemente

---

## 🚀 Exemplo Completo: Adicionar Novo Plugin

### 1. Criar Plugin (Zero mudanças no Hub)

```python
# plugins/face_recognition/plugin.py
class FaceRecognitionPlugin(PluginBase):
    def get_name(self) -> str:
        return "face_recognition"
    
    def get_routing_keys(self) -> list[str]:
        return ["clip.analysis.requested"]
    
    async def process_event(self, event: Dict) -> Dict:
        if event.get("analysis_type") != "face":
            return None
        
        faces = await self.detect_faces(event["file_path"])
        
        return {
            "event_type": "clip.analysis.completed",
            "clip_id": event["clip_id"],
            "analysis_type": "face",
            "results": faces
        }
```

### 2. Adicionar ao Docker Compose

```yaml
# docker-compose.yml (apenas adicionar serviço)
services:
  plugin-face:
    image: vms-plugin-face:latest
    depends_on:
      - rabbitmq
    environment:
      RABBITMQ_URL: amqp://rabbitmq:5672
```

### 3. Deploy

```bash
docker-compose up -d plugin-face
```

**Pronto!** Plugin funcionando sem modificar uma linha do Hub.

---

**Última atualização**: 2025-01-16
**Versão**: 1.0
**Autor**: GT-Vision Team
