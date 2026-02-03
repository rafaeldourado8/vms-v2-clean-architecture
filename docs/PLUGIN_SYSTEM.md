# 🔌 Sistema de Plugins - VMS v2

## ✅ Sim! Plugins são completamente isolados

Os plugins funcionam através de **message queue (RabbitMQ)** e **não interferem** no core do sistema.

## 🏗️ Arquitetura de Plugins

```
┌─────────────────┐
│   Core VMS      │
│   (FastAPI)     │
└────────┬────────┘
         │
    ┌────▼────┐
    │ RabbitMQ│ ◄─── Message Queue
    └────┬────┘
         │
    ┌────▼────────────────────┐
    │  Plugins (Isolados)     │
    ├─────────────────────────┤
    │ • LPR Plugin            │
    │ • Face Recognition      │
    │ • Object Detection      │
    │ • Custom Analytics      │
    └─────────────────────────┘
```

## 🎯 Vantagens

✅ **Isolamento Total**: Cada plugin roda em seu próprio container
✅ **Hot-Plug**: Adicione/remova plugins sem reiniciar o core
✅ **Escalabilidade**: Escale plugins independentemente
✅ **Tecnologia Agnóstica**: Use qualquer linguagem (Python, Node, Go, etc)
✅ **Falha Isolada**: Se um plugin falhar, o core continua funcionando

## 📦 Estrutura de um Plugin

```
plugins/meu-plugin/
├── plugin.json          # Manifest (obrigatório)
├── main.py             # Entry point
├── Dockerfile          # Container
├── requirements.txt    # Dependências
└── README.md          # Documentação
```

## 📝 plugin.json (Manifest)

```json
{
  "name": "face-recognition",
  "version": "1.0.0",
  "description": "Reconhecimento facial em tempo real",
  "author": "Seu Nome",
  "routing_keys": [
    "camera.frame.captured",
    "recording.segment.created"
  ],
  "publishes": [
    "face.detected",
    "face.recognized"
  ],
  "health_endpoint": "/health",
  "config_schema": {
    "confidence_threshold": {
      "type": "float",
      "default": 0.85,
      "min": 0.0,
      "max": 1.0,
      "description": "Confiança mínima para detecção"
    },
    "model_path": {
      "type": "string",
      "default": "/models/face_recognition.onnx",
      "description": "Caminho do modelo"
    }
  }
}
```

## 🐍 main.py (Exemplo Python)

```python
import asyncio
import json
import aio_pika
from typing import Dict, Any

class FaceRecognitionPlugin:
    def __init__(self):
        self.name = "face-recognition"
        self.config = self.load_config()
        
    def load_config(self) -> Dict[str, Any]:
        with open('plugin.json') as f:
            return json.load(f)
    
    async def process_event(self, event: Dict[str, Any]) -> Dict[str, Any]:
        """Processa evento recebido"""
        event_type = event.get('event_type')
        
        if event_type == 'camera.frame.captured':
            return await self.detect_faces(event)
        
        return {}
    
    async def detect_faces(self, event: Dict[str, Any]) -> Dict[str, Any]:
        """Detecta faces no frame"""
        frame_url = event.get('frame_url')
        camera_id = event.get('camera_id')
        
        # Sua lógica de detecção aqui
        faces = self.run_detection(frame_url)
        
        return {
            'event_type': 'face.detected',
            'camera_id': camera_id,
            'faces': faces,
            'timestamp': event.get('timestamp')
        }
    
    def run_detection(self, frame_url: str):
        """Implementação da detecção"""
        # Carrega frame, processa, retorna resultados
        pass
    
    async def start(self):
        """Inicia o plugin"""
        connection = await aio_pika.connect_robust(
            os.getenv('RABBITMQ_URL', 'amqp://guest:guest@rabbitmq/')
        )
        
        channel = await connection.channel()
        
        # Cria exchange
        exchange = await channel.declare_exchange(
            'vms.events',
            aio_pika.ExchangeType.TOPIC,
            durable=True
        )
        
        # Cria fila para este plugin
        queue = await channel.declare_queue(
            f'plugin.{self.name}',
            durable=True
        )
        
        # Bind routing keys
        for routing_key in self.config['routing_keys']:
            await queue.bind(exchange, routing_key)
        
        # Consome mensagens
        async with queue.iterator() as queue_iter:
            async for message in queue_iter:
                async with message.process():
                    event = json.loads(message.body)
                    result = await self.process_event(event)
                    
                    if result:
                        await exchange.publish(
                            aio_pika.Message(
                                body=json.dumps(result).encode()
                            ),
                            routing_key=result['event_type']
                        )

if __name__ == '__main__':
    plugin = FaceRecognitionPlugin()
    asyncio.run(plugin.start())
```

