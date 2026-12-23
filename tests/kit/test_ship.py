"""fk-git-flow: ship.py push, ci and merge, against a bare remote and a fake `gh` (REST calls only)."""

import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import Runner, requires

pytestmark = requires("git")

GIT_ENV = {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull}
NO_CREDIT = (
    "The job was not started because recent account payments have failed or your spending limit "
    "needs to be increased. Please check the 'Billing & plans' section in your settings"
)
CREDIT_EXIT = 3
PENDING_EXIT = 4
FAKE_GH = f"""#!{sys.executable}
import json, os, re, sys
home = os.environ["FAKE_GH_HOME"]
args = sys.argv[1:]
assert args[0] == "api", "only `gh api` works in every session"
method, path, body = "GET", None, None
rest = args[1:]
while rest:
    arg = rest.pop(0)
    if arg in ("-X", "--method"):
        method = rest.pop(0)
    elif arg == "--input":
        rest.pop(0)
        body = json.load(sys.stdin)
    else:
        path = arg
with open(home + "/calls.jsonl", "a") as log:
    log.write(json.dumps([method, path, body]) + "\\n")
routes = json.load(open(home + "/routes.json"))
for i, (verb, pattern, replies) in enumerate(routes):
    if verb == method and re.fullmatch(pattern, path):
        reply = replies.pop(0) if len(replies) > 1 else replies[0]
        json.dump(routes, open(home + "/routes.json", "w"))
        if "error" in reply:
            print(reply["error"], file=sys.stderr)
            sys.exit(1)
        print(json.dumps(reply["ok"]))
        sys.exit(0)
print(f"no route for {{method}} {{path}}", file=sys.stderr)
sys.exit(1)
"""


def git(repo: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", *args], cwd=repo, capture_output=True, text=True, env={**os.environ, **GIT_ENV}, check=False
    )
    assert result.returncode == 0, f"git {args}: {result.stdout}{result.stderr}"
    return result.stdout.strip()


