"""Моделі предметної області."""
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Optional


class SpaceKind(str, Enum):
    STANDARD = "standard"
    EV = "ev"
    DISABLED = "disabled"


class ReservationStatus(str, Enum):
    ACTIVE = "active"
    CANCELLED = "cancelled"


@dataclass
class Space:
    number: str
    kind: SpaceKind
    rate: int
    active: bool = True
    id: Optional[int] = None


@dataclass
class Reservation:
    space_id: int
    plate: str
    start: datetime
    end: datetime
    price: int
    status: ReservationStatus = ReservationStatus.ACTIVE
    id: Optional[int] = None

    def overlaps(self, start: datetime, end: datetime) -> bool:
        """Чи перетинається бронювання з інтервалом [start, end)."""
        return self.start < end and start < self.end
