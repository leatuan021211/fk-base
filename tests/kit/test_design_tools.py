"""Design, diagram and find scripts: slopscan, tokens, mmdlint, deps, ff."""

from pathlib import Path

import pytest

from conftest import Runner

SLOP_HTML = (
    '<div class="card"><span>🚀</span><h1 style="background:linear-gradient(90deg,#8b5cf6,#ec4899);'
    '-webkit-background-clip:text;color:transparent">Unlock your potential</h1>'
    '<p>Trusted by 10,000+ teams</p><button style="outline:none">Get started →</button></div>\n'
)
CLEAN_HTML = "<main><h1>Orders</h1><p>3 orders today.</p></main>\n"


class TestSlopscan:
    def test_should_fail_gate_when_page_has_p1_tells(self, run: Runner, tmp_path: Path) -> None:
        (tmp_path / "slop.html").write_text(SLOP_HTML, encoding="utf-8")
        out = run("fk-visual-design/anti-slop", "slopscan.py", str(tmp_path), "--fail-on", "P1", expect=1).stdout
        assert "P1" in out

    def test_should_report_no_hits_when_page_is_plain(self, run: Runner, tmp_path: Path) -> None:
        (tmp_path / "clean.html").write_text(CLEAN_HTML, encoding="utf-8")
        out = run("fk-visual-design/anti-slop", "slopscan.py", str(tmp_path), "--fail-on", "P3", expect=0).stdout
        assert "0 hits" in out


class TestTokens:
    def test_should_return_21_to_1_when_checking_black_on_white(self, run: Runner) -> None:
        out = run("fk-visual-design/tokens", "tokens.py", "contrast", "#000000", "#ffffff", expect=0).stdout
        assert "21.00:1" in out and "AAA pass" in out

    def test_should_fail_aa_when_grey_text_is_too_light(self, run: Runner) -> None:
        out = run("fk-visual-design/tokens", "tokens.py", "contrast", "#bbbbbb", "#ffffff").stdout
        assert "text AA fail" in out

    def test_should_generate_accessible_palette_when_given_a_seed(self, run: Runner, tmp_path: Path) -> None:
        css = run(
            "fk-visual-design/tokens", "tokens.py", "palette", "--seed", "#2563eb", "--format", "css", expect=0
        ).stdout
        assert "--brand-500" in css and "prefers-color-scheme: dark" in css
        (tmp_path / "t.css").write_text(css, encoding="utf-8")
        out = run("fk-visual-design/tokens", "tokens.py", "check", str(tmp_path / "t.css"), expect=0).stdout
        assert "no contrast failures" in out


class TestMermaid:
    @pytest.mark.parametrize(
        ("block", "code"),
        [('flowchart LR\n  A["Start (x)"] --> B\n', 0), ("flowchart LR\n  A[Start (x)] --> B\n", 1)],
        ids=["quoted-label", "unquoted-parentheses"],
    )
    def test_should_flag_only_broken_labels_when_linting(
        self, run: Runner, tmp_path: Path, block: str, code: int
    ) -> None:
        (tmp_path / "d.md").write_text(f"```mermaid\n{block}```\n", encoding="utf-8")
        run("fk-diagram", "mmdlint.py", str(tmp_path / "d.md"), expect=code)

    def test_should_report_cycle_when_two_packages_import_each_other(self, run: Runner, tmp_path: Path) -> None:
        for name, other in (("a", "b"), ("b", "a")):
            package = tmp_path / "pkg" / name
            package.mkdir(parents=True)
            (package / "__init__.py").write_text("", encoding="utf-8")
            (package / "m.py").write_text(f"from pkg.{other} import m\n", encoding="utf-8")
        (tmp_path / "pkg" / "__init__.py").write_text("", encoding="utf-8")
        out = run("fk-diagram", "deps.py", str(tmp_path), expect=0).stdout
        assert "CYCLE: pkg/a <-> pkg/b" in out
        assert out.splitlines()[2].startswith("flowchart")


class TestFind:
    @pytest.fixture
    def tree(self, tmp_path: Path) -> Path:
        for rel in ("src/users/user_controller.ts", "src/orders/order_service.ts", "docs/readme.md"):
            (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
            (tmp_path / rel).write_text("x\n", encoding="utf-8")
        return tmp_path

    @pytest.mark.parametrize("query", [["usr ctrl"], ["usr", "ctrl"]], ids=["one-quoted-arg", "two-args"])
    def test_should_match_all_terms_when_query_has_several(self, run: Runner, tree: Path, query: list[str]) -> None:
        out = run("fk-find", "ff.py", *query, "-t", "f", cwd=tree, expect=0).stdout
        assert out.splitlines()[0] == "src/users/user_controller.ts"

    def test_should_filter_by_extension_when_asked(self, run: Runner, tree: Path) -> None:
        out = run("fk-find", "ff.py", "-e", "md", "-t", "f", cwd=tree, expect=0).stdout
        assert [line for line in out.splitlines() if not line.startswith("#")] == ["docs/readme.md"]


class TestAssets:
    @pytest.mark.parametrize(("args", "code"), [(["sprite", "--help"], 0), (["sprite"], 2)])
    def test_should_write_no_file_when_there_is_nothing_to_put_in_a_sprite(
        self, run: Runner, tmp_path: Path, args: list[str], code: int
    ) -> None:
        run("fk-visual-design/assets", "assets.py", *args, cwd=tmp_path, expect=code)
        assert list(tmp_path.iterdir()) == []
