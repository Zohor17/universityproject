from datetime import date, timedelta
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import select

from app.db.session import SessionLocal
from app.main import app
from app.models import Genre, Profile

client = TestClient(app)


def author_payload() -> dict[str, str]:
    suffix = uuid4().hex[:8]
    return {"name": f"Автор {suffix}", "email": f"{suffix}@example.test"}


def create_author() -> dict[str, object]:
    response = client.post("/api/v1/authors", json=author_payload())
    assert response.status_code == 201
    return response.json()


def genre_id() -> int:
    with SessionLocal() as session:
        genre = session.scalar(select(Genre).order_by(Genre.id))
        assert genre is not None, "Load db/seed.sql before running tests"
        return genre.id


def create_book(author_id: str, *, copies: int = 2) -> dict[str, object]:
    suffix = uuid4().int % 10_000_000
    response = client.post(
        "/api/v1/books",
        json={
            "title": f"Том {suffix}",
            "author_id": author_id,
            "genre_ids": [genre_id()],
            "isbn": f"978{suffix:010d}",
            "publication_year": 2022,
            "total_copies": copies,
        },
    )
    assert response.status_code == 201
    return response.json()


def profile_id() -> int:
    with SessionLocal() as session:
        profile = session.scalar(select(Profile).order_by(Profile.id))
        assert profile is not None, "Load db/seed.sql before running loan tests"
        return profile.id


def test_health_checks_database() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}


def test_author_create_and_read() -> None:
    created = create_author()
    response = client.get(f"/api/v1/authors/{created['id']}")
    assert response.status_code == 200
    assert response.json()["id"] == created["id"]


def test_duplicate_isbn_returns_conflict() -> None:
    author = create_author()
    first = create_book(str(author["id"]))
    response = client.post(
        "/api/v1/books",
        json={
            "title": "Повторный ISBN",
            "author_id": author["id"],
            "genre_ids": [genre_id()],
            "isbn": first["isbn"],
            "publication_year": 2020,
        },
    )
    assert response.status_code == 409


def test_book_patch_updates_only_selected_fields() -> None:
    author = create_author()
    book = create_book(str(author["id"]))
    response = client.patch(f"/api/v1/books/{book['id']}", json={"title": "Обновлённое название"})
    assert response.status_code == 200
    assert response.json()["title"] == "Обновлённое название"
    assert response.json()["isbn"] == book["isbn"]


def test_catalog_filters_and_pagination_use_db_response_shape() -> None:
    author = create_author()
    book = create_book(str(author["id"]))
    response = client.get(f"/api/v1/books?genre=fiction&page=1&size=3")
    assert response.status_code == 200
    assert response.json()["page"] == 1
    assert response.json()["size"] == 3
    assert response.json()["total"] >= 1
    assert any(item["id"] == book["id"] for item in response.json()["items"])


def test_missing_book_returns_404() -> None:
    missing_id = "00000000-0000-0000-0000-000000000001"
    assert client.get(f"/api/v1/books/{missing_id}").status_code == 404


def test_author_books_endpoint_is_paginated() -> None:
    author = create_author()
    book = create_book(str(author["id"]))
    response = client.get(f"/api/v1/authors/{author['id']}/books?page=1&size=10")
    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert response.json()["items"][0]["id"] == book["id"]


def test_last_copy_cannot_be_loaned_twice() -> None:
    author = create_author()
    book = create_book(str(author["id"]), copies=1)
    payload = {
        "book_id": book["id"],
        "profile_id": profile_id(),
        "due_date": (date.today() + timedelta(days=14)).isoformat(),
    }
    assert client.post("/api/v1/loans", json=payload).status_code == 201
    assert client.post("/api/v1/loans", json=payload).status_code == 409
