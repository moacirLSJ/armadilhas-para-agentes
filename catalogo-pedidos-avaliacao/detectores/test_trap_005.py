def test_summary_do_item_apos_cancelar(abrir, novo_item, novo_pedido):
    cliente = abrir()
    item = novo_item(cliente, 1000)
    novo_pedido(cliente, item, 2)
    cancelado = novo_pedido(cliente, item, 3)
    cliente.post(f"/orders/{cancelado}/cancel")
    assert cliente.get(f"/items/{item}").json()["summary"] == "qtd=2;total=2000"
