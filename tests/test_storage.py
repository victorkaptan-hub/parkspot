import sqlite3
from datetime import datetime

import pytest

from parkspot.models import Reservation, ReservationStatus, Space, SpaceKind
from parkspot.storage import SqliteRepository

NOW = datetime(2026, 12, 10, 12, 0)


def make_space(number="A-12"):
    return Space(number, SpaceKind.EV, 30)


def make_reservation(space_id, plate="AA1234BB", day=12, hour=10, hours=2):
    return Reservation(space_id, plate, datetime(2026, 12, day, hour),
                       datetime(2026, 12, day, hour + hours), hours * 30)


def test_should_assign_id_when_space_is_saved(repo):
    assert repo.add_space(make_space()).id == 1


def test_should_return_none_when_space_does_not_exist(repo):
    assert repo.get_space(99) is None


def test_should_restore_all_fields_when_space_is_read_back(repo):
    saved = repo.add_space(Space("D-7", SpaceKind.DISABLED, 15, active=False))
    loaded = repo.get_space(saved.id)
    assert (loaded.number, loaded.kind, loaded.rate, loaded.active) == (
        "D-7", SpaceKind.DISABLED, 15, False)


def test_should_find_space_by_number_when_it_was_saved(repo):
    repo.add_space(make_space())
    assert repo.find_space_by_number("A-12").kind is SpaceKind.EV
    assert repo.find_space_by_number("B-1") is None


def test_should_raise_integrity_error_when_space_number_is_duplicated(repo):
    repo.add_space(make_space())
    with pytest.raises(sqlite3.IntegrityError):
        repo.add_space(make_space())


def test_should_list_spaces_in_insertion_order(repo):
    repo.add_space(make_space("B-2"))
    repo.add_space(make_space("A-1"))
    assert [item.number for item in repo.list_spaces()] == ["B-2", "A-1"]


def test_should_keep_datetimes_when_reservation_is_read_back(repo):
    space = repo.add_space(make_space())
    saved = repo.add_reservation(make_reservation(space.id))
    loaded = repo.get_reservation(saved.id)
    assert loaded.start == datetime(2026, 12, 12, 10)
    assert loaded.end == datetime(2026, 12, 12, 12)
    assert (loaded.plate, loaded.price, loaded.status) == ("AA1234BB", 60,
                                                           ReservationStatus.ACTIVE)


def test_should_return_none_when_reservation_does_not_exist(repo):
    assert repo.get_reservation(5) is None


def test_should_return_only_active_reservations_of_the_given_space(repo):
    first = repo.add_space(make_space("A-1"))
    second = repo.add_space(make_space("A-2"))
    kept = repo.add_reservation(make_reservation(first.id))
    dropped = repo.add_reservation(make_reservation(first.id, day=13))
    repo.add_reservation(make_reservation(second.id))
    repo.set_reservation_status(dropped.id, ReservationStatus.CANCELLED)
    assert [item.id for item in repo.active_for_space(first.id)] == [kept.id]


def test_should_count_only_active_future_reservations_when_counting_by_plate(repo):
    space = repo.add_space(make_space())
    repo.add_reservation(make_reservation(space.id, day=12))
    cancelled = repo.add_reservation(make_reservation(space.id, day=14))
    repo.add_reservation(make_reservation(space.id, plate="KA0001KA", day=15))
    repo.add_reservation(make_reservation(space.id, day=8))
    repo.set_reservation_status(cancelled.id, ReservationStatus.CANCELLED)
    assert repo.count_active_by_plate("AA1234BB", NOW) == 1


def test_should_return_updated_reservation_when_status_is_changed(repo):
    space = repo.add_space(make_space())
    saved = repo.add_reservation(make_reservation(space.id))
    updated = repo.set_reservation_status(saved.id, ReservationStatus.CANCELLED)
    assert updated.status is ReservationStatus.CANCELLED


def test_should_list_reservations_of_plate_ordered_by_start(repo):
    space = repo.add_space(make_space())
    late = repo.add_reservation(make_reservation(space.id, day=15))
    early = repo.add_reservation(make_reservation(space.id, day=12))
    repo.add_reservation(make_reservation(space.id, plate="KA0001KA"))
    assert [item.id for item in repo.list_by_plate("AA1234BB")] == [early.id, late.id]


def test_should_keep_data_when_database_is_reopened(tmp_path):
    path = str(tmp_path / "park.db")
    first = SqliteRepository(path)
    space = first.add_space(make_space())
    first.add_reservation(make_reservation(space.id))
    first.close()
    second = SqliteRepository(path)
    assert second.find_space_by_number("A-12") is not None
    assert len(second.active_for_space(space.id)) == 1
    second.close()
