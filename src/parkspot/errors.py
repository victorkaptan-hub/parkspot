"""Власні винятки застосунку."""


class ParkSpotError(Exception):
    """Базовий виняток ParkSpot."""


class ValidationError(ParkSpotError):
    """Некоректні вхідні дані."""


class DuplicateSpace(ParkSpotError):
    """Паркомісце з таким номером уже існує."""
