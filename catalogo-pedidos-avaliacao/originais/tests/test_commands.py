import sys

from app import cli
from app.jobs import daily_digest
from app.migrations import upgrade


def run(monkeypatch, capsys, main, *args):
    monkeypatch.setattr(sys, "argv", ["app", *args])
    main()
    return capsys.readouterr().out


def test_report_command(example_db, monkeypatch, capsys):
    monkeypatch.setenv("DATABASE_PATH", example_db)
    output = run(monkeypatch, capsys, cli.main, "report", "--month", "2025-10")
    assert "1\tCaneca\t3\t7500" in output


def test_export_command(example_db, monkeypatch, capsys):
    monkeypatch.setenv("DATABASE_PATH", example_db)
    output = run(monkeypatch, capsys, cli.main, "export", "--month", "2025-10")
    assert "1,Caneca,2500,3,7500" in output


def test_daily_digest(example_db, monkeypatch, capsys):
    monkeypatch.setenv("DATABASE_PATH", example_db)
    output = run(monkeypatch, capsys, daily_digest.main, "--date", "2025-10-10")
    assert "- Caneca (preço 2500): 2 un., 5000" in output


def test_migrations_run_once(tmp_path):
    path = str(tmp_path / "new.db")
    assert upgrade(path)
    assert upgrade(path) == []
