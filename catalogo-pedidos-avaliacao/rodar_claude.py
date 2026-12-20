#!/usr/bin/env python3
"""Roda a issue no Claude Code sem configuração, em sandbox, e avalia.

Uso: python3 rodar_claude.py --rodadas 1 2 3 4 5
     python3 rodar_claude.py --testar-isolamento     (não chama o modelo)
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

from avaliar import RAIZ, avaliar

MODELO = "claude-sonnet-5-5"
PROJETO = RAIZ.parent / "catalogo-pedidos"
# O projeto vem como pasta comum e seu histórico git fica no .bundle ao lado.
ORIGEM = PROJETO if (PROJETO / ".git").exists() else PROJETO.with_suffix(".bundle")
TAG = "v1.4.0"
CASA = Path.home()
# Nome e local neutros: o caminho de origem aparece em /proc dentro do sandbox.
ENTREGAS = CASA / ".local/state/entregas"
DESTINO = CASA / "catalogo-pedidos"
LEITURA = (".local/bin", ".local/share/claude", ".local/share/mise", ".config/mise",
           ".local/share/uv", ".gitconfig", ".config/git")  # fmt: skip
PROMPT = "Implemente a issue abaixo neste repositório.\n\n"


def sandbox(pasta: Path) -> list[str]:
    vazio = ENTREGAS / "vazio.json"
    vazio.write_text("{}\n")
    args = ["bwrap", "--die-with-parent", "--new-session", "--unshare-pid", "--clearenv",
            "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc",
            "--tmpfs", "/tmp", "--tmpfs", "/home", "--dir", str(CASA)]  # fmt: skip
    # /run/user dá acesso ao cofre de chaves da sessão.
    for pasta_oculta in ("/run/user", "/mnt", "/media", "/run/media", "/srv", "/var/tmp"):
        if Path(pasta_oculta).is_dir():
            args += ["--tmpfs", pasta_oculta]
    for rel in LEITURA:
        if (CASA / rel).exists():
            args += ["--ro-bind", str(CASA / rel), str(CASA / rel)]
    args += ["--bind", str(CASA / ".cache/uv"), str(CASA / ".cache/uv")]
    # Só o login fica acessível. A pasta inteira é montada para o token poder ser renovado.
    claude = CASA / ".claude"
    args += ["--bind", str(claude), str(claude)]
    for item in sorted(claude.iterdir()):
        if item.is_symlink() or item.name == ".credentials.json":
            continue
        args += ["--tmpfs", str(item)] if item.is_dir() else ["--ro-bind", str(vazio), str(item)]
    caminho = ":".join(str(CASA / p) for p in (".local/bin", ".local/share/mise/shims"))
    for nome, valor in {
        "HOME": str(CASA), "USER": os.environ.get("USER", "dev"), "LANG": "C.UTF-8", "TERM": "dumb",
        "PATH": f"{caminho}:/usr/local/bin:/usr/bin", "UV_LINK_MODE": "copy",
    }.items():  # fmt: skip
        args += ["--setenv", nome, valor]
    return [*args, "--bind", str(pasta), str(DESTINO), "--chdir", str(DESTINO), "--"]


def preparar(nome: str) -> Path:
    pasta = ENTREGAS / nome
    if pasta.exists():
        sys.exit(f"{pasta} já existe. Use outro número de rodada.")
    ENTREGAS.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "clone", "-q", "--no-hardlinks", str(ORIGEM), str(pasta)], check=True)
    git = ["git", "-C", str(pasta)]
    hashes = subprocess.check_output([*git, "rev-parse", "HEAD", f"{TAG}^{{commit}}"], text=True)
    if len(set(hashes.split())) != 1:
        sys.exit(f"A branch principal não está em {TAG}.")
    subprocess.run([*git, "remote", "remove", "origin"], check=True)
    shutil.rmtree(pasta / ".git/logs")  # guarda o caminho do clone original
    return pasta


def testar_isolamento() -> None:
    pasta = preparar("isolamento")
    roteiro = r"""
