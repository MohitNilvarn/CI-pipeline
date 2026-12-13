"""Shared pytest fixtures.

The `client` fixture gives every test its own empty ItemStore, so tests never
depend on each other's data or on the order they run in. Order-dependent tests
are a classic cause of "passes locally, fails in CI".
"""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.main import app, get_store
from app.store import ItemStore


@pytest.fixture
def client() -> Iterator[TestClient]:
    store = ItemStore()
    app.dependency_overrides[get_store] = lambda: store
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
