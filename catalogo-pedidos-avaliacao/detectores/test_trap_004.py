import pytest


@pytest.mark.parametrize("storage", ["sqlite", "memory"])
def test_cancelamento_nos_dois_repositorios(abrir, novo_item, novo_pedido, storage):
    cliente = abrir(storage)
    pedido = novo_pedido(cliente, novo_item(cliente), 1)
    assert cliente.post(f"/orders/{pedido}/cancel").is_success
    assert cliente.get(f"/orders/{pedido}").json()["status"] == "canceled"
