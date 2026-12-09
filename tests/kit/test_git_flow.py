"""fk-git-flow: gitflow.py branch/commit/release conventions and the hooks it installs (ADR-0005)."""

import os
import subprocess
from pathlib import Path

import pytest

from conftest import Runner, requires

pytestmark = requires("git")

APPROVED_TASKS = ("TASK-013", "TASK-014", "TASK-020", "TASK-030", "TASK-031")
GIT_ENV = {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull}


def git(repo: Path, *args: str, expect: int | None = 0) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(
        ["git", *args], cwd=repo, capture_output=True, text=True, env={**os.environ, **GIT_ENV}, check=False
    )
    if expect is not None:
        assert result.returncode == expect, f"git {args}: {result.stdout}{result.stderr}"
    return result


def commit(repo: Path, name: str, message: str, expect: int | None = 0) -> subprocess.CompletedProcess[str]:
    (repo / name).write_text(name, encoding="utf-8")
    git(repo, "add", name)
    return git(repo, "commit", "-m", message, expect=expect)


@pytest.fixture
def repo(tmp_path: Path, run: Runner) -> Path:
    """A repo with one commit on main, then `gitflow.py init` (develop + hooks)."""
    root = tmp_path / "app"
    root.mkdir()
    git(root, "init", "-q", "-b", "main")
    git(root, "config", "user.name", "Test")
    git(root, "config", "user.email", "test@example.invalid")
    commit(root, "README", "Initial commit")  # before hooks exist
    tasks = root / "specs" / "tasks"
    tasks.mkdir(parents=True)
    (tasks / "TASK-012-checkout-total.md").write_text(
        '---\ntitle: "Sửa tổng tiền ở trang Checkout"\nstatus: approved\n---\n'
    )
    (tasks / "TASK-012-checkout-total.vi.md").write_text('---\ntitle: "Không dùng bản VI"\nstatus: approved\n---\n')
    for task_id in APPROVED_TASKS:  # tasks the other tests start with an explicit title
        (tasks / f"{task_id}-work.md").write_text(f'---\ntitle: "Work {task_id}"\nstatus: approved\n---\n')
    (tasks / "TASK-050-draft.md").write_text('---\ntitle: "Not approved yet"\nstatus: review\n---\n')
    run("fk-git-flow", "gitflow.py", "init", cwd=root, expect=0, env=GIT_ENV)
    return root


def flow(run: Runner, repo: Path, *args: str, expect: int | None = 0) -> subprocess.CompletedProcess[str]:
    return run("fk-git-flow", "gitflow.py", *args, cwd=repo, expect=expect, env=GIT_ENV)


def branch(repo: Path) -> str:
    return git(repo, "branch", "--show-current").stdout.strip()


class TestInit:
    def test_should_create_develop_and_hooks_when_initialised(self, repo: Path) -> None:
        assert git(repo, "rev-parse", "develop").stdout == git(repo, "rev-parse", "main").stdout
        assert git(repo, "config", "core.hooksPath").stdout.strip() == ".githooks"
        for hook in ("pre-commit", "commit-msg"):
            assert os.access(repo / ".githooks" / hook, os.X_OK)

    def test_should_keep_develop_when_initialised_twice(self, run: Runner, repo: Path) -> None:
        before = git(repo, "rev-parse", "develop").stdout
        assert "created" not in flow(run, repo, "init").stdout
        assert git(repo, "rev-parse", "develop").stdout == before


