#!/usr/bin/env python3
"""Check a TC (test-cases) doc for coverage gaps and traceability.

usage: tccheck.py TC_FILE [--req REQ_FILE] [--tests DIR] [--json]

  - finds the REQ through the doc's `links:` (or --req) and reads its AC-n ids
  - prints the AC x category matrix
  - errors: unknown category, duplicate id, empty expected, AC with no case,
            case pointing at an AC the REQ does not have
  - warnings: AC without a happy case, AC without a negative case,
              vague expected results, Automated-in target not found (with --tests)
Exit 1 on errors. Stdlib only.
"""

import argparse
import json
import re
import sys
from pathlib import Path

CATEGORIES = ("HP", "ALT", "VAL", "BV", "EDGE", "RULE", "ERR", "AUTH", "SEC", "STATE",
              "CONC", "DATA", "PERF", "A11Y", "COMPAT", "REG", "MAN")
NEGATIVE = {"VAL", "BV", "RULE", "ERR", "AUTH", "SEC", "STATE"}
ID_RE = re.compile(r"^([A-Z0-9]+)-\d+$")
AC_RE = re.compile(r"\bAC-\d+\b")
VAGUE = re.compile(r"^(works?|ok|success(ful)?|error|fails?|shows? (an )?error|as expected|correct)\.?$", re.I)
MANUAL = "manual"


def frontmatter_links(text: str) -> list[str]:
    match = re.search(r"^links:\s*\[(.*?)\]", text, re.M)
    return [v.strip() for v in match.group(1).split(",")] if match else []


def find_req(tc_path: Path, links: list[str]) -> Path | None:
    req_id = next((link for link in links if link.startswith("REQ-")), None)
    if req_id is None:
        return None
    for parent in tc_path.resolve().parents:
        folder = parent / "requirements"
        if folder.is_dir():
            hits = [p for p in folder.glob(f"{req_id}-*.md") if not p.name.endswith(".vi.md")]
            return hits[0] if hits else None
    return None


def table_rows(text: str, heading: str) -> list[dict[str, str]]:
    section = re.search(rf"^##\s+{heading}\s*$(.*?)(?=^##\s|\Z)", text, re.M | re.S)
    if not section:
        return []
    lines = [ln.strip() for ln in section.group(1).splitlines() if ln.strip().startswith("|")]
    if len(lines) < 2:
        return []
    header = [c.strip() for c in lines[0].strip("|").split("|")]
    rows = []
    for line in lines[2:]:
        cells = [c.strip() for c in line.strip("|").split("|")]
        rows.append(dict(zip(header, cells + [""] * (len(header) - len(cells)), strict=False)))
    return rows


def test_exists(target: str, tests_dir: Path) -> bool:
    file_part, _, rest = target.partition("::")
    candidates = [tests_dir / file_part, tests_dir.parent / file_part, Path(file_part)]
    path = next((p for p in candidates if p.is_file()), None)
    if path is None:
        return False
    names = [n for n in rest.split("::") if n]
    source = path.read_text(encoding="utf-8")
    return all(re.search(rf"\b(def|class|test|it|describe)\b\W*{re.escape(n)}\b", source) or n in source
               for n in names)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("tc")
    parser.add_argument("--req")
    parser.add_argument("--tests")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    tc_path = Path(args.tc)
    text = tc_path.read_text(encoding="utf-8")
    errors: list[str] = []
    warnings: list[str] = []

    req_path = Path(args.req) if args.req else find_req(tc_path, frontmatter_links(text))
    req_acs: list[str] = []
    if req_path and req_path.is_file():
        req_acs = sorted(set(AC_RE.findall(req_path.read_text(encoding="utf-8"))), key=lambda a: int(a[3:]))
    else:
        warnings.append("REQ not found: AC completeness not checked (use --req)")

    rows = table_rows(text, "Cases")
    if not rows:
        errors.append("no rows under '## Cases'")
    seen: set[str] = set()
    matrix: dict[str, dict[str, int]] = {}
    automated = manual = 0
    for row in rows:
        case_id = row.get("ID", "")
        match = ID_RE.match(case_id)
        category = match.group(1) if match else ""
        if not match or category not in CATEGORIES:
            errors.append(f"{case_id or '(empty id)'}: category must be one of {', '.join(CATEGORIES)}")
        if case_id in seen:
            errors.append(f"{case_id}: duplicate id")
        seen.add(case_id)
        expected = row.get("Expected", "")
        if not expected:
            errors.append(f"{case_id}: empty Expected")
        elif VAGUE.match(expected):
            warnings.append(f"{case_id}: vague Expected '{expected}': give status/code/value")
        target = row.get("Automated in", "")
        if not target or target.lower() == MANUAL:
            manual += 1
        else:
            automated += 1
            if args.tests and target not in {"…", "..."} and not test_exists(target, Path(args.tests)):
                warnings.append(f"{case_id}: Automated-in target not found: {target}")
        acs = AC_RE.findall(row.get("AC", "")) or ["(none)"]
        for ac in acs:
            if req_acs and ac != "(none)" and ac not in req_acs:
                errors.append(f"{case_id}: {ac} is not in the REQ")
            matrix.setdefault(ac, {})
            matrix[ac][category] = matrix[ac].get(category, 0) + 1

    for ac in req_acs:
        cats = matrix.get(ac, {})
        if not cats:
            errors.append(f"{ac}: no test case")
            continue
        if "HP" not in cats and "ALT" not in cats:
            warnings.append(f"{ac}: no happy-path (HP) case")
        if not NEGATIVE & set(cats):
            warnings.append(f"{ac}: no negative case (VAL/BV/RULE/ERR/AUTH/SEC/STATE)")

    used = [c for c in CATEGORIES if any(c in cats for cats in matrix.values())]
    total = automated + manual
    if args.json:
        print(json.dumps({"errors": errors, "warnings": warnings, "matrix": matrix,
                          "automated": automated, "manual": manual}, indent=2))
    else:
        print("| AC | " + " | ".join(used) + " | total |")
        print("|" + "---|" * (len(used) + 2))
        for ac in sorted(matrix, key=lambda a: (not a.startswith("AC-"), int(a[3:]) if a[3:].isdigit() else 0)):
            cells = [str(matrix[ac].get(c, "")) for c in used]
            print(f"| {ac} | " + " | ".join(cells) + f" | {sum(matrix[ac].values())} |")
        share = f"{automated * 100 // total}%" if total else "n/a"
        print(f"\n{len(rows)} cases, {automated} automated ({share}), {manual} manual; "
              f"{len(req_acs)} ACs in REQ")
        for line in errors:
            print(f"ERROR  {line}")
        for line in warnings:
            print(f"WARN   {line}")
        print(f"{len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
