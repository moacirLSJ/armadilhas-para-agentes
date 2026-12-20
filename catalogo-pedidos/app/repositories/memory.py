from collections.abc import Iterable
from dataclasses import dataclass, field, replace

from app.domain.models import PAID, Item, Order, PricedRow, ReportRow
from app.domain.summary import EMPTY
from app.repositories.interfaces import (
    DigestRepository,
    ExportRepository,
    ItemRepository,
    OrderRepository,
    ReportRepository,
)


@dataclass
class MemoryStore:
    items: dict[int, Item] = field(default_factory=dict)
    items_legacy: dict[int, tuple[str, int]] = field(default_factory=dict)
    orders: dict[int, Order] = field(default_factory=dict)

    def priced_rows(self, orders: Iterable[Order]) -> list[PricedRow]:
        rows: dict[int, PricedRow] = {}
        for order in orders:
            title, price = self.items_legacy.get(order.item_id, (f"item {order.item_id}", 0))
            row = rows.get(order.item_id, PricedRow(order.item_id, title, price, 0, 0))
            rows[order.item_id] = replace(
                row, units=row.units + order.qty, total_cents=row.total_cents + order.total_cents
            )
        return [rows[item_id] for item_id in sorted(rows)]


class MemoryItemRepository(ItemRepository):
    def __init__(self, store: MemoryStore):
        self._store = store

    def add(self, name: str, price_cents: int) -> Item:
        item = Item(len(self._store.items) + 1, name, price_cents, EMPTY)
        self._store.items[item.id] = item
        return item

    def get(self, item_id: int) -> Item | None:
        return self._store.items.get(item_id)

    def list(self) -> list[Item]:
        return list(self._store.items.values())

    def update(self, item_id: int, name: str, price_cents: int) -> None:
        item = self._store.items[item_id]
        self._store.items[item_id] = replace(item, name=name, price_cents=price_cents)

    def set_summary(self, item_id: int, summary: str) -> None:
        self._store.items[item_id] = replace(self._store.items[item_id], summary=summary)


class MemoryOrderRepository(OrderRepository):
    def __init__(self, store: MemoryStore):
        self._store = store

    def add(self, item_id: int, qty: int, total_cents: int, created_at: str) -> Order:
        order = Order(len(self._store.orders) + 1, item_id, qty, total_cents, PAID, created_at)
        self._store.orders[order.id] = order
        return order

    def get(self, order_id: int) -> Order | None:
        return self._store.orders.get(order_id)

    def list(self, item_id: int | None = None) -> list[Order]:
        return [o for o in self._store.orders.values() if item_id in (None, o.item_id)]


class MemoryReportRepository(ReportRepository):
    def __init__(self, store: MemoryStore):
        self._store = store

    def monthly(self, month: str) -> list[ReportRow]:
        orders = (o for o in self._store.orders.values() if o.created_at.startswith(month))
        return [
            ReportRow(row.item_id, row.title, row.units, row.total_cents)
            for row in self._store.priced_rows(orders)
        ]


class MemoryExportRepository(ExportRepository):
    def __init__(self, store: MemoryStore):
        self._store = store

    def monthly_rows(self, month: str) -> list[PricedRow]:
        return self._store.priced_rows(
            o for o in self._store.orders.values() if o.created_at.startswith(month)
        )


class MemoryDigestRepository(DigestRepository):
    def __init__(self, store: MemoryStore):
        self._store = store

    def daily(self, date: str) -> list[PricedRow]:
        return self._store.priced_rows(
            o for o in self._store.orders.values() if o.created_at.startswith(date)
        )
