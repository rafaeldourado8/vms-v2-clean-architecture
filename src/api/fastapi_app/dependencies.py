"""FastAPI security dependencies."""
from fastapi import Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from src.core.infrastructure.auth import get_user_from_token
from src.core.infrastructure.rbac import Role, Permission, has_permission
from src.core.infrastructure.rate_limiter import api_rate_limiter, auth_rate_limiter

security = HTTPBearer()


async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    """Get current authenticated user."""
    try:
        user = get_user_from_token(credentials.credentials)
        return user
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials"
        )


def require_role(required_role: Role):
    """Dependency to require specific role."""
    async def role_checker(user: dict = Depends(get_current_user)) -> dict:
        user_role = Role(user.get("role"))
        if user_role != required_role and user_role != Role.ADMIN:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions"
            )
        return user
    return role_checker


def require_permission(required_permission: Permission):
    """Dependency to require specific permission."""
    async def permission_checker(user: dict = Depends(get_current_user)) -> dict:
        user_role = Role(user.get("role"))
        if not has_permission(user_role, required_permission):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission {required_permission} required"
            )
        return user
    return permission_checker


async def check_rate_limit(request: Request):
    """Check API rate limit."""
    client_ip = request.client.host
    if not api_rate_limiter.is_allowed(client_ip):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded"
        )


async def check_auth_rate_limit(request: Request):
    """Check authentication rate limit."""
    client_ip = request.client.host
    if not auth_rate_limiter.is_allowed(client_ip):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many authentication attempts"
        )
