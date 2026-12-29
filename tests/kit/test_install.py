"""install.sh replaces the kit's own files only, and keeps what it replaced where Claude Code does not load it."""

import os
import subprocess
from pathlib import Path
from typing import NamedTuple

import pytest

from conftest import AGENTS, REPO, SKILLS

INSTALLER = REPO / "install.sh"
KIT_SKILLS = {path.name for path in SKILLS.glob("fk-*")}
KIT_AGENTS = {path.name for path in AGENTS.glob("*.md")}
SETTINGS = '{"model": "opus"}'
USER_FILES = {"skills/my-notes/SKILL.md": "my own skill", "agents/my-agent.md": "my own agent"}
EDITED = ("skills/fk-verify/SKILL.md", "agents/verifier.md")


class Installed(NamedTuple):
    home: Path
    claude: Path  # the .claude folder the kit went into
    first: dict[str, bytes]  # the kit's files between the two installs


def install(home: Path, target: str) -> None:
    subprocess.run(["bash", str(INSTALLER), target], env={**os.environ, "HOME": str(home)}, check=True)


def names(folder: Path) -> set[str]:
    return {path.name for path in folder.iterdir()}


def contents(folder: Path) -> dict[str, bytes]:
    return {str(path.relative_to(folder)): path.read_bytes() for path in folder.rglob("*") if path.is_file()}


@pytest.fixture(scope="module", params=["user", "project"])
def installed(request: pytest.FixtureRequest, tmp_path_factory: pytest.TempPathFactory) -> Installed:
    """The kit installed twice next to a user's own files; two kit files were edited in between."""
    root = tmp_path_factory.mktemp(request.param)
    home, project = root / "home", root / "project"
    claude = (home if request.param == "user" else project) / ".claude"
    target = "--user" if request.param == "user" else str(project)
    for folder in (home / ".claude", project):
        folder.mkdir(parents=True)
    (home / ".claude/settings.json").write_text(SETTINGS)
    for rel, text in USER_FILES.items():
        (claude / rel).parent.mkdir(parents=True)
        (claude / rel).write_text(text)

    install(home, target)
    assert not (claude / "fk-backup").exists(), "nothing was replaced yet"
    for rel in EDITED:
        (claude / rel).write_text("edited by the user")
    first = {
        rel: data
        for rel, data in contents(claude).items()
        if rel.startswith(("skills/", "agents/")) and rel not in USER_FILES
    }
    install(home, target)
    return Installed(home, claude, first)


class TestUpgrade:
    def test_should_move_merged_skills_away_when_an_older_kit_is_installed(self, tmp_path: Path) -> None:
        skills = tmp_path / ".claude" / "skills"
        for name in ("fk-py-quality", "fk-next-ux", "fk-my-own"):
            (skills / name).mkdir(parents=True)
            (skills / name / "SKILL.md").write_text(name)
        install(tmp_path, "--user")
        assert names(skills) == KIT_SKILLS | {"fk-my-own"}
        (backup,) = (tmp_path / ".claude" / "fk-backup").iterdir()
        assert names(backup / "skills") == {"fk-py-quality", "fk-next-ux"}


class TestInstallTwice:
    def test_should_hold_only_the_kit_and_the_users_own_when_skills_are_listed(self, installed: Installed) -> None:
        assert names(installed.claude / "skills") == KIT_SKILLS | {"my-notes"}
        assert names(installed.claude / "agents") == KIT_AGENTS | {"my-agent.md"}

    def test_should_keep_the_first_install_in_one_backup_folder_when_replaced(self, installed: Installed) -> None:
        backups = list((installed.claude / "fk-backup").glob("*"))
        assert len(backups) == 1
        assert contents(backups[0]) == installed.first

    def test_should_install_the_kits_version_when_a_kit_file_was_edited(self, installed: Installed) -> None:
        for rel in EDITED:
            assert (installed.claude / rel).read_bytes() == (REPO / ".claude" / rel).read_bytes()

    def test_should_leave_the_users_files_unchanged_when_they_are_not_part_of_the_kit(
        self, installed: Installed
    ) -> None:
        assert (installed.home / ".claude/settings.json").read_text() == SETTINGS
        for rel, text in USER_FILES.items():
            assert (installed.claude / rel).read_text() == text
