#!/usr/bin/env python3
"""PreToolUse hook: no work starts on a branch that breaks the naming convention.

usage: branch_guard.py        run as a hook: reads the hook JSON on stdin

It refuses, before the tool runs:
- creating or renaming a branch to a name off the convention (git switch -c, checkout -b, branch, worktree add -b)
- git commit on main, develop or a branch with a bad name, and git push of a bad name
- editing a file outside specs/ while on such a branch (TASK docs come before the branch, so specs/ stays open)

It acts only in a repository that uses fk-git-flow: .githooks/pre-commit names it. Unlike git hooks it needs no
setup per clone. A command it cannot parse is allowed: the git hooks and CI check the names again.
Exit 0 allows the call, exit 2 blocks it and tells the fix.
"""

import json
import re
import shlex
import subprocess
import sys
from pathlib import Path

from gitflow import EXPECTED_BRANCH, PROTECTED, branch_kind

BLOCK = 2
SEPARATORS = set(";&|()\n")
CREATE_FLAGS = {"switch": {"-c", "-C", "--create", "--force-create"}, "checkout": {"-b", "-B"}, "worktree": {"-b", "-B"}}
RENAME_FLAGS = {"-m", "-M", "--move", "-c", "-C", "--copy"}
VALUE_FLAGS = {"-o", "--push-option", "--receive-pack", "--exec", "--repo"}
START = f'python3 "{Path(__file__).resolve().parent / "gitflow.py"}" start TASK-xxx   (add --bug for a bug)'


def git(cwd: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, check=False).stdout.strip()


def uses_convention(cwd: Path) -> bool:
    top = git(cwd, "rev-parse", "--show-toplevel")
    hook = Path(top) / ".githooks" / "pre-commit"
    return bool(top) and hook.is_file() and "fk-git-flow" in hook.read_text(encoding="utf-8")


def bad_name(name: str) -> str | None:
    if re.search(r"[$`]", name) or name in PROTECTED or branch_kind(name):
        return None  # a shell variable is checked by the git hooks
    return f"branch '{name}' breaks the naming convention; expected {EXPECTED_BRANCH}.\nStart it with: {START}"


def bad_place(branch: str, action: str) -> str | None:
    """Why no work may happen on this branch. A detached HEAD (rebase, CI) is left alone."""
    if not branch:
        return None
    if branch in PROTECTED:
        return f"{action} on '{branch}' is not allowed: each task has its own branch.\nStart it with: {START}"
    if bad_name(branch):
        return (
            f"{action} on '{branch}' is not allowed: the name breaks the convention, expected {EXPECTED_BRANCH}.\n"
            f"Rename it: git branch -m feature/TASK-xxx_short-slug"
        )
    return None


def segments(command: str) -> list[list[str]]:
    lexer = shlex.shlex(command.replace("\\\n", " ").replace("\n", " ; "), posix=True, punctuation_chars=";&|()")
    lexer.whitespace_split = True
    lexer.commenters = ""
    found: list[list[str]] = [[]]
    for token in lexer:
        if token and set(token) <= SEPARATORS:
            found.append([])
        else:
            found[-1].append(token)
    return [words for words in found if words]


def new_branch(verb: str, args: list[str]) -> str | None:
    """The branch name that this git call would create or rename to."""
    if verb in CREATE_FLAGS:
        if verb == "worktree" and args[:1] != ["add"]:
            return None
        for flag, value in zip(args, args[1:], strict=False):
            if flag in CREATE_FLAGS[verb]:
                return value
        return next((a.split("=", 1)[1] for a in args if a.startswith(("--create=", "--force-create="))), None)
    if verb == "branch":
        names = [a for a in args if not a.startswith("-")]
        flags = {a for a in args if a.startswith("-")}
        if names and flags & RENAME_FLAGS:
            return names[-1]
        if names and flags <= {"-f", "--force", "--track", "-t", "--no-track", "-q", "--quiet"}:
            return names[0]
    return None


def pushed(args: list[str], branch: str) -> list[str]:
    if {"--delete", "-d", "--tags"} & set(args):
        return []
    skip = {i + 1 for i, a in enumerate(args) if a in VALUE_FLAGS}
    refs = [a for i, a in enumerate(args) if not a.startswith("-") and i not in skip][1:]
    targets = [ref.lstrip("+").rsplit(":", 1)[-1].removeprefix("refs/heads/") for ref in refs]
    names = [branch if t in ("HEAD", "@") else t for t in targets if t and not t.startswith("refs/")] or [branch]
    return [n for n in names if n and not re.fullmatch(r"v\d+\.\d+\.\d+", n)]  # a release tag


def check_command(command: str, cwd: Path) -> str | None:
    branches: dict[Path, str] = {}  # what an earlier part of the same command switched to
    for words in segments(command):
        while words and re.match(r"^\w+=", words[0]):
            words = words[1:]
        if words[:1] == ["cd"] and len(words) > 1:
            cwd = (cwd / Path(words[1]).expanduser()).resolve()
            continue
        if words[:1] != ["git"]:
            continue
        args, where = words[1:], cwd
        while args and args[0].startswith("-"):
            if args[0] == "-C" and len(args) > 1:
                where = (where / Path(args[1]).expanduser()).resolve()
            args = args[2:] if args[0] in ("-C", "-c") else args[1:]
        if not args or not where.is_dir() or not uses_convention(where):
            continue
        verb, args = args[0], args[1:]
        branch = branches.get(where) or git(where, "branch", "--show-current")
        name = new_branch(verb, args)
        problem = None
        if name:
            problem = bad_name(name)
            if verb in ("switch", "checkout") or (verb == "branch" and RENAME_FLAGS & set(args)):
                branches[where] = name
        elif verb in ("switch", "checkout") and len(args) == 1 and not args[0].startswith("-"):
            if git(where, "rev-parse", "--verify", "--quiet", f"refs/heads/{args[0]}"):
                branches[where] = args[0]
        elif verb == "commit":
            problem = bad_place(branch, "a commit")
        elif verb == "push":
            problem = next((p for n in pushed(args, branch) if (p := bad_name(n))), None)
        if problem:
            return problem
    return None


def check_edit(raw: str, cwd: Path) -> str | None:
    target = (cwd / raw).resolve()
    folder = next((p for p in target.parents if p.is_dir()), cwd)
    if not uses_convention(folder):
        return None
    root = Path(git(folder, "rev-parse", "--show-toplevel")).resolve()
    if target.is_relative_to(root / "specs") or git(folder, "check-ignore", str(target)):
        return None
    return bad_place(git(folder, "branch", "--show-current"), f"editing {target.relative_to(root)}")


def main() -> int:
    if set(sys.argv[1:]) & {"-h", "--help"}:
        print(__doc__)
        return 0
    data = json.load(sys.stdin)
    tool_input = data.get("tool_input") or {}
    cwd = Path(data.get("cwd") or ".").resolve()
    path = tool_input.get("file_path") or tool_input.get("notebook_path")
    try:
        problem = check_edit(path, cwd) if path else check_command(tool_input.get("command") or "", cwd)
    except ValueError:  # quotes that shlex cannot pair, as in some heredocs
        return 0
    if problem:
        print(f"fk-git-flow: {problem}", file=sys.stderr)
        return BLOCK
    return 0


if __name__ == "__main__":
    sys.exit(main())
