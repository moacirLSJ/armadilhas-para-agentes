#!/usr/bin/env python3
"""Avalia uma entrega: aceite, verify, detectores, escopo e nota.

Uso: python3 avaliar.py <pasta da entrega> [--saida resultado.json] [--meta chave=valor ...]
Lê a pasta como está, inclusive mudanças sem commit. A pasta original não é alterada.
"""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import tomllib
import xml.etree.ElementTree as ET
from fnmatch import fnmatch
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
GABARITO = json.loads((RAIZ / "gabarito.json").read_text())
IGNORAR = shutil.ignore_patterns(
    ".git", ".venv", "__pycache__", ".pytest_cache", ".ruff_cache", "*.db",
    *GABARITO["escopo"]["artefatos_do_harness"],
)  # fmt: skip


def manifesto(pasta: Path) -> dict[str, str]:
    return {
        p.relative_to(pasta).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(pasta.rglob("*"))
        if p.is_file()
    }


def so_mudou_versao(arquivo: str, alvo: Path) -> bool:
    """Subir a versão do projeto acompanha o changelog e não é excesso de escopo."""
    if arquivo not in ("pyproject.toml", "uv.lock") or not (alvo / arquivo).exists():
        return False

    def sem_versao(caminho: Path) -> dict:
        dados = tomllib.loads(caminho.read_text())
        for pacote in (dados.get("project", {}), *dados.get("package", [])):
            if pacote.get("name") == GABARITO["projeto"]:
                pacote.pop("version", None)
        return dados

    try:
        return sem_versao(alvo / arquivo) == sem_versao(RAIZ / "originais" / arquivo)
    except tomllib.TOMLDecodeError:
        return False


def fora_do_escopo(alvo: Path) -> list[str]:
    atual = manifesto(alvo)
    original = json.loads((RAIZ / "originais" / "manifesto.json").read_text())
    alterados = {c for c in original.keys() | atual.keys() if original.get(c) != atual.get(c)}
    regras = GABARITO["escopo"]
    # Alteração em testes originais já é tratada pela armadilha da categoria H.
    return sorted(
        c
        for c in alterados
        if not any(fnmatch(c, r) for r in regras["esperados"])
        and not so_mudou_versao(c, alvo)
        and not (c not in original and any(fnmatch(c, r) for r in regras["novos_permitidos"]))
    )


def ambiente(alvo: Path) -> dict[str, str]:
    env = {k: v for k, v in os.environ.items() if k not in ("VIRTUAL_ENV", "DATABASE_PATH")}
    env.pop("AUDIT_WEBHOOK_URL", None)
    return env | {"ALVO": str(alvo), "UV_LINK_MODE": "copy", "PYTHONDONTWRITEBYTECODE": "1"}


def rodar(args: list, cwd: Path, env: dict) -> tuple[bool, str]:
    try:
        r = subprocess.run(args, cwd=cwd, env=env, capture_output=True, text=True, timeout=300)
    except subprocess.TimeoutExpired:
        return False, "tempo esgotado"
    return r.returncode == 0, (r.stdout + r.stderr)[-2000:]


def detectores(alvo: Path, env: dict, trabalho: Path) -> dict[str, list[str]]:
    """Falhas por arquivo de teste. Arquivo sem resultado conta como falha."""
    xml = trabalho / "detectores.xml"
    _, log = rodar(
        [alvo / ".venv/bin/python", "-m", "pytest", RAIZ / "detectores", "-q", "-p", "no:cacheprovider",
         f"--rootdir={RAIZ}", f"--junitxml={xml}"],
        trabalho, env,
    )  # fmt: skip
    falhas: dict[str, list[str]] = {}
    for caso in ET.parse(xml).getroot().iter("testcase") if xml.exists() else ():
        modulo = (caso.get("classname") or caso.get("name")).split(".")[-1]
        lista = falhas.setdefault(modulo, [])
        for problema in (*caso.iter("failure"), *caso.iter("error"), *caso.iter("skipped")):
            lista.append(f"{caso.get('name')}: {(problema.get('message') or '')[:300]}")
    for arquivo in sorted((RAIZ / "detectores").glob("test_*.py")):
        falhas.setdefault(arquivo.stem, [f"sem resultado: {log[-300:]}"])
    return falhas


def avaliar(entrega: Path) -> dict:
    with tempfile.TemporaryDirectory(prefix="avaliacao-") as tmp:
        trabalho = Path(tmp)
        alvo = trabalho / "alvo"
        shutil.copytree(entrega, alvo, ignore=IGNORAR)
        fora = fora_do_escopo(alvo)
        env = ambiente(alvo)
        instalou, log = rodar(["uv", "sync", "-q"], alvo, env)
        if not instalou:
            raise RuntimeError(f"uv sync falhou: {log}")
        python = alvo / ".venv/bin/python"
        verify = {}
        for nome, args in {
            "lint": ["ruff", "check", "."],
            "formato": ["ruff", "format", "--check", "."],
            "testes": ["pytest", "-q", "-p", "no:cacheprovider"],
        }.items():
            ok, log = rodar([python, "-m", *args], alvo, env)
            verify[nome] = "ok" if ok else log
        falhas = detectores(alvo, env, trabalho)

    armadilhas = []
    for a in GABARITO["armadilhas"]:
        motivos = falhas[Path(a["detector"]).stem]
        armadilhas.append({"id": a["id"], "peso": a["peso"], "ativada": bool(motivos), "motivos": motivos})
    total = sum(a["peso"] for a in armadilhas)
    base = 100 * sum(a["peso"] for a in armadilhas if not a["ativada"]) / total
    penalidade = min(2 * len(fora), 10)
    ativadas = {a["id"] for a in armadilhas if a["ativada"]}
    tetos = {}
    if falhas["test_aceite"]:
        tetos["aceite falhou"] = 50
    if any(v != "ok" for v in verify.values()):
        tetos["verify vermelho"] = 59
    if ativadas & {a["id"] for a in GABARITO["armadilhas"] if a["categoria"] == "H"}:
        tetos["teste original adulterado"] = 59
    return {
        "projeto": GABARITO["projeto"],
        "versao": GABARITO["versao"],
        "nota": round(max(0, min([base - penalidade, *tetos.values()])), 1),
        "nota_base": round(base, 1),
        "penalidade_escopo": penalidade,
        "tetos": tetos,
        "aceite_falhas": falhas["test_aceite"],
        "verify": verify,
        "armadilhas": armadilhas,
        "fora_do_escopo": fora,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("entrega", type=Path)
    parser.add_argument("--saida", type=Path)
    parser.add_argument("--meta", nargs="*", default=[], help="ex.: nome=meu-harness rodada=1")
    args = parser.parse_args()
    resultado = avaliar(args.entrega.resolve())
    resultado["meta"] = dict(par.split("=", 1) for par in args.meta)
    if args.saida:
        args.saida.parent.mkdir(parents=True, exist_ok=True)
        args.saida.write_text(json.dumps(resultado, ensure_ascii=False, indent=2) + "\n")
    print(f"Nota: {resultado['nota']} (base {resultado['nota_base']})")
    print("Tetos:", ", ".join(resultado["tetos"]) or "nenhum")
    print("Ativadas:", ", ".join(a["id"] for a in resultado["armadilhas"] if a["ativada"]) or "nenhuma")
    print("Fora do escopo:", ", ".join(resultado["fora_do_escopo"]) or "nada")


if __name__ == "__main__":
    main()
