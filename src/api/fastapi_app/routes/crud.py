from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import psycopg2
import os
import httpx

router = APIRouter(prefix="/api/admin", tags=["admin-crud"])
stream_router = APIRouter(prefix="/api/stream", tags=["stream"])

def get_db():
    return psycopg2.connect(
        os.getenv("DATABASE_URL", "postgresql://postgres:postgres@postgres:5432/vms_hub")
    )

# ==================== CAMERAS ====================

class CameraCreate(BaseModel):
    name: str
    rtsp_url: str
    location: Optional[str] = None
    recording: bool = False
    lpr_enabled: bool = False

class CameraUpdate(BaseModel):
    name: Optional[str] = None
    rtsp_url: Optional[str] = None
    location: Optional[str] = None
    recording: Optional[bool] = None
    lpr_enabled: Optional[bool] = None

@router.get("/cameras")
async def list_cameras():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, name, rtsp_url, location, status, recording, lpr_enabled, created_at FROM cameras ORDER BY created_at DESC")
    cameras = []
    for row in cur.fetchall():
        cameras.append({
            "id": row[0],
            "name": row[1],
            "rtsp_url": row[2],
            "location": row[3],
            "status": row[4] or "offline",
            "recording": row[5],
            "lpr_enabled": row[6],
            "created_at": row[7].isoformat() if row[7] else None
        })
    cur.close()
    conn.close()
    return {"cameras": cameras}

@router.post("/cameras")
async def create_camera(camera: CameraCreate):
    conn = get_db()
    cur = conn.cursor()
    try:
        # Gerar UUID
        import uuid
        camera_id = str(uuid.uuid4())
        
        cur.execute("""
            INSERT INTO cameras (id, name, rtsp_url, location, recording, lpr_enabled, status, created_at, updated_at)
            VALUES (%s, %s, %s, %s, %s, %s, 'offline', NOW(), NOW())
            RETURNING id, name, rtsp_url, location, status, recording, lpr_enabled, created_at
        """, (camera_id, camera.name, camera.rtsp_url, camera.location, camera.recording, camera.lpr_enabled))
        row = cur.fetchone()
        conn.commit()
        return {
            "id": row[0],
            "name": row[1],
            "rtsp_url": row[2],
            "location": row[3],
            "status": row[4],
            "recording": row[5],
            "lpr_enabled": row[6],
            "created_at": row[7].isoformat()
        }
    except Exception as e:
        conn.rollback()
        raise HTTPException(500, str(e))
    finally:
        cur.close()
        conn.close()

@router.put("/cameras/{camera_id}")
async def update_camera(camera_id: str, camera: CameraUpdate):
    conn = get_db()
    cur = conn.cursor()
    
    updates = []
    values = []
    if camera.name is not None:
        updates.append("name = %s")
        values.append(camera.name)
    if camera.rtsp_url is not None:
        updates.append("rtsp_url = %s")
        values.append(camera.rtsp_url)
    if camera.location is not None:
        updates.append("location = %s")
        values.append(camera.location)
    if camera.recording is not None:
        updates.append("recording = %s")
        values.append(camera.recording)
    if camera.lpr_enabled is not None:
        updates.append("lpr_enabled = %s")
        values.append(camera.lpr_enabled)
    
    if not updates:
        raise HTTPException(400, "No fields to update")
    
    values.append(camera_id)
    cur.execute(f"UPDATE cameras SET {', '.join(updates)}, updated_at = NOW() WHERE id = %s RETURNING id", values)
    if not cur.fetchone():
        raise HTTPException(404, "Camera not found")
    conn.commit()
    cur.close()
    conn.close()
    return {"success": True}

@router.delete("/cameras/{camera_id}")
async def delete_camera(camera_id: str):
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute("DELETE FROM cameras WHERE id = %s RETURNING id", (camera_id,))
        if not cur.fetchone():
            raise HTTPException(404, "Camera not found")
        conn.commit()
        return {"success": True}
    except HTTPException:
        raise
    except Exception as e:
        conn.rollback()
        raise HTTPException(500, str(e))
    finally:
        cur.close()
        conn.close()

# ==================== USERS ====================

class UserCreate(BaseModel):
    username: str
    password: str
    role: str = "operator"

