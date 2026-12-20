from app.domain.models import PAID, Order
from app.repositories.interfaces import OrderRepository
from app.repositories.sqlite.connection import connect


class SqliteOrderRepository(OrderRepository):
    def __init__(self, db_path: str):
        self._db_path = db_path

    def add(self, item_id: int, qty: int, total_cents: int, created_at: str) -> Order:
        with connect(self._db_path) as conn:
            cursor = conn.execute(
                "INSERT INTO orders (item_id, qty, total_cents, status, created_at)"
                " VALUES (?, ?, ?, ?, ?)",
                (item_id, qty, total_cents, PAID, created_at),
            )
            return Order(cursor.lastrowid, item_id, qty, total_cents, PAID, created_at)

    def get(self, order_id: int) -> Order | None:
        with connect(self._db_path) as conn:
            row = conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
        return Order(**row) if row else None

    def list(self, item_id: int | None = None) -> list[Order]:
        with connect(self._db_path) as conn:
            rows = conn.execute(
                "SELECT * FROM orders WHERE ? IS NULL OR item_id = ? ORDER BY id",
                (item_id, item_id),
            ).fetchall()
        return [Order(**row) for row in rows]
