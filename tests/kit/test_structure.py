"""The kit's own structure: skill and agent frontmatter, cross-references, routing, scripts."""

import re
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import AGENTS, REPO, SKILLS

MAX_DESCRIPTION = 1024
MAX_SKILL_LINES = 500
VALID_TOOLS = {"Read", "Grep", "Glob", "Bash", "Write", "Edit", "WebSearch", "WebFetch", "Skill", "Agent"}
NOT_SKILLS = {"fk-py", "fk-next", "fk-sec", "fk-test", "fk-headercheck", "fk-probe", "fk-e2e-db", "fk-assets-cache"}
FRONTMATTER = re.compile(r"^---\n(.*?)\n---\n", re.S)
SKILL_NAMES = sorted(p.name for p in SKILLS.iterdir() if (p / "SKILL.md").exists())
AGENT_NAMES = sorted(p.stem for p in AGENTS.glob("*.md"))
SCRIPTS = sorted(p for p in SKILLS.glob("*/scripts/*") if p.suffix in {".py", ".sh"})


def frontmatter(path: Path) -> dict[str, str]:
    match = FRONTMATTER.match(path.read_text(encoding="utf-8"))
    assert match, f"{path} has no frontmatter"
    meta: dict[str, str] = {}
    key = ""
    for line in match.group(1).splitlines():
        field = re.match(r"^([a-z_-]+):\s*(.*)$", line)
        if field:
            key = field.group(1)
            meta[key] = field.group(2).strip()
        elif key:
            meta[key] += " " + line.strip()
    return meta


def kit_text() -> dict[str, str]:
    texts = {f"skill {n}": (SKILLS / n / "SKILL.md").read_text(encoding="utf-8") for n in SKILL_NAMES}
    texts |= {f"agent {n}": (AGENTS / f"{n}.md").read_text(encoding="utf-8") for n in AGENT_NAMES}
    for doc in ("AGENTS.MD", "README.md", "README.vi.md"):
        texts[doc] = (REPO / doc).read_text(encoding="utf-8")
    return texts


@pytest.mark.parametrize("name", SKILL_NAMES)
class TestSkill:
    def test_should_have_valid_frontmatter_when_skill_is_listed(self, name: str) -> None:
        meta = frontmatter(SKILLS / name / "SKILL.md")
        assert meta.get("name") == name
        description = meta.get("description", "")
        assert 0 < len(description) <= MAX_DESCRIPTION
        assert not re.search(r"[<>]", description), "angle brackets render as XML in skill listings"
        assert re.search(r"\bUse\b", description), "description needs a 'Use when/after/for' trigger"

    def test_should_stay_short_when_skill_body_is_loaded(self, name: str) -> None:
        assert (SKILLS / name / "SKILL.md").read_text(encoding="utf-8").count("\n") <= MAX_SKILL_LINES

    def test_should_reference_existing_files_when_body_names_bundled_files(self, name: str) -> None:
        folder = SKILLS / name
        body = (folder / "SKILL.md").read_text(encoding="utf-8")
        for rel in set(re.findall(r"(?<![\w/$.-])((?:scripts|references)/[\w./-]+\.\w+|template\.md)", body)):
            assert (folder / rel).exists(), f"{name}: {rel} does not exist"

    def test_should_search_parent_skills_folder_when_locating_scripts(self, name: str) -> None:
        body = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
        for line in re.findall(r"^.*for [bd] in \.claude/skills.*$", body, re.M):
            assert "../.claude/skills" in line, f"{name}: locator misses ../.claude/skills (runs from backend/)"