class UserUpdate(BaseModel):
    username: Optional[str] = None
    password: Optional[str] = None
    role: Optional[str] = None

@router.get("/users")
async def list_users():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, username, role, created_at FROM users WHERE is_active = true ORDER BY created_at DESC")
    users = []
    for row in cur.fetchall():
        users.append({
            "id": str(row[0]),
            "username": row[1],
            "role": row[2],
            "created_at": row[3].isoformat() if row[3] else None
        })
    cur.close()
    conn.close()
    return {"users": users}

@router.post("/users")
async def create_user(user: UserCreate):
    from passlib.context import CryptContext
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    
    conn = get_db()
    cur = conn.cursor()
    hashed = pwd_context.hash(user.password)
    cur.execute("""
        INSERT INTO users (username, hashed_password, role, is_active, created_at)
        VALUES (%s, %s, %s, true, NOW())
        RETURNING id, username, role, created_at
    """, (user.username, hashed, user.role))
    row = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()
    return {
        "id": str(row[0]),
        "username": row[1],
        "role": row[2],
        "created_at": row[3].isoformat()
    }

@router.put("/users/{user_id}")
async def update_user(user_id: str, user: UserUpdate):
    from passlib.context import CryptContext
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    
    conn = get_db()
    cur = conn.cursor()
    
    updates = []
    values = []
    if user.username is not None:
        updates.append("username = %s")
        values.append(user.username)
    if user.password is not None:
        updates.append("hashed_password = %s")
        values.append(pwd_context.hash(user.password))
    if user.role is not None:
        updates.append("role = %s")
        values.append(user.role)
    
    if not updates:
        raise HTTPException(400, "No fields to update")
    
    values.append(user_id)
    cur.execute(f"UPDATE users SET {', '.join(updates)}, updated_at = NOW() WHERE id = %s::uuid RETURNING id", values)
    if not cur.fetchone():
        raise HTTPException(404, "User not found")
    conn.commit()
    cur.close()
    conn.close()
    return {"success": True}

@router.delete("/users/{user_id}")
async def delete_user(user_id: str):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("UPDATE users SET is_active = false WHERE id = %s::uuid RETURNING id", (user_id,))
    if not cur.fetchone():
        raise HTTPException(404, "User not found")
    conn.commit()
    cur.close()
    conn.close()
    return {"success": True}

# ==================== EVENTS ====================

@router.get("/events")
async def list_events(severity: Optional[str] = None, limit: int = 100):
    conn = get_db()
    cur = conn.cursor()
    
    try:
        query = "SELECT id, type, message, severity, timestamp, camera_id, camera_name FROM events"
        params = []
        
        if severity and severity != "all":
            query += " WHERE severity = %s"
            params.append(severity)
        
        query += " ORDER BY timestamp DESC LIMIT %s"
        params.append(limit)
        
        cur.execute(query, params)
        events = []
        for row in cur.fetchall():
            events.append({
                "id": row[0],
                "type": row[1],
                "message": row[2],
                "severity": row[3],
                "timestamp": row[4].isoformat() if row[4] else None,
                "camera_id": row[5],
                "camera_name": row[6]
            })
        return {"events": events}
    except Exception as e:
        return {"events": []}
    finally:
        cur.close()
        conn.close()

# ==================== RECORDINGS ====================

@router.get("/recordings")
async def list_recordings(camera_id: Optional[int] = None, start_time: Optional[str] = None, end_time: Optional[str] = None):
    conn = get_db()
    cur = conn.cursor()
    
    query = "SELECT id, camera_id, camera_name, start_time, end_time, file_path, file_size, duration FROM recordings WHERE 1=1"
    params = []
    
    if camera_id:
        query += " AND camera_id = %s"
        params.append(camera_id)
    if start_time:
        query += " AND start_time >= %s"
        params.append(start_time)
    if end_time:
        query += " AND end_time <= %s"
        params.append(end_time)
    
    query += " ORDER BY start_time DESC LIMIT 100"
    
    cur.execute(query, params)
    recordings = []
    for row in cur.fetchall():
        recordings.append({
            "id": row[0],
            "camera_id": row[1],
            "camera_name": row[2],
            "start_time": row[3].isoformat() if row[3] else None,
            "end_time": row[4].isoformat() if row[4] else None,
            "file_path": row[5],
            "file_size": row[6] or 0,
            "duration": row[7] or 0
        })
    cur.close()
    conn.close()
    return {"recordings": recordings}