class Project:
    """A clone of acme/app with an approved TASK-012 on its own branch, and a scripted GitHub."""

    def __init__(self, root: Path, run: Runner) -> None:
        self.run = run
        self.home = root / "gh"
        bin_dir = self.home / "bin"
        bin_dir.mkdir(parents=True)
        (bin_dir / "gh").write_text(FAKE_GH)
        (bin_dir / "gh").chmod(0o755)
        self.env = {
            **GIT_ENV,
            "FAKE_GH_HOME": str(self.home),
            "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}",
        }
        self.remote = root / "acme" / "app.git"
        self.repo = root / "app"
        subprocess.run(["git", "init", "-q", "--bare", "-b", "develop", str(self.remote)], check=True)
        subprocess.run(["git", "init", "-q", "-b", "main", str(self.repo)], check=True)
        git(self.repo, "config", "user.name", "Test")
        git(self.repo, "config", "user.email", "test@example.invalid")
        git(self.repo, "remote", "add", "origin", str(self.remote))
        self.write("specs/tasks/TASK-012-total.md", self.task_doc())
        self.write(".github/workflows/ci.yml", "name: CI\n")
        git(self.repo, "add", ".")
        git(self.repo, "commit", "-qm", "Initial commit")
        git(self.repo, "branch", "develop")
        git(self.repo, "push", "-q", "origin", "main", "develop")
        self.flow("start", "TASK-012")
        self.commit("total.py", "[TASK-012] Add checkout total")
        self.routes([])

    @staticmethod
    def task_doc() -> str:
        return (
            '---\nid: TASK-012\ntitle: "Checkout total"\nstatus: approved\n---\n\n# TASK-012 Checkout total\n\n'
            "## Summary\nThe total includes VAT.\n\n## Files\n- `total.py`\n\n"
            "## Definition of done\n- [x] AC-1\n\n## Evidence\n- `pytest` → 3 passed\n\n## Risk / rollback\n- none\n"
        )

    def write(self, name: str, text: str) -> None:
        path = self.repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def commit(self, name: str, message: str) -> None:
        self.write(name, name)
        git(self.repo, "add", name)
        git(self.repo, "commit", "-qm", message)

    def flow(self, *args: str, expect: int | None = 0) -> subprocess.CompletedProcess[str]:
        return self.run("fk-git-flow", "gitflow.py", *args, cwd=self.repo, expect=expect, env=self.env)

    def ship(self, *args: str, expect: int | None = 0) -> subprocess.CompletedProcess[str]:
        return self.run("fk-git-flow", "ship.py", *args, cwd=self.repo, expect=expect, env=self.env)

    def routes(self, routes: list[tuple[str, str, list[dict]]]) -> None:
        (self.home / "routes.json").write_text(json.dumps(routes))

    def calls(self, method: str) -> list[tuple[str, dict]]:
        log = self.home / "calls.jsonl"
        rows = [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []
        return [(path, body) for verb, path, body in rows if verb == method]

    @property
    def head(self) -> str:
        return git(self.repo, "rev-parse", "HEAD")

    @property
    def branch(self) -> str:
        return git(self.repo, "branch", "--show-current")


@pytest.fixture
def project(tmp_path: Path, run: Runner) -> Project:
    return Project(tmp_path, run)


def workflow_run(status: str = "completed", conclusion: str | None = "success", run_id: int = 7, **extra) -> dict:
    return {
        "id": run_id,
        "workflow_id": 1,
        "event": "pull_request",
        "name": "CI",
        "status": status,
        "conclusion": conclusion,
        "html_url": f"https://github.test/runs/{run_id}",
        **extra,
    }


def ci_routes(*replies: list[dict], annotations: dict[int, str] | None = None) -> list:
    """GitHub answers the runs query with each list in turn; failed runs hold one job per annotation."""
    jobs = [
        {"id": job, "name": f"job {job}", "conclusion": "failure", "html_url": f"https://github.test/jobs/{job}"}
        for job in annotations or {}
    ]
    return [
        ("GET", r"repos/acme/app/actions/runs\?head_sha=.*", [{"ok": {"workflow_runs": r}} for r in replies]),
        ("GET", r"repos/acme/app/actions/runs/\d+/jobs.*", [{"ok": {"jobs": jobs}}]),
        *(
            ("GET", rf"repos/acme/app/check-runs/{job}/annotations.*", [{"ok": [{"message": text}]}])
            for job, text in (annotations or {}).items()
        ),
    ]


def pull(project: Project, base: str = "develop", sha: str | None = None) -> list:
    pr = {
        "number": 5,
        "html_url": "https://github.test/pull/5",
        "title": "[TASK-012] Checkout total",
        "base": {"ref": base},
        "head": {"sha": sha or project.head},
    }
    return [("GET", r"repos/acme/app/pulls\?.*", [{"ok": [pr]}])]


CREATED = {"ok": {"number": 5, "html_url": "https://github.test/pull/5"}}
NO_PULL = ("GET", r"repos/acme/app/pulls\?.*", [{"ok": []}])


class TestPush:
    def test_should_push_and_open_pull_request_from_task_doc_when_branch_is_clean(self, project: Project) -> None:
        project.routes([NO_PULL, ("POST", "repos/acme/app/pulls", [CREATED])])
        out = project.ship("push").stdout
        assert "https://github.test/pull/5" in out
        assert git(project.remote, "rev-parse", project.branch) == project.head
        [(_, body)] = project.calls("POST")
        assert (body["base"], body["head"], body["title"]) == ("develop", project.branch, "[TASK-012] Checkout total")
        assert "The total includes VAT." in body["body"]
        assert "- [x] AC-1" in body["body"] and "3 passed" in body["body"]
        assert "## Files" not in body["body"]

    def test_should_reuse_the_open_pull_request_when_pushed_again(self, project: Project) -> None:
        project.routes(pull(project))
        assert "pull/5" in project.ship("push").stdout
        assert not project.calls("POST")

    def test_should_use_the_given_body_when_a_body_file_is_passed(self, project: Project, tmp_path: Path) -> None:
        body = tmp_path / "body.md"
        body.write_text("Written by hand")
        project.routes([*pull(project), ("PATCH", "repos/acme/app/pulls/5", [CREATED])])
        project.ship("push", "--body-file", str(body))
        assert project.calls("PATCH") == [("repos/acme/app/pulls/5", {"body": "Written by hand"})]

    def test_should_push_nothing_when_verify_fails(self, project: Project) -> None:
        project.write("left-over.txt", "x")
        assert "not committed" in project.ship("push", expect=1).stderr
        assert project.branch not in git(project.remote, "branch", "--list")

    def test_should_refuse_when_gh_is_missing(self, project: Project, tmp_path: Path) -> None:
        only_git = tmp_path / "only-git"
        only_git.mkdir()
        git_binary = subprocess.run(["which", "git"], capture_output=True, text=True, check=True).stdout.strip()
        (only_git / "git").symlink_to(git_binary)
        project.env["PATH"] = str(only_git)
        assert "gh is not installed" in project.ship("push", expect=1).stderr


class TestCi:
    def test_should_pass_when_every_run_succeeded(self, project: Project) -> None:
        project.routes(ci_routes([workflow_run()]))
        assert "CI passed" in project.ship("ci").stdout

    def test_should_wait_when_runs_have_not_started_or_finished(self, project: Project) -> None:
        project.routes(ci_routes([], [workflow_run("queued", None)], [workflow_run()]))
        assert "CI passed" in project.ship("ci", "--interval", "0").stdout

    def test_should_name_the_failed_job_when_ci_is_red(self, project: Project) -> None:
        project.routes(ci_routes([workflow_run(conclusion="failure")], annotations={71: "exit code 1"}))
        out = project.ship("ci", expect=1)
        assert "job 71" in out.stderr and "https://github.test/jobs/71" in out.stderr

    def test_should_exit_differently_when_github_is_out_of_credit(self, project: Project) -> None:
        project.routes(ci_routes([workflow_run(conclusion="failure")], annotations={71: NO_CREDIT, 72: NO_CREDIT}))
        err = project.ship("ci", expect=CREDIT_EXIT).stderr
        assert "spending limit" in err and "--without-ci" in err

    def test_should_be_red_when_one_job_really_failed_and_others_lacked_credit(self, project: Project) -> None:
        project.routes(ci_routes([workflow_run(conclusion="failure")], annotations={71: NO_CREDIT, 72: "exit 1"}))
        err = project.ship("ci", expect=1).stderr
        assert "job 72" in err

    def test_should_say_ci_did_not_run_when_no_run_ever_starts(self, project: Project) -> None:
        project.routes(ci_routes([]))
        err = project.ship("ci", "--interval", "0", "--grace", "0", expect=CREDIT_EXIT).stderr
        assert "no workflow run" in err

    def test_should_stop_waiting_when_the_timeout_passes(self, project: Project) -> None:
        project.routes(ci_routes([workflow_run("in_progress", None)]))
        err = project.ship("ci", "--interval", "0", "--timeout", "0", expect=PENDING_EXIT).stderr
        assert "still running" in err

    def test_should_judge_only_the_newest_run_when_a_workflow_was_run_again(self, project: Project) -> None:
        old, new = workflow_run(conclusion="failure", run_id=7), workflow_run(run_id=8)
        project.routes(ci_routes([new, old], annotations={71: "exit code 1"}))
        project.ship("ci")


class TestMerge:
    MERGED = ("PUT", "repos/acme/app/pulls/5/merge", [{"ok": {"merged": True}}])

    def test_should_merge_the_checked_commit_when_ci_passed(self, project: Project) -> None:
        project.routes([*pull(project), *ci_routes([workflow_run()]), self.MERGED])
        head = project.head
        assert "merged" in project.ship("merge").stdout
        [(_, body)] = project.calls("PUT")
        assert body["sha"] == head and body["merge_method"] == "merge"
        assert project.branch == "develop"

    @pytest.mark.parametrize(
        ("runs", "annotations", "reason"),
        [
            ([workflow_run(conclusion="failure")], {71: "exit code 1"}, "CI failed"),
            ([workflow_run("in_progress", None)], {}, "still running"),
            ([workflow_run(conclusion="failure")], {71: NO_CREDIT}, "--without-ci"),
            ([], {}, "--without-ci"),
        ],
    )
    def test_should_refuse_when_ci_did_not_pass(
        self, project: Project, runs: list[dict], annotations: dict[int, str], reason: str
    ) -> None:
        project.routes([*pull(project), *ci_routes(runs, annotations=annotations), self.MERGED])
        assert reason in project.ship("merge", expect=1).stderr
        assert not project.calls("PUT")

    def test_should_record_local_gates_when_github_is_out_of_credit(self, project: Project) -> None:
        runs = [workflow_run(conclusion="failure")]
        project.routes([*pull(project), *ci_routes(runs, annotations={71: NO_CREDIT}), self.MERGED])
        project.ship("merge", "--without-ci", "make check: exit 0")
        [(_, body)] = project.calls("PUT")
        assert "make check: exit 0" in body["commit_message"]

    def test_should_refuse_without_ci_when_ci_is_red(self, project: Project) -> None:
        runs = [workflow_run(conclusion="failure")]
        project.routes([*pull(project), *ci_routes(runs, annotations={71: "exit code 1"}), self.MERGED])
        assert "CI failed" in project.ship("merge", "--without-ci", "trust me", expect=1).stderr
        assert not project.calls("PUT")

    def test_should_refuse_when_the_pull_request_targets_main(self, project: Project) -> None:
        project.routes([*pull(project, base="main"), *ci_routes([workflow_run()]), self.MERGED])
        assert "the user merges" in project.ship("merge", expect=1).stderr
        assert not project.calls("PUT")

    def test_should_refuse_when_local_commits_are_not_pushed(self, project: Project) -> None:
        project.routes([*pull(project, sha="0" * 40), *ci_routes([workflow_run()]), self.MERGED])
        assert "push" in project.ship("merge", expect=1).stderr
        assert not project.calls("PUT")

    def test_should_report_githubs_reason_when_the_merge_is_rejected(self, project: Project) -> None:
        rejected = ("PUT", "repos/acme/app/pulls/5/merge", [{"error": "Pull Request is not mergeable (HTTP 405)"}])
        project.routes([*pull(project), *ci_routes([workflow_run()]), rejected])
        assert "not mergeable" in project.ship("merge", expect=1).stderr


class TestRelease:
    def _develop_ahead(self, project: Project) -> None:
        git(project.repo, "push", "-q", "origin", f"{project.branch}:develop")

    def test_should_tag_and_open_a_pull_request_to_main_when_a_release_is_pushed(self, project: Project) -> None:
        self._develop_ahead(project)
        project.routes([NO_PULL, ("POST", "repos/acme/app/pulls", [CREATED])])
        project.flow("release", "0.1.0", "--all")
        project.ship("push")
        assert git(project.remote, "rev-parse", "v0.1.0^{commit}") == project.head
        [(_, body)] = project.calls("POST")
        assert (body["base"], body["head"], body["title"]) == ("main", "release/v0.1.0", "Release v0.1.0")
        assert "[TASK-012] Add checkout total" in body["body"]

    def test_should_refuse_to_move_a_tag_when_the_release_changed_after_it(self, project: Project) -> None:
        self._develop_ahead(project)
        project.routes([NO_PULL, ("POST", "repos/acme/app/pulls", [CREATED])])
        project.flow("release", "0.1.0", "--all")
        project.ship("push")
        project.commit("fix.py", "[RELEASE 0.1.0] Fix after the tag")
        err = project.ship("push", expect=1).stderr
        assert "never moves" in err and re.search(r"0\.1\.1", err)

    def test_should_leave_the_merge_to_the_user_when_on_a_release_branch(self, project: Project) -> None:
        self._develop_ahead(project)
        project.flow("release", "0.1.0", "--all")
        assert "the user merges" in project.ship("merge", expect=1).stderr
