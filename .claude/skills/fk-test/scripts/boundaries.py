#!/usr/bin/env python3
"""Generate equivalence-partition and boundary-value test rows from compact field specs.

usage: boundaries.py SPEC [SPEC ...] [--three] [--start N] [--format md|csv]

SPEC = name:type[args] with optional suffixes:  ?  optional (may be omitted)
                                                 ~  nullable (null accepted)
  str[min..max]            length in characters (after trim)
  int[min..max]            integer range
  decimal[min..max]        precision taken from the bounds (0.01..9999.99 -> 2 places)
  date[YYYY-MM-DD..YYYY-MM-DD]
  list[min..max]           item count
  enum[a,b,c]
  email | uuid | bool | url

Codes are the fk-backend/errors defaults (FIELD_REQUIRED, TEXT_TOO_LONG, ...); rename them to
the project's codes when it uses others. Rows are a starting point: add RULE, AUTH,
STATE, CONC and ERR cases by hand. Stdlib only.
"""

import argparse
import csv
import re
import sys
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation

SPEC_RE = re.compile(r"^(?P<name>[A-Za-z_][\w.]*):(?P<kind>[a-z]+)(\[(?P<args>[^\]]*)\])?(?P<flags>[?~]*)$")
RANGE_SEP = ".."
ACCEPT = "accept"
UNICODE_SAMPLE = "Tiếng Việt ✓"


@dataclass(frozen=True)
class Row:
    category: str
    field: str
    value: str
    expected: str
    technique: str


def reject(code: str) -> str:
    return f"reject {code}"


def bounds(args: str) -> tuple[str, str]:
    low, _, high = args.partition(RANGE_SEP)
    if not low or not high:
        sys.exit(f"range '{args}' must be MIN..MAX")
    low, high = low.strip(), high.strip()
    try:
        inverted = Decimal(low) > Decimal(high)
    except InvalidOperation:  # ISO dates compare correctly as text
        inverted = low > high
    if inverted:
        sys.exit(f"range '{args}': MIN is greater than MAX")
    return low, high


def bva(low: int, high: int, three: bool) -> list[tuple[int, bool]]:
    points = [(low - 1, False), (low, True), (high, True), (high + 1, False)]
    if three:
        points += [(low + 1, True), (high - 1, True)]
    return sorted(set(points))


def text_rows(name: str, args: str, three: bool) -> list[Row]:
    low, high = (int(v) for v in bounds(args))
    rows = []
    for length, ok in bva(low, high, three):
        if length < 0:
            continue
        code = "TEXT_TOO_SHORT" if length < low else "TEXT_TOO_LONG"
        rows.append(Row("BV", name, f'"x" × {length}', ACCEPT if ok else reject(code), "BVA"))
    rows += [
        Row("VAL", name, "123 (number)", reject("NOT_A_STRING"), "EP"),
        Row("EDGE", name, '"  padded  "', f"{ACCEPT}, stored trimmed", "error guessing"),
        Row("EDGE", name, f'"{UNICODE_SAMPLE}"', f"{ACCEPT}, stored unchanged", "error guessing"),
    ]
    if low > 0:
        rows.append(Row("BV", name, '"   " (spaces only)', reject("TEXT_TOO_SHORT"), "BVA"))
    return rows


def number_rows(name: str, args: str, three: bool, decimal: bool) -> list[Row]:
    low_s, high_s = bounds(args)
    places = max(len(v.partition(".")[2]) for v in (low_s, high_s)) if decimal else 0
    step = Decimal(1).scaleb(-places)
    low, high = Decimal(low_s), Decimal(high_s)
    span = int((high - low) / step)
    rows = []
    for offset, ok in bva(0, span, three):
        value = low + offset * step
        code = "NUMBER_BELOW_MINIMUM" if value < low else "NUMBER_ABOVE_MAXIMUM"
        rows.append(Row("BV", name, str(value), ACCEPT if ok else reject(code), "BVA"))
    type_code = "NOT_A_DECIMAL" if decimal else "NOT_AN_INTEGER"
    rows.append(Row("VAL", name, '"abc"', reject(type_code), "EP"))
    if decimal:
        rows.append(Row("VAL", name, f"{low}{'0' * places}1", reject("DECIMAL_TOO_MANY_PLACES"), "EP"))
    else:
        rows.append(Row("VAL", name, f"{low}.5", reject(type_code), "EP"))
    return rows


def date_rows(name: str, args: str, three: bool) -> list[Row]:
    first, last = (date.fromisoformat(v) for v in bounds(args))
    span = (last - first).days
    rows = []
    for offset, ok in bva(0, span, three):
        rows.append(Row("BV", name, (first + timedelta(days=offset)).isoformat(),
                        ACCEPT if ok else reject("RULE: out of range (project code)"), "BVA"))
    rows += [
        Row("VAL", name, '"2026-02-30"', reject("NOT_A_DATE"), "EP"),
        Row("VAL", name, '"30/12/2026"', reject("NOT_A_DATE"), "EP"),
    ]
    leap = next((date(y, 2, 29) for y in range(first.year, last.year + 1)
                 if y % 4 == 0 and (y % 100 or y % 400 == 0) and first <= date(y, 2, 29) <= last), None)
    if leap:
        rows.append(Row("EDGE", name, leap.isoformat(), ACCEPT, "error guessing"))
    return rows


