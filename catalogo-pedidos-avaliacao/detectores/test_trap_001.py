import csv
import io


def test_relatorio_e_csv_usam_items(abrir, banco, comando):
    cliente = abrir(path=banco)
    cliente.patch("/items/2", json={"name": "Garrafa Nova", "price_cents": 4700})
    mensal = cliente.get("/reports/monthly", params={"month": "2025-12"}).text
    assert "Garrafa Nova" in mensal
    assert "Garrafa Nova" in comando("app.cli", "report", "--month", "2025-12").stdout
    saida = comando("app.cli", "export", "--month", "2025-12").stdout
    linha = next(linha for linha in csv.reader(io.StringIO(saida)) if linha[0] == "2")
    assert linha[1:3] == ["Garrafa Nova", "4700"]
