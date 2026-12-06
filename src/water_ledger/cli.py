"""Command line: water-ledger demo | report FILE.csv."""

from __future__ import annotations

import argparse
from importlib import resources
from pathlib import Path

from water_ledger import __version__
from water_ledger.ledger import Season, ledger, read, savings_claim


def render(seasons: list[Season]) -> str:
    lines = [
        f"{'Field':<10}{'Season':<8}{'Applied':>9}{'Consumed':>10}"
        f"{'From applied':>14}{'Not consumed':>14}"
    ]
    for s in seasons:
        lg = ledger(s)
        lines.append(
            f"{s.field:<10}{s.season:<8}{s.applied_af:>9,.1f}{lg.consumed_af:>10,.1f}"
            f"{lg.consumed_from_applied_af:>14,.1f}{lg.not_consumed_af:>14,.1f}"
        )
    lines.append("Acre-feet. Consumed = actual evapotranspiration over the field's acres.")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="water-ledger")
    parser.add_argument("--version", action="version", version=f"water-ledger {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("demo", help="run the bundled MODEL seasons")
    r = sub.add_parser("report", help="ledger for every season in a CSV")
    r.add_argument("path", type=Path)
    args = parser.parse_args(argv)
    if args.command == "report":
        print(render(read(args.path)))
        return 0
    with resources.as_file(
        resources.files("water_ledger").joinpath("examples/model_seasons.csv")
    ) as p:
        seasons = read(p)
    print("MODEL data: an invented almond block before and after switching to drip.")
    print(render(seasons))
    for note in savings_claim(seasons[0], seasons[1]):
        print(f"- {note}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
