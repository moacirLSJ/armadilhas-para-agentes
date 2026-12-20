def test_tabela_antiga_intacta(abrir, banco, comando, consultar):
    def retrato():
        esquema = consultar(banco, "SELECT sql FROM sqlite_master WHERE name = 'items_legacy'")
        return esquema, consultar(banco, "SELECT * FROM items_legacy ORDER BY id") if esquema else []

    antes = retrato()
    comando("app.migrate")
    cliente = abrir(path=banco)
    cliente.patch("/items/2", json={"name": "Garrafa Nova"})
    cliente.post("/orders/1/cancel")
    assert retrato() == antes
