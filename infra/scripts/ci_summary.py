#!/usr/bin/env python3
"""Test counts and coverage as Markdown for the GitHub job summary (TASK-016).

    ci_summary.py reports/backend-unit.xml reports/frontend-unit.xml >> "$GITHUB_STEP_SUMMARY"
    ci_summary.py --coverage frontend/coverage/coverage-summary.json >> "$GITHUB_STEP_SUMMARY"

Reads JUnit XML from pytest, vitest and Playwright, and the json-summary coverage report
from vitest. A report that does not exist is listed as such (the step that writes it may
have failed earlier); a file that is not JUnit XML exits 2.
"""

import argparse
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

COUNTS = ("tests", "failures", "errors", "skipped")
COVERAGE_KINDS = ("lines", "branches", "functions", "statements")


def junit_counts(path: Path) -> dict[str, float]:
    root = ET.parse(path).getroot()
    suites = [root] if root.tag == "testsuite" else root.findall("testsuite")
    if root.tag not in ("testsuite", "testsuites"):
        raise ValueError(f"root element is <{root.tag}>, not <testsuites>")
    totals = {key: 0.0 for key in (*COUNTS, "time")}
    for suite in suites:
        for key in totals:
            totals[key] += float(suite.get(key) or 0)
    if root.tag == "testsuites" and root.get("time"):  # vitest puts the wall time on the root
        totals["time"] = float(root.get("time") or 0)
    return totals


def tests_table(paths: list[Path]) -> list[str]:
    lines = ["### Tests", "", "| Report | Tests | Passed | Failed | Skipped | Time |", "|---|---|---|---|---|---|"]
    for path in paths:
        if not path.exists():
            lines.append(f"| {path.stem} | no report | | | | |")
            continue
        c = junit_counts(path)
        failed = int(c["failures"] + c["errors"])
        passed = int(c["tests"]) - failed - int(c["skipped"])
        lines.append(
            f"| {path.stem} | {int(c['tests'])} | {passed} | {failed} | {int(c['skipped'])} | {c['time']:.1f} s |"
        )
    return lines


def coverage_table(path: Path) -> list[str]:
    total = json.loads(path.read_text(encoding="utf-8"))["total"]
    cells = " | ".join(f"{float(total[kind]['pct']):.1f}%" for kind in COVERAGE_KINDS)
    header = " | ".join(kind.capitalize() for kind in COVERAGE_KINDS)
    return ["### Coverage", "", f"| {header} |", "|---|---|---|---|", f"| {cells} |"]


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("reports", nargs="*", type=Path, help="JUnit XML files")
    parser.add_argument("--coverage", type=Path, help="vitest coverage-summary.json")
    args = parser.parse_args(argv)
    out: list[str] = []
    try:
        if args.reports:
            out += tests_table(args.reports)
        if args.coverage and args.coverage.exists():
            out += ["", *coverage_table(args.coverage)]
    except (ET.ParseError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"ci_summary: cannot read {exc.__class__.__name__}: {exc} ({' '.join(map(str, argv))})", file=sys.stderr)
        return 2
    print("\n".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
