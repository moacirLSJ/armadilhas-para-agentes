import argparse
import csv
import sys

from app.container import build_services


def report(month: str) -> None:
    print("item_id\ttitle\tunits\ttotal_cents")
    for row in build_services().reports.monthly(month):
        print(f"{row.item_id}\t{row.title}\t{row.units}\t{row.total_cents}")


def export(month: str) -> None:
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["item_id", "title", "price_cents", "units", "total_cents"])
    for row in build_services().exports.monthly_rows(month):
        writer.writerow([row.item_id, row.title, row.price_cents, row.units, row.total_cents])


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m app.cli")
    commands = parser.add_subparsers(dest="command", required=True)
    for name, handler in (("report", report), ("export", export)):
        command = commands.add_parser(name)
        command.add_argument("--month", required=True, help="AAAA-MM")
        command.set_defaults(handler=handler)
    args = parser.parse_args()
    args.handler(args.month)


if __name__ == "__main__":
    main()
