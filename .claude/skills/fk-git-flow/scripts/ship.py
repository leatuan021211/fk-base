#!/usr/bin/env python3
"""The GitHub side of the branch conventions (ADR-0005): push, pull request, CI, merge.

usage:
  ship.py push [--body-file FILE]     verify, push the branch, open its pull request or reuse the open one
                                      (task branch -> develop; release branch -> tag it, then -> main)
  ship.py ci [--timeout 2400]         wait for GitHub Actions on HEAD
  ship.py merge [--without-ci TEXT]   merge the pull request into develop, only when CI passed for HEAD;
                                      TEXT is the local gate result, accepted only when CI could not run

Exit codes: 0 done or CI passed, 1 refused or CI failed, 3 CI could not run (GitHub is out of
credit, Actions is off, or no workflow matched), 4 still running at the timeout.

Every call goes through `gh api` (REST): `gh pr ...` needs GraphQL, which cloud sessions block.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Any
from urllib.parse import quote

import gitflow as flow
from gitflow import FlowError, git

EXIT_CI_COULD_NOT_RUN = 3
EXIT_STILL_RUNNING = 4
GREEN = ("success", "skipped", "neutral")
# GitHub starts no runner and leaves this annotation on the job, e.g. "The job was not started because
# recent account payments have failed or your spending limit needs to be increased."
NO_CREDIT = re.compile(r"not started because.*(payment|spending limit|billing|budget)", re.I | re.S)
PASSED, FAILED, RUNNING, NOT_RUN = "passed", "failed", "running", "not run"


def slug() -> str:
    url = git("remote", "get-url", "origin")
    match = re.search(r"([^/:]+/[^/:]+?)(?:\.git)?/?$", url)
    if not match:
        raise FlowError(f"cannot read owner/repo from the origin URL {url}")
    return match[1]


def api(method: str, path: str, body: dict[str, Any] | None = None) -> Any:
    command = ["gh", "api", "-X", method, f"repos/{slug()}/{path}"]
    if body is not None:
        command += ["--input", "-"]
    try:
        result = subprocess.run(command, input=json.dumps(body or {}), capture_output=True, text=True, check=False)
    except FileNotFoundError:
        raise FlowError("gh is not installed: https://cli.github.com, then `gh auth login`") from None
    if result.returncode != 0:
        raise FlowError(f"GitHub refused {method} {path}: {result.stderr.strip() or result.stdout.strip()}")
    return json.loads(result.stdout or "null")


# ---------------------------------------------------------------- pull request


def open_pull(branch: str) -> dict[str, Any] | None:
    owner = slug().split("/")[0]
    pulls = api("GET", f"pulls?state=open&head={quote(f'{owner}:{branch}', safe='')}")
    return pulls[0] if pulls else None


def task_sections(task: str) -> str:
    """Summary, checklist and evidence of the TASK doc: what a reviewer needs, already written."""
    docs = [p for p in sorted((flow.toplevel() / "specs" / "tasks").glob(f"{task}-*.md")) if ".vi." not in p.name]
    if not docs:
        return ""
    text = docs[0].read_text(encoding="utf-8")
    wanted = ("Summary", "Definition of done", "Evidence")
    sections = re.findall(r"^## (.+?)\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    parts = [f"## {name}\n{body.strip()}" for name, body in sections if name.split(" (")[0] in wanted]
    return "\n\n".join([*parts, f"Task: `{docs[0].relative_to(flow.toplevel()).as_posix()}`"])


def describe(branch: str) -> tuple[str, str]:
    kind = flow.branch_kind(branch)
    assert kind, "verify() accepted the branch name"
    base = flow.base_ref(flow.target(branch))
    if kind[0] == "release":
        subjects = git("log", "--reverse", "--no-merges", "--cherry-pick", "--right-only", "--format=- %s", f"{base}...HEAD")
        return f"Release v{kind[1]['version']}", f"## Changes\n{subjects}"
    task = kind[1]["task"]
    title = (flow.task_doc(task) or {}).get("title")
    subject = git("log", "--reverse", "--format=%s", f"{base}..HEAD").splitlines()[0]
    return f"[{task}] {title}" if title else subject, task_sections(task) or git("log", "--reverse", "--format=- %s", f"{base}..HEAD")


def tag_release(version: str) -> str:
    tag = f"v{version}"
    if flow.git_ok("show-ref", "--verify", "--quiet", f"refs/tags/{tag}"):
        if git("rev-parse", f"{tag}^{{commit}}") != git("rev-parse", "HEAD"):
            major, minor, patch = version.split(".")
            raise FlowError(
                f"{tag} already marks another commit, and a published version never moves: "
                f"cut {major}.{minor}.{int(patch) + 1} instead"
            )
        return tag
    git("tag", "-a", tag, "-m", f"Release {version}")
    return tag


def push(body_file: str | None) -> str:
    branch = flow.current_branch()
    flow.fetch(flow.target(branch), flow.DEVELOP)
    print("\n".join(flow.verify()))
    pull = open_pull(branch)  # before the push: a missing or logged-out gh leaves nothing half done
    kind = flow.branch_kind(branch)
    refs = [branch]
    if kind and kind[0] == "release":
        refs.append(f"refs/tags/{tag_release(kind[1]['version'])}")
    git("push", "--atomic", "-u", "origin", *refs)
    written = Path(body_file).read_text(encoding="utf-8") if body_file else None
    if pull is None:
        title, body = describe(branch)
        payload = {"title": title, "head": branch, "base": flow.target(branch), "body": written or body}
        pull = api("POST", "pulls", payload)
    elif written:
        api("PATCH", f"pulls/{pull['number']}", {"body": written})
    return pull["html_url"]


# ---------------------------------------------------------------- CI


def why_red(run: dict[str, Any]) -> tuple[list[str], list[str]]:
    """(real failures, jobs GitHub never started for lack of credit) of one red workflow run."""
    failures, unpaid = [], []
    jobs = api("GET", f"actions/runs/{run['id']}/jobs?per_page=100")["jobs"]
    for job in jobs:
        if job["conclusion"] in GREEN:
            continue
        notes = [note["message"] for note in api("GET", f"check-runs/{job['id']}/annotations?per_page=50")]
        blocked = next((note for note in notes if NO_CREDIT.search(note)), None)
        if blocked:
            unpaid.append(blocked)
        else:
            failures.append(f"{job['name']} ({job['conclusion']}): {job['html_url']}")
    if not failures and not unpaid:
        failures.append(f"{run['name']} ({run['conclusion']}): {run['html_url']}")
    return failures, unpaid


def ci_state(sha: str) -> tuple[str, str]:
    runs = api("GET", f"actions/runs?head_sha={sha}&per_page=100")["workflow_runs"]
    newest: dict[tuple[int, str], dict[str, Any]] = {}
    for run in sorted(runs, key=lambda item: item["id"]):
        newest[run["workflow_id"], run["event"]] = run
    if not newest:
        return NOT_RUN, "no workflow run started for this commit"
    if any(run["status"] != "completed" for run in newest.values()):
        return RUNNING, "CI is still running"
    failures: list[str] = []
    unpaid: list[str] = []
    for run in newest.values():
        if run["conclusion"] not in GREEN:
            real, blocked = why_red(run)
            failures += real
            unpaid += blocked
    if failures:
        return FAILED, "CI failed:\n  " + "\n  ".join(failures)
    if unpaid:
        return NOT_RUN, f"GitHub is out of credit: {unpaid[0]}"
    return PASSED, f"CI passed for {sha[:7]}"


LOCAL_GATES = 'run the same gates here (make check), then: ship.py merge --without-ci "<command>: <result>"'


def ci(timeout: float, interval: float, grace: float) -> int:
    sha = git("rev-parse", "HEAD")
    started = time.monotonic()
    while True:
        state, text = ci_state(sha)
        waited = time.monotonic() - started
        missing = state == NOT_RUN and text.startswith("no workflow run")
        if state == PASSED:
            print(text)
            return 0
        if state == FAILED:
            print(text, file=sys.stderr)
            return 1
        if state == NOT_RUN and (not missing or waited >= grace):
            print(f"CI could not run. {text}\n{LOCAL_GATES}", file=sys.stderr)
            return EXIT_CI_COULD_NOT_RUN
        if state == RUNNING and waited >= timeout:
            print(f"{text} after {waited:.0f} s", file=sys.stderr)
            return EXIT_STILL_RUNNING
        time.sleep(interval)


# ---------------------------------------------------------------- merge


def merge(without_ci: str | None) -> str:
    branch = flow.current_branch()
    if flow.target(branch) == flow.MAIN:
        raise FlowError("a release goes live when the user merges its pull request on GitHub")
    flow.verify()
    pull = open_pull(branch)
    if pull is None:
        raise FlowError(f"no open pull request for {branch}: run ship.py push")
    base = pull["base"]["ref"]
    if base == flow.MAIN:
        raise FlowError(f"{pull['html_url']} targets {base}: only the user merges into {base}")
    sha = git("rev-parse", "HEAD")
    if pull["head"]["sha"] != sha:
        raise FlowError("the pull request does not hold your last commit: run ship.py push, then ship.py ci")
    state, text = ci_state(sha)
    if state != PASSED and not (state == NOT_RUN and without_ci):
        raise FlowError(f"{text}\n{LOCAL_GATES}" if state == NOT_RUN else text)
    message = pull["title"] if state == PASSED else f"{pull['title']}\n\nCI did not run ({text}). Local gates: {without_ci}"
    api("PUT", f"pulls/{pull['number']}/merge", {"merge_method": "merge", "sha": sha, "commit_message": message})
    flow.fetch(base)
    git("switch", base) if flow.branch_exists(base) else git("switch", "-c", base, f"origin/{base}")
    git("merge", "--ff-only", f"origin/{base}")
    return f"merged {pull['html_url']} into {base}"


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("push")
    p.add_argument("--body-file")
    p = sub.add_parser("ci")
    p.add_argument("--timeout", type=float, default=2400, help="seconds to wait for a running CI")
    p.add_argument("--interval", type=float, default=20, help="seconds between two looks")
    p.add_argument("--grace", type=float, default=120, help="seconds to wait for the first run to appear")
    p = sub.add_parser("merge")
    p.add_argument("--without-ci", metavar="TEXT")
    args = parser.parse_args(argv)
    try:
        if args.command == "push":
            print(push(args.body_file))
        elif args.command == "ci":
            return ci(args.timeout, args.interval, args.grace)
        else:
            print(merge(args.without_ci))
    except FlowError as error:
        print(f"ship: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
