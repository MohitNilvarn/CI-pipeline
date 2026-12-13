from typing import Any

import pytest
from fastapi.testclient import TestClient

VALID_ITEM = {"name": "Keyboard", "price": 49.99}


def test_create_item_returns_201_and_assigns_id(client: TestClient) -> None:
    response = client.post("/items", json=VALID_ITEM)

    assert response.status_code == 201
    assert response.json() == {"id": 1, "name": "Keyboard", "price": 49.99, "in_stock": True}


def test_ids_increment(client: TestClient) -> None:
    first = client.post("/items", json=VALID_ITEM).json()
    second = client.post("/items", json=VALID_ITEM).json()

    assert second["id"] == first["id"] + 1


def test_list_items_starts_empty(client: TestClient) -> None:
    # Passes only because conftest.py gives every test a fresh store.
    assert client.get("/items").json() == []


def test_list_items_returns_created_items(client: TestClient) -> None:
    client.post("/items", json=VALID_ITEM)
    client.post("/items", json={"name": "Mouse", "price": 19.5, "in_stock": False})

    names = [item["name"] for item in client.get("/items").json()]

    assert names == ["Keyboard", "Mouse"]


def test_get_item_by_id(client: TestClient) -> None:
    created = client.post("/items", json=VALID_ITEM).json()

    response = client.get(f"/items/{created['id']}")

    assert response.status_code == 200
    assert response.json() == created


def test_get_missing_item_returns_404(client: TestClient) -> None:
    response = client.get("/items/999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Item not found"}


def test_delete_item(client: TestClient) -> None:
    created = client.post("/items", json=VALID_ITEM).json()

    assert client.delete(f"/items/{created['id']}").status_code == 204
    assert client.get(f"/items/{created['id']}").status_code == 404


def test_delete_missing_item_returns_404(client: TestClient) -> None:
    assert client.delete("/items/999").status_code == 404


# One test function, many inputs: each tuple becomes its own test case.
@pytest.mark.parametrize(
    "payload",
    [
        {"name": "", "price": 10},  # empty name
        {"name": "x" * 101, "price": 10},  # name too long
        {"name": "Pen", "price": 0},  # price must be > 0
        {"name": "Pen", "price": -5},  # negative price
        {"name": "Pen"},  # missing price
        {"price": 10},  # missing name
        {"name": "Pen", "price": "free"},  # wrong type
    ],
)
def test_invalid_payload_is_rejected_with_422(client: TestClient, payload: dict[str, Any]) -> None:
    response = client.post("/items", json=payload)

    assert response.status_code == 422
