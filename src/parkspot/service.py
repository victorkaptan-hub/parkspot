"""Бізнес-логіка ParkSpot."""
from datetime import datetime

from .errors import ValidationError
from .models import Space, SpaceKind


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
        space = Space(number.strip(), kind, rate)
        return self.repo.add_space(space)
