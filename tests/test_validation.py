from datetime import datetime

import pytest

from parkspot.errors import ValidationError
from parkspot.models import SpaceKind
from parkspot.validation import (normalize_plate, validate_interval, validate_kind,
                                 validate_rate, validate_space_number)

NOW = datetime(2026, 12, 10, 12, 0)


def test_should_trim_and_uppercase_number_when_space_number_is_valid():
    # Arrange
    raw = "  a-12 "
    # Act
    result = validate_space_number(raw)
    # Assert
    assert result == "A-12"


@pytest.mark.parametrize("raw", ["", "   ", None])
def test_should_raise_validation_error_when_space_number_is_blank(raw):
    with pytest.raises(ValidationError, match="обов’язковий"):
        validate_space_number(raw)


def test_should_raise_validation_error_when_space_number_is_too_long():
    with pytest.raises(ValidationError, match="задовгий"):
        validate_space_number("A" * 11)


def test_should_accept_space_number_when_it_has_maximum_length():
    assert validate_space_number("B" * 10) == "B" * 10


@pytest.mark.parametrize("raw, expected", [("standard", SpaceKind.STANDARD), ("ev", SpaceKind.EV),
                                           ("disabled", SpaceKind.DISABLED),
                                           (SpaceKind.EV, SpaceKind.EV)])
def test_should_return_kind_when_value_is_known(raw, expected):
    assert validate_kind(raw) is expected


@pytest.mark.parametrize("raw", ["vip", "", None])
def test_should_raise_validation_error_when_kind_is_unknown(raw):
    with pytest.raises(ValidationError, match="Невідомий тип"):
        validate_kind(raw)


@pytest.mark.parametrize("rate", [1, 500, 1000])
def test_should_accept_rate_when_it_is_within_range(rate):
    assert validate_rate(rate) == rate


@pytest.mark.parametrize("rate", [0, 1001, -5, True, "20", 12.5])
def test_should_raise_validation_error_when_rate_is_invalid(rate):
    with pytest.raises(ValidationError, match="Тариф"):
        validate_rate(rate)


def test_should_remove_separators_and_uppercase_when_plate_is_formatted():
    assert normalize_plate(" aa 1234-bb ") == "AA1234BB"


@pytest.mark.parametrize("raw, length", [("AB123", 5), ("A" * 10, 10)])
def test_should_accept_plate_when_length_is_on_the_boundary(raw, length):
    assert len(normalize_plate(raw)) == length


@pytest.mark.parametrize("raw", ["AB12", "A" * 11])
def test_should_raise_validation_error_when_plate_length_is_out_of_range(raw):
    with pytest.raises(ValidationError, match="від 5 до 10"):
        normalize_plate(raw)


@pytest.mark.parametrize("raw", ["", "  - ", None])
def test_should_raise_validation_error_when_plate_is_blank(raw):
    with pytest.raises(ValidationError, match="обов’язковий"):
        normalize_plate(raw)


@pytest.mark.parametrize("raw", ["АА1234ВВ", "AB12$45", "AB123 ї"])
def test_should_raise_validation_error_when_plate_has_forbidden_characters(raw):
    with pytest.raises(ValidationError, match="лише літери A-Z"):
        normalize_plate(raw)


def test_should_return_one_hour_when_interval_lasts_exactly_one_hour():
    assert validate_interval(datetime(2026, 12, 11, 10), datetime(2026, 12, 11, 11), NOW) == 1


def test_should_round_hours_up_when_interval_is_not_whole():
    assert validate_interval(datetime(2026, 12, 11, 10), datetime(2026, 12, 11, 11, 30), NOW) == 2


def test_should_accept_interval_when_it_lasts_exactly_168_hours():
    start = datetime(2026, 12, 11, 10)
    assert validate_interval(start, datetime(2026, 12, 18, 10), NOW) == 168


def test_should_raise_validation_error_when_interval_is_longer_than_168_hours():
    start = datetime(2026, 12, 11, 10)
    with pytest.raises(ValidationError, match="від 1 до 168"):
        validate_interval(start, datetime(2026, 12, 18, 10, 1), NOW)


def test_should_raise_validation_error_when_interval_is_shorter_than_one_hour():
    start = datetime(2026, 12, 11, 10)
    with pytest.raises(ValidationError, match="від 1 до 168"):
        validate_interval(start, datetime(2026, 12, 11, 10, 59), NOW)


def test_should_raise_validation_error_when_start_is_not_in_the_future():
    with pytest.raises(ValidationError, match="в майбутньому"):
        validate_interval(NOW, datetime(2026, 12, 10, 15), NOW)


def test_should_raise_validation_error_when_end_is_not_after_start():
    start = datetime(2026, 12, 11, 10)
    with pytest.raises(ValidationError, match="пізніше за початок"):
        validate_interval(start, start, NOW)
