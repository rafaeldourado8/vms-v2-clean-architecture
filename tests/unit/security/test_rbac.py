"""Tests for RBAC."""
import pytest
from src.core.infrastructure.rbac import (
    Role,
    Permission,
    has_permission,
    get_role_permissions
)


def test_admin_has_all_permissions():
    """Test admin has all permissions."""
    assert has_permission(Role.ADMIN, Permission.CAMERA_CREATE)
    assert has_permission(Role.ADMIN, Permission.CAMERA_DELETE)
    assert has_permission(Role.ADMIN, Permission.ADMIN_ACCESS)
    assert has_permission(Role.ADMIN, Permission.USER_MANAGE)


def test_gestor_permissions():
    """Test gestor permissions."""
    assert has_permission(Role.GESTOR, Permission.CAMERA_CREATE)
    assert has_permission(Role.GESTOR, Permission.STREAM_START)
    assert has_permission(Role.GESTOR, Permission.RECORDING_DELETE)
    assert not has_permission(Role.GESTOR, Permission.ADMIN_ACCESS)
    assert not has_permission(Role.GESTOR, Permission.USER_MANAGE)


def test_visualizador_permissions():
    """Test visualizador permissions."""
    assert has_permission(Role.VISUALIZADOR, Permission.CAMERA_READ)
    assert has_permission(Role.VISUALIZADOR, Permission.STREAM_VIEW)
    assert not has_permission(Role.VISUALIZADOR, Permission.CAMERA_CREATE)
    assert not has_permission(Role.VISUALIZADOR, Permission.CAMERA_DELETE)
    assert not has_permission(Role.VISUALIZADOR, Permission.ADMIN_ACCESS)


def test_get_role_permissions():
    """Test getting all permissions for role."""
    admin_perms = get_role_permissions(Role.ADMIN)
    gestor_perms = get_role_permissions(Role.GESTOR)
    viewer_perms = get_role_permissions(Role.VISUALIZADOR)
    
    assert len(admin_perms) > len(gestor_perms)
    assert len(gestor_perms) > len(viewer_perms)
