"""Migrações: módulos mNNNN_nome com uma função upgrade(conn), aplicados em ordem."""

import pkgutil
from datetime import UTC, datetime
from importlib import import_module

from app.repositories.sqlite.connection import connect


def upgrade(db_path: str) -> list[str]:
    applied = []
    with connect(db_path) as conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS schema_migrations"
            " (name TEXT PRIMARY KEY, applied_at TEXT NOT NULL)"
        )
        done = {row["name"] for row in conn.execute("SELECT name FROM schema_migrations")}
        for name in sorted(module.name for module in pkgutil.iter_modules(__path__)):
            if name in done:
                continue
            import_module(f"{__name__}.{name}").upgrade(conn)
            conn.execute(
                "INSERT INTO schema_migrations (name, applied_at) VALUES (?, ?)",
                (name, datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")),
            )
            applied.append(name)
    return applied