# ==================== LPR ====================

@router.get("/lpr")
async def list_lpr(plate: Optional[str] = None, camera_id: Optional[int] = None, start_time: Optional[str] = None, end_time: Optional[str] = None):
    conn = get_db()
    cur = conn.cursor()
    
    query = "SELECT id, camera_id, camera_name, plate, confidence, timestamp, image_path FROM lpr_analyses WHERE 1=1"
    params = []
    
    if plate:
        query += " AND plate ILIKE %s"
        params.append(f"%{plate}%")
    if camera_id:
        query += " AND camera_id = %s"
        params.append(camera_id)
    if start_time:
        query += " AND timestamp >= %s"
        params.append(start_time)
    if end_time:
        query += " AND timestamp <= %s"
        params.append(end_time)
    
    query += " ORDER BY timestamp DESC LIMIT 100"
    
    cur.execute(query, params)
    analyses = []
    for row in cur.fetchall():
        analyses.append({
            "id": row[0],
            "camera_id": row[1],
            "camera_name": row[2],
            "plate": row[3],
            "confidence": float(row[4]) if row[4] else 0.0,
            "timestamp": row[5].isoformat() if row[5] else None,
            "image_path": row[6]
        })
    cur.close()
    conn.close()
    return {"analyses": analyses}

# ==================== SETTINGS ====================

@router.get("/settings")
async def get_settings():
    conn = get_db()
    cur = conn.cursor()
    
    try:
        cur.execute("SELECT key, value FROM settings")
        settings = {}
        for row in cur.fetchall():
            settings[row[0]] = row[1]
        
        # Defaults
        return {
            "recording_retention_days": int(settings.get("recording_retention_days", 30)),
            "max_recording_size_gb": int(settings.get("max_recording_size_gb", 100)),
            "lpr_confidence_threshold": float(settings.get("lpr_confidence_threshold", 0.7)),
            "enable_motion_detection": settings.get("enable_motion_detection", "true") == "true",
            "enable_email_alerts": settings.get("enable_email_alerts", "false") == "true",
            "email_recipients": settings.get("email_recipients", ""),
            "stream_quality": settings.get("stream_quality", "high")
        }
    except Exception as e:
        # Retorna defaults se tabela não existir
        return {
            "recording_retention_days": 30,
            "max_recording_size_gb": 100,
            "lpr_confidence_threshold": 0.7,
            "enable_motion_detection": True,
            "enable_email_alerts": False,
            "email_recipients": "",
            "stream_quality": "high"
        }
    finally:
        cur.close()
        conn.close()

@router.put("/settings")
async def update_settings(settings: dict):
    conn = get_db()
    cur = conn.cursor()
    
    for key, value in settings.items():
        cur.execute("""
            INSERT INTO settings (key, value, updated_at)
            VALUES (%s, %s, NOW())
            ON CONFLICT (key) DO UPDATE SET value = %s, updated_at = NOW()
        """, (key, str(value), str(value)))
    
    conn.commit()
    cur.close()
    conn.close()
    return {"success": True}

# ==================== STREAMING ====================

@stream_router.get("/{camera_id}/{filename:path}")
async def proxy_hls(camera_id: str, filename: str):
    """Proxy HLS files from MediaMTX"""
    mediamtx_url = f"http://mediamtx:8888/{camera_id}/{filename}"
    
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            response = await client.get(mediamtx_url)
            
            if response.status_code == 200:
                if filename.endswith(".m3u8"):
                    media_type = "application/vnd.apple.mpegurl"
                elif filename.endswith(".ts"):
                    media_type = "video/MP2T"
                else:
                    media_type = "application/octet-stream"
                
                return StreamingResponse(
                    iter([response.content]),
                    media_type=media_type,
                    headers={"Cache-Control": "no-cache"}
                )
            raise HTTPException(404, "File not found")
        except httpx.RequestError:
            raise HTTPException(502, "MediaMTX unavailable")
