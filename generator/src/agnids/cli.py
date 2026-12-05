import argparse
import sys
from pathlib import Path

from agnids.reading import DeclarationError, DeclarationReader
from agnids.targets.catalog import Catalog


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(
        prog="agnids", description="Declare identity once, derive every provider and binding."
    )
    commands = root.add_subparsers(dest="command", required=True)
    check = commands.add_parser("check", help="validate identity folders")
    check.add_argument("folders", nargs="+", type=Path)
    build = commands.add_parser("build", help="render targets from identity folders")
    build.add_argument("folders", nargs="+", type=Path)
    build.add_argument("--target", action="append", choices=Catalog.names(), default=[])
    build.add_argument("--out", type=Path, default=Path("build"), help="written to OUT/<name>/")
    commands.add_parser("targets", help="list the targets")
    return root


def main() -> int:
    arguments = parser().parse_args()
    if arguments.command == "targets":
        for target in Catalog.targets():
            maturity = "  (experimental, untested)" if target.experimental else ""
            print(f"{target.name:12} {target.summary}{maturity}")
        return 0
    try:
        declaration = DeclarationReader().read(arguments.folders)
    except DeclarationError as error:
        print("\n".join(error.problems), file=sys.stderr)
        return 1
    if arguments.command == "check":
        audiences, clients = len(declaration.audiences), len(declaration.clients)
        print(f"{declaration.name}: {audiences} audiences, {clients} clients")
        return 0
    for target in Catalog.select(tuple(arguments.target)):
        for rendered in target.render(declaration):
            print(rendered.write(arguments.out / declaration.name / target.folder))
    return 0
