#!/usr/bin/env python3
"""Testa sistema de mensageria"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.core.infrastructure.message_broker import broker
import time

def test_publish():
    print("📤 Publicando mensagem de teste...")
    
    broker.publish("recording.start", {
        "camera_id": "test_cam_123",
        "mode": "continuous",
        "duration": 60
    })
    
    print("✅ Mensagem publicada!")
    print("👀 Verifique os logs do worker: docker-compose logs -f worker")

if __name__ == "__main__":
    test_publish()
