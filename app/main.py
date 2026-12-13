"""FastAPI application: routes and dependency wiring."""

from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, status

from app.models import Item, ItemCreate
from app.store import ItemStore

app = FastAPI(title="Items API", version="0.1.0")

_store = ItemStore()


def get_store() -> ItemStore:
    """Dependency that hands each request the store. Tests override this."""
    return _store


StoreDep = Annotated[ItemStore, Depends(get_store)]


@app.get("/health", tags=["ops"])
def health() -> dict[str, str]:
    """Liveness probe used by Docker, Kubernetes and our CI smoke test."""
    return {"status": "ok"}


@app.post("/items", status_code=status.HTTP_201_CREATED, tags=["items"])
def create_item(payload: ItemCreate, store: StoreDep) -> Item:
    return store.add(payload)


@app.get("/items", tags=["items"])
def list_items(store: StoreDep) -> list[Item]:
    return store.list_all()


@app.get("/items/{item_id}", tags=["items"])
def get_item(item_id: int, store: StoreDep) -> Item:
    item = store.get(item_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
    return item


@app.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["items"])
def delete_item(item_id: int, store: StoreDep) -> None:
    if not store.delete(item_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
