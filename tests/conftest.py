from datetime import datetime

import pytest

from parkspot.models import Space, SpaceKind
from parkspot.service import ParkingService
from parkspot.storage import SqliteRepository

NOW = datetime(2026, 12, 10, 12, 0)


def at(day, hour, minute=0):
    """Момент у грудні 2026 року (допоміжна функція для тестів)."""
    return datetime(2026, 12, day, hour, minute)


@pytest.fixture
def repo():
    repository = SqliteRepository(":memory:")
    yield repository
    repository.close()


@pytest.fixture
def service(repo):
    return ParkingService(repo, clock=lambda: NOW)


@pytest.fixture
def space(service):
    return service.add_space("A-12", "standard", 20)


@pytest.fixture
def inactive_space(repo):
    return repo.add_space(Space("Z-1", SpaceKind.STANDARD, 10, active=False))
