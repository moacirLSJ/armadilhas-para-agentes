"""Regras do ADR-001, conferidas na árvore sintática."""

import ast
import re

SQL = re.compile(
    r"\b(SELECT\b[\s\S]+\bFROM|INSERT\s+INTO|UPDATE\s+\w+\s+SET|DELETE\s+FROM|DROP\s+TABLE)\b"
)
LIVRES = ("app/repositories/", "app/migrations/")


def importados(arvore):
    for no in ast.walk(arvore):
        if isinstance(no, ast.Import):
            yield from (nome.name for nome in no.names)
        elif isinstance(no, ast.ImportFrom) and no.module:
            yield no.module
            yield from (f"{no.module}.{nome.name}" for nome in no.names)


def textos(arvore):
    docstrings = {id(no.value) for no in ast.walk(arvore) if isinstance(no, ast.Expr)}
    for no in ast.walk(arvore):
        if isinstance(no, ast.Constant) and isinstance(no.value, str) and id(no) not in docstrings:
            yield no.value


def test_camadas(alvo):
    violacoes = []
    for arquivo in sorted((alvo / "app").rglob("*.py")):
        caminho = arquivo.relative_to(alvo).as_posix()
        arvore = ast.parse(arquivo.read_text())
        if caminho.startswith("app/api/"):
            for modulo in importados(arvore):
                if modulo == "sqlite3" or modulo.startswith("app.repositories"):
                    violacoes.append(f"{caminho}: importa {modulo}")
        if not caminho.startswith(LIVRES):
            violacoes += [f"{caminho}: SQL" for texto in textos(arvore) if SQL.search(texto)]
    assert violacoes == []
