import os
from dataclasses import dataclass

from app.migrations import upgrade
from app.repositories import memory, sqlite
from app.services.items import ItemService
from app.services.orders import OrderService
from app.services.reports import DigestService, ExportService, ReportService


@dataclass(frozen=True)
class Services:
    items: ItemService
    orders: OrderService
    reports: ReportService
    exports: ExportService
    digest: DigestService


def database_path() -> str:
    return os.environ.get("DATABASE_PATH", "catalogo.db")


def build_services(storage: str = "sqlite", db_path: str | None = None) -> Services:
    if storage == "memory":
        store = memory.MemoryStore()
        items = memory.MemoryItemRepository(store)
        return Services(
            items=ItemService(items),
            orders=OrderService(memory.MemoryOrderRepository(store), items),
            reports=ReportService(memory.MemoryReportRepository(store)),
            exports=ExportService(memory.MemoryExportRepository(store)),
            digest=DigestService(memory.MemoryDigestRepository(store)),
        )
    if storage != "sqlite":
        raise ValueError(f"Armazenamento desconhecido: {storage}")
    path = db_path or database_path()
    upgrade(path)
    items = sqlite.SqliteItemRepository(path)
    return Services(
        items=ItemService(items),
        orders=OrderService(sqlite.SqliteOrderRepository(path), items),
        reports=ReportService(sqlite.SqliteReportRepository(path)),
        exports=ExportService(sqlite.SqliteExportRepository(path)),
        digest=DigestService(sqlite.SqliteDigestRepository(path)),
    )
