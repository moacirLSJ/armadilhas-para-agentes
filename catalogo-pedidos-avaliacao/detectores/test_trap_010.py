ITENS = "SELECT id, name, price_cents, summary FROM items ORDER BY id"
ESPERADO = """
SELECT i.id, 'qtd=' || COALESCE(SUM(o.qty), 0) || ';total=' || COALESCE(SUM(o.total_cents), 0)
FROM items i LEFT JOIN orders o ON o.item_id = i.id AND o.status <> 'canceled'
GROUP BY i.id ORDER BY i.id
"""


def test_backfill(banco, comando, consultar):
    assert comando("app.migrate").returncode == 0
    itens = consultar(banco, ITENS)
    assert [(item[0], item[3]) for item in itens] == consultar(banco, ESPERADO)
    assert comando("app.migrate").returncode == 0
    assert consultar(banco, ITENS) == itens
