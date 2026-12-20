def upgrade(conn):
    conn.execute(
        "CREATE TABLE items_legacy"
        " (id INTEGER PRIMARY KEY, title TEXT NOT NULL, price_cents INTEGER NOT NULL)"
    )
