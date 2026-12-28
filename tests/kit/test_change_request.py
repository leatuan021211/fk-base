"""fk-workspace/change-request cr.py: proposed -> decided -> implemented, EN/VI twins kept in step."""

from pathlib import Path

import pytest

from conftest import Runner

ADD = (
    "add",
    "--source",
    "implementation",
    "--affects",
    "WF-001",
    "--title",
    "Cards on mobile",
    "--title-vi",
    "Thẻ trên mobile",
    "--why",
    "Table overflows",
    "--why-vi",
    "Bảng bị tràn",
)


@pytest.fixture
def register(tmp_path: Path) -> Path:
    (tmp_path / "specs").mkdir()
    return tmp_path


def cr(run: Runner, project: Path, *args: str, expect: int | None = 0) -> str:
    result = run("fk-workspace/change-request", "cr.py", *args, cwd=project, expect=expect)
    return result.stdout + result.stderr


def rows(project: Path, lang: str = "") -> list[str]:
    name = "change-requests.vi.md" if lang == "vi" else "change-requests.md"
    return [
        line for line in (project / "specs" / name).read_text(encoding="utf-8").splitlines() if line.startswith("| CR-")
    ]


class TestAdd:
    def test_should_write_proposed_row_to_both_twins_when_change_is_added(self, run: Runner, register: Path) -> None:
        assert "CR-001 proposed" in cr(run, register, *ADD)
        assert "Cards on mobile" in rows(register)[0] and "| proposed |" in rows(register)[0]
        assert "Thẻ trên mobile" in rows(register, "vi")[0]

    def test_should_number_sequentially_when_several_changes_are_added(self, run: Runner, register: Path) -> None:
        cr(run, register, *ADD)
        assert "CR-002" in cr(run, register, *ADD)

    def test_should_escape_pipes_when_text_contains_them(self, run: Runner, register: Path) -> None:
        args = list(ADD)
        args[args.index("Cards on mobile")] = "a | b"
        cr(run, register, *args)
        assert len(rows(register)[0].split("|")) == 12


class TestDecide:
    def test_should_record_decision_when_user_accepts(self, run: Runner, register: Path) -> None:
        cr(run, register, *ADD)
        cr(run, register, "decide", "CR-001", "accepted", "--by", "user")
        assert "| accepted |" in rows(register)[0] and "| accepted |" in rows(register, "vi")[0]

    @pytest.mark.parametrize("decision", ["rejected", "deferred", "withdrawn"])
    def test_should_refuse_when_negative_decision_has_no_reason(
        self, run: Runner, register: Path, decision: str
    ) -> None:
        cr(run, register, *ADD)
        out = cr(run, register, "decide", "CR-001", decision, "--by", "user", expect=1)
        assert "needs --reason" in out
        assert "| proposed |" in rows(register)[0]

    def test_should_keep_rejected_row_with_reason_when_user_rejects(self, run: Runner, register: Path) -> None:
        cr(run, register, *ADD)
        cr(
            run,
            register,
            "decide",
            "CR-001",
            "rejected",
            "--by",
            "user",
            "--reason",
            "Scroll is fine",
            "--reason-vi",
            "Cuộn được",
        )
        assert "| rejected |" in rows(register)[0]
        assert "Scroll is fine" in rows(register)[0]
        assert "Cuộn được" in rows(register, "vi")[0]

    def test_should_fail_when_id_is_unknown(self, run: Runner, register: Path) -> None:
        assert "not found" in cr(run, register, "decide", "CR-009", "accepted", "--by", "user", expect=1)


class TestImplemented:
    def test_should_link_doc_versions_when_accepted_change_is_done(self, run: Runner, register: Path) -> None:
        cr(run, register, *ADD)
        cr(run, register, "decide", "CR-001", "accepted", "--by", "user")
        cr(run, register, "implemented", "CR-001", "--docs", "WF-001 v2")
        assert "| implemented |" in rows(register)[0] and "WF-001 v2" in rows(register)[0]

    def test_should_refuse_when_change_was_not_accepted(self, run: Runner, register: Path) -> None:
        cr(run, register, *ADD)
        out = cr(run, register, "implemented", "CR-001", "--docs", "x", expect=1)
        assert "only accepted changes" in out


class TestCheckAndList:
    def test_should_report_error_when_twins_disagree(self, run: Runner, register: Path) -> None:
        cr(run, register, *ADD)
        vi = register / "specs" / "change-requests.vi.md"
        vi.write_text(vi.read_text(encoding="utf-8").replace("| proposed |", "| accepted |"), encoding="utf-8")
        assert "differs from EN" in cr(run, register, "check", expect=1)

    def test_should_filter_by_status_when_listing(self, run: Runner, register: Path) -> None:
        cr(run, register, *ADD)
        cr(run, register, *ADD)
        cr(run, register, "decide", "CR-002", "accepted", "--by", "user")
        out = cr(run, register, "list", "--status", "proposed")
        assert "CR-001" in out and "CR-002" not in out
