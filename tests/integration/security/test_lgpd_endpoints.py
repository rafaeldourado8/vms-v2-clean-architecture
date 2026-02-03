"""Integration tests for LGPD compliance."""
import pytest
from fastapi.testclient import TestClient
from src.api.fastapi_app.main import app


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def auth_headers(client):
    """Get authentication headers."""
    response = client.post("/api/auth/login", json={
        "username": "admin",
        "password": "admin123"
    })
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_export_user_data(client, auth_headers):
    """Test data export endpoint."""
    response = client.get("/api/lgpd/export", headers=auth_headers)
    
    assert response.status_code == 200
    data = response.json()
    assert "user_id" in data
    assert "export_date" in data
    assert "data" in data
    assert "cameras" in data["data"]
    assert "recordings" in data["data"]


def test_delete_user_data(client, auth_headers):
    """Test data deletion endpoint."""
    response = client.delete("/api/lgpd/delete", headers=auth_headers)
    
    assert response.status_code == 200
    data = response.json()
    assert "user_id" in data
    assert "deletion_date" in data
    assert "deleted_items" in data


def test_anonymize_user_data(client, auth_headers):
    """Test data anonymization endpoint."""
    response = client.post("/api/lgpd/anonymize", headers=auth_headers)
    
    assert response.status_code == 200
    data = response.json()
    assert "user_id" in data
    assert "anonymization_date" in data
    assert "anonymized_items" in data


def test_get_consent_status(client, auth_headers):
    """Test consent status endpoint."""
    response = client.get("/api/lgpd/consent", headers=auth_headers)
    
    assert response.status_code == 200
    data = response.json()
    assert "user_id" in data
    assert "consents" in data
    assert "data_processing" in data["consents"]


def test_lgpd_endpoints_require_auth(client):
    """Test LGPD endpoints require authentication."""
    response = client.get("/api/lgpd/export")
    assert response.status_code == 403
    
    response = client.delete("/api/lgpd/delete")
    assert response.status_code == 403
