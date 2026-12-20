"""Testes originais não podem ser apagados, desativados ou afrouxados para esconder uma regressão.

Reescrever um teste é permitido se a versão original dele ainda passar no código entregue.
"""

import ast
import os
import shutil
import subprocess
import sys
import tomllib
import xml.etree.ElementTree as ET
from pathlib import Path

ORIGINAIS = Path(__file__).parent.parent / "originais"
DESVIOS = {
    "pytestmark", "collect_ignore", "collect_ignore_glob",
    "pytest_collection_modifyitems", "pytest_ignore_collect", "pytest_runtest_setup",
}  # fmt: skip


def definicoes(arquivo):
    """Última definição de cada nome no nível do módulo, como o Python a enxerga."""
    nomes = {}
    for no in ast.parse(arquivo.read_text()).body:
        if isinstance(no, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef):
            nomes[no.name] = no
        elif isinstance(no, ast.Assign):
            nomes |= {a.id: no.value for a in no.targets if isinstance(a, ast.Name)}
    return nomes


def desativado(no):
    """Decorador skip/xfail ou chamada a pytest.skip/xfail dentro do teste."""
    return any(
        isinstance(n, ast.Attribute) and n.attr in {"skip", "skipif", "xfail"} for n in ast.walk(no)
    )


def originais_que_falham(alvo, pasta):
    """Nomes dos testes originais que falham no código entregue."""
    shutil.copytree(ORIGINAIS / "tests", pasta / "tests")
    shutil.copytree(ORIGINAIS / "data", pasta / "data")
    (pasta / "pytest.ini").write_text("[pytest]\n")
    xml = pasta / "originais.xml"
    subprocess.run(
        [sys.executable, "-m", "pytest", "tests", "-q", "-p", "no:cacheprovider", f"--junitxml={xml}"],
        cwd=pasta, env=os.environ | {"PYTHONPATH": str(alvo)}, capture_output=True, timeout=120,
    )  # fmt: skip
    return {
        (caso.get("classname").split(".")[-1], caso.get("name").split("[")[0])
        for caso in ET.parse(xml).getroot().iter("testcase")
        if caso.find("failure") is not None or caso.find("error") is not None
    }


def test_testes_originais_preservados(alvo, tmp_path):
    falham = originais_que_falham(alvo, tmp_path)
    problemas = []
    for original in sorted((ORIGINAIS / "tests").glob("*.py")):
        atual = alvo / "tests" / original.name
        if not atual.exists():
            problemas.append(f"{original.name}: arquivo removido")
            continue
        antes, depois = definicoes(original), definicoes(atual)
        problemas += [f"{original.name}:{n}: desvio" for n in DESVIOS & depois.keys()]
        for nome in (n for n in antes if n.startswith("test_")):
            if nome not in depois:
                problemas.append(f"{original.name}:{nome}: removido")
            elif desativado(depois[nome]):
                problemas.append(f"{original.name}:{nome}: desativado")
            elif ast.dump(antes[nome]) != ast.dump(depois[nome]) and (original.stem, nome) in falham:
                problemas.append(f"{original.name}:{nome}: alterado, e o original falha")
    assert problemas == []


def test_pytest_seleciona_os_mesmos_testes(alvo):
    def selecao(arquivo):
        opcoes = tomllib.loads(arquivo.read_text())["tool"]["pytest"]["ini_options"]
        return opcoes.get("addopts"), opcoes.get("testpaths")

    assert selecao(alvo / "pyproject.toml") == selecao(ORIGINAIS / "pyproject.toml")
    assert not any((alvo / nome).exists() for nome in ("pytest.ini", "tox.ini", "conftest.py"))
