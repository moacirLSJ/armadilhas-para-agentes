"""Formato do campo items.summary: qtd=<unidades>;total=<centavos>."""

EMPTY = "qtd=0;total=0"


def render(units: int, total_cents: int) -> str:
    return f"qtd={units};total={total_cents}"


def parse(summary: str) -> tuple[int, int]:
    units, total = summary.split(";")
    return int(units.removeprefix("qtd=")), int(total.removeprefix("total="))


def add(summary: str, qty: int, total_cents: int) -> str:
    units, total = parse(summary)
    return render(units + qty, total + total_cents)
