from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.api.deps import ServicesDep
from app.domain.models import Item

router = APIRouter(prefix="/items", tags=["items"])


class ItemIn(BaseModel):
    name: str = Field(min_length=1)
    price_cents: int = Field(ge=0)


class ItemPatch(BaseModel):
    name: str | None = Field(default=None, min_length=1)
    price_cents: int | None = Field(default=None, ge=0)


@router.post("", status_code=201)
def create_item(body: ItemIn, services: ServicesDep) -> Item:
    return services.items.create(body.name, body.price_cents)


@router.get("")
def list_items(services: ServicesDep) -> list[Item]:
    return services.items.list()


@router.get("/{item_id}")
def get_item(item_id: int, services: ServicesDep) -> Item:
    return services.items.get(item_id)


@router.patch("/{item_id}")
def update_item(item_id: int, body: ItemPatch, services: ServicesDep) -> Item:
    return services.items.update(item_id, body.name, body.price_cents)
