"""infra/scripts/ci_summary.py (TASK-016): test counts and coverage as Markdown for the GitHub job summary."""

import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / "infra" / "scripts" / "ci_summary.py"

PYTEST_XML = """<?xml version="1.0" encoding="utf-8"?>
<testsuites name="pytest tests"><testsuite name="pytest" errors="1" failures="2" skipped="3" tests="20" time="1.5"/>
</testsuites>"""
VITEST_XML = """<?xml version="1.0" encoding="UTF-8" ?>
<testsuites name="vitest tests" tests="7" failures="0" errors="0" time="0.9">
  <testsuite name="a.test.ts" tests="4" failures="0" errors="0" skipped="1" time="0.4"/>
  <testsuite name="b.test.ts" tests="3" failures="0" errors="0" skipped="0" time="0.5"/>
</testsuites>"""
COVERAGE_JSON = (
    '{"total": {"lines": {"pct": 100}, "branches": {"pct": 99.13}, "functions": {"pct": 100},'
    ' "statements": {"pct": 98.5}}}'
)


def summary(*args: str | Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-I", str(SCRIPT), *map(str, args)], capture_output=True, text=True, check=False
    )


@pytest.fixture
def reports(tmp_path: Path) -> Path:
    (tmp_path / "backend-unit.xml").write_text(PYTEST_XML, encoding="utf-8")
    (tmp_path / "frontend-unit.xml").write_text(VITEST_XML, encoding="utf-8")
    (tmp_path / "coverage-summary.json").write_text(COVERAGE_JSON, encoding="utf-8")
    return tmp_path


class TestCiSummary:
    def test_should_count_tests_per_report_when_given_pytest_and_vitest_junit(self, reports: Path) -> None:
        out = summary(reports / "backend-unit.xml", reports / "frontend-unit.xml").stdout
        assert "| backend-unit | 20 | 14 | 3 | 3 | 1.5 s |" in out, out
        assert "| frontend-unit | 7 | 6 | 0 | 1 | 0.9 s |" in out, out

    def test_should_render_coverage_table_when_coverage_json_is_given(self, reports: Path) -> None:
        out = summary("--coverage", reports / "coverage-summary.json").stdout
        assert "| 100.0% | 99.1% | 100.0% | 98.5% |" in out, out

    def test_should_note_missing_report_when_file_does_not_exist(self, tmp_path: Path) -> None:
        result = summary(tmp_path / "e2e.xml")
        assert result.returncode == 0
        assert "| e2e | no report |" in result.stdout

    def test_should_exit_nonzero_when_report_is_not_junit(self, tmp_path: Path) -> None:
        bad = tmp_path / "bad.xml"
        bad.write_text("not xml", encoding="utf-8")
        result = summary(bad)
        assert result.returncode == 2 and "bad.xml" in result.stderr
