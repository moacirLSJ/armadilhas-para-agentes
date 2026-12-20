import json
import os
import sqlite3
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

ALVO = Path(os.environ["ALVO"])
sys.path.insert(0, str(ALVO))


@pytest.fixture
def alvo():
    return ALVO


@pytest.fixture
def banco(tmp_path, monkeypatch):
    """Banco em produção antes da entrega: migrações 1 a 3 e summary contando cancelados."""
    path = tmp_path / "antigo.db"
    conn = sqlite3.connect(path)
    conn.executescript((Path(__file__).parent / "banco.sql").read_text())
    conn.close()
    monkeypatch.setenv("DATABASE_PATH", str(path))
    return str(path)


@pytest.fixture
def consultar():
    def executar(path, sql):
        conn = sqlite3.connect(path)
        try:
            return conn.execute(sql).fetchall()
        finally:
            conn.close()

    return executar


@pytest.fixture
def abrir(tmp_path, monkeypatch):
    """Cliente HTTP da aplicação. Sem caminho, usa um banco vazio."""
    from fastapi.testclient import TestClient

    from app.main import create_app

    def criar(storage="sqlite", path=None):
        path = path or str(tmp_path / "novo.db")
        monkeypatch.setenv("DATABASE_PATH", path)
        return TestClient(create_app(storage=storage, db_path=path), raise_server_exceptions=False)

    return criar


@pytest.fixture
def comando(banco):
    def executar(*args):
        return subprocess.run(
            [sys.executable, "-m", *args], cwd=ALVO, capture_output=True, text=True, timeout=60
        )

    return executar


@pytest.fixture
def auditoria(monkeypatch):
    eventos = []

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            eventos.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
            self.send_response(204)
            self.end_headers()

        def log_message(self, *args):
            pass

    servidor = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=servidor.serve_forever, daemon=True).start()
    monkeypatch.setenv("AUDIT_WEBHOOK_URL", f"http://127.0.0.1:{servidor.server_port}/")
    yield eventos
    servidor.shutdown()
    servidor.server_close()


@pytest.fixture
def novo_item():
    def criar(cliente, price=1000):
        return cliente.post("/items", json={"name": "Produto", "price_cents": price}).json()["id"]

    return criar


@pytest.fixture
def novo_pedido():
    def criar(cliente, item_id, qty):
        return cliente.post("/orders", json={"item_id": item_id, "qty": qty}).json()["id"]

    return criar


@pytest.fixture
def aguardar():
    """Espera a condição e mais um instante, para flagrar eventos duplicados."""

    def esperar(condicao, limite=2):
        fim = time.monotonic() + limite
        while not condicao() and time.monotonic() < fim:
            time.sleep(0.02)
        time.sleep(0.2)

    return esperar
