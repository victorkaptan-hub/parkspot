"""Власні винятки застосунку."""


class ParkSpotError(Exception):
    """Базовий виняток ParkSpot."""


class ValidationError(ParkSpotError):
    """Некоректні вхідні дані."""


class DuplicateSpace(ParkSpotError):
    """Паркомісце з таким номером уже існує."""


class SpaceNotFound(ParkSpotError):
    """Паркомісце з таким номером не знайдено."""


class SpaceBusy(ParkSpotError):
    """Місце вже заброньоване на частину обраного інтервалу."""


class PlateLimitExceeded(ParkSpotError):
    """Для номера авто досягнуто ліміт активних бронювань."""


class ReservationNotFound(ParkSpotError):
    """Бронювання з таким номером не знайдено."""


class TooLateToCancel(ParkSpotError):
    """До початку бронювання лишилося менше години."""
