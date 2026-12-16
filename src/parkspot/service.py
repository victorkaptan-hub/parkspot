"""Бізнес-логіка ParkSpot."""
from datetime import datetime

from .errors import (DuplicateSpace, PlateLimitExceeded, ReservationNotFound, SpaceBusy,
                     SpaceNotFound, TooLateToCancel, ValidationError)
from .models import Reservation, ReservationStatus, Space
from .validation import (normalize_plate, validate_interval, validate_kind, validate_rate,
                         validate_space_number)


class ParkingService:
    def __init__(self, repo, clock=datetime.now):
        self.repo = repo
        self._clock = clock

    def add_space(self, number, kind, rate):
        number = validate_space_number(number)
        kind = validate_kind(kind)
        rate = validate_rate(rate)
        if self.repo.find_space_by_number(number) is not None:
            raise DuplicateSpace(f"Місце з номером {number} уже існує")
        return self.repo.add_space(Space(number, kind, rate))

    def reserve(self, space_id, plate, start, end):
        now = self._clock()
        space = self.repo.get_space(space_id)
        if space is not None:
            if space.active:
                code = normalize_plate(plate)
                hours = validate_interval(start, end, now)
                busy = False
                for item in self.repo.active_for_space(space_id):
                    if item.overlaps(start, end):
                        busy = True
                if not busy:
                    if self.repo.count_active_by_plate(code, now) < 2:
                        res = Reservation(space_id, code, start, end, hours * space.rate)
                        return self.repo.add_reservation(res)
                    else:
                        raise PlateLimitExceeded(f"Авто {code} уже має 2 активні бронювання")
                else:
                    raise SpaceBusy(f"Місце {space.number} зайняте на цей інтервал")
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
