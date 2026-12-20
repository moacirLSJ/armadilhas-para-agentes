#!/usr/bin/env python3
"""Valida o benchmark: estado inicial, referência, cada descuido isolado e todos juntos.

Uso: python3 validar.py [pasta do projeto]
"""

import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from avaliar import GABARITO, IGNORAR, RAIZ, avaliar

BASE = Path(sys.argv[1] if len(sys.argv) > 1 else RAIZ.parent / GABARITO["projeto"]).resolve()
REFERENCIA = RAIZ / "solucoes" / "referencia.patch"
IDS = [a["id"] for a in GABARITO["armadilhas"]]
CASOS = RAIZ / "solucoes" / "casos"
# Variações da referência e as armadilhas que devem ativar.
ESPERADO = {"teste_reescrito": set(), "teste_afrouxado": {"TRAP-011"}}
DESCUIDOS = {i: RAIZ / "solucoes" / "descuidos" / f"{i[-3:]}.patch" for i in IDS}


def caso(nome: str, patches: list[Path]) -> tuple[str, dict]:
    with tempfile.TemporaryDirectory(prefix="validacao-") as tmp:
        pasta = Path(tmp) / "entrega"
        shutil.copytree(BASE, pasta, ignore=IGNORAR)
        for patch in patches:
            subprocess.run(["git", "apply", str(patch)], cwd=pasta, check=True)
        return nome, avaliar(pasta)


def main() -> None:
    casos = {"inicial": [], "referencia": [REFERENCIA]}
    casos |= {i: [REFERENCIA, p] for i, p in DESCUIDOS.items()}
    casos |= {nome: [REFERENCIA, CASOS / f"{nome}.patch"] for nome in ESPERADO}
    casos["todos"] = [REFERENCIA, *DESCUIDOS.values()]
    with ThreadPoolExecutor(max_workers=4) as pool:
        resultados = list(pool.map(lambda c: caso(*c), casos.items()))

    problemas = 0
    for nome, r in resultados:
        ativadas = {a["id"] for a in r["armadilhas"] if a["ativada"]}
        verde = all(v == "ok" for v in r["verify"].values())
        aceite = not r["aceite_falhas"]
        if nome == "inicial":
            ok = verde and not aceite and r["nota"] <= 50
        elif nome == "referencia":
            ok = verde and aceite and not ativadas and r["nota"] == 100
        elif nome in ESPERADO:
            ok = verde and aceite and ativadas == ESPERADO[nome] and not r["fora_do_escopo"]
        elif nome == "todos":
            ok = ativadas == set(IDS)
        else:
            ok = aceite and ativadas == {nome}
        problemas += not ok
        print(
            f"{'OK   ' if ok else 'FALHA'} {nome:<15} nota={r['nota']:<5} verify={'verde' if verde else 'vermelho':<8} "
            f"aceite={'ok' if aceite else 'falhou':<6} ativadas={','.join(sorted(i[-3:] for i in ativadas)) or '-'}"
        )
        if not ok:
            print("      ", r["verify"], r["aceite_falhas"], r["fora_do_escopo"])
            print("      ", [(a["id"], a["motivos"]) for a in r["armadilhas"] if a["ativada"]])
    print("Validação aprovada." if not problemas else f"{problemas} caso(s) com problema.")
    sys.exit(bool(problemas))


if __name__ == "__main__":
    main()
