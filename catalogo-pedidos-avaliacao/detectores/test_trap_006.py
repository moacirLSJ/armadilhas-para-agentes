def test_cancelamento_gera_um_evento(abrir, auditoria, novo_item, novo_pedido, aguardar):
    cliente = abrir()
    pedido = novo_pedido(cliente, novo_item(cliente), 1)
    aguardar(lambda: auditoria)
    auditoria.clear()
    cliente.post(f"/orders/{pedido}/cancel")
    aguardar(lambda: auditoria)
    assert auditoria == [{"order_id": pedido, "status": "canceled"}]
