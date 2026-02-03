"""Role-Based Access Control for VMS v2."""
from enum import Enum
from typing import List


class Role(str, Enum):
    """User roles."""
    ADMIN = "admin"
    GESTOR = "gestor"
    VISUALIZADOR = "visualizador"


class Permission(str, Enum):
    """System permissions."""
    # Cameras
    CAMERA_CREATE = "camera:create"
    CAMERA_READ = "camera:read"
    CAMERA_UPDATE = "camera:update"
    CAMERA_DELETE = "camera:delete"
    
    # Streams
    STREAM_START = "stream:start"
    STREAM_STOP = "stream:stop"
    STREAM_VIEW = "stream:view"
    
    # Recordings
    RECORDING_CREATE = "recording:create"
    RECORDING_READ = "recording:read"
    RECORDING_DELETE = "recording:delete"
    
    # Clips
    CLIP_CREATE = "clip:create"
    CLIP_READ = "clip:read"
    CLIP_DELETE = "clip:delete"
    
    # Admin
    ADMIN_ACCESS = "admin:access"
    USER_MANAGE = "user:manage"


ROLE_PERMISSIONS = {
    Role.ADMIN: [p for p in Permission],
    Role.GESTOR: [
        Permission.CAMERA_CREATE, Permission.CAMERA_READ, Permission.CAMERA_UPDATE,
        Permission.STREAM_START, Permission.STREAM_STOP, Permission.STREAM_VIEW,
        Permission.RECORDING_CREATE, Permission.RECORDING_READ, Permission.RECORDING_DELETE,
        Permission.CLIP_CREATE, Permission.CLIP_READ, Permission.CLIP_DELETE,
    ],
    Role.VISUALIZADOR: [
        Permission.CAMERA_READ,
        Permission.STREAM_VIEW,
        Permission.RECORDING_READ,
        Permission.CLIP_READ,
    ],
}


def has_permission(role: Role, permission: Permission) -> bool:
    """Check if role has permission."""
    return permission in ROLE_PERMISSIONS.get(role, [])


def get_role_permissions(role: Role) -> List[Permission]:
    """Get all permissions for role."""
    return ROLE_PERMISSIONS.get(role, [])
