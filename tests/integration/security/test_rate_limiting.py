"""Integration tests for rate limiting."""
import pytest
from fastapi.testclient import TestClient
from src.api.fastapi_app.main import app
from src.core.infrastructure.rate_limiter import auth_rate_limiter


@pytest.fixture
def client():
    return TestClient(app)


def test_auth_rate_limiting(client):
    """Test authentication rate limiting."""
    # Clear rate limiter
    auth_rate_limiter._requests.clear()
    
    # First 5 attempts should work
    for i in range(5):
        response = client.post("/api/auth/login", json={
            "username": "admin",
            "password": "wrong"
        })
        assert response.status_code in [401, 429]
    
    # 6th attempt should be rate limited
    response = client.post("/api/auth/login", json={
        "username": "admin",
        "password": "admin123"
    })
    assert response.status_code == 429
    assert "Rate limit exceeded" in response.json()["detail"]
