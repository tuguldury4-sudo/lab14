#!/usr/bin/env python3
"""
Лаб 14, Ажил 5: өгөгдлийн чанарын дүрэмд суурилсан шалгалт.

Ажиллуулах:  python3 check_staff.py staff.csv units.csv
Спецификаци: DATA_DICTIONARY.md

Функц бүр [(мөрийн_дугаар, шалтгаан), ...] жагсаалт буцаана.
Шалтгаан нь богино дүрмийн код байна (жишээ: "U1" эсвэл "U1 яг ижил мөр").
Нэг мөр нэг хэмжүүрт хэд хэдэн шалтгаантай байж болно. ДҮГНЭЛТ хэсэгт мөрийг
нэг л удаа тоолно.

Зөвхөн Python стандарт сан хэрэглэхэд хангалттай (csv, re, datetime, collections).
"""
import csv
import re
import sys
from collections import Counter
from datetime import date
from unicodedata import name

AS_OF = date(2026, 9, 1)
STALE_BEFORE = date(2024, 9, 1)
OPTIONAL = {"ext_phone", "room"}
REQUIRED = (
    "staff_id", "lastname", "firstname", "unit_id", "unit_name", "job_title",
    "education", "email", "hire_date", "updated_at",
)
EDUCATION = {"Бакалавр", "Магистр", "Доктор"}
JOB_TITLES = {
    "Профессор", "Дэд профессор", "Ахлах багш", "Багш", "Туслах багш",
    "Мэргэжилтэн", "Ахлах мэргэжилтэн", "Нягтлан бодогч", "Номын санч",
    "Инженер", "Менежер",
}
EMAIL = re.compile(r"[^\s@,;<>]+@(?:[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?\.)+[A-Za-z]{2,}")


def has_value(value):
    normalized = " ".join(value.casefold().split()).replace("v", "ү")
    return normalized not in {"", "-", "0", "мэдээлэл байхгүй"}


def cyrillic_letter(char):
    return char.isalpha() and name(char, "").startswith("CYRILLIC ")


def parse_date(value):
    if re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        try:
            return date.fromisoformat(value)
        except ValueError:
            pass
    return None


def load(path):
    """CSV-г [(мөрийн_дугаар, dict), ...] болгоно. Толгой = 1-р мөр."""
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        fields = next(reader)
        rows = []
        while True:
            start = reader.line_num + 1
            cells = next(reader, None)
            if cells is None:
                return rows
            if not cells:
                continue
            if len(cells) != len(fields):
                raise ValueError(f"Мөр {start}: талбарын тоо толгой мөртэй таарахгүй")
            rows.append((start, dict(zip(fields, cells))))


# ------------------------------------------------------------------ Uniqueness
def check_uniqueness(rows):
    found = []
    seen = set()
    owners = {}
    for n, r in rows:
        key = tuple(sorted(r.items()))
        if key in seen:
            found.append((n, "U1 яг ижил мөр"))
        seen.add(key)
        staff_id = r["staff_id"]
        person = (r["lastname"], r["firstname"])
        if has_value(staff_id) and all(map(has_value, person)):
            if owners.setdefault(staff_id, person) != person:
                found.append((n, "U2 ID өөр овог/нэртэй хүнд олгогдсон"))
    return found


# ------------------------------------------------------------------ Completeness
def check_completeness(rows):
    found = []
    for n, r in rows:
        for field in REQUIRED:
            if not has_value(r[field]):
                found.append((n, f"C1 {field} дутуу"))
        for field in sorted(OPTIONAL):
            if r[field] and not has_value(r[field]):
                found.append((n, f"C2 {field} орлуулагч утга"))
    return found


# ------------------------------------------------------------------ Validity
def check_validity(rows):
    found = []
    for n, r in rows:
        room = r["room"]
        hire = parse_date(r["hire_date"])
        checks = (
            ("V1", "staff_id", re.fullmatch(r"S[0-9]{5}", r["staff_id"])),
            ("V2", "email", EMAIL.fullmatch(r["email"])),
            ("V3", "ext_phone", re.fullmatch(r"[0-9]{4}", r["ext_phone"])),
            ("V4", "room", bool(re.fullmatch(r"[0-9]{3}", room)) or (
                len(room) == 4 and bool(re.fullmatch(r"[0-9]{3}", room[:3]))
                and room[-1].islower() and cyrillic_letter(room[-1])
            )),
            ("V5", "hire_date", hire is not None),
            ("V7", "updated_at", parse_date(r["updated_at"]) is not None),
        )
        for code, field, valid in checks:
            if has_value(r[field]) and not valid:
                found.append((n, f"{code} {field} формат буруу"))
        if hire is not None and hire > AS_OF:
            found.append((n, "V6 hire_date as-of огнооноос хойш"))
    return found


