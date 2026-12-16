import pytest

from parkspot.errors import (DuplicateSpace, PlateLimitExceeded, ReservationNotFound, SpaceBusy,
                             SpaceNotFound, TooLateToCancel, ValidationError)
from parkspot.models import ReservationStatus, SpaceKind
from parkspot.service import ParkingService
from tests.conftest import at


def test_should_save_normalised_space_when_data_is_valid(service):
    saved = service.add_space("  a-12 ", "ev", 25)
    assert (saved.id, saved.number, saved.kind, saved.rate) == (1, "A-12", SpaceKind.EV, 25)


def test_should_raise_duplicate_space_when_number_differs_only_by_case(service, space):
    with pytest.raises(DuplicateSpace):
        service.add_space("a-12", "ev", 25)


@pytest.mark.parametrize("number, kind, rate", [("", "ev", 10), ("A-1", "vip", 10),
                                                ("A-1", "ev", 0), ("A-1", "ev", 1001)])
def test_should_raise_validation_error_when_space_data_is_invalid(service, number, kind, rate):
    with pytest.raises(ValidationError):
        service.add_space(number, kind, rate)


def test_should_calculate_price_by_hours_when_space_is_reserved(service, space):
    res = service.reserve(space.id, "AA1234BB", at(12, 10), at(12, 13))
    assert (res.price, res.status, res.id) == (60, ReservationStatus.ACTIVE, 1)


def test_should_round_hours_up_when_interval_is_not_whole(service, space):
    res = service.reserve(space.id, "AA1234BB", at(12, 10), at(12, 11, 30))
    assert res.price == 40


def test_should_normalise_plate_when_it_has_spaces_and_lowercase(service, space):
    res = service.reserve(space.id, "aa 1234-bb", at(12, 10), at(12, 12))
    assert res.plate == "AA1234BB"


def test_should_raise_space_not_found_when_space_id_is_unknown(service):
    with pytest.raises(SpaceNotFound):
        service.reserve(42, "AA1234BB", at(12, 10), at(12, 12))


def test_should_raise_validation_error_when_space_is_inactive(service, inactive_space):
    with pytest.raises(ValidationError, match="вимкнене"):
        service.reserve(inactive_space.id, "AA1234BB", at(12, 10), at(12, 12))


def test_should_raise_validation_error_when_start_is_in_the_past(service, space):
    with pytest.raises(ValidationError, match="в майбутньому"):
        service.reserve(space.id, "AA1234BB", at(10, 9), at(10, 11))


def test_should_raise_validation_error_when_plate_is_too_short(service, space):
    with pytest.raises(ValidationError, match="Номер авто"):
        service.reserve(space.id, "AB1", at(12, 10), at(12, 12))


def test_should_raise_space_busy_when_intervals_overlap(service, space):
    service.reserve(space.id, "AA1234BB", at(12, 10), at(12, 14))
    with pytest.raises(SpaceBusy):
        service.reserve(space.id, "KA0001KA", at(12, 13), at(12, 16))


def test_should_allow_reservation_when_it_starts_exactly_at_the_end_of_another(service, space):
    service.reserve(space.id, "AA1234BB", at(12, 10), at(12, 14))
    res = service.reserve(space.id, "KA0001KA", at(12, 14), at(12, 16))
    assert res.id == 2


def test_should_allow_reservation_when_other_space_is_busy(service, space):
    other = service.add_space("B-1", "standard", 10)
    service.reserve(space.id, "AA1234BB", at(12, 10), at(12, 14))
    assert service.reserve(other.id, "KA0001KA", at(12, 10), at(12, 14)).space_id == other.id


def test_should_ignore_cancelled_reservation_when_checking_overlap(service, space):
    first = service.reserve(space.id, "AA1234BB", at(12, 10), at(12, 14))
    service.cancel_reservation(first.id)
    assert service.reserve(space.id, "KA0001KA", at(12, 11), at(12, 13)).id == 2


def test_should_raise_plate_limit_exceeded_when_plate_has_two_active_reservations(service, space):
    service.reserve(space.id, "AA1234BB", at(12, 10), at(12, 12))
    service.reserve(space.id, "AA1234BB", at(13, 10), at(13, 12))
    with pytest.raises(PlateLimitExceeded):
        service.reserve(space.id, "AA 1234 BB", at(14, 10), at(14, 12))


def test_should_allow_third_reservation_when_one_of_two_was_cancelled(service, space):
    first = service.reserve(space.id, "AA1234BB", at(12, 10), at(12, 12))
    service.reserve(space.id, "AA1234BB", at(13, 10), at(13, 12))
    service.cancel_reservation(first.id)
    assert service.reserve(space.id, "AA1234BB", at(14, 10), at(14, 12)).id == 3


def test_should_allow_reservation_when_other_plate_is_used(service, space):
    service.reserve(space.id, "AA1234BB", at(12, 10), at(12, 12))
    service.reserve(space.id, "AA1234BB", at(13, 10), at(13, 12))
    assert service.reserve(space.id, "KA0001KA", at(14, 10), at(14, 12)).plate == "KA0001KA"


def test_should_cancel_reservation_when_more_than_one_hour_is_left(service, space):
    res = service.reserve(space.id, "AA1234BB", at(12, 10), at(12, 12))
    assert service.cancel_reservation(res.id).status is ReservationStatus.CANCELLED


def test_should_cancel_reservation_when_exactly_one_hour_is_left(repo, space):
    res = ParkingService(repo, clock=lambda: at(10, 8)).reserve(
        space.id, "AA1234BB", at(10, 10), at(10, 12))
    on_time = ParkingService(repo, clock=lambda: at(10, 9))
    assert on_time.cancel_reservation(res.id).status is ReservationStatus.CANCELLED


def test_should_raise_too_late_to_cancel_when_less_than_one_hour_is_left(repo, space):
    res = ParkingService(repo, clock=lambda: at(10, 8)).reserve(
        space.id, "AA1234BB", at(10, 10), at(10, 12))
    too_late = ParkingService(repo, clock=lambda: at(10, 9, 1))
    with pytest.raises(TooLateToCancel):
        too_late.cancel_reservation(res.id)


def test_should_raise_reservation_not_found_when_cancelling_unknown_id(service):
    with pytest.raises(ReservationNotFound):
        service.cancel_reservation(77)


def test_should_raise_validation_error_when_reservation_is_cancelled_twice(service, space):
    res = service.reserve(space.id, "AA1234BB", at(12, 10), at(12, 12))
    service.cancel_reservation(res.id)
    with pytest.raises(ValidationError, match="вже скасовано"):
        service.cancel_reservation(res.id)
