"""The kit's own structure: skill and agent frontmatter, cross-references, routing, scripts."""

import functools
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import AGENTS, REPO, SKILLS

MAX_DESCRIPTION = 1024
MAX_SKILL_LINES = 500
# Claude Code lists skills within 1% of the context window (about 8,000 characters at 200k tokens)
# and drops the descriptions that do not fit.
MAX_LISTING = 8_000
DELIVERY = "fk-deliver"
VALID_TOOLS = {"Read", "Grep", "Glob", "Bash", "Write", "Edit", "WebSearch", "WebFetch", "Skill", "Agent"}
NOT_SKILLS = {
    "fk-py",
    "fk-next",
    "fk-sec",
    "fk-test",
    "fk-headercheck",
    "fk-probe",
    "fk-e2e-db",
    "fk-assets-cache",
    "fk-backup",
    "fk-kit",
}
FRONTMATTER = re.compile(r"^---\n(.*?)\n---\n", re.S)
GUIDES = sorted(str(p.relative_to(SKILLS)) for p in SKILLS.glob("*/*/guide.md"))
SKILL_NAMES = sorted(p.name for p in SKILLS.iterdir() if (p / "SKILL.md").exists())
AGENT_NAMES = sorted(p.stem for p in AGENTS.glob("*.md"))
SCRIPTS = sorted(p for p in SKILLS.glob("**/scripts/*") if p.suffix in {".py", ".sh"})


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


@functools.cache
def help_text(script_name: str, command: str = "") -> str:
    """The help of every script with this name: both scaffolds are called scaffold.py."""
    text = ""
    for path in (p for p in SCRIPTS if p.name == script_name):
        call = [sys.executable, str(path), *([command] if command else []), "--help"]
        result = subprocess.run(call, capture_output=True, text=True, timeout=60, check=False)
        text += result.stdout + result.stderr
    return text


def documented_flags(text: str) -> set[tuple[str, str, str]]:
    """(script, subcommand, --flag) for every kit script call in a text, `$VAR` locators included."""
    text = text.replace("\\\n", " ")
    python_scripts = {p.name for p in SCRIPTS if p.suffix == ".py"}
    variables = {name: file for name, file in re.findall(r"\b([A-Z_]+)=\S*?([a-z_]+\.py)\b", text)}
    calls = re.findall(r'(?:([a-z_]+\.py)|\$\{?([A-Z_]+)\}?)"?[ \t]+([^`#|;&\n]*)', text)
    found = set()
    for file, variable, arguments in calls:
        name = file or variables.get(variable, "")
        if name in python_scripts:
            command = re.match(r"[a-z][a-z-]+\b", arguments)
            for flag in set(re.findall(r"(?<![\w-])--[a-z][a-z-]*", arguments)) - {"--help"}:  # every script has it
                found.add((name, command.group(0) if command else "", flag))
    return found


def kit_text() -> dict[str, str]:
    texts = {f"skill {n}": (SKILLS / n / "SKILL.md").read_text(encoding="utf-8") for n in SKILL_NAMES}
    texts |= {f"guide {g}": (SKILLS / g).read_text(encoding="utf-8") for g in GUIDES}
    texts |= {f"agent {n}": (AGENTS / f"{n}.md").read_text(encoding="utf-8") for n in AGENT_NAMES}
    for doc in ("AGENTS.md", "README.md", "README.vi.md"):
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
        for rel in set(re.findall(r"(?<![\w/$.-])((?:scripts|references)/[\w./-]+\.\w+|template\.(?:md|html))", body)):
            assert (folder / rel).exists(), f"{name}: {rel} does not exist"

    def test_should_ship_every_reference_when_a_script_or_doc_names_one(self, name: str) -> None:
        folder = SKILLS / name
        sources = [*folder.glob("*.md"), *folder.glob("references/*.md"), *folder.glob("scripts/*.py")]
        for source in sources:
            for rel in re.findall(r"(?<![\w/.-])references/[\w-]+\.md", source.read_text(encoding="utf-8")):
                assert (folder / rel).exists(), f"{source.relative_to(SKILLS)} names {rel}, which does not exist"

    def test_should_find_its_scripts_when_a_command_uses_the_skill_folder(self, name: str) -> None:
        body = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
        folder = str(SKILLS / name)
        body = re.sub(r'\bS="\$\{CLAUDE_SKILL_DIR\}/\.\."', "", body.replace("$S/", "${CLAUDE_SKILL_DIR}/../"))
        for path in re.findall(r'\$\{CLAUDE_SKILL_DIR\}(/[^"\s`]+)', body):
            assert Path(folder + path).exists(), f"{name}: {path} does not exist"

    def test_should_set_each_variable_where_it_is_used_when_a_block_runs_alone(self, name: str) -> None:
        """Every Bash call is a new shell, so a path set in an earlier block is empty in the next one."""
        body = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
        for block in re.findall(r"^ *```bash\n(.*?)^ *```", body, re.S | re.M):
            used = set(re.findall(r'(?:python3|bash) "?\$\{?([A-Z_]+)', block)) - {"CLAUDE_SKILL_DIR"}
            assert used <= set(re.findall(r"\b([A-Z_]+)=", block)), f"{name}: unset variable in\n{block}"

    def test_should_not_search_for_itself_when_the_skill_folder_is_substituted(self, name: str) -> None:
        """fk-workspace keeps the search: agents preload it, and their `$FKW` calls rely on it."""
        body = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
        locators = re.findall(r"^.*for [bd] in \.claude/skills.*$", body, re.M)
        if name == "fk-workspace":
            assert locators and all("../.claude/skills" in line for line in locators), "must also run from backend/"
        else:
            assert not locators, f"{name}: use ${{CLAUDE_SKILL_DIR}}"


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

    def test_should_preload_the_shared_rules_when_agent_starts(self, name: str) -> None:
        skills = re.findall(r"- (fk-[\w-]+)", frontmatter(AGENTS / f"{name}.md").get("skills", ""))
        assert {"fk-workspace", "fk-agent-protocol"} <= set(skills)

    def test_should_name_its_reply_sections_when_agent_answers(self, name: str) -> None:
        body = (AGENTS / f"{name}.md").read_text(encoding="utf-8")
        assert "**Reply sections:**" in body
        assert "STATUS: DONE" not in body, "the reply format belongs to fk-agent-protocol"

    def test_should_be_registered_when_agent_exists(self, name: str) -> None:
        for doc in ("AGENTS.md", "README.md", "README.vi.md"):
            assert name in (REPO / doc).read_text(encoding="utf-8"), f"{name} missing from {doc}"


