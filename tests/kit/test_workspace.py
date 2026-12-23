"""fk-workspace: init.sh skeleton and check.py validation (types, twins, CR register, TM/SEC docs)."""

from pathlib import Path

import pytest

from conftest import Runner, write_twins

TODAY = "2026-12-09"


def doc(doc_id: str, doc_type: str, *, status: str = "draft", links: str = "[]", body: str = "") -> str:
    return (
        f"---\nid: {doc_id}\ntype: {doc_type}\ntitle: {doc_id} title\nstatus: {status}\nversion: 1\n"
        f"updated: {TODAY}\nlang: en\nlinks: {links}\n---\n\n# {doc_id} title\n\n{body}\n"
    )


REQ = doc("REQ-001", "requirement", body="## Acceptance criteria\n- **AC-1** Given x, when y, then z.\n")
SEC_WITH_OPEN_HIGH = doc(
    "SEC-001",
    "security-audit",
    status="approved",
    links="[REQ-001]",
    body="## Scope\nAPI\n\n## Findings\n| ID | Severity | Title | Status |\n|---|---|---|---|\n"
    "| F-01 | high | BOLA on update | open |\n\n## Verdict\nfail\n",
)


def task(
    *, status: str, state: str, dod: str = "- [x] Gates green", evidence: str | None = "- `make check` → exit 0"
) -> str:
    body = f"## Definition of done\n{dod}\n"
    if evidence is not None:
        body += f"\n## Evidence\n{evidence}\n"
    return (
        f"---\nid: TASK-001\ntype: task\ntitle: Task\nstatus: {status}\nversion: 1\nupdated: {TODAY}\nlang: en\n"
        f"links: []\nstate: {state}\nowner: planner\nestimate: S\ndepends_on: []\n---\n\n# TASK-001 Task\n\n{body}"
    )


def check(run: Runner, specs: Path, *flags: str) -> tuple[int, str]:
    result = run("fk-workspace", "check.py", str(specs), *flags)
    return result.returncode, result.stdout + result.stderr


class TestInit:
    def test_should_create_skeleton_with_no_errors_when_project_has_no_specs(self, run: Runner, specs: Path) -> None:
        for name in ("README.md", "CHANGELOG.vi.md", "glossary.md", "change-requests.md", "change-requests.vi.md"):
            assert (specs / name).exists(), name
        assert (specs / "design" / "security").is_dir()
        code, out = check(run, specs)
        assert code == 0, out
        assert "0 error(s)" in out

    def test_should_change_nothing_when_specs_already_exists(self, run: Runner, specs: Path) -> None:
        marker = specs / "README.md"
        marker.write_text("kept", encoding="utf-8")
        result = run("fk-workspace", "init.sh", str(specs.parent), expect=0)
        assert "nothing changed" in result.stdout
        assert marker.read_text(encoding="utf-8") == "kept"


class TestCheck:
    def test_should_pass_when_doc_has_its_vi_twin(self, run: Runner, specs: Path) -> None:
        write_twins(specs, "requirements/REQ-001-orders.md", REQ)
        code, out = check(run, specs)
        assert code == 0, out

    def test_should_report_error_when_vi_twin_is_missing(self, run: Runner, specs: Path) -> None:
        (specs / "requirements" / "REQ-001-orders.md").write_text(REQ, encoding="utf-8")
        code, out = check(run, specs)
        assert code == 1
        assert "missing VI twin" in out

    def test_should_report_error_when_type_does_not_match_prefix(self, run: Runner, specs: Path) -> None:
        write_twins(specs, "requirements/REQ-001-orders.md", REQ.replace("type: requirement", "type: task"))
        code, out = check(run, specs)
        assert code == 1
        assert "should be 'requirement'" in out

    def test_should_report_error_when_link_points_to_unknown_id(self, run: Runner, specs: Path) -> None:
        write_twins(specs, "requirements/REQ-001-orders.md", REQ.replace("links: []", "links: [ADR-0042]"))
        code, out = check(run, specs)
        assert code == 1
        assert "unknown id ADR-0042" in out

    def test_should_report_error_when_approved_audit_has_open_high_finding(self, run: Runner, specs: Path) -> None:
        write_twins(specs, "requirements/REQ-001-orders.md", REQ)
        write_twins(specs, "quality/SEC-001-orders.md", SEC_WITH_OPEN_HIGH)
        code, out = check(run, specs)
        assert code == 1
        assert "open critical/high finding" in out

    def test_should_pass_when_audit_high_finding_is_verified(self, run: Runner, specs: Path) -> None:
        write_twins(specs, "requirements/REQ-001-orders.md", REQ)
        write_twins(specs, "quality/SEC-001-orders.md", SEC_WITH_OPEN_HIGH.replace("| open |", "| verified |"))
        code, out = check(run, specs)
        assert code == 0, out

    @pytest.mark.parametrize(
        ("doc_type", "rel", "warning"),
        [
            ("threat-model", "design/security/TM-001-orders.md", "threat model links to no SYS/REQ/TS"),
            ("security-audit", "quality/SEC-001-orders.md", "security audit has no 'Findings' section"),
            ("test-cases", "quality/TC-001-orders.md", "test-case catalogue links to no REQ"),
        ],
    )
    def test_should_warn_when_doc_misses_required_parts(
        self, run: Runner, specs: Path, doc_type: str, rel: str, warning: str
    ) -> None:
        write_twins(specs, rel, doc(rel.split("/")[-1][:7].rstrip("-"), doc_type))
        code, out = check(run, specs)
        assert warning in out, out

    def test_should_report_error_when_change_request_twins_disagree(self, run: Runner, specs: Path) -> None:
        row = "| CR-001 | 2026-12-09 | user | REQ-001 | x | y | {status} | 2026-12-09 | user | - |\n"
        for name, status in (("change-requests.md", "accepted"), ("change-requests.vi.md", "rejected")):
            path = specs / name
            path.write_text(path.read_text(encoding="utf-8") + row.format(status=status), encoding="utf-8")
        code, out = check(run, specs)
        assert code == 1
        assert "CR ids or statuses differ" in out

    def test_should_print_usage_when_asked_for_help(self, run: Runner) -> None:
        result = run("fk-workspace", "check.py", "--help", expect=0)
        assert "--board" in result.stdout


