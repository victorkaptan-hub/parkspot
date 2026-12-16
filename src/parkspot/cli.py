"""Командний рядок ParkSpot."""
import argparse
from datetime import datetime

from .constants import DATE_FORMAT
from .errors import ParkSpotError, ValidationError
from .service import ParkingService
from .storage import SqliteRepository


def parse_datetime(text):
    try:
        return datetime.strptime(text, DATE_FORMAT)
    except ValueError:
        raise ValidationError("Дата має мати формат РРРР-ММ-ДД ГГ:ХХ")


def build_parser():
    parser = argparse.ArgumentParser(prog="parkspot", description="Облік паркомісць і бронювань")
    parser.add_argument("--db", default="parkspot.db", help="шлях до файлу бази даних")
    sub = parser.add_subparsers(dest="command", required=True)
    add = sub.add_parser("add-space", help="додати паркомісце")
    add.add_argument("number")
    add.add_argument("kind", choices=["standard", "ev", "disabled"])
    add.add_argument("rate", type=int, help="тариф, грн за годину")
    reserve = sub.add_parser("reserve", help="забронювати місце на інтервал")
    reserve.add_argument("space_id", type=int)
    reserve.add_argument("plate")
    reserve.add_argument("start", help="початок: РРРР-ММ-ДД ГГ:ХХ")
    reserve.add_argument("end", help="кінець: РРРР-ММ-ДД ГГ:ХХ")
    cancel = sub.add_parser("cancel", help="скасувати бронювання")
    cancel.add_argument("reservation_id", type=int)
    return parser


def run(argv=None, clock=datetime.now):
    args = build_parser().parse_args(argv)
    repo = SqliteRepository(args.db)
    service = ParkingService(repo, clock)
    try:
        if args.command == "add-space":
            space = service.add_space(args.number, args.kind, args.rate)
            print(f"Додано місце [{space.id}] {space.number} ({space.kind.value}), "
                  f"{space.rate} грн/год")
        elif args.command == "reserve":
            start = parse_datetime(args.start)
            end = parse_datetime(args.end)
            res = service.reserve(args.space_id, args.plate, start, end)
            print(f"Бронювання №{res.id}: місце {res.space_id}, авто {res.plate}, "
                  f"{res.start.strftime(DATE_FORMAT)} – "
                  f"{res.end.strftime(DATE_FORMAT)}, до сплати {res.price} грн")
        elif args.command == "cancel":
            res = service.cancel_reservation(args.reservation_id)
            print(f"Бронювання №{res.id} скасовано")
    except ParkSpotError as err:
        print(f"Помилка: {err}")
        return 1
    finally:
        repo.close()
    return 0


def main():
    raise SystemExit(run())
