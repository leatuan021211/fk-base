"""build_plugin.py packs the kit as it is in the repo, and the packed kit works on its own."""

import json
import os
import re
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

from conftest import AGENTS, REPO, SKILLS


@pytest.fixture(scope="module")
def plugin(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """The built zip, unpacked where Claude Code keeps plugins in a home folder."""
    home = tmp_path_factory.mktemp("home")
    archive = home / "fk-kit.zip"
    command = [sys.executable, str(REPO / "build_plugin.py"), "--version", "1.2.3", "--out", str(archive)]
    subprocess.run(command, check=True)
    folder = home / ".claude" / "plugins" / "cache" / "fk-kit"
    with zipfile.ZipFile(archive) as packed:
        assert not [n for n in packed.namelist() if re.search(r"[\[\]]", n)]
        packed.extractall(folder)
    return folder


class TestPlugin:
    def test_should_hold_every_skill_and_agent_when_built(self, plugin: Path) -> None:
        assert json.loads((plugin / ".claude-plugin" / "plugin.json").read_text())["version"] == "1.2.3"
        assert {p.name for p in (plugin / "skills").iterdir()} == {p.name for p in SKILLS.glob("fk-*")}
        for agent in AGENTS.glob("*.md"):
            assert (plugin / "agents" / agent.name).read_bytes() == agent.read_bytes()

    def test_should_find_the_workspace_scripts_when_only_the_plugin_is_installed(
        self, plugin: Path, tmp_path: Path
    ) -> None:
        body = (plugin / "skills" / "fk-workspace" / "SKILL.md").read_text(encoding="utf-8")
        locator = re.search(r"^FKW=.*$", body, re.M)
        assert locator
        home = plugin.parents[3]
        found = subprocess.run(
            ["bash", "-c", f'{locator.group(0)}\nprintf %s "$FKW"'],
            cwd=tmp_path,
            env={**os.environ, "HOME": str(home)},
            capture_output=True,
            text=True,
            check=True,
        ).stdout
        assert Path(found) == plugin / "skills" / "fk-workspace"

    def test_should_block_product_code_when_the_plugin_hook_runs(self, plugin: Path, tmp_path: Path) -> None:
        hooks = json.loads((plugin / "hooks" / "hooks.json").read_text())["hooks"]["PreToolUse"]
        payload = {"cwd": str(tmp_path), "agent_type": "fk-kit:planner", "tool_input": {"file_path": "backend/x.py"}}
        result = subprocess.run(
            ["bash", "-c", hooks[0]["hooks"][0]["command"]],
            input=json.dumps(payload),
            env={**os.environ, "CLAUDE_PLUGIN_ROOT": str(plugin)},
            text=True,
            check=False,
        )
        assert result.returncode == 2
