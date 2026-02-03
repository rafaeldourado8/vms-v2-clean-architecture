from fastapi import APIRouter
from pydantic import BaseModel
from typing import List, Dict
from src.modules.admin import DashboardService

router = APIRouter(prefix="/api/admin", tags=["admin"])

dashboard_service = DashboardService()


class CameraStats(BaseModel):
    total: int
    online: int
    offline: int
    cameras: List[Dict]


class PluginStats(BaseModel):
    total: int
    active: int
    plugins: List[Dict]


class LPRStats(BaseModel):
    total_analyses: int
    completed: int
    pending: int
    failed: int
    plates_detected: int
    recent_analyses: List[Dict]


@router.get("/dashboard/cameras", response_model=CameraStats)
async def get_cameras_dashboard():
    """Dashboard de câmeras com status, FPS, bitrate"""
    return dashboard_service.get_cameras_stats()


@router.get("/dashboard/plugins", response_model=PluginStats)
async def get_plugins_dashboard():
    """Dashboard de plugins com health status"""
    return dashboard_service.get_plugins_stats()


@router.get("/dashboard/lpr", response_model=LPRStats)
async def get_lpr_dashboard():
    """Dashboard de análises LPR com estatísticas"""
    return dashboard_service.get_lpr_stats()
