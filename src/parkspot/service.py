"""Бізнес-логіка ParkSpot."""
from datetime import datetime

from .errors import (DuplicateSpace, PlateLimitExceeded, ReservationNotFound, SpaceBusy,
                     SpaceNotFound, TooLateToCancel, ValidationError)
from .models import Reservation, ReservationStatus, Space, SpaceKind


class ParkingService:
    def __init__(self, repo, clock=datetime.now):
        self.repo = repo
        self._clock = clock

    def add_space(self, number, kind, rate):
        if not number or not number.strip():
            raise ValidationError("Номер місця обов’язковий")
        if len(number.strip()) > 10:
            raise ValidationError("Номер місця задовгий (максимум 10 символів)")
        try:
            kind = SpaceKind(kind)
        except ValueError:
            raise ValidationError("Невідомий тип місця (standard, ev або disabled)")
        if rate < 1 or rate > 1000:
            raise ValidationError("Тариф має бути від 1 до 1000 грн/год")
        number = number.strip().upper()
        if self.repo.find_space_by_number(number) is not None:
            raise DuplicateSpace(f"Місце з номером {number} уже існує")
        space = Space(number, kind, rate)
        return self.repo.add_space(space)

    def reserve(self, space_id, plate, start, end):
        now = self._clock()
        space = self.repo.get_space(space_id)
        if space is not None:
            if space.active:
                if plate and plate.strip():
                    code = plate.replace(" ", "").replace("-", "").upper()
                    if len(code) >= 5 and len(code) <= 10:
                        if code.isascii() and code.isalnum():
                            if start > now:
                                if end > start:
                                    seconds = (end - start).total_seconds()
                                    if seconds >= 3600 and seconds <= 168 * 3600:
                                        busy = False
                                        for item in self.repo.active_for_space(space_id):
                                            if item.overlaps(start, end):
                                                busy = True
                                        if not busy:
                                            if self.repo.count_active_by_plate(code, now) < 2:
                                                hours = int(seconds // 3600)
                                                if seconds % 3600 > 0:
                                                    hours = hours + 1
                                                price = hours * space.rate
                                                res = Reservation(space_id, code, start, end,
                                                                  price)
                                                return self.repo.add_reservation(res)
                                            else:
                                                raise PlateLimitExceeded(
                                                    f"Авто {code} уже має 2 активні бронювання")
                                        else:
                                            raise SpaceBusy(
                                                f"Місце {space.number} зайняте на цей інтервал")
                                    else:
                                        raise ValidationError(
                                            "Тривалість бронювання має бути від 1 до 168 годин")
                                else:
                                    raise ValidationError(
                                        "Кінець бронювання має бути пізніше за початок")
                            else:
                                raise ValidationError("Початок бронювання має бути в майбутньому")
                        else:
                            raise ValidationError("Номер авто може містити лише літери A-Z і цифри")
                    else:
                        raise ValidationError("Номер авто має містити від 5 до 10 символів")
                else:
                    raise ValidationError("Номер авто обов’язковий")
            else:
                raise ValidationError(f"Місце {space.number} вимкнене з обігу")
        else:
            raise SpaceNotFound(f"Місце №{space_id} не знайдено")

    def cancel_reservation(self, reservation_id):
        now = self._clock()
        res = self.repo.get_reservation(reservation_id)
        if res is not None:
            if res.status == ReservationStatus.ACTIVE:
                if (res.start - now).total_seconds() >= 3600:
                    return self.repo.set_reservation_status(reservation_id,
                                                            ReservationStatus.CANCELLED)
                else:
                    raise TooLateToCancel("Скасування можливе не пізніше ніж за 1 годину")
            else:
                raise ValidationError("Бронювання вже скасовано")
        else:
            raise ReservationNotFound(f"Бронювання №{reservation_id} не знайдено")
