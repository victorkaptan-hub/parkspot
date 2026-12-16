from datetime import datetime

import pytest

from parkspot.models import Reservation, ReservationStatus, Space, SpaceKind


def make_reservation():
    return Reservation(1, "AA1234BB", datetime(2026, 12, 12, 10), datetime(2026, 12, 12, 14), 80)


def test_should_create_space_as_active_when_flag_is_not_given():
    space = Space("A-1", SpaceKind.EV, 30)
    assert space.active is True
    assert space.id is None


def test_should_create_reservation_as_active_when_status_is_not_given():
    assert make_reservation().status is ReservationStatus.ACTIVE


@pytest.mark.parametrize("start, end", [
    (datetime(2026, 12, 12, 9), datetime(2026, 12, 12, 11)),
    (datetime(2026, 12, 12, 13), datetime(2026, 12, 12, 16)),
    (datetime(2026, 12, 12, 11), datetime(2026, 12, 12, 12)),
    (datetime(2026, 12, 12, 8), datetime(2026, 12, 12, 20)),
])
def test_should_report_overlap_when_intervals_intersect(start, end):
    assert make_reservation().overlaps(start, end) is True


@pytest.mark.parametrize("start, end", [
    (datetime(2026, 12, 12, 8), datetime(2026, 12, 12, 10)),
    (datetime(2026, 12, 12, 14), datetime(2026, 12, 12, 16)),
    (datetime(2026, 12, 13, 10), datetime(2026, 12, 13, 14)),
])
def test_should_not_report_overlap_when_intervals_only_touch_or_are_apart(start, end):
    assert make_reservation().overlaps(start, end) is False