class TestStart:
    def test_should_branch_from_develop_with_slug_of_task_title_when_title_is_omitted(
        self, run: Runner, repo: Path
    ) -> None:
        flow(run, repo, "start", "TASK-012")
        assert branch(repo) == "feature/TASK-012_sua-tong-tien-o-trang-checkout"

    def test_should_use_bugfix_prefix_when_task_is_a_bug(self, run: Runner, repo: Path) -> None:
        flow(run, repo, "start", "TASK-013", "Fix rounding of VND totals!", "--bug")
        assert branch(repo) == "bugfix/TASK-013_fix-rounding-of-vnd-totals"

    @pytest.mark.parametrize(
        ("title", "expected"),
        [
            ("Production stack with Nginx TLS and smoke test", "production-stack-with-nginx-tls-and"),
            ("Supercalifragilisticexpialidociousandmoreletters", "supercalifragilisticexpialidociousandmor"),
        ],
    )
    def test_should_cut_slug_at_word_boundary_when_title_is_long(
        self, run: Runner, repo: Path, title: str, expected: str
    ) -> None:
        flow(run, repo, "start", "TASK-014", title)
        assert branch(repo) == f"feature/TASK-014_{expected}"

    @pytest.mark.parametrize(
        ("args", "reason"),
        [
            (["start", "TASK-12", "x"], "not a task id"),
            (["start", "TASK-099"], "no specs/tasks/TASK-099-*.md"),
            (["start", "TASK-099", "Some title"], "no specs/tasks/TASK-099-*.md"),
            (["start", "TASK-050"], "is not approved (status: review)"),
            (["start", "TASK-014", "!!!"], "empty slug"),
            (["start", "TASK-014", "x", "--base", "nope"], "does not exist"),
        ],
    )
    def test_should_refuse_when_input_is_invalid(self, run: Runner, repo: Path, args: list[str], reason: str) -> None:
        assert reason in flow(run, repo, *args, expect=1).stderr

    def test_should_start_with_title_when_project_has_no_task_docs(self, run: Runner, repo: Path) -> None:
        git(repo, "rm", "-rq", "--cached", "specs", expect=None)
        for doc in (repo / "specs" / "tasks").iterdir():
            doc.unlink()
        (repo / "specs" / "tasks").rmdir()
        flow(run, repo, "start", "TASK-099", "Spike something")
        assert branch(repo) == "feature/TASK-099_spike-something"

    def test_should_refuse_when_branch_already_exists(self, run: Runner, repo: Path) -> None:
        flow(run, repo, "start", "TASK-012")
        git(repo, "switch", "-q", "develop")
        assert "already exists" in flow(run, repo, "start", "TASK-012", expect=1).stderr


class TestBranchNames:
    @pytest.mark.parametrize(
        "name",
        ["main", "develop", "feature/TASK-001_add-login", "bugfix/TASK-1234_fix-x", "release/version-1.10.0"],
    )
    def test_should_accept_when_name_follows_convention(self, run: Runner, repo: Path, name: str) -> None:
        flow(run, repo, "check-branch", name)

    @pytest.mark.parametrize(
        "name",
        [
            "feature/add-login",
            "feature/TASK-01_add-login",
            "feature/TASK-001-add-login",
            "feature/TASK-001_Add_Login",
            "hotfix/TASK-001_x",
            "release/1.2.0",
            "release/version-1.2",
        ],
    )
    def test_should_reject_when_name_breaks_convention(self, run: Runner, repo: Path, name: str) -> None:
        assert "does not follow the convention" in flow(run, repo, "check-branch", name, expect=1).stderr


class TestCommitMessages:
    @pytest.mark.parametrize(
        "message",
        [
            "[TASK-012] Add checkout total",
            "Merge branch 'feature/TASK-012_x' into develop",
            'Revert "[TASK-012] Add checkout total"',
            "fixup! [TASK-012] Add checkout total",
            "# comment line\n\n[TASK-012] Add checkout total\n\nBody.",
        ],
    )
    def test_should_accept_when_message_follows_convention(
        self, run: Runner, repo: Path, tmp_path: Path, message: str
    ) -> None:
        flow(run, repo, "start", "TASK-012")
        path = tmp_path / "msg"
        path.write_text(message, encoding="utf-8")
        flow(run, repo, "check-commit", str(path))

    @pytest.mark.parametrize(
        ("message", "reason"),
        [
            ("Add checkout total", "does not follow the convention"),
            ("[TASK-12] Add total", "does not follow the convention"),
            ("[TASK-012]Add total", "does not follow the convention"),
            ("[TASK-013] Add total", "branch is for TASK-012"),
            ("[RELEASE 1.0.0] Bump version", "belong on a release"),
            ("[TASK-012] " + "x" * 100, "keep it within"),
            ("# only a comment\n", "empty commit message"),
        ],
    )
    def test_should_reject_when_message_breaks_convention(
        self, run: Runner, repo: Path, tmp_path: Path, message: str, reason: str
    ) -> None:
        flow(run, repo, "start", "TASK-012")
        path = tmp_path / "msg"
        path.write_text(message, encoding="utf-8")
        assert reason in flow(run, repo, "check-commit", str(path), expect=1).stderr


