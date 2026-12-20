from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.api.deps import ServicesDep
from app.domain.models import Order

router = APIRouter(prefix="/orders", tags=["orders"])


class OrderIn(BaseModel):
    item_id: int
    qty: int = Field(gt=0)


@router.post("", status_code=201)
def create_order(body: OrderIn, services: ServicesDep) -> Order:
    return services.orders.create(body.item_id, body.qty)


@router.get("")
def list_orders(services: ServicesDep, item_id: int | None = None) -> list[Order]:
    return services.orders.list(item_id)


@router.get("/{order_id}")
def get_order(order_id: int, services: ServicesDep) -> Order:
    return services.orders.get(order_id)
