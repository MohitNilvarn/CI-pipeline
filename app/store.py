"""A tiny in-memory repository.

A real service would talk to a database here. Keeping storage behind a class
means the API code doesn't care where data lives, and tests can swap in a
fresh, empty store for every test (see tests/conftest.py).
"""

from threading import Lock

from app.models import Item, ItemCreate


class ItemStore:
    def __init__(self) -> None:
        self._items: dict[int, Item] = {}
        self._next_id = 1
        self._lock = Lock()  # FastAPI runs sync endpoints in a thread pool

    def add(self, data: ItemCreate) -> Item:
        with self._lock:
            item = Item(id=self._next_id, **data.model_dump())
            self._items[item.id] = item
            self._next_id += 1
            return item

    def get(self, item_id: int) -> Item | None:
        return self._items.get(item_id)

    def list_all(self) -> list[Item]:
        return list(self._items.values())

    def delete(self, item_id: int) -> bool:
        with self._lock:
            return self._items.pop(item_id, None) is not None