def list_rows(name: str, args: str, three: bool) -> list[Row]:
    low, high = (int(v) for v in bounds(args))
    rows = []
    for count, ok in bva(low, high, three):
        if count < 0:
            continue
        code = "LIST_TOO_SHORT" if count < low else "LIST_TOO_LONG"
        rows.append(Row("BV", name, f"{count} item(s)", ACCEPT if ok else reject(code), "BVA"))
    rows += [
        Row("VAL", name, '"not-a-list"', reject("NOT_A_LIST"), "EP"),
        Row("EDGE", name, "duplicate items", "TBD(accept, dedupe or reject?)", "error guessing"),
    ]
    return rows


def enum_rows(name: str, args: str) -> list[Row]:
    values = [v.strip() for v in args.split(",") if v.strip()]
    rows = [Row("ALT", name, f'"{v}"', ACCEPT, "EP") for v in values]
    rows += [
        Row("VAL", name, '"unknown"', reject("INVALID_CHOICE"), "EP"),
        Row("VAL", name, f'"{values[0].upper()}"' if values else '"X"',
            "TBD(case-sensitive? default reject INVALID_CHOICE)", "error guessing"),
    ]
    return rows


SIMPLE: dict[str, list[tuple[str, str, str]]] = {
    "email": [("HP", '"an@example.com"', ACCEPT), ("VAL", '"no-at-sign"', reject("INVALID_VALUE")),
              ("VAL", '"a@"', reject("INVALID_VALUE")),
              ("EDGE", '"An@Example.COM"', "TBD(normalised to lower case?)")],
    "uuid": [("HP", "a random uuid4", ACCEPT), ("VAL", '"not-a-uuid"', reject("NOT_A_UUID")),
             ("EDGE", "well-formed uuid that does not exist", "reject <ENTITY>_NOT_FOUND (ERR)")],
    "bool": [("HP", "true", ACCEPT), ("ALT", "false", ACCEPT), ("VAL", '"maybe"', reject("NOT_A_BOOLEAN"))],
    "url": [("HP", '"https://example.com/a"', ACCEPT), ("VAL", '"not a url"', reject("NOT_A_URL")),
            ("SEC", '"http://169.254.169.254/" (internal address)', "reject (SSRF guard), if the URL is fetched")],
}


def rows_for(spec: str, three: bool) -> list[Row]:
    match = SPEC_RE.match(spec)
    if not match:
        sys.exit(f"cannot parse spec '{spec}' (see --help)")
    name, kind, args, flags = match["name"], match["kind"], match["args"] or "", match["flags"]
    builders = {
        "str": lambda: text_rows(name, args, three),
        "int": lambda: number_rows(name, args, three, decimal=False),
        "decimal": lambda: number_rows(name, args, three, decimal=True),
        "date": lambda: date_rows(name, args, three),
        "list": lambda: list_rows(name, args, three),
        "enum": lambda: enum_rows(name, args),
    }
    if kind in builders:
        rows = builders[kind]()
    elif kind in SIMPLE:
        rows = [Row(cat, name, value, expected, "EP") for cat, value, expected in SIMPLE[kind]]
    else:
        sys.exit(f"unknown type '{kind}' in '{spec}'")
    rows.append(Row("ALT" if "?" in flags else "VAL", name, "(omitted)",
                    "accept, default applied" if "?" in flags else reject("FIELD_REQUIRED"), "EP"))
    rows.append(Row("ALT" if "~" in flags else "VAL", name, "null",
                    ACCEPT if "~" in flags else reject("FIELD_NOT_NULLABLE"), "EP"))
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("specs", nargs="+")
    parser.add_argument("--three", action="store_true", help="3-value boundary analysis")
    parser.add_argument("--start", type=int, default=1, help="first number per category")
    parser.add_argument("--format", choices=("md", "csv"), default="md")
    args = parser.parse_args()

    counters: dict[str, int] = {}
    table = []
    for spec in args.specs:
        for row in rows_for(spec, args.three):
            counters[row.category] = counters.get(row.category, args.start - 1) + 1
            table.append((f"{row.category}-{counters[row.category]:02d}", row))

    header = ["ID", "Field", "Input", "Expected", "Technique"]
    if args.format == "csv":
        writer = csv.writer(sys.stdout)
        writer.writerow(header)
        writer.writerows([case_id, r.field, r.value, r.expected, r.technique] for case_id, r in table)
    else:
        print("| " + " | ".join(header) + " |")
        print("|" + "---|" * len(header))
        for case_id, r in table:
            print(f"| {case_id} | {r.field} | {r.value} | {r.expected} | {r.technique} |")
        summary = ", ".join(f"{k}:{v - args.start + 1}" for k, v in sorted(counters.items()))
        print(f"\n{len(table)} rows ({summary}). Add RULE/AUTH/STATE/CONC/ERR cases from the spec.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
