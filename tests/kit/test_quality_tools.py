"""Quality and test-design scripts: pyguard, boundaries, tccheck, dupes, hotspots."""

import json
import shutil
from pathlib import Path

import pytest

from conftest import BACKEND, SKILLS, Runner, write_twins

LOOP = (
    "def f(a):\n    total = 0\n    for i in range(a):\n        if i % 2:\n            total += i\n"
    "        else:\n            total -= i\n    return total\n"
)


@pytest.fixture(scope="module")
def backend_copy(tmp_path_factory: pytest.TempPathFactory) -> Path:
    target = tmp_path_factory.mktemp("be")
    for folder in ("src", "tests"):
        shutil.copytree(BACKEND / folder, target / folder, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy(BACKEND / "pyproject.toml", target / "pyproject.toml")
    return target


class TestPyguard:
    def test_should_report_nothing_when_backend_follows_the_rules(self, run: Runner, backend_copy: Path) -> None:
        result = run("fk-py-quality", "pyguard.py", str(backend_copy), expect=0)
        assert "0 finding(s)" in result.stdout

    @pytest.mark.parametrize(
        ("rel", "append", "rule"),
        [
            ("src/app/api/pagination.py", "\n\ndef helper(x: int) -> int:\n    return x * 37\n", "MAGIC001"),
            (
                "tests/unit/core/test_core.py",
                "\n\nclass TestThing:\n    def test_it_works(self) -> None:\n        assert True\n",
                "TEST001",
            ),
        ],
    )
    def test_should_report_rule_when_code_breaks_it(
        self, run: Runner, backend_copy: Path, tmp_path: Path, rel: str, append: str, rule: str
    ) -> None:
        project = tmp_path / "p"
        shutil.copytree(backend_copy, project)
        with (project / rel).open("a", encoding="utf-8") as handle:
            handle.write(append)
        result = run("fk-py-quality", "pyguard.py", str(project), "--json", expect=1)
        assert rule in {f["rule"] for f in json.loads(result.stdout)}


class TestGatesWithNothingToCheck:
    """A gate run from the wrong folder must not look like a pass."""

    @pytest.mark.parametrize(
        ("skill", "name", "arguments"),
        [
            ("fk-py-quality", "pyguard.py", ["."]),
            ("fk-next-security", "nextguard.py", ["."]),
            ("fk-anti-slop", "slopscan.py", ["."]),
            ("fk-anti-slop", "slopscan.py", ["missing/"]),
            ("fk-sec-scan", "secscan.py", ["scan", "missing", "--engines", "secrets,python"]),
        ],
    )
    def test_should_exit_with_an_error_when_no_file_was_checked(
        self, run: Runner, tmp_path: Path, skill: str, name: str, arguments: list[str]
    ) -> None:
        result = run(skill, name, *arguments, cwd=tmp_path, expect=2)
        assert "nothing was checked" in result.stderr


class TestBoundaries:
    def test_should_emit_both_sides_of_each_limit_when_string_has_a_range(self, run: Runner) -> None:
        out = run("fk-test-design", "boundaries.py", "name:str[1..120]", expect=0).stdout
        assert '"x" × 0 | reject TEXT_TOO_SHORT' in out
        assert '"x" × 1 | accept' in out and '"x" × 120 | accept' in out
        assert '"x" × 121 | reject TEXT_TOO_LONG' in out

    def test_should_accept_omission_when_field_is_optional(self, run: Runner) -> None:
        out = run("fk-test-design", "boundaries.py", "age:int[0..150]?", expect=0).stdout
        assert "(omitted) | accept, default applied" in out
        assert "-1" in out and "151" in out

    def test_should_fail_when_spec_is_malformed(self, run: Runner) -> None:
        result = run("fk-test-design", "boundaries.py", "name:str[9..1]")
        assert result.returncode != 0


class TestTccheck:
    @staticmethod
    def write_docs(specs: Path, acs: int) -> Path:
        criteria = "\n".join(f"- **AC-{n}** Given x, when y, then z." for n in range(1, acs + 1))
        write_twins(
            specs,
            "requirements/REQ-001-products.md",
            "---\nid: REQ-001\ntype: requirement\ntitle: Products\nstatus: approved\nversion: 1\n"
            f"updated: 2026-12-09\nlang: en\nlinks: []\n---\n\n## Acceptance criteria\n{criteria}\n",
        )
        template = (SKILLS / "fk-test-design" / "template.md").read_text(encoding="utf-8")
        return write_twins(specs, "quality/TC-001-products.md", template.replace("YYYY-MM-DD", "2026-12-09"))

    def test_should_pass_when_every_ac_has_cases(self, run: Runner, specs: Path) -> None:
        tc = self.write_docs(specs, acs=1)
        out = run("fk-test-design", "tccheck.py", str(tc), expect=0).stdout
        assert "| AC-1 |" in out

    def test_should_report_error_when_an_ac_has_no_case(self, run: Runner, specs: Path) -> None:
        tc = self.write_docs(specs, acs=2)
        out = run("fk-test-design", "tccheck.py", str(tc), expect=1).stdout
        assert "AC-2: no test case" in out


class TestImproveAudit:
    def test_should_group_clones_when_two_files_share_a_block(self, run: Runner, tmp_path: Path) -> None:
        (tmp_path / "a.py").write_text(LOOP, encoding="utf-8")
        (tmp_path / "b.py").write_text(LOOP, encoding="utf-8")
        (tmp_path / "c.py").write_text("x = 1\n", encoding="utf-8")
        out = run("fk-improve-audit", "dupes.py", str(tmp_path), "--min-lines", "5", expect=0).stdout
        assert "1 clone group(s)" in out and "a.py:1-8" in out and "b.py:1-8" in out

    def test_should_rank_by_complexity_when_folder_has_no_git_history(self, run: Runner, tmp_path: Path) -> None:
        (tmp_path / "complex.py").write_text(LOOP * 3, encoding="utf-8")
        (tmp_path / "simple.py").write_text("x = 1\n", encoding="utf-8")
        out = run("fk-improve-audit", "hotspots.py", str(tmp_path), expect=0).stdout
        assert "NO usable git history" in out
        assert out.index("complex.py") < out.index("simple.py")
