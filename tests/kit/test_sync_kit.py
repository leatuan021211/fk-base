"""sync_kit.py copies the kit, removes upstream-deleted files and detects drift."""

import json
import subprocess
import sys
from pathlib import Path

from conftest import REPO

SYNC = REPO / "sync_kit.py"


def run(project: Path, *flags: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SYNC), str(project), *flags], capture_output=True, text=True, check=False
    )


class TestSyncKit:
    def test_should_match_the_checkout_when_synced_into_an_empty_project(self, tmp_path: Path) -> None:
        assert run(tmp_path).returncode == 0
        assert run(tmp_path, "--check").returncode == 0

    def test_should_report_changed_when_a_synced_file_is_edited(self, tmp_path: Path) -> None:
        run(tmp_path)
        (tmp_path / ".claude/skills/fk-adr/SKILL.md").write_text("edited")
        result = run(tmp_path, "--check")
        assert result.returncode == 1
        assert "changed .claude/skills/fk-adr/SKILL.md".replace(".claude/", "") in result.stdout

    def test_should_delete_a_file_removed_upstream_when_listed_in_the_manifest(self, tmp_path: Path) -> None:
        run(tmp_path)
        manifest = tmp_path / ".claude/fk-kit.manifest.json"
        data = json.loads(manifest.read_text())
        data["files"]["skills/fk-gone/SKILL.md"] = "0"
        manifest.write_text(json.dumps(data))
        stale = tmp_path / ".claude/skills/fk-gone/SKILL.md"
        stale.parent.mkdir(parents=True)
        stale.write_text("x")
        run(tmp_path)
        assert not stale.exists()
