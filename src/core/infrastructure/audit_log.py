"""Audit log for VMS v2."""
from datetime import datetime
from typing import Optional
from dataclasses import dataclass


@dataclass
class AuditLog:
    """Audit log entry."""
    id: str
    user_id: str
    action: str
    resource_type: str
    resource_id: str
    ip_address: Optional[str]
    user_agent: Optional[str]
    timestamp: datetime
    details: Optional[dict] = None


class AuditLogger:
    """Audit logger service."""
    
    def __init__(self):
        self._logs: list[AuditLog] = []
    
    def log(
        self,
        user_id: str,
        action: str,
        resource_type: str,
        resource_id: str,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        details: Optional[dict] = None
    ) -> AuditLog:
        """Log an action."""
        log_entry = AuditLog(
            id=f"audit-{len(self._logs) + 1}",
            user_id=user_id,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            ip_address=ip_address,
            user_agent=user_agent,
            timestamp=datetime.utcnow(),
            details=details
        )
        self._logs.append(log_entry)
        return log_entry
    
    def get_logs(
        self,
        user_id: Optional[str] = None,
        resource_type: Optional[str] = None,
        limit: int = 100
    ) -> list[AuditLog]:
        """Get audit logs with filters."""
        logs = self._logs
        
        if user_id:
            logs = [log for log in logs if log.user_id == user_id]
        
        if resource_type:
            logs = [log for log in logs if log.resource_type == resource_type]
        
        return logs[-limit:]


# Global audit logger instance
audit_logger = AuditLogger()