@pytest.mark.parametrize("guide", GUIDES)
class TestGuide:
    def test_should_be_listed_when_its_skill_is_loaded(self, guide: str) -> None:
        skill, topic, _ = guide.split("/")
        assert f"]({topic}/guide.md)" in (SKILLS / skill / "SKILL.md").read_text(encoding="utf-8")

    def test_should_name_only_files_that_exist_when_read_alone(self, guide: str) -> None:
        skill = guide.split("/")[0]
        body = (SKILLS / guide).read_text(encoding="utf-8")
        assert "CLAUDE_SKILL_DIR" not in body, "it is replaced in SKILL.md only; write <skill-name>"
        assert not body.startswith("---"), "a guide has no frontmatter"
        folder = (SKILLS / guide).parent
        for rel in re.findall(r"\]\(((?:references/|template)[\w./-]+)\)", body):
            assert (folder / rel).exists(), rel
        body = body.replace("$S/", f"<{skill}>/../")
        for path in re.findall(rf'<{skill}>(/[^"\s`]+)', body):
            assert Path(f"{SKILLS / skill}{path}").exists(), path

    def test_should_set_each_variable_where_it_is_used_when_a_block_runs_alone(self, guide: str) -> None:
        for block in re.findall(r"^ *```bash\n(.*?)^ *```", (SKILLS / guide).read_text(encoding="utf-8"), re.S | re.M):
            used = set(re.findall(r'(?:python3|bash) "?\$\{?([A-Z_]+)', block))
            assert used <= set(re.findall(r"\b([A-Z_]+)=", block)), block


class TestSharedRules:
    def test_should_hold_the_contract_when_agents_rely_on_it(self) -> None:
        body = (SKILLS / "fk-agent-protocol" / "SKILL.md").read_text(encoding="utf-8")
        assert "STATUS: DONE | NEEDS_INPUT | BLOCKED" in body
        assert re.search(r"\*\*Never\*\* commit, push, merge", body)


class TestListing:
    def test_should_fit_the_listing_budget_when_all_skills_are_installed(self) -> None:
        listed = {n: frontmatter(SKILLS / n / "SKILL.md")["description"] for n in SKILL_NAMES}
        assert sum(len(name) + len(text) for name, text in listed.items()) <= MAX_LISTING


class TestIndependentCheck:
    def test_should_reach_the_verifier_when_work_is_delivered(self) -> None:
        assert "`verifier`" in (SKILLS / DELIVERY / "SKILL.md").read_text(encoding="utf-8")

    def test_should_give_two_verdicts_and_edit_nothing_when_verifier_replies(self) -> None:
        text = (AGENTS / "verifier.md").read_text(encoding="utf-8")
        sections = text.split("**Reply sections:**")[1]
        assert "Requirements" in sections and "Code quality" in sections
        assert not {"Write", "Edit"} & {t.strip() for t in frontmatter(AGENTS / "verifier.md")["tools"].split(",")}


