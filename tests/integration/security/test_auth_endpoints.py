"""Integration tests for authentication."""
import pytest
from fastapi.testclient import TestClient
from src.api.fastapi_app.main import app


@pytest.fixture
def client():
    return TestClient(app)


def test_login_success(client):
    """Test successful login."""
    response = client.post("/api/auth/login", json={
        "username": "admin",
        "password": "admin123"
    })
    
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"


def test_login_invalid_credentials(client):
    """Test login with invalid credentials."""
    response = client.post("/api/auth/login", json={
        "username": "admin",
        "password": "wrong"
    })
    
    assert response.status_code == 401
    assert "Incorrect username or password" in response.json()["detail"]


def test_refresh_token(client):
    """Test token refresh."""
    # Login first
    login_response = client.post("/api/auth/login", json={
        "username": "admin",
        "password": "admin123"
    })
    refresh_token = login_response.json()["refresh_token"]
    
    # Refresh
    response = client.post("/api/auth/refresh", json={
        "refresh_token": refresh_token
    })
    
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data


def test_logout(client):
    """Test logout."""
    response = client.post("/api/auth/logout")
    
    assert response.status_code == 200
    assert response.json()["message"] == "Logged out successfully"
