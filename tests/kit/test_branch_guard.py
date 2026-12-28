"""branch_guard.py stops a badly named branch, and work on develop, before it happens."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import Runner, requires, script

pytestmark = requires("git")
GUARD = script("fk-git-flow", "branch_guard.py")
ALLOWED, BLOCKED = 0, 2
GOOD = "feature/TASK-012_checkout-total"


def git(repo: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)


@pytest.fixture
def repo(tmp_path: Path, run: Runner) -> Path:
    """On develop, with .githooks/ committed but not installed: the state of a fresh clone."""
    root = tmp_path / "app"
    root.mkdir()
    git(root, "init", "-q", "-b", "develop")
    git(root, "config", "user.name", "Test")
    git(root, "config", "user.email", "test@example.invalid")
    run("fk-git-flow", "gitflow.py", "install-hooks", cwd=root, expect=0)
    git(root, "config", "--unset", "core.hooksPath")
    (root / ".gitignore").write_text(".env\n")
    git(root, "add", ".")
    git(root, "commit", "-qm", "Initial commit")
    return root


def guard(cwd: Path, **tool_input: str) -> subprocess.CompletedProcess[str]:
    payload = json.dumps({"cwd": str(cwd), "tool_input": tool_input})
    return subprocess.run([sys.executable, str(GUARD)], input=payload, capture_output=True, text=True, check=False)


class TestCreate:
    @pytest.mark.parametrize(
        "command",
        [
            "git switch -c fix-login",
            "git checkout -b claude/happy-tesla-x1",
            "git checkout -b feature/login origin/develop",
            "git branch my-work",
            "git branch -m feature/task-012-total",
            "git worktree add -b tmp ../wt",
            "git fetch origin && git switch --create=wip",
            f"git -c a.b=c switch -c feat/TASK-012_x && git switch {GOOD}",
        ],
    )
    def test_should_block_and_show_the_form_when_name_is_wrong(self, repo: Path, command: str) -> None:
        result = guard(repo, command=command)
        assert result.returncode == BLOCKED
        assert "feature/TASK-012_short-slug" in result.stderr and "gitflow.py" in result.stderr

    @pytest.mark.parametrize(
        "command",
        [
            f"git switch -c {GOOD}",
            "git checkout -b bugfix/TASK-013_fix-total origin/develop",
            "git switch -c release/v1.2.0",
            f'git switch -c {GOOD} && git add . && git commit -m "[TASK-012] Add total; fix (x)"',
            'git switch -c "$NAME"',
            "git branch",
            "git branch -a --list 'x*'",
            "git branch -d old-name",
            "git checkout -- file.txt",
            "echo git switch -c nope",
            "git log --oneline | head",
            "cat <<'X'\ndon't\nX",
        ],
    )
    def test_should_allow_when_name_is_right_or_nothing_is_created(self, repo: Path, command: str) -> None:
        result = guard(repo, command=command)
        assert result.returncode == ALLOWED, result.stderr


class TestCommitAndPush:
    def test_should_block_a_commit_when_on_develop_without_git_hooks(self, repo: Path) -> None:
        assert guard(repo, command="git add . && git commit -m x").returncode == BLOCKED
        assert guard(repo.parent, command="git -C app commit -m x").returncode == BLOCKED
        assert guard(repo.parent, command="cd app && git commit -m x").returncode == BLOCKED

    def test_should_offer_a_rename_when_the_session_began_on_a_generated_branch(self, repo: Path) -> None:
        git(repo, "switch", "-qc", "claude/happy-tesla-x1")
        result = guard(repo, command="git commit -m x")
        assert result.returncode == BLOCKED and "git branch -m" in result.stderr
        assert guard(repo, command="git push -u origin HEAD").returncode == BLOCKED
        assert guard(repo, command=f"git branch -m {GOOD} && git commit -m x").returncode == ALLOWED

    def test_should_check_the_remote_name_when_pushing(self, repo: Path) -> None:
        git(repo, "switch", "-qc", GOOD)
        assert guard(repo, command="git push -u origin HEAD").returncode == ALLOWED
        assert guard(repo, command="git push origin v1.2.0").returncode == ALLOWED
        assert guard(repo, command="git push origin HEAD:refs/heads/tmp").returncode == BLOCKED


class TestEdit:
    def test_should_block_code_and_allow_specs_when_on_develop(self, repo: Path) -> None:
        assert guard(repo, file_path="backend/new/x.py").returncode == BLOCKED
        assert guard(repo, file_path=str(repo / "README.md")).returncode == BLOCKED
        assert guard(repo, file_path="specs/tasks/TASK-012-x.md").returncode == ALLOWED
        assert guard(repo, file_path=".env").returncode == ALLOWED

    def test_should_allow_code_when_on_a_task_branch(self, repo: Path) -> None:
        git(repo, "switch", "-qc", GOOD)
        assert guard(repo, file_path="backend/x.py").returncode == ALLOWED

    def test_should_stay_out_when_the_project_does_not_use_the_convention(self, tmp_path: Path) -> None:
        git(tmp_path, "init", "-q", "-b", "main")
        assert guard(tmp_path, file_path="x.py").returncode == ALLOWED
        assert guard(tmp_path, command="git switch -c anything").returncode == ALLOWED
