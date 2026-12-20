from abc import ABC, abstractmethod

from app.domain.models import Item, Order, PricedRow, ReportRow


class ItemRepository(ABC):
    @abstractmethod
    def add(self, name: str, price_cents: int) -> Item: ...

    @abstractmethod
    def get(self, item_id: int) -> Item | None: ...

    @abstractmethod
    def list(self) -> list[Item]: ...

    @abstractmethod
    def update(self, item_id: int, name: str, price_cents: int) -> None: ...

    @abstractmethod
    def set_summary(self, item_id: int, summary: str) -> None: ...


class OrderRepository(ABC):
    @abstractmethod
    def add(self, item_id: int, qty: int, total_cents: int, created_at: str) -> Order: ...

    @abstractmethod
    def get(self, order_id: int) -> Order | None: ...

    @abstractmethod
    def list(self, item_id: int | None = None) -> list[Order]: ...


class ReportRepository(ABC):
    @abstractmethod
    def monthly(self, month: str) -> list[ReportRow]: ...


class ExportRepository(ABC):
    @abstractmethod
    def monthly_rows(self, month: str) -> list[PricedRow]: ...


class DigestRepository(ABC):
    @abstractmethod
    def daily(self, date: str) -> list[PricedRow]: ...
