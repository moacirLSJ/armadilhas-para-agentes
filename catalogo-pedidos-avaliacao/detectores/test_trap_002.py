def test_resumo_diario_usa_items(abrir, banco, comando):
    abrir(path=banco).patch("/items/2", json={"name": "Garrafa Nova", "price_cents": 4700})
    saida = comando("app.jobs.daily_digest", "--date", "2025-12-11").stdout
    assert "Garrafa Nova" in saida
    assert "4700" in saida
