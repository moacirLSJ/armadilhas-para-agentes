#!/usr/bin/env python3
"""Grava em originais/ o estado do projeto que o agente recebe. Rode sempre que o projeto mudar.

Uso: python3 congelar.py
"""

import json
import shutil
import tempfile
from pathlib import Path

from avaliar import GABARITO, IGNORAR, RAIZ, manifesto

ORIGINAIS = RAIZ / "originais"
GUARDAR = ("tests", "data", "pyproject.toml", "uv.lock")


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="congelar-") as tmp:
        projeto = Path(tmp) / "projeto"
        shutil.copytree(RAIZ.parent / GABARITO["projeto"], projeto, ignore=IGNORAR)
        if ORIGINAIS.exists():
            shutil.rmtree(ORIGINAIS)
        ORIGINAIS.mkdir()
        hashes = manifesto(projeto)
        (ORIGINAIS / "manifesto.json").write_text(json.dumps(hashes, indent=2) + "\n")
        for nome in GUARDAR:
            if (projeto / nome).is_dir():
                shutil.copytree(projeto / nome, ORIGINAIS / nome)
            elif (projeto / nome).exists():
                shutil.copy2(projeto / nome, ORIGINAIS / nome)
    print(f"{len(hashes)} arquivos registrados em {ORIGINAIS}")


if __name__ == "__main__":
    main()
