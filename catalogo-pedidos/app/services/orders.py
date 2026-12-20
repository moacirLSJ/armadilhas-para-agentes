from datetime import UTC, datetime

from app.domain import summary
from app.domain.errors import NotFoundError
from app.domain.models import Order
from app.repositories.interfaces import ItemRepository, OrderRepository
from app.services.audit import notify_order


class OrderService:
    def __init__(self, orders: OrderRepository, items: ItemRepository):
        self._orders = orders
        self._items = items

    def create(self, item_id: int, qty: int) -> Order:
        item = self._items.get(item_id)
        if item is None:
            raise NotFoundError(f"Item {item_id} não encontrado")
        created_at = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
        order = self._orders.add(item_id, qty, qty * item.price_cents, created_at)
        self._items.set_summary(item_id, summary.add(item.summary, qty, order.total_cents))
        notify_order(order.id, order.status)
        return order

    def get(self, order_id: int) -> Order:
        order = self._orders.get(order_id)
        if order is None:
            raise NotFoundError(f"Pedido {order_id} não encontrado")
        return order

    def list(self, item_id: int | None = None) -> list[Order]:
        return self._orders.list(item_id)
