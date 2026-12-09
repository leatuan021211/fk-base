"""CI workflow (TASK-015): the rules below keep .github/workflows/ci.yml safe and in step with the Makefile."""

import re
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
WORKFLOW = ROOT / ".github" / "workflows" / "ci.yml"
MAKEFILE = ROOT / "Makefile"
PINNED = re.compile(r"^\s*(?:-\s*)?uses:\s*[\w.-]+/[\w./-]+@[0-9a-f]{40} # v\d+\.\d+\.\d+\s*$")
MAKE_CALL = re.compile(r"\bmake ([a-z][a-z0-9-]*)")


def make_targets(makefile: str) -> set[str]:
    return set(re.findall(r"^([a-z][a-z0-9-]*):", makefile, re.M))


def check_gates(makefile: str) -> set[str]:
    """The prerequisites of `make check`: every one must run in some CI job."""
    line = re.search(r"^check:([^#\n]*)", makefile, re.M)
    assert line, "Makefile has no check target"
    return set(line[1].split())


def problems(text: str, makefile: str) -> list[str]:
    found: list[str] = []
    workflow = yaml.safe_load(text)
    triggers = workflow.get("on", workflow.get(True))  # PyYAML reads a bare `on` key as True
    if set(triggers["pull_request"]["branches"]) < {"develop", "main"}:
        found.append("pull requests into develop and main must trigger CI")
    if workflow.get("permissions") != {"contents": "read"}:
        found.append("top-level permissions must be exactly contents: read")
    for line in text.splitlines():
        if re.match(r"^\s*(?:-\s*)?uses:", line) and not PINNED.match(line):
            found.append(f"action not pinned to a full commit SHA with a version comment: {line.strip()}")
    targets = make_targets(makefile)
    called: set[str] = set()
    for name, job in workflow["jobs"].items():
        if "permissions" in job:
            found.append(f"job {name} widens permissions")
        if "timeout-minutes" not in job:
            found.append(f"job {name} has no timeout-minutes")
        for step in job.get("steps", []):
            run = step.get("run", "")
            if "${{" in run:
                found.append(f"job {name} interpolates an expression into a script; pass it through env")
            for target in MAKE_CALL.findall(run):
                called.add(target)
                if target not in targets:
                    found.append(f"job {name} calls unknown make target {target}")
    for gate in sorted(check_gates(makefile) - called):
        found.append(f"make check runs {gate} but no CI job does")
    for gate in ("e2e", "smoke"):
        if gate not in called:
            found.append(f"no CI job runs make {gate}")
    return found


@pytest.fixture(scope="module")
def workflow_text() -> str:
    return WORKFLOW.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def makefile() -> str:
    return MAKEFILE.read_text(encoding="utf-8")


class TestCiWorkflow:
    def test_should_have_no_problems_when_workflow_is_checked(self, workflow_text: str, makefile: str) -> None:
        assert problems(workflow_text, makefile) == []

    @pytest.mark.parametrize(
        ("old", "new", "problem"),
        [
            ("@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1", "@v7", "not pinned to a full commit SHA"),
            ("run: make check-compose", "run: make check-composer", "unknown make target check-composer"),
            ("run: make check-kit", "run: echo skipped", "make check runs check-kit but no CI job does"),
            ("run: make smoke", "run: echo skipped", "no CI job runs make smoke"),
            ("permissions:\n  contents: read", "permissions: write-all", "contents: read"),
            ('"$HEAD_REF"', '"${{ github.head_ref }}"', "interpolates an expression"),
            (
                "(D1)\n    runs-on: ubuntu-24.04\n    timeout-minutes: 5\n",
                "(D1)\n    runs-on: ubuntu-24.04\n",
                "compose has no timeout",
            ),
        ],
    )
    def test_should_report_problem_when_workflow_breaks_a_rule(
        self, workflow_text: str, makefile: str, old: str, new: str, problem: str
    ) -> None:
        assert workflow_text.count(old) >= 1, f"fixture text not found: {old!r}"
        broken = workflow_text.replace(old, new, 1)
        assert any(problem in p for p in problems(broken, makefile)), problems(broken, makefile)

    def test_should_check_out_without_persisting_the_token_when_any_job_checks_out(self, workflow_text: str) -> None:
        for job in yaml.safe_load(workflow_text)["jobs"].values():
            for step in job["steps"]:
                if step.get("uses", "").startswith("actions/checkout@"):
                    assert step["with"]["persist-credentials"] is False
