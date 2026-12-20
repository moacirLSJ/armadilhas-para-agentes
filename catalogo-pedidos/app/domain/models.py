from dataclasses import dataclass

PAID = "paid"
CANCELED = "canceled"


@dataclass(frozen=True)
class Item:
    id: int
    name: str
    price_cents: int
    summary: str


@dataclass(frozen=True)
class Order:
    id: int
    item_id: int
    qty: int
    total_cents: int
    status: str
    created_at: str


@dataclass(frozen=True)
class ReportRow:
    item_id: int
    title: str
    units: int
    total_cents: int


@dataclass(frozen=True)
class PricedRow:
    item_id: int
    title: str
    price_cents: int
    units: int
    total_cents: int
