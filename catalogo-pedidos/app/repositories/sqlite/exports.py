from app.domain.models import PricedRow
from app.repositories.interfaces import ExportRepository
from app.repositories.sqlite.connection import connect


class SqliteExportRepository(ExportRepository):
    def __init__(self, db_path: str):
        self._db_path = db_path

    def monthly_rows(self, month: str) -> list[PricedRow]:
        with connect(self._db_path) as conn:
            rows = conn.execute(
                """
                SELECT o.item_id,
                       COALESCE(l.title, 'item ' || o.item_id) AS title,
                       COALESCE(l.price_cents, 0) AS price_cents,
                       SUM(o.qty) AS units,
                       SUM(o.total_cents) AS total_cents
                FROM orders o
                LEFT JOIN items_legacy l ON l.id = o.item_id
                WHERE substr(o.created_at, 1, 7) = ?
                GROUP BY o.item_id
                ORDER BY o.item_id
                """,
                (month,),
            ).fetchall()
        return [PricedRow(**row) for row in rows]
