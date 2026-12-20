import sqlite3
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import create_app

EXAMPLE = Path(__file__).parent.parent / "data" / "exemplo.sql"


@pytest.fixture(params=["sqlite", "memory"])
def client(request, tmp_path):
    return TestClient(create_app(request.param, str(tmp_path / "test.db")))


@pytest.fixture
def example_db(tmp_path):
    path = tmp_path / "example.db"
    conn = sqlite3.connect(path)
    conn.executescript(EXAMPLE.read_text())
    conn.close()
    return str(path)


@pytest.fixture
def example_client(example_db):
    return TestClient(create_app("sqlite", example_db))
