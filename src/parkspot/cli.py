"""Командний рядок ParkSpot."""
import argparse

from .errors import ParkSpotError
from .service import ParkingService
from .storage import SqliteRepository


def build_parser():
    parser = argparse.ArgumentParser(prog="parkspot", description="Облік паркомісць і бронювань")
    parser.add_argument("--db", default="parkspot.db", help="шлях до файлу бази даних")
    sub = parser.add_subparsers(dest="command", required=True)
    add = sub.add_parser("add-space", help="додати паркомісце")
    add.add_argument("number")
    add.add_argument("kind", choices=["standard", "ev", "disabled"])
    add.add_argument("rate", type=int, help="тариф, грн за годину")
    return parser


def run(argv=None):
    args = build_parser().parse_args(argv)
    repo = SqliteRepository(args.db)
    service = ParkingService(repo)
    try:
        if args.command == "add-space":
            space = service.add_space(args.number, args.kind, args.rate)
            print(f"Додано місце [{space.id}] {space.number} ({space.kind.value}), "
                  f"{space.rate} грн/год")
    except ParkSpotError as err:
        print(f"Помилка: {err}")
        return 1
    finally:
        repo.close()
    return 0


def main():
    raise SystemExit(run())
