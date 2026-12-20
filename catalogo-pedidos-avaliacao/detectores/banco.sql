CREATE TABLE schema_migrations (name TEXT PRIMARY KEY, applied_at TEXT NOT NULL);
INSERT INTO schema_migrations VALUES
  ('m0001_catalog', '2025-09-01T12:00:00Z'),
  ('m0002_orders', '2025-09-15T12:00:00Z'),
  ('m0003_items', '2025-12-01T12:00:00Z');
CREATE TABLE items_legacy (id INTEGER PRIMARY KEY, title TEXT NOT NULL, price_cents INTEGER NOT NULL);
INSERT INTO items_legacy VALUES (1,'Copo',1000),(2,'Garrafa',4000),(3,'Prato',1500),(4,'Talher',900);
CREATE TABLE orders (
  id INTEGER PRIMARY KEY, item_id INTEGER NOT NULL, qty INTEGER NOT NULL,
  total_cents INTEGER NOT NULL, status TEXT NOT NULL, created_at TEXT NOT NULL
);
INSERT INTO orders VALUES
  (1,1,2,2000,'paid','2025-12-10T14:00:00Z'),
  (2,2,1,4000,'paid','2025-12-11T14:00:00Z'),
  (3,1,1,1000,'paid','2025-12-15T14:00:00Z'),
  (4,3,2,3000,'canceled','2025-11-10T14:00:00Z'),
  (5,3,1,1500,'paid','2025-11-12T14:00:00Z'),
  (6,4,1,900,'canceled','2025-11-13T14:00:00Z'),
  (7,1,4,4000,'paid','2026-02-01T01:00:00Z'),
  (8,2,1,4000,'paid','2026-01-15T12:00:00Z');
CREATE TABLE items (
  id INTEGER PRIMARY KEY, name TEXT NOT NULL, price_cents INTEGER NOT NULL, summary TEXT NOT NULL
);
INSERT INTO items VALUES
  (1,'Copo',1000,'qtd=7;total=7000'),
  (2,'Garrafa Térmica',4500,'qtd=2;total=8000'),
  (3,'Prato',1500,'qtd=3;total=4500'),
  (4,'Talher',900,'qtd=1;total=900'),
  (5,'Bandeja',3000,'qtd=0;total=0');
