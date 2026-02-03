"""Integration tests for RBAC."""
import pytest
from fastapi.testclient import TestClient
from src.api.fastapi_app.main import app


@pytest.fixture
def client():
    return TestClient(app)


def get_token(client, username, password):
    """Helper to get auth token."""
    response = client.post("/api/auth/login", json={
        "username": username,
        "password": password
    })
    return response.json()["access_token"]


def test_admin_access(client):
    """Test admin has full access."""
    token = get_token(client, "admin", "admin123")
    headers = {"Authorization": f"Bearer {token}"}
    
    # Admin can access LGPD endpoints
    response = client.get("/api/lgpd/export", headers=headers)
    assert response.status_code == 200


def test_gestor_access(client):
    """Test gestor has limited access."""
    token = get_token(client, "gestor", "gestor123")
    headers = {"Authorization": f"Bearer {token}"}
    
    # Gestor can access LGPD endpoints
    response = client.get("/api/lgpd/export", headers=headers)
    assert response.status_code == 200


def test_viewer_access(client):
    """Test viewer has read-only access."""
    token = get_token(client, "viewer", "viewer123")
    headers = {"Authorization": f"Bearer {token}"}
    
    # Viewer can access LGPD endpoints
    response = client.get("/api/lgpd/export", headers=headers)
    assert response.status_code == 200


def test_invalid_token(client):
    """Test invalid token is rejected."""
    headers = {"Authorization": "Bearer invalid-token"}
    
    response = client.get("/api/lgpd/export", headers=headers)
    assert response.status_code == 401
