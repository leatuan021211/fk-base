#!/usr/bin/env python3
"""Change-request register: every proposed change to agreed scope, design or behaviour, and
the user's decision (accepted / rejected / deferred / withdrawn), kept in EN and VI twins.
Rows are never deleted: a rejected change stays as the record of why not.

usage:
  cr.py add --title T --title-vi T --why W --why-vi W --source SRC --affects IDS [--specs DIR]
  cr.py decide CR-001 accepted|rejected|deferred|withdrawn --by WHO [--reason R --reason-vi R]
  cr.py implemented CR-001 --docs "UI-001 v3, WF-001 v2"
  cr.py list [--status S]
  cr.py check

  SRC: user | analysis | design | implementation | review | qa | ops
  IDS: comma-separated doc IDs the change touches (REQ-001,UI-002) or "-"
Files: specs/change-requests.md and specs/change-requests.vi.md. Stdlib only.
"""

import argparse
import datetime
import re
import sys
from pathlib import Path

FILE_EN, FILE_VI = "change-requests.md", "change-requests.vi.md"
SOURCES = ("user", "analysis", "design", "implementation", "review", "qa", "ops")
DECISIONS = ("accepted", "rejected", "deferred", "withdrawn")
STATUSES = ("proposed", *DECISIONS, "implemented")
NEEDS_REASON = {"rejected", "deferred", "withdrawn"}
ID_RE = re.compile(r"^CR-(\d{3,})$")
COLUMNS = ("id", "raised", "source", "affects", "change", "why", "status", "decided", "by", "reason")
HEADERS = {
    "en": ("# Change requests\n\nEvery proposed change to agreed scope, design or behaviour, and the decision. "
           "Rows are never deleted. Managed by `cr.py`; only the user decides.\n\n"
           "| ID | Raised | Source | Affects | Change | Why requested | Status | Decided | By | Decision reason |\n"
           "|---|---|---|---|---|---|---|---|---|---|\n"),
    "vi": ("# Yêu cầu thay đổi\n\nMọi đề xuất thay đổi phạm vi, thiết kế hay hành vi đã thống nhất, cùng quyết định. "
           "Không bao giờ xoá dòng. Quản lý bằng `cr.py`; chỉ người dùng quyết định.\n\n"
           "| ID | Ngày đề xuất | Nguồn | Ảnh hưởng | Thay đổi | Lý do đề xuất | Trạng thái | Ngày quyết định | Người quyết định | Lý do quyết định |\n"
           "|---|---|---|---|---|---|---|---|---|---|\n"),
}


def today() -> str:
    return datetime.date.today().isoformat()


def clean(text: str) -> str:
    return text.replace("|", "/").replace("\n", " ").strip()


def find_specs(start: str | None) -> Path:
    if start:
        return Path(start)
    for folder in (Path.cwd(), *Path.cwd().parents):
        if (folder / "specs").is_dir():
            return folder / "specs"
    sys.exit("specs/ not found (run fk-workspace init.sh, or pass --specs)")


def read(path: Path, lang: str) -> list[dict[str, str]]:
    if not path.exists():
        path.write_text(HEADERS[lang], encoding="utf-8")
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("| CR-") and len(cells) == len(COLUMNS):
            rows.append(dict(zip(COLUMNS, cells, strict=True)))
    return rows


def write(path: Path, lang: str, rows: list[dict[str, str]]) -> None:
    body = "".join("| " + " | ".join(row[c] for c in COLUMNS) + " |\n" for row in rows)
    path.write_text(HEADERS[lang] + body, encoding="utf-8")