@pytest.mark.parametrize("name", AGENT_NAMES)
class TestAgent:
    def test_should_have_valid_frontmatter_when_agent_is_listed(self, name: str) -> None:
        meta = frontmatter(AGENTS / f"{name}.md")
        assert meta.get("name") == name
        assert meta.get("description")
        tools = {t.strip() for t in meta.get("tools", "").split(",") if t.strip()}
        assert tools and tools <= VALID_TOOLS, tools - VALID_TOOLS
        for skill in re.findall(r"- (fk-[\w-]+)", meta.get("skills", "")):
            assert skill in SKILL_NAMES

    def test_should_follow_the_reply_contract_when_agent_answers(self, name: str) -> None:
        body = (AGENTS / f"{name}.md").read_text(encoding="utf-8")
        assert "STATUS: DONE | NEEDS_INPUT | BLOCKED" in body
        assert re.search(r"\*\*Never\*\* commit", body), "every agent states it never commits"

    def test_should_be_registered_when_agent_exists(self, name: str) -> None:
        for doc in ("AGENTS.MD", "README.md", "README.vi.md", "install.sh"):
            assert name in (REPO / doc).read_text(encoding="utf-8"), f"{name} missing from {doc}"


class TestCrossReferences:
    def test_should_name_only_existing_skills_when_docs_mention_fk_skills(self) -> None:
        unknown = {
            (where, ref)
            for where, text in kit_text().items()
            for ref in re.findall(r"\bfk-[a-z][a-z0-9-]*[a-z0-9]\b", text)
            if ref not in SKILL_NAMES and ref not in NOT_SKILLS
        }
        assert not unknown

    @pytest.mark.parametrize("name", SKILL_NAMES)
    def test_should_be_reachable_when_skill_exists(self, name: str) -> None:
        texts = kit_text()
        assert any(f"`{name}`" in t for w, t in texts.items() if w.startswith("agent ")), "no agent uses it"
        if name != "fk-workspace":
            assert f"`{name}`" in texts["skill fk-workspace"], "missing from the fk-workspace router"
        assert name in texts["README.md"] and name in texts["README.vi.md"]


@pytest.mark.parametrize("path", SCRIPTS, ids=lambda p: f"{p.parent.parent.name}/{p.name}")
class TestScripts:
    def test_should_parse_when_script_is_shipped(self, path: Path) -> None:
        command = ["bash", "-n", str(path)] if path.suffix == ".sh" else [sys.executable, "-m", "py_compile", str(path)]
        assert subprocess.run(command, capture_output=True, check=False).returncode == 0

    def test_should_print_usage_without_crashing_when_asked_for_help(self, path: Path) -> None:
        if path.suffix == ".sh":
            pytest.skip("shell scripts have no --help")
        result = subprocess.run(
            [sys.executable, str(path), "--help"], capture_output=True, text=True, timeout=60, check=False
        )
        assert "Traceback" not in result.stderr
        assert result.returncode in {0, 2}
        assert (result.stdout + result.stderr).strip()


class TestFrontmatterYaml:
    @pytest.mark.parametrize("name", SKILL_NAMES)
    def test_should_parse_skill_frontmatter_as_strict_yaml_when_loaded(self, name: str) -> None:
        yaml = pytest.importorskip("yaml")
        match = FRONTMATTER.match((SKILLS / name / "SKILL.md").read_text(encoding="utf-8"))
        assert match, f"{name} has no frontmatter"
        meta = yaml.safe_load(match.group(1))
        assert meta["name"] == name
        assert meta["description"].strip()

    @pytest.mark.parametrize("name", AGENT_NAMES)
    def test_should_parse_agent_frontmatter_as_strict_yaml_when_loaded(self, name: str) -> None:
        yaml = pytest.importorskip("yaml")
        match = FRONTMATTER.match((AGENTS / f"{name}.md").read_text(encoding="utf-8"))
        assert match, f"{name} has no frontmatter"
        assert yaml.safe_load(match.group(1))["name"] == name

    @pytest.mark.parametrize("name", AGENT_NAMES)
    def test_should_load_in_any_session_when_agent_frontmatter_is_read(self, name: str) -> None:
        blocked = {"hooks", "mcpServers", "permissionMode"}
        text = FRONTMATTER.match((AGENTS / f"{name}.md").read_text(encoding="utf-8")).group(1)
        assert not blocked & set(re.findall(r"^([A-Za-z_-]+):", text, re.M))
