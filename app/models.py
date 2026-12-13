"""Request and response schemas. Pydantic validates every request for us."""

from pydantic import BaseModel, Field


class ItemCreate(BaseModel):
    """What a client sends to create an item."""

    name: str = Field(min_length=1, max_length=100)
    price: float = Field(gt=0, description="Price in USD; must be positive.")
    in_stock: bool = True
    time_created: str | None = Field(
        default=None,
        description="Time the item was created, in ISO 8601 format.",
    )


class Item(ItemCreate):
    """What the API returns: the submitted fields plus a server-assigned id."""

    id: int
