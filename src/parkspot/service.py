"""Бізнес-логіка ParkSpot."""
from datetime import datetime, timedelta

from .constants import MAX_ACTIVE_PER_PLATE, MIN_CANCEL_NOTICE_HOURS
from .errors import (DuplicateSpace, PlateLimitExceeded, ReservationNotFound, SpaceBusy,
                     SpaceNotFound, TooLateToCancel, ValidationError)
from .models import Reservation, ReservationStatus, Space
from .validation import (normalize_plate, validate_interval, validate_kind, validate_rate,
                         validate_space_number)

MIN_CANCEL_NOTICE = timedelta(hours=MIN_CANCEL_NOTICE_HOURS)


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
        space = self._get_bookable_space(space_id)
        code = normalize_plate(plate)
        hours = validate_interval(start, end, now)
        self._ensure_slot_free(space, start, end)
        self._ensure_plate_limit(code, now)
        reservation = Reservation(space.id, code, start, end, hours * space.rate)
        return self.repo.add_reservation(reservation)

    def cancel_reservation(self, reservation_id):
        res = self.repo.get_reservation(reservation_id)
        if res is None:
            raise ReservationNotFound(f"Бронювання №{reservation_id} не знайдено")
        if res.status is ReservationStatus.CANCELLED:
            raise ValidationError("Бронювання вже скасовано")
        if res.start - self._clock() < MIN_CANCEL_NOTICE:
            raise TooLateToCancel(
                f"Скасування можливе не пізніше ніж за {MIN_CANCEL_NOTICE_HOURS} "
                "год до початку")
        return self.repo.set_reservation_status(reservation_id, ReservationStatus.CANCELLED)

    def _get_bookable_space(self, space_id):
        space = self.repo.get_space(space_id)
        if space is None:
            raise SpaceNotFound(f"Місце №{space_id} не знайдено")
        if not space.active:
            raise ValidationError(f"Місце {space.number} вимкнене з обігу")
        return space

    def _ensure_slot_free(self, space, start, end):
        if any(item.overlaps(start, end) for item in self.repo.active_for_space(space.id)):
            raise SpaceBusy(f"Місце {space.number} зайняте на цей інтервал")

    def _ensure_plate_limit(self, code, now):
        if self.repo.count_active_by_plate(code, now) >= MAX_ACTIVE_PER_PLATE:
            raise PlateLimitExceeded(
                f"Авто {code} уже має максимум активних бронювань ({MAX_ACTIVE_PER_PLATE})")
