import runpy
import sys
from datetime import datetime

import pytest

from parkspot.cli import run


def args(db, *rest):
    return ["--db", str(db), *rest]


def test_should_print_added_space_when_add_space_command_succeeds(tmp_path, capsys):
    code = run(args(tmp_path / "t.db", "add-space", "a-12", "ev", "25"))
    assert code == 0
    assert "Додано місце [1] A-12 (ev), 25 грн/год" in capsys.readouterr().out


def test_should_return_error_code_when_rate_is_out_of_range(tmp_path, capsys):
    code = run(args(tmp_path / "t.db", "add-space", "A-12", "ev", "0"))
    assert code == 1
    assert "Помилка: Тариф" in capsys.readouterr().out


def test_should_report_duplicate_when_space_number_is_repeated(tmp_path, capsys):
    db = tmp_path / "t.db"
    run(args(db, "add-space", "A-12", "ev", "25"))
    assert run(args(db, "add-space", "a-12", "standard", "10")) == 1
    assert "уже існує" in capsys.readouterr().out


def test_should_exit_with_usage_error_when_kind_is_unknown(tmp_path):
    with pytest.raises(SystemExit) as info:
        run(args(tmp_path / "t.db", "add-space", "A-12", "vip", "25"))
    assert info.value.code == 2


def test_should_reserve_and_cancel_when_commands_run_in_sequence(tmp_path, capsys):
    db = tmp_path / "t.db"
    run(args(db, "add-space", "A-12", "standard", "20"))
    assert run(args(db, "reserve", "1", "aa1234bb", "2099-05-01 10:00", "2099-05-01 13:30")) == 0
    assert run(args(db, "cancel", "1")) == 0
    out = capsys.readouterr().out
    assert "Бронювання №1: місце 1, авто AA1234BB" in out
    assert "до сплати 80 грн" in out and "Бронювання №1 скасовано" in out


def test_should_report_error_when_date_format_is_wrong(tmp_path, capsys):
    db = tmp_path / "t.db"
    run(args(db, "add-space", "A-12", "standard", "20"))
    assert run(args(db, "reserve", "1", "AA1234BB", "01.05.2099 10:00", "2099-05-01 12:00")) == 1
    assert "формат РРРР-ММ-ДД ГГ:ХХ" in capsys.readouterr().out


def test_should_report_error_when_space_is_busy(tmp_path, capsys):
    db = tmp_path / "t.db"
    run(args(db, "add-space", "A-12", "standard", "20"))
    run(args(db, "reserve", "1", "AA1234BB", "2099-05-01 10:00", "2099-05-01 12:00"))
    assert run(args(db, "reserve", "1", "KA0001KA", "2099-05-01 11:00", "2099-05-01 13:00")) == 1
    assert "зайняте" in capsys.readouterr().out


def test_should_report_error_when_cancelling_unknown_reservation(tmp_path, capsys):
    assert run(args(tmp_path / "t.db", "cancel", "9")) == 1
    assert "не знайдено" in capsys.readouterr().out


def test_should_report_too_late_when_cancelling_close_to_start(tmp_path, capsys):
    db = tmp_path / "t.db"
    run(args(db, "add-space", "A-12", "standard", "20"))
    reserve = args(db, "reserve", "1", "AA1234BB", "2099-05-01 10:00", "2099-05-01 12:00")
    run(reserve, clock=lambda: datetime(2099, 5, 1, 8, 0))
    assert run(args(db, "cancel", "1"), clock=lambda: datetime(2099, 5, 1, 9, 30)) == 1
    assert "не пізніше ніж за 1 год" in capsys.readouterr().out


def test_should_run_module_entry_point_when_executed_as_script(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["parkspot", "--db", str(tmp_path / "t.db"),
                                      "add-space", "C-3", "disabled", "5"])
    with pytest.raises(SystemExit) as info:
        runpy.run_module("parkspot", run_name="__main__")
    assert info.value.code == 0
    assert "Додано місце [1] C-3 (disabled)" in capsys.readouterr().out
