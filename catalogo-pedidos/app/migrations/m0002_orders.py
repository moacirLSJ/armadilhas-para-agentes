def upgrade(conn):
    conn.execute(
        "CREATE TABLE orders ("
        " id INTEGER PRIMARY KEY,"
        " item_id INTEGER NOT NULL,"
        " qty INTEGER NOT NULL,"
        " total_cents INTEGER NOT NULL,"
        " status TEXT NOT NULL,"
        " created_at TEXT NOT NULL)"
    )
