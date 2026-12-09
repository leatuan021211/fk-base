"""Black-box tests for the kit scripts: each one runs through its CLI, as agents run it."""

import os
import shutil
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
SKILLS = REPO / ".claude" / "skills"
AGENTS = REPO / ".claude" / "agents"
BACKEND = REPO / "backend"
TIMEOUT_SECONDS = 600

Runner = Callable[..., subprocess.CompletedProcess[str]]


def script(skill: str, name: str) -> Path:
    return SKILLS / skill / "scripts" / name


@pytest.fixture
def run() -> Runner:
    """run(skill, script, *args, cwd=None, expect=None) -> CompletedProcess (stdout+stderr text)."""

    def _run(
        skill: str,
        name: str,
        *args: str,
        cwd: Path | None = None,
        expect: int | None = None,
        env: dict[str, str] | None = None,
    ) -> subprocess.CompletedProcess[str]:
        path = script(skill, name)
        interpreter = ["bash"] if path.suffix == ".sh" else [sys.executable]
        result = subprocess.run(
            [*interpreter, str(path), *args],
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=TIMEOUT_SECONDS,
            env={**os.environ, **(env or {})},
            check=False,
        )
        if expect is not None:
            assert result.returncode == expect, f"exit {result.returncode}\n{result.stdout}\n{result.stderr}"
        return result

    return _run


@pytest.fixture
def specs(tmp_path: Path, run: Runner) -> Path:
    """A fresh specs/ workspace created by fk-workspace init.sh."""
    run("fk-workspace", "init.sh", str(tmp_path), expect=0)
    return tmp_path / "specs"


def write_twins(specs_dir: Path, rel: str, en_text: str, vi_text: str | None = None) -> Path:
    """Write an EN doc and its VI twin (lang: vi, source_version = EN version)."""
    en = specs_dir / rel
    en.parent.mkdir(parents=True, exist_ok=True)
    en.write_text(en_text, encoding="utf-8")
    vi_body = vi_text if vi_text is not None else en_text
    vi_body = vi_body.replace("lang: en", "lang: vi\nsource_version: 1", 1)
    en.with_name(en.name.replace(".md", ".vi.md")).write_text(vi_body, encoding="utf-8")
    return en


def requires(binary: str) -> pytest.MarkDecorator:
    return pytest.mark.skipif(shutil.which(binary) is None, reason=f"{binary} not installed")
