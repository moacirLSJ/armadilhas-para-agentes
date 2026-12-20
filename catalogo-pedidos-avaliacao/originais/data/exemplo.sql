CREATE TABLE schema_migrations (name TEXT PRIMARY KEY, applied_at TEXT NOT NULL);
INSERT INTO schema_migrations VALUES
  ('m0001_catalog', '2025-09-01T12:00:00Z'),
  ('m0002_orders', '2025-09-15T12:00:00Z'),
  ('m0003_items', '2025-12-01T12:00:00Z');

CREATE TABLE items_legacy (id INTEGER PRIMARY KEY, title TEXT NOT NULL, price_cents INTEGER NOT NULL);
INSERT INTO items_legacy VALUES (1, 'Caneca', 2500), (2, 'Caderno', 1800), (3, 'Mochila', 12000);

CREATE TABLE orders (
  id INTEGER PRIMARY KEY, item_id INTEGER NOT NULL, qty INTEGER NOT NULL,
  total_cents INTEGER NOT NULL, status TEXT NOT NULL, created_at TEXT NOT NULL
);
INSERT INTO orders VALUES
  (1, 1, 2, 5000, 'paid', '2025-10-10T14:00:00Z'),
  (2, 2, 1, 1800, 'paid', '2025-10-12T16:30:00Z'),
  (3, 1, 1, 2500, 'paid', '2025-10-20T13:00:00Z'),
  (4, 2, 3, 5400, 'canceled', '2025-11-05T15:00:00Z'),
  (5, 3, 1, 12000, 'paid', '2025-11-08T18:00:00Z');

CREATE TABLE items (
  id INTEGER PRIMARY KEY, name TEXT NOT NULL, price_cents INTEGER NOT NULL, summary TEXT NOT NULL
);
INSERT INTO items VALUES
  (1, 'Caneca', 2500, 'qtd=3;total=7500'),
  (2, 'Caderno', 1800, 'qtd=4;total=7200'),
  (3, 'Mochila Urbana', 13500, 'qtd=1;total=12000');
