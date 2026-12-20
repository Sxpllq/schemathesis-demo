"""Обычные тесты: входные данные и ожидаемые результаты заданы вручную."""

from fastapi.testclient import TestClient

from app import app

client = TestClient(app)


def test_t01_list_books():
    response = client.get("/products", params={"category": "books"})
    assert response.status_code == 200
    assert response.json() == [
        {"id": 1, "name": "Python Handbook", "category": "books", "price_cents": 1500},
        {"id": 2, "name": "REST API Guide", "category": "books", "price_cents": 2400},
    ]


def test_t02_invalid_category():
    response = client.get("/products", params={"category": "unknown"})
    assert response.status_code == 422


def test_t03_existing_product():
    response = client.get("/products/1")
    assert response.status_code == 200
    assert response.json() == {
        "id": 1, "name": "Python Handbook", "category": "books", "price_cents": 1500,
    }


def test_t04_missing_product():
    response = client.get("/products/3")
    assert response.status_code == 404
    assert response.json() == {"detail": "Product not found"}


def test_t05_calculate_quote():
    response = client.post("/quotes", json={"unit_price_cents": 100, "quantity": 2})
    assert response.status_code == 200
    total = response.json()["total_cents"]
    assert type(total) is int
    assert total == 200


def test_t06_invalid_quantity():
    response = client.post("/quotes", json={"unit_price_cents": 100, "quantity": 0})
    assert response.status_code == 422
