from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_private_endpoint_requires_authentication() -> None:
    response = client.get("/api/v1/auth/me")
    assert response.status_code == 401


def test_invalid_access_token_is_rejected() -> None:
    response = client.get(
        "/api/v1/auth/me", headers={"Authorization": "Bearer invalid-token"}
    )
    assert response.status_code == 401