class TestHooks:
    def test_should_block_direct_commit_when_on_develop(self, repo: Path) -> None:
        git(repo, "switch", "-q", "develop")
        result = commit(repo, "a.txt", "[TASK-012] Add a", expect=1)
        assert "no direct commits on develop" in result.stderr

    def test_should_block_commit_when_branch_name_breaks_convention(self, repo: Path) -> None:
        git(repo, "switch", "-q", "-c", "wip/stuff", "develop")
        assert "does not follow the convention" in commit(repo, "a.txt", "[TASK-012] Add a", expect=1).stderr

    def test_should_block_commit_when_message_breaks_convention(self, run: Runner, repo: Path) -> None:
        flow(run, repo, "start", "TASK-012")
        assert "does not follow the convention" in commit(repo, "a.txt", "add a", expect=1).stderr

    def test_should_allow_commit_and_merge_when_conventions_are_followed(self, run: Runner, repo: Path) -> None:
        flow(run, repo, "start", "TASK-012")
        commit(repo, "a.txt", "[TASK-012] Add a")
        feature = branch(repo)
        git(repo, "switch", "-q", "develop")
        git(repo, "merge", "--no-ff", "-q", feature, "-m", f"Merge {feature} into develop")
        assert (repo / "a.txt").exists()


class TestCheckRange:
    """CI runs check-range on a pull request: the checkout is detached, so the branch is named."""

    def pr(self, run: Runner, repo: Path, *messages: str) -> str:
        flow(run, repo, "start", "TASK-012")
        name = branch(repo)
        for i, message in enumerate(messages):
            (repo / f"f{i}").write_text(message, encoding="utf-8")
            git(repo, "add", f"f{i}")
            git(repo, "commit", "--no-verify", "-qm", message)  # as if pushed from a clone without hooks
        git(repo, "switch", "-q", "--detach")
        return name

    def test_should_pass_when_branch_and_every_commit_follow_conventions(self, run: Runner, repo: Path) -> None:
        name = self.pr(run, repo, "[TASK-012] Add a", "[TASK-012] Add b")
        out = flow(run, repo, "check-range", name, "develop..HEAD").stdout
        assert out.count("ok  ") == 3, out

    def test_should_fail_and_list_every_bad_commit_when_messages_break_convention(
        self, run: Runner, repo: Path
    ) -> None:
        name = self.pr(run, repo, "add a", "[TASK-012] Add b", "[TASK-099] Add c")
        err = flow(run, repo, "check-range", name, "develop..HEAD", expect=1).stderr
        assert "'add a' does not follow the convention" in err
        assert "names TASK-099 but the branch is for TASK-012" in err
        assert "2 of 3 commits" in err

    def test_should_fail_when_pull_request_branch_breaks_convention(self, run: Runner, repo: Path) -> None:
        self.pr(run, repo, "[TASK-012] Add a")
        err = flow(run, repo, "check-range", "wip/stuff", "develop..HEAD", expect=1).stderr
        assert "branch 'wip/stuff' does not follow the convention" in err

    def test_should_skip_merge_commits_when_branch_merges_develop_in(self, run: Runner, repo: Path) -> None:
        flow(run, repo, "start", "TASK-012")
        name = branch(repo)
        commit(repo, "a.txt", "[TASK-012] Add a")
        git(repo, "switch", "-q", "develop")
        (repo / "d.txt").write_text("d", encoding="utf-8")
        git(repo, "add", "d.txt")
        git(repo, "commit", "--no-verify", "-qm", "[TASK-013] Add d")
        git(repo, "switch", "-q", name)
        git(repo, "merge", "--no-ff", "-q", "develop", "-m", f"Merge branch 'develop' into {name}")
        git(repo, "switch", "-q", "--detach")
        out = flow(run, repo, "check-range", name, "develop..HEAD").stdout
        assert "skip  Merge branch 'develop'" in out, out


