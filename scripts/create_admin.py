#!/usr/bin/env python3
"""Cria usuário admin inicial"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import psycopg2
import os
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def create_admin():
    # Conecta ao banco
    conn = psycopg2.connect(
        os.getenv("DATABASE_URL", "postgresql://vms_user:vms_password@postgres:5432/vms_hub")
    )
    cur = conn.cursor()
    
    # Verifica se admin já existe
    cur.execute("SELECT id FROM users WHERE username = 'admin'")
    if cur.fetchone():
        print("❌ Admin já existe")
        return
    
    # Cria admin
    hashed_password = pwd_context.hash("admin123")
    cur.execute(
        """
        INSERT INTO users (id, username, email, hashed_password, role, is_active, created_at)
        VALUES (gen_random_uuid(), 'admin', 'admin@vms.local', %s, 'admin', true, NOW())
        """,
        (hashed_password,)
    )
    conn.commit()
    cur.close()
    conn.close()
    
    print("✅ Admin criado: username=admin, password=admin123")

if __name__ == "__main__":
    create_admin()
