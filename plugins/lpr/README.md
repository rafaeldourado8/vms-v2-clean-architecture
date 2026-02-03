# Plugin LPR - License Plate Recognition

## Descrição
Plugin para análise sob demanda de placas de veículos em clips de vídeo.

## Características
- Análise sob demanda (não realtime)
- Processa clips de até 20 minutos
- Otimização: 1 frame por segundo
- Detecção com OpenCV + Tesseract OCR

## Eventos

### Consome
- `lpr.analyze.requested` - Solicitação de análise

### Publica
- `lpr.analysis.completed` - Análise concluída (sucesso ou erro)

## Configuração
```json
{
  "frames_per_second": 1,
  "confidence_threshold": 0.7
}
```

## Uso

### Docker
```bash
docker build -t vms-lpr-plugin .
docker run vms-lpr-plugin
```

### Local
```bash
pip install -r requirements.txt
python main.py
```

## Fluxo
1. Usuário cria clip (máx 20 min)
2. Solicita análise LPR via API
3. Hub publica evento `lpr.analyze.requested`
4. Plugin consome evento
5. Processa vídeo (1 fps)
6. Detecta placas com OpenCV + OCR
7. Publica resultado `lpr.analysis.completed`
8. Hub atualiza análise no banco
