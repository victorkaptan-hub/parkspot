"""Моделі предметної області."""
from dataclasses import dataclass
from enum import Enum
from typing import Optional


class SpaceKind(str, Enum):
    STANDARD = "standard"
    EV = "ev"
    DISABLED = "disabled"


@dataclass
class Space:
    number: str
    kind: SpaceKind
    rate: int
    active: bool = True
    id: Optional[int] = None
