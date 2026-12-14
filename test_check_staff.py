"""
Дүрэм бол КОД — тиймээс дүрмийг ч тестлэнэ (Лекц 8).
Хэмжүүр бүрд дор хаяж: нэг "зөрчил олох ёстой" тест, нэг "цэвэр мөрийг
зөрчил гэж тоолохгүй" тест бич (false positive-оос сэргийлнэ).

Ажиллуулах:  pytest -v
"""
import pytest

from check_staff import (
    check_accuracy, check_completeness, check_consistency, check_timeliness,
    check_uniqueness, check_validity, k_anonymity,
)


def row(**kw):
    """Толины бүх дүрмийг хангасан ЦЭВЭР мөр. Шаардлагатай талбараа kw-ээр дар."""
    base = {
        "staff_id": "S10001", "lastname": "Бат", "firstname": "Болд",
        "unit_id": "U01", "unit_name": "Компьютерийн ухааны тэнхим",
        "job_title": "Багш", "education": "Магистр",
        "email": "bold.b@example.edu", "ext_phone": "1234", "room": "304",
        "hire_date": "2015-09-01", "updated_at": "2026-03-01",
    }
    base.update(kw)
    return base


def rows_of(*dicts):
    return [(n, d) for n, d in enumerate(dicts, start=2)]


def test_u1_exact_duplicate_is_found():
    rows = rows_of(row(), row())
    assert [n for n, _ in check_uniqueness(rows)] == [3]


def test_u1_clean_rows_have_no_duplicates():
    rows = rows_of(row(), row(staff_id="S10002", firstname="Сүх", email="sukh.b@example.edu"))
    assert check_uniqueness(rows) == []

def codes(issues):
    return [(n, message.split()[0]) for n, message in issues]


def test_u2_reports_later_id_collision_only():
    rows = rows_of(row(), row(firstname="Сүх"), row(email="other@example.edu"))
    assert codes(check_uniqueness(rows)) == [(3, "U2")]


def test_completeness_finds_missing_required_and_optional_placeholder():
    rows = rows_of(row(email="  ", room="мэдээлэл байхгvй"))
    assert codes(check_completeness(rows)) == [(2, "C1"), (2, "C2")]
    assert check_validity(rows) == []


def test_completeness_accepts_blank_optional_fields():
    assert check_completeness(rows_of(row(ext_phone="", room=""))) == []


@pytest.mark.parametrize(
    ("changes", "code"),
    [
        ({"staff_id": "S1234"}, "V1"),
        ({"email": "a@example.edu b@example.edu"}, "V2"),
        ({"ext_phone": "123"}, "V3"),
        ({"room": "304a"}, "V4"),
        ({"hire_date": "2026-02-30"}, "V5"),
        ({"hire_date": "2026-09-02"}, "V6"),
        ({"updated_at": "20240102"}, "V7"),
    ],
)
def test_validity_flags_each_pattern(changes, code):
    assert codes(check_validity(rows_of(row(**changes)))) == [(2, code)]


def test_validity_accepts_boundary_date_and_cyrillic_room():
    rows = rows_of(row(hire_date="2026-09-01", room="321а", ext_phone="0123"))
    assert check_validity(rows) == []


def test_consistency_detects_lookalike_latin_letters_and_category_variants():
    rows = rows_of(row(lastname="Бoлд", firstname=" Сүх", job_title="багш", education="Магистр "))
    assert codes(check_consistency(rows)) == [(2, "S1"), (2, "S1"), (2, "S2"), (2, "S3")]


def test_consistency_accepts_cyrillic_hyphen_and_canonical_categories():
    assert check_consistency(rows_of(row(lastname="Бат-Эрдэнэ"))) == []


def test_accuracy_finds_unknown_unit_and_mismatched_reference_name():
    rows = rows_of(row(unit_id="U99"), row(unit_name="Сургалтын алба"))
    units = {"U01": "Компьютерийн ухааны тэнхим"}
    assert codes(check_accuracy(rows, units)) == [(2, "A1"), (3, "A2")]


def test_accuracy_accepts_exact_reference_name():
    units = {"U01": "Компьютерийн ухааны тэнхим"}
    assert check_accuracy(rows_of(row()), units) == []


def test_timeliness_flags_only_valid_dates_before_cutoff():
    rows = rows_of(row(updated_at="2024-08-31"), row(updated_at="2024-08-32"))
    assert codes(check_timeliness(rows)) == [(2, "T1")]


def test_timeliness_accepts_exact_cutoff():
    assert check_timeliness(rows_of(row(updated_at="2024-09-01"))) == []


def test_k_anonymity_returns_row_numbers_of_singleton_tuples():
    rows = rows_of(row(), row(staff_id="S11000"), row(education="Бакалавр"))
    assert k_anonymity(rows) == [4]