class TestDeliveryFlow:
    """fk-deliver only orders the work: each of its ten steps names the skill or command that does it."""

    BODY = (SKILLS / DELIVERY / "SKILL.md").read_text(encoding="utf-8")

    def test_should_name_an_owner_when_a_step_is_listed(self) -> None:
        steps = re.findall(r"^\| (\d+) \| (.+?) \| (.+?) \| (.+?) \|$", self.BODY, re.M)
        assert [int(number) for number, *_ in steps] == list(range(1, 11))
        owner = re.compile(r"`(fk-[\w/-]+|(?:gitflow|ship)\.py [\w-]+|make \w+)`|the table below")
        for number, _, how, done in steps:
            assert owner.search(how), f"step {number} names no skill or command"
            assert done.strip(), f"step {number} has no finish line"

    def test_should_be_the_first_choice_when_work_is_requested(self) -> None:
        assert f"`{DELIVERY}`" in (REPO / "AGENTS.md").read_text(encoding="utf-8")


class TestCrossReferences:
    def test_should_name_only_existing_skills_when_docs_mention_fk_skills(self) -> None:
        unknown = {
            (where, ref)
            for where, text in kit_text().items()
            for ref in re.findall(
                r"(?<!\[)\bfk-[a-z][a-z0-9-]*[a-z0-9]\b", text
            )  # "[fk-…]" is a marker in generated code
            if ref not in SKILL_NAMES and ref not in NOT_SKILLS
        }
        assert not unknown

    @pytest.mark.parametrize("name", SKILL_NAMES)
    def test_should_be_reachable_when_skill_exists(self, name: str) -> None:
        texts = kit_text()
        if name != DELIVERY:  # it dispatches the agents, so none of them uses it
            users = [t for w, t in texts.items() if w.startswith("agent ") or w == "skill fk-agent-protocol"]
            assert any(re.search(rf"`{name}[`/]|^  - {name}$", t, re.M) for t in users), "no agent uses it"
        if name != "fk-workspace":
            assert f"`{name}`" in texts["skill fk-workspace"], "missing from the fk-workspace router"
        assert name in texts["README.md"] and name in texts["README.vi.md"]

    def test_should_name_only_existing_guides_when_a_skill_path_is_quoted(self) -> None:
        unknown = {
            (where, ref)
            for where, text in kit_text().items()
            for ref in re.findall(r"`(fk-[a-z-]+/[a-z-]+)`", text)
            if f"{ref}/guide.md" not in GUIDES
        }
        assert not unknown


class TestDocumentedCommands:
    def test_should_find_the_calls_when_flags_are_collected(self) -> None:
        text = 'TOK="$b/scripts/tokens.py"\npython3 "$TOK" palette --seed x\npython3 check.py specs --board'
        assert documented_flags(text) == {("tokens.py", "palette", "--seed"), ("check.py", "specs", "--board")}

    def test_should_accept_every_flag_when_a_skill_or_agent_shows_a_command(self) -> None:
        texts = kit_text() | {
            str(p.relative_to(SKILLS)): p.read_text(encoding="utf-8") for p in SKILLS.glob("**/references/*.md")
        }
        calls = {(where, *call) for where, text in texts.items() for call in documented_flags(text)}
        assert len(calls) > 40, "the pattern stopped matching the commands in the skills"
        unknown = {
            (where, name, command, flag)
            for where, name, command, flag in calls
            if flag not in help_text(name) and flag not in help_text(name, command)
        }
        assert not unknown


class TestFrontendTemplate:
    """The scaffold follows the Next.js rules its own skills state."""

    TEMPLATE = SKILLS / "fk-frontend/scaffold" / "template"

    def test_should_pin_a_patched_next_when_the_security_skill_names_a_floor(self) -> None:
        rules = (SKILLS / "fk-frontend/security" / "guide.md").read_text(encoding="utf-8")
        floor = re.search(r"at least \*\*(\d+)\.(\d+)\.(\d+)\*\*", rules)
        assert floor, "fk-frontend/security states no minimum Next.js version"
        for package in (self.TEMPLATE / "package.json", REPO / "frontend" / "package.json"):
            pinned = json.loads(package.read_text(encoding="utf-8"))["dependencies"]["next"]
            assert tuple(map(int, pinned.split("."))) >= tuple(map(int, floor.groups())), f"{package}: {pinned}"

    def test_should_request_wcag22_rules_when_axe_runs(self) -> None:
        specs = [
            p
            for skill in ("fk-frontend/scaffold", "fk-frontend/screen")
            for p in SKILLS.glob(f"{skill}/template/**/*.spec.ts*")
        ]
        scans = [p for p in specs if "withTags" in p.read_text(encoding="utf-8")]
        assert scans
        assert all("wcag22aa" in p.read_text(encoding="utf-8") for p in scans)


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
