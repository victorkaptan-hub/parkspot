"""Перевірка та нормалізація вхідних даних."""
import math
import re

from .constants import (MAX_DURATION_HOURS, MAX_PLATE_LENGTH, MAX_RATE, MAX_SPACE_NUMBER_LENGTH,
                        MIN_DURATION_HOURS, MIN_PLATE_LENGTH, MIN_RATE, PLATE_PATTERN,
                        SECONDS_PER_HOUR)
from .errors import ValidationError
from .models import SpaceKind


def validate_space_number(raw):
    """Повертає номер місця у верхньому регістрі або кидає ValidationError."""
    number = (raw or "").strip().upper()
    if not number:
        raise ValidationError("Номер місця обов’язковий")
    if len(number) > MAX_SPACE_NUMBER_LENGTH:
        raise ValidationError(
            f"Номер місця задовгий (максимум {MAX_SPACE_NUMBER_LENGTH} символів)")
    return number


def validate_kind(raw):
    try:
        return SpaceKind(raw)
    except ValueError:
        raise ValidationError("Невідомий тип місця (standard, ev або disabled)")


def validate_rate(rate):
    if isinstance(rate, bool) or not isinstance(rate, int) or not MIN_RATE <= rate <= MAX_RATE:
        raise ValidationError(f"Тариф має бути від {MIN_RATE} до {MAX_RATE} грн/год")
    return rate


def normalize_plate(raw):
    """Прибирає пробіли й дефіси, переводить у верхній регістр, перевіряє формат."""
    code = (raw or "").replace(" ", "").replace("-", "").upper()
    if not code:
        raise ValidationError("Номер авто обов’язковий")
    if not MIN_PLATE_LENGTH <= len(code) <= MAX_PLATE_LENGTH:
        raise ValidationError(
            f"Номер авто має містити від {MIN_PLATE_LENGTH} до {MAX_PLATE_LENGTH} символів")
    if not re.fullmatch(PLATE_PATTERN, code):
        raise ValidationError("Номер авто може містити лише літери A-Z і цифри")
    return code


def validate_interval(start, end, now):
    """Перевіряє інтервал бронювання; повертає кількість оплачуваних годин."""
    if start <= now:
        raise ValidationError("Початок бронювання має бути в майбутньому")
    if end <= start:
        raise ValidationError("Кінець бронювання має бути пізніше за початок")
    seconds = (end - start).total_seconds()
    if seconds < MIN_DURATION_HOURS * SECONDS_PER_HOUR \
            or seconds > MAX_DURATION_HOURS * SECONDS_PER_HOUR:
        raise ValidationError(
            f"Тривалість бронювання має бути від {MIN_DURATION_HOURS} "
            f"до {MAX_DURATION_HOURS} годин")
    return math.ceil(seconds / SECONDS_PER_HOUR)
