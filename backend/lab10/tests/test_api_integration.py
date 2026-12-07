from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import select

from app.db.session import SessionLocal
from app.main import app
from app.models import Profile, User

client = TestClient(app)


def unique_email() -> str:
    return f"reader-{uuid4().hex}@example.test"


def register_reader(email: str | None = None) -> dict[str, str]:
    response = client.post(
        "/api/v1/auth/register",
        json={"email": email or unique_email(), "password": "Strong-BookNest-2026", "display_name": "Тестовый читатель"},
    )
    assert response.status_code == 201
    return response.json()


def login_reader(email: str) -> str:
    response = client.post(
        "/api/v1/auth/token",
        data={"username": email, "password": "Strong-BookNest-2026"},
    )
    assert response.status_code == 200
    return response.json()["access_token"]


def profile_id_for(email: str) -> int:
    with SessionLocal() as session:
        user = session.scalar(select(User).where(User.email == email))
        assert user is not None
        profile = session.scalar(select(Profile).where(Profile.user_id == user.id))
        assert profile is not None
        return profile.id


def test_health_returns_request_id() -> None:
    response = client.get("/health", headers={"X-Request-ID": "lab10-test-01"})
    assert response.status_code == 200
    assert response.headers["X-Request-ID"] == "lab10-test-01"


def test_me_requires_authentication() -> None:
    assert client.get("/api/v1/auth/me").status_code == 401


def test_register_creates_member_account() -> None:
    reader = register_reader()
    assert reader["role"] == "member"
    assert reader["display_name"] == "Тестовый читатель"


def test_duplicate_email_is_conflict() -> None:
    email = unique_email()
    register_reader(email)
    response = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "Strong-BookNest-2026", "display_name": "Другой читатель"},
    )
    assert response.status_code == 409


def test_password_login_returns_access_and_refresh_tokens() -> None:
    email = unique_email()
    register_reader(email)
    response = client.post(
        "/api/v1/auth/token",
        data={"username": email, "password": "Strong-BookNest-2026"},
    )
    assert response.status_code == 200
    assert response.json()["access_token"]
    assert response.json()["refresh_token"]
    assert response.json()["expires_in"] == 1200


def test_invalid_refresh_token_is_rejected() -> None:
    response = client.post("/api/v1/auth/refresh", json={"refresh_token": "not-a-jwt"})
    assert response.status_code == 401


def test_catalog_returns_page_envelope() -> None:
    response = client.get("/api/v1/books?page=1&size=5")
    assert response.status_code == 200
    assert set(response.json()) == {"items", "total", "page", "size"}
    assert response.json()["page"] == 1


def test_member_cannot_read_another_profile() -> None:
    first_email = unique_email()
    second_email = unique_email()
    register_reader(first_email)
    register_reader(second_email)
    access_token = login_reader(first_email)
    other_profile_id = profile_id_for(second_email)
    response = client.get(
        f"/api/v1/profiles/{other_profile_id}",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    assert response.status_code == 403
