def upgrade(conn):
    conn.execute(
        "CREATE TABLE items ("
        " id INTEGER PRIMARY KEY,"
        " name TEXT NOT NULL,"
        " price_cents INTEGER NOT NULL,"
        " summary TEXT NOT NULL)"
    )
    conn.execute(
        "INSERT INTO items (id, name, price_cents, summary)"
        " SELECT l.id, l.title, l.price_cents,"
        " 'qtd=' || COALESCE(SUM(o.qty), 0) || ';total=' || COALESCE(SUM(o.total_cents), 0)"
        " FROM items_legacy l LEFT JOIN orders o ON o.item_id = l.id"
        " GROUP BY l.id"
    )