def problems(en: list[dict[str, str]], vi: list[dict[str, str]]) -> list[str]:
    found = []
    ids = [r["id"] for r in en]
    if len(ids) != len(set(ids)):
        found.append("duplicate CR ids in the EN register")
    if ids != [r["id"] for r in vi]:
        found.append("EN and VI registers list different CR ids (or order)")
    for row in en:
        if not ID_RE.match(row["id"]):
            found.append(f"{row['id']}: bad id")
        if row["status"] not in STATUSES:
            found.append(f"{row['id']}: status '{row['status']}' not in {STATUSES}")
        if row["source"] not in SOURCES:
            found.append(f"{row['id']}: source '{row['source']}' not in {SOURCES}")
        if row["status"] in NEEDS_REASON and row["reason"] in {"", "-"}:
            found.append(f"{row['id']}: {row['status']} needs a decision reason")
        if row["status"] != "proposed" and row["by"] in {"", "-"}:
            found.append(f"{row['id']}: decided without 'By'")
    for en_row, vi_row in zip(en, vi, strict=False):
        if (en_row["id"], en_row["status"]) != (vi_row["id"], vi_row["status"]):
            found.append(f"{en_row['id']}: VI status '{vi_row['status']}' differs from EN '{en_row['status']}'")
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--specs")
    sub = parser.add_subparsers(dest="command", required=True)
    add = sub.add_parser("add")
    for name in ("--title", "--title-vi", "--why", "--why-vi", "--affects"):
        add.add_argument(name, required=True)
    add.add_argument("--source", required=True, choices=SOURCES)
    decide = sub.add_parser("decide")
    decide.add_argument("id")
    decide.add_argument("decision", choices=DECISIONS)
    decide.add_argument("--by", required=True)
    decide.add_argument("--reason", default="-")
    decide.add_argument("--reason-vi", default="-")
    done = sub.add_parser("implemented")
    done.add_argument("id")
    done.add_argument("--docs", required=True)
    listing = sub.add_parser("list")
    listing.add_argument("--status", choices=STATUSES)
    sub.add_parser("check")
    args = parser.parse_args()

    specs = find_specs(args.specs)
    path_en, path_vi = specs / FILE_EN, specs / FILE_VI
    en, vi = read(path_en, "en"), read(path_vi, "vi")

    if args.command == "add":
        number = max((int(ID_RE.match(r["id"]).group(1)) for r in en if ID_RE.match(r["id"])), default=0) + 1
        base = {"id": f"CR-{number:03d}", "raised": today(), "source": args.source, "affects": clean(args.affects),
                "status": "proposed", "decided": "-", "by": "-"}
        en.append({**base, "change": clean(args.title), "why": clean(args.why), "reason": "-"})
        vi.append({**base, "change": clean(args.title_vi), "why": clean(args.why_vi), "reason": "-"})
        print(f"{base['id']} proposed: ask the user to accept, reject or defer it")
    elif args.command in {"decide", "implemented"}:
        rows = {r["id"]: (r, v) for r, v in zip(en, vi, strict=False)}
        if args.id not in rows:
            sys.exit(f"{args.id} not found")
        row_en, row_vi = rows[args.id]
        if args.command == "decide":
            if args.decision in NEEDS_REASON and args.reason == "-":
                sys.exit(f"{args.decision} needs --reason and --reason-vi")
            for row, reason in ((row_en, args.reason), (row_vi, args.reason_vi)):
                row.update(status=args.decision, decided=today(), by=clean(args.by), reason=clean(reason))
        else:
            if row_en["status"] != "accepted":
                sys.exit(f"{args.id} is {row_en['status']}: only accepted changes can be implemented")
            for row in (row_en, row_vi):
                row.update(status="implemented", affects=clean(f"{row['affects']} → {args.docs}"))
        print(f"{args.id} {row_en['status']}")
    elif args.command == "list":
        for row in en:
            if not args.status or row["status"] == args.status:
                print(f"{row['id']}  {row['status']:<11} {row['affects']:<20} {row['change']}")
        return 0
    else:
        found = problems(en, vi)
        for line in found:
            print(f"ERROR  {line}")
        counts = {s: sum(r["status"] == s for r in en) for s in STATUSES}
        print(", ".join(f"{k}:{v}" for k, v in counts.items() if v) or "no change requests")
        return 1 if found else 0

    found = problems(en, vi)
    if found:
        sys.exit("refusing to write: " + "; ".join(found))
    write(path_en, "en", en)
    write(path_vi, "vi", vi)
    return 0


if __name__ == "__main__":
    sys.exit(main())
