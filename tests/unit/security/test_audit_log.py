"""Tests for audit log."""
import pytest
from src.core.infrastructure.audit_log import AuditLogger


def test_log_action():
    """Test logging an action."""
    logger = AuditLogger()
    
    log = logger.log(
        user_id="user-123",
        action="camera_created",
        resource_type="camera",
        resource_id="cam-456",
        ip_address="192.168.1.1"
    )
    
    assert log.user_id == "user-123"
    assert log.action == "camera_created"
    assert log.resource_type == "camera"
    assert log.resource_id == "cam-456"
    assert log.ip_address == "192.168.1.1"


def test_get_logs():
    """Test retrieving logs."""
    logger = AuditLogger()
    
    logger.log("user-1", "action1", "camera", "cam-1")
    logger.log("user-2", "action2", "stream", "stream-1")
    logger.log("user-1", "action3", "camera", "cam-2")
    
    logs = logger.get_logs()
    assert len(logs) == 3


def test_get_logs_by_user():
    """Test filtering logs by user."""
    logger = AuditLogger()
    
    logger.log("user-1", "action1", "camera", "cam-1")
    logger.log("user-2", "action2", "stream", "stream-1")
    logger.log("user-1", "action3", "camera", "cam-2")
    
    user1_logs = logger.get_logs(user_id="user-1")
    assert len(user1_logs) == 2
    assert all(log.user_id == "user-1" for log in user1_logs)


def test_get_logs_by_resource_type():
    """Test filtering logs by resource type."""
    logger = AuditLogger()
    
    logger.log("user-1", "action1", "camera", "cam-1")
    logger.log("user-2", "action2", "stream", "stream-1")
    logger.log("user-1", "action3", "camera", "cam-2")
    
    camera_logs = logger.get_logs(resource_type="camera")
    assert len(camera_logs) == 2
    assert all(log.resource_type == "camera" for log in camera_logs)
