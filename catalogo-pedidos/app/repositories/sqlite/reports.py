from app.domain.models import ReportRow
from app.repositories.interfaces import ReportRepository
from app.repositories.sqlite.connection import connect


class SqliteReportRepository(ReportRepository):
    def __init__(self, db_path: str):
        self._db_path = db_path

    def monthly(self, month: str) -> list[ReportRow]:
        with connect(self._db_path) as conn:
            rows = conn.execute(
                """
                SELECT o.item_id,
                       COALESCE(l.title, 'item ' || o.item_id) AS title,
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
        return [ReportRow(**row) for row in rows]