## 🐳 Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "main.py"]
```

## 📋 requirements.txt

```txt
aio-pika==9.3.0
opencv-python-headless==4.8.1.78
numpy==1.24.3
```

## 🚀 Como Adicionar um Novo Plugin

### 1. Criar estrutura
```bash
cd vms-v2/plugins
cp -r _template meu-plugin
cd meu-plugin
```

### 2. Editar plugin.json
```json
{
  "name": "meu-plugin",
  "routing_keys": ["camera.motion.detected"],
  "publishes": ["alert.created"]
}
```

### 3. Implementar lógica em main.py

### 4. Adicionar ao docker-compose.yml
```yaml
  plugin-meu-plugin:
    build:
      context: ./plugins/meu-plugin
    environment:
      RABBITMQ_URL: amqp://guest:guest@rabbitmq/
      PLUGIN_NAME: meu-plugin
    depends_on:
      - rabbitmq
    restart: unless-stopped
```

### 5. Build e run
```bash
docker-compose up -d plugin-meu-plugin
```

## 🔄 Eventos Disponíveis

### Core publica:
- `camera.connected` - Câmera conectada
- `camera.disconnected` - Câmera desconectada
- `camera.frame.captured` - Frame capturado
- `recording.started` - Gravação iniciada
- `recording.stopped` - Gravação parada
- `recording.segment.created` - Segmento criado

### Plugins podem publicar:
- `lpr.plate.detected` - Placa detectada
- `face.detected` - Face detectada
- `object.detected` - Objeto detectado
- `alert.created` - Alerta criado
- `analytics.result` - Resultado de análise

## 🎛️ Gerenciamento via API

### Listar plugins
```bash
GET /api/admin/plugins
```

### Instalar plugin
```bash
POST /api/admin/plugins
{
  "name": "meu-plugin",
  "source": "registry" | "upload" | "git"
}
```

### Configurar plugin
```bash
PUT /api/admin/plugins/{name}/config
{
  "confidence_threshold": 0.9
}
```

### Ativar/Desativar
```bash
POST /api/admin/plugins/{name}/enable
POST /api/admin/plugins/{name}/disable
```

### Remover plugin
```bash
DELETE /api/admin/plugins/{name}
```

## 📊 Monitoramento

Cada plugin expõe:
- `/health` - Health check
- `/metrics` - Métricas Prometheus
- `/config` - Configuração atual

## 🔒 Segurança

- Plugins rodam em containers isolados
- Sem acesso direto ao banco de dados
- Comunicação apenas via message queue
- Rate limiting por plugin
- Validação de mensagens

## 💡 Exemplos de Plugins

### 1. LPR (Já implementado)
```
plugins/lpr/
├── detector.py      # Detecção de placas
├── main.py         # Entry point
└── plugin.json     # Manifest
```

### 2. Face Recognition
```python
# Detecta e reconhece faces
routing_keys: ["camera.frame.captured"]
publishes: ["face.detected", "face.recognized"]
```

### 3. Object Detection
```python
# Detecta objetos (pessoas, veículos, etc)
routing_keys: ["camera.frame.captured"]
publishes: ["object.detected"]
```

### 4. Motion Detection
```python
# Detecta movimento
routing_keys: ["camera.frame.captured"]
publishes: ["motion.detected"]
```

### 5. Alert Manager
```python
# Gerencia alertas baseado em eventos
routing_keys: ["lpr.plate.detected", "face.detected"]
publishes: ["alert.created", "notification.sent"]
```

## 🎯 Boas Práticas

1. **Idempotência**: Processar a mesma mensagem múltiplas vezes deve ter o mesmo resultado
2. **Timeout**: Defina timeout para processamento
3. **Retry**: Implemente retry com backoff exponencial
4. **Logging**: Use structured logging
5. **Métricas**: Exponha métricas relevantes
6. **Health Check**: Implemente health check robusto
7. **Graceful Shutdown**: Finalize processamento antes de desligar

## 🔧 Debugging

### Ver logs do plugin
```bash
docker-compose logs -f plugin-meu-plugin
```

### Testar localmente
```bash
cd plugins/meu-plugin
python main.py
```

### Inspecionar mensagens
```bash
# RabbitMQ Management
http://localhost:15672
```

## 📚 SDK do Plugin

Você pode criar um SDK para facilitar:

```python
from vms_plugin_sdk import Plugin, Event

class MeuPlugin(Plugin):
    @Event.on('camera.frame.captured')
    async def on_frame(self, event):
        # Processa frame
        return Event('meu.resultado', data={...})

plugin = MeuPlugin('meu-plugin')
plugin.run()
```

## 🌟 Conclusão

O sistema de plugins permite:
- ✅ Adicionar funcionalidades sem modificar o core
- ✅ Escalar componentes independentemente
- ✅ Usar diferentes tecnologias
- ✅ Falha isolada
- ✅ Deploy independente
- ✅ Versionamento independente

**Plugins são a forma recomendada de estender o VMS!**
