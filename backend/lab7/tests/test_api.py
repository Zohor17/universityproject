from fastapi.testclient import TestClient

from app.main import create_app


def make_client() -> TestClient:
    return TestClient(create_app())


def create_author(client: TestClient) -> dict[str, object]:
    response = client.post(
        "/api/v1/authors",
        json={"name": "Анна Лесная", "email": "anna@example.com"},
    )
    assert response.status_code == 201
    return response.json()


def create_book(client: TestClient, author_id: str, isbn: str = "9781234567890") -> dict[str, object]:
    response = client.post(
        "/api/v1/books",
        json={
            "title": "Тихий сад",
            "author_id": author_id,
            "genre": "fiction",
            "isbn": isbn,
            "publication_year": 2023,
            "available": True,
            "total_copies": 2,
        },
    )
    assert response.status_code == 201
    return response.json()


def test_health_and_paginated_list() -> None:
    client = make_client()
    author = create_author(client)
    create_book(client, str(author["id"]))

    assert client.get("/health").json() == {"status": "ok"}
    response = client.get("/api/v1/books?page=1&size=1")
    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert response.json()["size"] == 1


def test_duplicate_isbn_returns_conflict() -> None:
    client = make_client()
    author = create_author(client)
    create_book(client, str(author["id"]))

    response = client.post(
        "/api/v1/books",
        json={
            "title": "Другой том",
            "author_id": author["id"],
            "genre": "fantasy",
            "isbn": "9781234567890",
            "publication_year": 2024,
        },
    )
    assert response.status_code == 409


def test_invalid_book_payload_returns_422() -> None:
    client = make_client()
    author = create_author(client)
    response = client.post(
        "/api/v1/books",
        json={
            "title": "A",
            "author_id": author["id"],
            "genre": "fiction",
            "isbn": "bad-isbn",
            "publication_year": 3000,
        },
    )
    assert response.status_code == 422


def test_book_patch_updates_only_passed_field() -> None:
    client = make_client()
    author = create_author(client)
    book = create_book(client, str(author["id"]))

    response = client.patch(f"/api/v1/books/{book['id']}", json={"title": "Новый сад"})
    assert response.status_code == 200
    assert response.json()["title"] == "Новый сад"
    assert response.json()["isbn"] == "9781234567890"


def test_missing_book_returns_404_for_read_patch_and_delete() -> None:
    client = make_client()
    missing = "00000000-0000-0000-0000-000000000001"

    assert client.get(f"/api/v1/books/{missing}").status_code == 404
    assert client.patch(f"/api/v1/books/{missing}", json={"title": "Название"}).status_code == 404
    assert client.delete(f"/api/v1/books/{missing}").status_code == 404


def test_delete_returns_204_without_body() -> None:
    client = make_client()
    author = create_author(client)
    book = create_book(client, str(author["id"]))

    response = client.delete(f"/api/v1/books/{book['id']}")
    assert response.status_code == 204
    assert response.content == b""


def test_authors_support_create_read_update_delete() -> None:
    client = make_client()
    author = create_author(client)
    author_id = author["id"]

    assert client.get(f"/api/v1/authors/{author_id}").status_code == 200
    updated = client.patch(f"/api/v1/authors/{author_id}", json={"name": "Анна Новая"})
    assert updated.status_code == 200
    assert updated.json()["name"] == "Анна Новая"
    assert client.delete(f"/api/v1/authors/{author_id}").status_code == 204


def test_duplicate_author_email_returns_409() -> None:
    client = make_client()
    create_author(client)
    response = client.post(
        "/api/v1/authors",
        json={"name": "Другой автор", "email": "ANNA@example.com"},
    )
    assert response.status_code == 409


def test_author_books_endpoint_is_paginated() -> None:
    client = make_client()
    author = create_author(client)
    create_book(client, str(author["id"]))

    response = client.get(f"/api/v1/authors/{author['id']}/books?page=1&size=5")
    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert response.json()["items"][0]["author_id"] == author["id"]


def test_filters_combine() -> None:
    client = make_client()
    author = create_author(client)
    create_book(client, str(author["id"]))

    response = client.get("/api/v1/books?q=сад&genre=fiction&available_only=true")
    assert response.status_code == 200
    assert [book["title"] for book in response.json()["items"]] == ["Тихий сад"]
