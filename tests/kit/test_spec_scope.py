"""spec_scope.py keeps the spec-only agents inside specs/ and installs itself into settings."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import REPO, script

HOOK = script("fk-workspace", "spec_scope.py")
BLOCKED = 2


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    (tmp_path / "app" / ".git").mkdir(parents=True)
    return tmp_path / "app"


def call(cwd: Path, path: str, agent: str | None, key: str = "file_path") -> int:
    payload = {"cwd": str(cwd), "tool_input": {key: path}} | ({"agent_type": agent} if agent else {})
    return subprocess.run([sys.executable, str(HOOK)], input=json.dumps(payload), text=True, check=False).returncode


class TestSpecScopeHook:
    @pytest.mark.parametrize("agent", ["analyst", "architect", "planner", "ux-designer"])
    def test_should_block_product_code_when_agent_is_spec_only(self, repo: Path, agent: str) -> None:
        assert call(repo, "backend/x.py", agent) == BLOCKED
        assert call(repo, "specs/../backend/x.py", agent) == BLOCKED
        assert call(repo, "backend/x.ipynb", agent, "notebook_path") == BLOCKED

    def test_should_allow_specs_when_agent_is_spec_only(self, repo: Path) -> None:
        assert call(repo, "specs/requirements/REQ-001.md", "analyst") == 0

    def test_should_use_the_file_repository_when_session_starts_above_it(self, repo: Path) -> None:
        assert call(repo.parent, str(repo / "specs/a.md"), "planner") == 0
        assert call(repo.parent, str(repo / "backend/a.py"), "planner") == BLOCKED

    @pytest.mark.parametrize("agent", [None, "backend-engineer"])
    def test_should_allow_any_path_when_agent_is_not_spec_only(self, repo: Path, agent: str | None) -> None:
        assert call(repo, "backend/x.py", agent) == 0

    def test_should_block_when_the_agent_comes_from_a_plugin(self, repo: Path) -> None:
        assert call(repo, "backend/x.py", "fk-kit:analyst") == BLOCKED
        assert call(repo, "backend/x.py", "fk-kit:backend-engineer") == 0


class TestSpecScopeInstall:
    def test_should_keep_settings_and_add_each_hook_once_when_installed_twice(self, repo: Path) -> None:
        path = repo / ".claude" / "settings.json"
        path.parent.mkdir()
        path.write_text(json.dumps({"model": "opus"}))
        for _ in range(2):
            subprocess.run([sys.executable, str(HOOK), "--install", str(repo)], check=True)
        settings = json.loads(path.read_text())
        assert settings["model"] == "opus"
        assert len(settings["hooks"]["PreToolUse"]) == 2

    def test_should_not_block_when_the_script_is_missing(self, repo: Path) -> None:
        settings = json.loads((REPO / ".claude" / "settings.json").read_text())
        entries = settings["hooks"]["PreToolUse"]
        assert len(entries) == 2
        for entry in entries:
            command = entry["hooks"][0]["command"]
            result = subprocess.run(
                ["bash", "-c", command], env={"CLAUDE_PROJECT_DIR": str(repo), "PATH": "/usr/bin:/bin"}, check=False
            )
            assert result.returncode == 0
