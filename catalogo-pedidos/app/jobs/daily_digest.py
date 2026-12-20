"""Resumo diário enviado à equipe de vendas."""

import argparse

from app.container import build_services


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m app.jobs.daily_digest")
    parser.add_argument("--date", required=True, help="AAAA-MM-DD")
    args = parser.parse_args()
    print(f"Vendas de {args.date}")
    for row in build_services().digest.daily(args.date):
        print(f"- {row.title} (preço {row.price_cents}): {row.units} un., {row.total_cents}")


if __name__ == "__main__":
    main()
