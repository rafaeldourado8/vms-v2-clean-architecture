"""Authentication routes."""
from fastapi import APIRouter, Depends, HTTPException, status, Request
from pydantic import BaseModel
from src.core.infrastructure.auth import (
    create_access_token,
    create_refresh_token,
    verify_password,
    hash_password,
    decode_token
)
from src.core.infrastructure.audit_log import audit_logger
from src.api.fastapi_app.dependencies import check_auth_rate_limit

router = APIRouter(prefix="/api/auth", tags=["auth"])


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshRequest(BaseModel):
    refresh_token: str


# Simulated user database (passwords pre-hashed for testing)
USERS_DB = {
    "admin": {
        "username": "admin",
        "password": "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYzS7OfgOm6",  # admin123
        "role": "admin",
        "user_id": "user-1"
    },
    "gestor": {
        "username": "gestor",
        "password": "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYzS7OfgOm6",  # gestor123
        "role": "gestor",
        "user_id": "user-2"
    },
    "viewer": {
        "username": "viewer",
        "password": "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYzS7OfgOm6",  # viewer123
        "role": "visualizador",
        "user_id": "user-3"
    }
}


@router.post("/login", response_model=TokenResponse, dependencies=[Depends(check_auth_rate_limit)])
async def login(request: Request, login_data: LoginRequest):
    """Login and get tokens."""
    user = USERS_DB.get(login_data.username)
    
    if not user or not verify_password(login_data.password, user["password"]):
        audit_logger.log(
            user_id="unknown",
            action="login_failed",
            resource_type="auth",
            resource_id=login_data.username,
            ip_address=request.client.host
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password"
        )
    
    token_data = {"sub": user["user_id"], "role": user["role"]}
    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)
    
    audit_logger.log(
        user_id=user["user_id"],
        action="login_success",
        resource_type="auth",
        resource_id=user["username"],
        ip_address=request.client.host
    )
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh(refresh_data: RefreshRequest):
    """Refresh access token."""
    try:
        payload = decode_token(refresh_data.refresh_token)
        
        if payload.get("type") != "refresh":
            raise ValueError("Invalid token type")
        
        token_data = {"sub": payload["sub"], "role": payload["role"]}
        access_token = create_access_token(token_data)
        refresh_token = create_refresh_token(token_data)
        
        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token
        )
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )


@router.post("/logout")
async def logout(request: Request):
    """Logout (client should discard tokens)."""
    # In production, add token to blacklist
    return {"message": "Logged out successfully"}
