"""fk-test-ui look.mjs: what it reports about a page, and how it stops when it cannot run."""

import os
import shutil
import subprocess
from pathlib import Path

import pytest

from conftest import SKILLS, script

LOOK = script("fk-test-ui", "look.mjs")
NODE = shutil.which("node")
PAGE = "<!doctype html><title>Orders</title><h1>Orders</h1>"

pytestmark = pytest.mark.skipif(not NODE, reason="node is not installed")


def look(cwd: Path, *args: str, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [str(NODE), str(LOOK), *args], cwd=cwd, capture_output=True, text=True, timeout=120, check=False, env=env
    )


@pytest.fixture
def page(tmp_path: Path) -> Path:
    path = tmp_path / "orders.html"
    path.write_text(PAGE, encoding="utf-8")
    return path


@pytest.fixture
def browser(page: Path) -> None:
    """Skip where Playwright or its browser is missing: the kit's CI job installs neither."""
    probe = look(page.parent, str(page), "--widths", "360", "--locales", "en", "--out", "probe")
    if probe.returncode == 2:
        pytest.skip(probe.stderr.strip())


class TestUsage:
    def test_should_print_usage_when_asked_for_help(self, tmp_path: Path) -> None:
        result = look(tmp_path, "--help")
        assert result.returncode == 0 and "usage:" in result.stdout

    @pytest.mark.parametrize(
        ("args", "reason"),
        [
            ([], "usage:"),
            (["missing.html"], "no such file"),
            (["http://localhost:1", "--widths", "phone"], "--widths takes numbers"),
            (["http://localhost:1", "--wide"], "usage:"),
        ],
    )
    def test_should_stop_when_the_input_is_invalid(self, tmp_path: Path, args: list[str], reason: str) -> None:
        result = look(tmp_path, *args)
        assert result.returncode == 2 and reason in result.stderr, result.stderr

    def test_should_say_where_to_run_when_playwright_is_missing(self, page: Path) -> None:
        bare = {"PATH": os.environ["PATH"], "HOME": str(page.parent)}
        result = look(page.parent, str(page), env=bare)
        if result.returncode == 0:
            pytest.skip("this machine resolves playwright from every folder")
        assert result.returncode == 2 and "frontend folder" in result.stderr, result.stderr


@pytest.mark.usefixtures("browser")
class TestPage:
    def test_should_save_a_screenshot_per_width_and_language_when_the_page_is_clean(self, page: Path) -> None:
        result = look(page.parent, str(page), "--widths", "360,1440", "--out", "shots")
        assert result.returncode == 0, result.stdout + result.stderr
        names = sorted(p.name.split("orders.html-")[1] for p in (page.parent / "shots").iterdir())
        assert names == ["1440-en.png", "1440-vi.png", "360-en.png", "360-vi.png"]

    @pytest.mark.parametrize(
        ("body", "problem"),
        [
            ("<div style='width:900px'>wide</div>", "scrolls sideways by"),
            ("<script>console.error('no data')</script>", "console: no data"),
            ("<script>throw new Error('broken')</script>", "exception: broken"),
            ("<img src='missing.png'>", "missing.png"),
        ],
    )
    def test_should_report_the_problem_when_a_person_would_notice_it(self, page: Path, body: str, problem: str) -> None:
        page.write_text(PAGE + body, encoding="utf-8")
        result = look(page.parent, str(page), "--widths", "360", "--locales", "en")
        assert result.returncode == 1 and problem in result.stdout, result.stdout + result.stderr

    @pytest.mark.parametrize("name", ["fk-ui-design/template.html"])
    def test_should_find_nothing_when_the_design_template_is_opened(self, tmp_path: Path, name: str) -> None:
        result = look(tmp_path, str(SKILLS / name))
        assert result.returncode == 0, result.stdout + result.stderr