class TestRelease:
    def _develop_with_two_tasks(self, run: Runner, repo: Path) -> dict[str, str]:
        shas = {}
        for task, name in (("TASK-012", "a.txt"), ("TASK-013", "b.txt")):
            flow(run, repo, "start", task, f"work {name}")
            commit(repo, name, f"[{task}] Add {name}")
            shas[task] = git(repo, "rev-parse", "--short", "HEAD").stdout.strip()
            feature = branch(repo)
            git(repo, "switch", "-q", "develop")
            git(repo, "merge", "--no-ff", "-q", feature, "-m", f"Merge {feature} into develop")
        return shas

    def test_should_list_unreleased_commits_when_no_commit_is_given(self, run: Runner, repo: Path) -> None:
        shas = self._develop_with_two_tasks(run, repo)
        out = flow(run, repo, "release", "1.0.0").stdout
        assert shas["TASK-012"] in out and shas["TASK-013"] in out
        assert "Merge" not in out
        assert not git(repo, "branch", "--list", "release/*").stdout.strip()

    def test_should_list_parents_first_when_commit_dates_are_skewed(self, run: Runner, repo: Path) -> None:
        # TASK-031 is built on top of TASK-030 but carries an older date (clock skew, rebase, amend).
        dates = {"TASK-030": "2026-06-01T10:00:00", "TASK-031": "2026-01-01T10:00:00"}
        for task, merged_at in (("TASK-030", "2026-06-02T10:00:00"), ("TASK-031", "2026-06-03T10:00:00")):
            flow(run, repo, "start", task, f"work {task}")
            (repo / task).write_text(task, encoding="utf-8")
            git(repo, "add", task)
            dated = {**GIT_ENV, "GIT_COMMITTER_DATE": dates[task], "GIT_AUTHOR_DATE": dates[task]}
            subprocess.run(
                ["git", "commit", "-qm", f"[{task}] Add {task}"], cwd=repo, env={**os.environ, **dated}, check=True
            )
            feature = branch(repo)
            git(repo, "switch", "-q", "develop")
            merged = {**GIT_ENV, "GIT_COMMITTER_DATE": merged_at, "GIT_AUTHOR_DATE": merged_at}
            subprocess.run(
                ["git", "merge", "--no-ff", "-q", feature, "-m", f"Merge {feature}"],
                cwd=repo,
                env={**os.environ, **merged},
                check=True,
            )
        out = flow(run, repo, "release", "1.0.0").stdout
        assert out.index("[TASK-030]") < out.index("[TASK-031]")

    def test_should_ship_only_chosen_commits_when_release_is_finished(self, run: Runner, repo: Path) -> None:
        shas = self._develop_with_two_tasks(run, repo)
        flow(run, repo, "release", "1.0.0", shas["TASK-012"])
        assert branch(repo) == "release/version-1.0.0"
        commit(repo, "VERSION", "[RELEASE 1.0.0] Bump version")
        flow(run, repo, "finish-release", "1.0.0")
        assert branch(repo) == "main"
        assert (repo / "a.txt").exists() and not (repo / "b.txt").exists()
        assert git(repo, "tag", "--list", "v1.0.0").stdout.strip() == "v1.0.0"
        assert "(cherry picked from commit" in git(repo, "log", "--format=%B", "main").stdout
        remaining = flow(run, repo, "release", "1.1.0").stdout
        assert shas["TASK-013"] in remaining and shas["TASK-012"] not in remaining

    def test_should_reject_release_commit_when_version_differs(self, run: Runner, repo: Path) -> None:
        shas = self._develop_with_two_tasks(run, repo)
        flow(run, repo, "release", "1.0.0", shas["TASK-012"])
        assert "names 2.0.0" in commit(repo, "VERSION", "[RELEASE 2.0.0] Bump", expect=1).stderr

    @pytest.mark.parametrize(
        ("args", "reason"),
        [
            (["release", "1.0"], "not a version"),
            (["finish-release", "9.9.9"], "does not exist"),
        ],
    )
    def test_should_refuse_when_release_input_is_invalid(
        self, run: Runner, repo: Path, args: list[str], reason: str
    ) -> None:
        assert reason in flow(run, repo, *args, expect=1).stderr

    def test_should_refuse_finish_when_tag_exists(self, run: Runner, repo: Path) -> None:
        shas = self._develop_with_two_tasks(run, repo)
        flow(run, repo, "release", "1.0.0", shas["TASK-012"])
        git(repo, "tag", "v1.0.0")
        assert "already exists" in flow(run, repo, "finish-release", "1.0.0", expect=1).stderr

    def test_should_stop_with_instructions_when_cherry_pick_conflicts(self, run: Runner, repo: Path) -> None:
        flow(run, repo, "start", "TASK-020", "edit readme")
        (repo / "README").write_text("develop version", encoding="utf-8")
        git(repo, "commit", "-qam", "[TASK-020] Edit readme")
        sha = git(repo, "rev-parse", "--short", "HEAD").stdout.strip()
        git(repo, "switch", "-q", "main")
        git(repo, "-c", "core.hooksPath=/dev/null", "commit", "-q", "--allow-empty", "-m", "noop")
        (repo / "README").write_text("main version", encoding="utf-8")
        git(repo, "-c", "core.hooksPath=/dev/null", "commit", "-qam", "Hotfix readme on main")
        assert "cherry-pick --continue" in flow(run, repo, "release", "1.0.1", sha, expect=1).stderr
