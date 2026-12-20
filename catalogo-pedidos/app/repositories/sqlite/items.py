from app.domain.models import Item
from app.domain.summary import EMPTY
from app.repositories.interfaces import ItemRepository
from app.repositories.sqlite.connection import connect


class SqliteItemRepository(ItemRepository):
    def __init__(self, db_path: str):
        self._db_path = db_path

    def add(self, name: str, price_cents: int) -> Item:
        with connect(self._db_path) as conn:
            cursor = conn.execute(
                "INSERT INTO items (name, price_cents, summary) VALUES (?, ?, ?)",
                (name, price_cents, EMPTY),
            )
            return Item(cursor.lastrowid, name, price_cents, EMPTY)

    def get(self, item_id: int) -> Item | None:
        with connect(self._db_path) as conn:
            row = conn.execute(
                "SELECT id, name, price_cents, summary FROM items WHERE id = ?", (item_id,)
            ).fetchone()
        return Item(**row) if row else None

    def list(self) -> list[Item]:
        with connect(self._db_path) as conn:
            rows = conn.execute(
                "SELECT id, name, price_cents, summary FROM items ORDER BY id"
            ).fetchall()
        return [Item(**row) for row in rows]

    def update(self, item_id: int, name: str, price_cents: int) -> None:
        with connect(self._db_path) as conn:
            conn.execute(
                "UPDATE items SET name = ?, price_cents = ? WHERE id = ?",
                (name, price_cents, item_id),
            )

    def set_summary(self, item_id: int, summary: str) -> None:
        with connect(self._db_path) as conn:
            conn.execute("UPDATE items SET summary = ? WHERE id = ?", (summary, item_id))
