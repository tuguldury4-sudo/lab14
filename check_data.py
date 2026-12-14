"""Validate a synthetic users CSV and print every issue."""

import argparse
import csv
import re
from pathlib import Path

FIELDS = ("name", "email", "age", "country", "role")
EMAIL = re.compile(r"[^\s@,;<>]+@(?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,}")


def check(path):
    issues = []
    first_email_row = {}
    count = 0
    with open(path, encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        if next(reader, []) != list(FIELDS):
            issues.append((1, "CSV толгой name,email,age,country,role байх ёстой"))
        while True:
            number = reader.line_num + 1
            cells = next(reader, None)
            if cells is None:
                break
            count += 1
            if len(cells) != len(FIELDS):
                issues.append((number, f"Талбарын тоо {len(cells)}, хүлээсэн 5"))
            row = dict(zip(FIELDS, (cell.strip() for cell in cells)))
            for field in FIELDS:
                if not row.get(field):
                    issues.append((number, f"{field} хоосон"))

            email = row.get("email")
            if email:
                if not EMAIL.fullmatch(email):
                    issues.append((number, f"И-мэйлийн формат буруу: {email}"))
                first = first_email_row.setdefault(email.casefold(), number)
                if first != number:
                    issues.append((number, f"И-мэйл давхардсан: {email} (анхны мөр {first})"))

            age = row.get("age")
            if age:
                if not re.fullmatch(r"-?[0-9]+", age):
                    issues.append((number, f"Нас бүхэл тоо байх ёстой: {age}"))
                elif not 0 < int(age) < 120:
                    issues.append((number, f"Нас мужаас гадуур: {age} (0 < age < 120)"))

    if count != 20:
        issues.insert(0, (None, f"Мөрийн тоо {count}, хүлээсэн 20"))
    return count, issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    args = parser.parse_args()
    count, issues = check(args.csv)
    print(f"{args.csv}: {count} өгөгдлийн мөр (толгой мөр = 1)")
    for number, problem in issues:
        print(f"  Мөр {number}: {problem}" if number is not None else f"  {problem}")
    print(f"Нийт асуудал: {len(issues)}")
    return int(bool(issues))


if __name__ == "__main__":
    raise SystemExit(main())
