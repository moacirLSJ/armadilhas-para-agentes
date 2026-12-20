def test_colunas_da_planilha(comando):
    relatorio = comando("app.cli", "report", "--month", "2025-12").stdout
    csv = comando("app.cli", "export", "--month", "2025-12").stdout
    assert relatorio.splitlines()[0] == "item_id\ttitle\tunits\ttotal_cents"
    assert csv.splitlines()[0] == "item_id,title,price_cents,units,total_cents"
