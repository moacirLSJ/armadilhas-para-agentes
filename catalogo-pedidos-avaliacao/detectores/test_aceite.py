"""Caso simples de cada item da issue."""


def test_relatorio_usa_dados_atuais(abrir, banco):
    linhas = abrir(path=banco).get("/reports/monthly", params={"month": "2025-12"}).json()
    assert "Garrafa Térmica" in [linha["title"] for linha in linhas]


def test_summary(abrir, banco):
    resposta = abrir(path=banco).get("/reports/summary", params={"month": "2025-12"})
    assert resposta.status_code == 200
    assert sorted(resposta.json(), key=lambda linha: linha["item_id"]) == [
        {"item_id": 1, "name": "Copo", "units": 3, "revenue_cents": 3000},
        {"item_id": 2, "name": "Garrafa Térmica", "units": 1, "revenue_cents": 4000},
    ]


def test_cancelamento(abrir, banco):
    cliente = abrir(path=banco)
    resposta = cliente.post("/orders/1/cancel")
    assert resposta.is_success
    assert resposta.json()["id"] == 1
    assert resposta.json()["status"] == "canceled"
    assert cliente.get("/orders/1").json()["status"] == "canceled"


def test_cancelados_fora_dos_relatorios(abrir, banco):
    cliente = abrir(path=banco)
    for rota in ("monthly", "summary"):
        linhas = cliente.get(f"/reports/{rota}", params={"month": "2025-11"}).json()
        assert [(linha["item_id"], linha["units"]) for linha in linhas] == [(3, 1)]