class TestHtmlDesign:
    """A UI doc is designed in HTML, shows each of its screens, and speaks both languages."""

    PAGE = '<section data-screen="S-1"><h1 data-en="Orders" data-vi="Đơn hàng">Orders</h1></section>'
    REL = "design/ui/UI-001-orders"

    def design(self, specs: Path, *, page: str | None, status: str = "review") -> None:
        body = "### S-1 Order list\nx\n\n### S-2 Order detail\nx\n"
        write_twins(specs, "requirements/REQ-001-orders.md", REQ)
        write_twins(specs, f"{self.REL}.md", doc("UI-001", "ui", status=status, links="[REQ-001]", body=body))
        if page is not None:
            (specs / f"{self.REL}.html").write_text(page, encoding="utf-8")

    def test_should_warn_when_a_ui_doc_has_no_html_design(self, run: Runner, specs: Path) -> None:
        self.design(specs, page=None)
        code, out = check(run, specs)
        assert code == 0 and "no HTML design UI-001-<slug>.html" in out, out

    def test_should_stay_quiet_when_the_ui_doc_is_still_a_draft(self, run: Runner, specs: Path) -> None:
        self.design(specs, page=None, status="draft")
        assert "HTML design" not in check(run, specs)[1]

    def test_should_name_the_screen_when_the_design_does_not_show_it(self, run: Runner, specs: Path) -> None:
        self.design(specs, page=self.PAGE)
        assert "the HTML design does not show S-2" in check(run, specs)[1]

    def test_should_pass_when_every_screen_is_designed(self, run: Runner, specs: Path) -> None:
        self.design(specs, page=self.PAGE + self.PAGE.replace("S-1", "S-2"))
        code, out = check(run, specs)
        assert code == 0 and "HTML design" not in out, out

    @pytest.mark.parametrize("tag", ['<p data-en="Empty">', '<p data-vi="Trống">', '<p data-en="Empty" data-vi="">'])
    def test_should_report_error_when_a_string_has_one_language(self, run: Runner, specs: Path, tag: str) -> None:
        self.design(specs, page=self.PAGE + tag)
        code, out = check(run, specs)
        assert code == 1 and "1 strings lack data-en or data-vi" in out, out


class TestTaskCompletion:
    def test_should_pass_when_done_task_is_approved_ticked_and_evidenced(self, run: Runner, specs: Path) -> None:
        write_twins(specs, "tasks/TASK-001-task.md", task(status="approved", state="done"))
        code, out = check(run, specs)
        assert code == 0, out

    @pytest.mark.parametrize(
        ("fields", "error"),
        [
            ({"status": "review"}, "done but its doc is not approved"),
            ({"dod": "- [x] Gates green\n- [ ] Reviewed"}, "unticked Definition of done item"),
            ({"evidence": None}, "no Evidence"),
            ({"evidence": ""}, "no Evidence"),
        ],
    )
    def test_should_report_error_when_done_task_lacks_approval_ticks_or_evidence(
        self, run: Runner, specs: Path, fields: dict, error: str
    ) -> None:
        write_twins(specs, "tasks/TASK-001-task.md", task(**{"status": "approved", "state": "done", **fields}))
        code, out = check(run, specs)
        assert code == 1 and error in out, out

    @pytest.mark.parametrize("state", ["doing", "review"])
    def test_should_warn_when_work_starts_before_task_is_approved(self, run: Runner, specs: Path, state: str) -> None:
        write_twins(specs, "tasks/TASK-001-task.md", task(status="review", state=state, dod="- [ ] Gates green"))
        code, out = check(run, specs)
        assert code == 0 and "work started before the task was approved" in out, out

    def test_should_stay_quiet_when_unapproved_task_is_still_todo(self, run: Runner, specs: Path) -> None:
        write_twins(specs, "tasks/TASK-001-task.md", task(status="review", state="todo", dod="- [ ] Gates green"))
        assert "approved" not in check(run, specs)[1]