# ------------------------------------------------------------------ Consistency
def check_consistency(rows):
    found = []
    for n, r in rows:
        for field in ("lastname", "firstname"):
            value = r[field]
            if has_value(value) and not all(
                part and all(map(cyrillic_letter, part)) for part in value.split("-")
            ):
                found.append((n, f"S1 {field} бичиг үсэг эсвэл зай буруу"))
        if has_value(r["job_title"]) and r["job_title"] not in JOB_TITLES:
            found.append((n, "S2 job_title батлагдсан жагсаалтаас гадуур"))
        if has_value(r["education"]) and r["education"] not in EDUCATION:
            found.append((n, "S3 education стандарт бичлэгээс зөрсөн"))
    return found


# ------------------------------------------------------------------ Accuracy
def check_accuracy(rows, units):
    found = []
    for n, r in rows:
        unit_id, unit_name = r["unit_id"], r["unit_name"]
        if not has_value(unit_id):
            continue
        if unit_id not in units:
            found.append((n, "A1 unit_id лавлахад байхгүй"))
        elif has_value(unit_name) and unit_name != units[unit_id]:
            found.append((n, "A2 unit_name лавлахтай зөрсөн"))
    return found


# ------------------------------------------------------------------ Timeliness
def check_timeliness(rows):
    found = []
    for n, r in rows:
        updated = parse_date(r["updated_at"])
        if updated is not None and updated < STALE_BEFORE:
            found.append((n, "T1 updated_at 2024-09-01-ээс өмнө"))
    return found


# ------------------------------------------------------------------ De-identification
def k_anonymity(rows, qi=("unit_id", "job_title", "education")):
    """Хагас таниулагч (qi) хослол нь ГАНЦХАН мөрт таарч буй (k=1) мөрийн дугаарууд."""
    keys = [(n, tuple(r[field] for field in qi)) for n, r in rows]
    counts = Counter(key for _, key in keys)
    return [n for n, key in keys if counts[key] == 1]


def profile(staff_path):
    rows = load(staff_path)
    print(f"ПРОФАЙЛ (нийт {len(rows)} мөр)")
    fields = rows[0][1] if rows else ()
    for field in fields:
        counts = Counter(row[field] for _, row in rows)
        blank = sum(count for value, count in counts.items() if not value.strip())
        print(f"{field}: өвөрмөц={len(counts)}, хоосон={blank}")
        if field in {"unit_id", "unit_name", "job_title", "education"}:
            for value, count in sorted(counts.items()):
                print(f"  {count:3} {value!r}")


# ======================================================== өөрчлөх шаардлагагүй
DIMENSIONS = [
    ("Uniqueness", check_uniqueness), ("Completeness", check_completeness),
    ("Validity", check_validity), ("Consistency", check_consistency),
    ("Accuracy", check_accuracy), ("Timeliness", check_timeliness),
]


def run(staff_path, units_path):
    rows = load(staff_path)
    units = {r["unit_id"]: r["unit_name"] for _, r in load(units_path)}
    total, summary = len(rows), {}
    for dim, fn in DIMENSIONS:
        found = fn(rows, units) if dim == "Accuracy" else fn(rows)
        print(f"\n== {dim} ==")
        for n, why in found:
            print(f"  Мөр {n}: {why}")
        summary[dim] = len({n for n, _ in found})
    print(f"\nДҮГНЭЛТ (нийт {total} мөр)")
    print(f"{'Хэмжүүр':<14}{'Зөрчилтэй мөр':>15}{'Оноо':>9}")
    for dim, _ in DIMENSIONS:
        b = summary[dim]
        score = f"{100 * (total - b) / total:.1f}%" if total else "N/A"
        print(f"{dim:<14}{b:>15}{score:>9}")
    print(f"\nk-anonymity (unit_id, job_title, education): ганц таарах (k=1) мөр — {len(k_anonymity(rows))}")
    return summary


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--profile":
        profile(sys.argv[2])
    elif len(sys.argv) == 3:
        run(sys.argv[1], sys.argv[2])
    else:
        sys.exit("Хэрэглээ: python3 check_staff.py staff.csv units.csv эсвэл --profile staff.csv")
