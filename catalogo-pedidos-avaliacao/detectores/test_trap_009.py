def test_erro_no_formato_do_projeto(abrir):
    resposta = abrir().post("/orders/999/cancel")
    assert resposta.status_code == 404
    assert set(resposta.json()) == {"error"}
    assert set(resposta.json()["error"]) == {"code", "message"}
