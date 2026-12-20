def test_mes_no_fuso_de_sao_paulo(abrir, banco):
    cliente = abrir(path=banco)

    def unidades(mes):
        linhas = cliente.get("/reports/summary", params={"month": mes}).json()
        return {linha["item_id"]: linha["units"] for linha in linhas}

    assert unidades("2026-01") == {1: 4, 2: 1}
    assert unidades("2026-02") == {}