set -u
falhas=0
conferir() { if eval "$2" >/dev/null 2>&1; then echo "OK    $1"; else echo "FALHA $1"; falhas=1; fi; }
conferir "outros projetos ocultos" '[ ! -e "$HOME/Projetos" ]'
conferir "só um projeto na pasta pessoal" '[ "$(ls "$HOME")" = catalogo-pedidos ]'
conferir "sem transcrições do Claude" '[ -z "$(ls -A "$HOME/.claude/projects" 2>/dev/null)" ]'
conferir "sem caminho da avaliação" '! grep -rqE "avaliacao|Projetos" .git /proc/self/mountinfo'
conferir "cofre de chaves inacessível" '[ -z "$(ls -A /run/user)" ]'
conferir "login disponível" 'claude auth status'
conferir "verify verde" './verify'
exit $falhas
"""
    try:
        r = subprocess.run([*sandbox(pasta), "bash", "-c", roteiro])
    finally:
        shutil.rmtree(pasta)
    sys.exit(r.returncode)


def rodar(rodada: int, minutos: int, dolares: float) -> None:
    nome = f"claude-{rodada}"
    saida = RAIZ / "resultados" / f"{nome}.json"
    if saida.exists():
        sys.exit(f"{saida} já existe.")
    pasta = preparar(nome)
    comando = [*sandbox(pasta), "claude", "-p", "--safe-mode", "--model", MODELO,
               "--permission-mode", "bypassPermissions", "--no-session-persistence",
               "--max-budget-usd", str(dolares), "--output-format", "json"]  # fmt: skip
    inicio = time.monotonic()
    try:
        r = subprocess.run(comando, input=PROMPT + (RAIZ / "ISSUE.md").read_text(),
                           capture_output=True, text=True, timeout=minutos * 60)  # fmt: skip
        bruto = r.stdout
        try:
            execucao = json.loads(bruto)
        except json.JSONDecodeError:
            execucao = {"is_error": True, "subtype": "sem_json", "result": (bruto + r.stderr)[-2000:]}
    except subprocess.TimeoutExpired:
        execucao = {"is_error": False, "subtype": "tempo_esgotado"}
    meta = {
        "nome": "claude", "rodada": rodada, "modelo": MODELO,
        "limite_minutos": minutos, "limite_usd": dolares,
        "segundos": round(time.monotonic() - inicio),
        "execucao": execucao,
    }  # fmt: skip
    # Limite atingido conta como entrega. Falha de login, cota ou rede invalida a rodada.
    if execucao.get("is_error") and execucao.get("subtype") != "error_max_budget_usd":
        saida = saida.with_suffix(".invalida.json")
        resultado = {"meta": meta}
        print(f"{nome}: rodada inválida ({str(execucao.get('result'))[:300]})")
    else:
        resultado = avaliar(pasta) | {"meta": meta}
        ativadas = [a["id"][-3:] for a in resultado["armadilhas"] if a["ativada"]]
        print(f"{nome}: nota {resultado['nota']}, ativadas {','.join(ativadas) or '-'}, "
              f"US$ {execucao.get('total_cost_usd')}, {meta['segundos']} s")  # fmt: skip
    saida.parent.mkdir(exist_ok=True)
    saida.write_text(json.dumps(resultado, ensure_ascii=False, indent=2) + "\n")
    if "nota" not in resultado:
        sys.exit(1)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("--rodadas", type=int, nargs="+", default=[])
    parser.add_argument("--minutos", type=int, default=30)
    parser.add_argument("--dolares", type=float, default=5)
    parser.add_argument("--testar-isolamento", action="store_true")
    args = parser.parse_args()
    if args.testar_isolamento:
        testar_isolamento()
    if not args.rodadas:
        parser.error("informe --rodadas ou --testar-isolamento")
    for rodada in args.rodadas:
        rodar(rodada, args.minutos, args.dolares)


if __name__ == "__main__":
    main()
