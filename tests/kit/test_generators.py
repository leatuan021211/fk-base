"""Scaffolds and feature generators produce complete projects with every template token replaced.

Marked slow: they generate whole projects. The Python path also runs the generated project's own
gates (ruff, mypy, pytest with PostgreSQL through Testcontainers), so it needs uv and Docker.
Without Docker, set KIT_POSTGRES_URL and TEST_DATABASE_URL to two empty databases on a running
server (postgresql+asyncpg://…).
"""

import contextlib
import json
import os
import re
import subprocess
import sys
import time
from collections.abc import Iterator
from pathlib import Path

import pytest

from conftest import Runner, requires, script

pytestmark = pytest.mark.slow
TOKEN_RE = re.compile(
    r"__(?:project|app_name|entit\w*|Entit\w*|ENTITY\w*|[Ll]abels?_(?:en|vi)|entitiesCamel|"
    r"entityCamel)__"
)
SKIP = {".venv", "node_modules", "__pycache__", ".git"}


def leftover_tokens(root: Path) -> list[str]:
    found = []
    for path in root.rglob("*"):
        if SKIP & set(path.relative_to(root).parts):
            continue
        if TOKEN_RE.search(path.name):
            found.append(f"name: {path.relative_to(root)}")
        elif path.is_file() and path.suffix not in {".ico", ".png", ".lock"}:
            text = path.read_text(encoding="utf-8", errors="ignore")
            found += [f"{path.relative_to(root)}: {m.group(0)}" for m in TOKEN_RE.finditer(text)]
    return found


@contextlib.contextmanager
def postgres() -> Iterator[str]:
    """A throwaway PostgreSQL container on a free port, or KIT_POSTGRES_URL; yields an asyncpg URL."""
    if external := os.environ.get("KIT_POSTGRES_URL"):
        yield external
        return
    started = subprocess.run(
        [
            "docker",
            "run",
            "-d",
            "--rm",
            "-e",
            "POSTGRES_PASSWORD=pw",
            "-e",
            "POSTGRES_USER=app",
            "-e",
            "POSTGRES_DB=app",
            "-p",
            "127.0.0.1::5432",
            "postgres:17",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    container = started.stdout.strip()
    try:
        port = (
            subprocess.run(["docker", "port", container, "5432"], capture_output=True, text=True, check=True)
            .stdout.strip()
            .rsplit(":", 1)[1]
        )
        for _ in range(60):
            ready = subprocess.run(
                ["docker", "exec", container, "pg_isready", "-U", "app", "-d", "app", "-h", "127.0.0.1"],
                capture_output=True,
                check=False,
            )
            if ready.returncode == 0:
                break
            time.sleep(1)
        yield f"postgresql+asyncpg://app:pw@127.0.0.1:{port}/app"
    finally:
        subprocess.run(["docker", "rm", "-f", container], capture_output=True, check=False)


def uv(project: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["uv", "run", "--quiet", *args], cwd=project, capture_output=True, text=True, timeout=900, check=False
    )


@pytest.fixture(scope="module")
def py_project(tmp_path_factory: pytest.TempPathFactory) -> Path:
    root = tmp_path_factory.mktemp("py") / "shop-api"
    for args in (
        [str(script("fk-backend/scaffold", "scaffold.py")), str(root), "--name", "shop-api"],
        [
            str(script("fk-backend/feature", "new_feature.py")),
            "order_item",
            "--en",
            "order item",
            "--vi",
            "mục đơn hàng",
            "--root",
            str(root),
        ],
    ):
        result = subprocess.run([sys.executable, *args], capture_output=True, text=True, timeout=900, check=False)
        assert result.returncode == 0, result.stdout + result.stderr
    return root


class TestPythonGenerators:
    def test_should_replace_every_token_when_project_and_feature_are_generated(self, py_project: Path) -> None:
        assert leftover_tokens(py_project) == []
        feature = py_project / "src" / "app" / "features" / "order_item"
        assert {p.name for p in feature.glob("*.py")} >= {"models.py", "service.py", "repository.py", "router.py"}
        assert "order_item" in (py_project / "src" / "app" / "api" / "router.py").read_text(encoding="utf-8")

    @requires("uv")
    def test_should_pass_static_gates_when_project_is_generated(self, py_project: Path) -> None:
        for command in (["ruff", "check", "."], ["ruff", "format", "--check", "."], ["mypy"]):
            result = uv(py_project, *command)
            assert result.returncode == 0, f"{command}: {result.stdout}{result.stderr}"

    def test_should_ship_container_and_import_rules_when_project_is_generated(self, py_project: Path) -> None:
        for name in ("Dockerfile", ".dockerignore", ".importlinter"):
            assert (py_project / name).is_file(), name
        assert "USER app" in (py_project / "Dockerfile").read_text(encoding="utf-8")

    @requires("uv")
    def test_should_keep_import_contracts_when_feature_is_generated(self, py_project: Path) -> None:
        result = uv(py_project, "lint-imports", "--no-cache")
        assert result.returncode == 0, result.stdout + result.stderr
        assert "4 kept, 0 broken" in result.stdout

    @requires("uv")
    @requires("docker")
    def test_should_pass_its_own_tests_when_migration_is_generated(self, py_project: Path) -> None:
        with postgres() as url:  # the documented next step: autogenerate the migration against a live DB
            env = {**os.environ, "APP_DATABASE_URL": url}
            for command in (
                ["alembic", "upgrade", "head"],
                ["alembic", "revision", "--autogenerate", "-m", "create order_items"],
            ):
                result = subprocess.run(
                    ["uv", "run", "--quiet", *command],
                    cwd=py_project,
                    env=env,
                    capture_output=True,
                    text=True,
                    timeout=300,
                    check=False,
                )
                assert result.returncode == 0, result.stdout + result.stderr
        result = uv(py_project, "pytest", "-q", "-p", "no:cacheprovider")
        assert result.returncode == 0, result.stdout[-3000:] + result.stderr[-2000:]
        assert "Required test coverage of 90% reached" in result.stdout


@pytest.fixture(scope="module")
def web(tmp_path_factory: pytest.TempPathFactory) -> Path:
    root = tmp_path_factory.mktemp("web") / "shop-web"
    for args in (
        [str(script("fk-frontend/scaffold", "scaffold.py")), str(root), "--name", "shop-web", "--app-name", "Shop"],
        [
            str(script("fk-frontend/screen", "new_screen.py")),
            "order_item",
            "--en",
            "order item",
            "--en-plural",
            "order items",
            "--vi",
            "mục đơn hàng",
            "--root",
            str(root),
        ],
    ):
        result = subprocess.run([sys.executable, *args], capture_output=True, text=True, timeout=600, check=False)
        assert result.returncode == 0, result.stdout + result.stderr
    return root


class TestNextGenerators:
    def test_should_replace_every_token_when_project_and_screen_are_generated(self, web: Path) -> None:
        assert leftover_tokens(web) == []
        assert json.loads((web / "package.json").read_text(encoding="utf-8"))["name"] == "shop-web"
        assert (web / "src" / "app" / "order-items" / "page.tsx").exists()
        assert (
            (web / "src" / "features" / "order_item" / "dal.ts")
            .read_text(encoding="utf-8")
            .startswith('import "server-only"')
        )

    def test_should_merge_messages_in_both_languages_when_screen_is_added(self, web: Path) -> None:
        en = json.loads((web / "src" / "messages" / "en.json").read_text(encoding="utf-8"))
        vi = json.loads((web / "src" / "messages" / "vi.json").read_text(encoding="utf-8"))
        assert set(en) == set(vi)
        assert set(en["orderItems"]) == set(vi["orderItems"])

    def test_should_add_nav_item_once_when_screen_is_generated_twice(self, web: Path) -> None:
        nav = web / "src" / "lib" / "navigation.ts"
        before = nav.read_text(encoding="utf-8")
        subprocess.run(
            [
                sys.executable,
                str(script("fk-frontend/screen", "new_screen.py")),
                "order_item",
                "--en",
                "order item",
                "--en-plural",
                "order items",
                "--vi",
                "mục đơn hàng",
                "--root",
                str(web),
            ],
            capture_output=True,
            text=True,
            timeout=600,
            check=False,
        )
        assert nav.read_text(encoding="utf-8").count("/order-items") == before.count("/order-items") == 1

    def test_should_format_generated_files_when_project_has_prettier_installed(self, tmp_path: Path) -> None:
        root = tmp_path / "shop-web"
        scaffold = [sys.executable, str(script("fk-frontend/scaffold", "scaffold.py")), str(root), "--name", "shop-web"]
        assert subprocess.run(scaffold, capture_output=True, text=True, check=False).returncode == 0
        bin_dir = root / "node_modules" / ".bin"
        bin_dir.mkdir(parents=True)
        stub = bin_dir / "prettier"  # records its arguments instead of formatting
        stub.write_text('#!/bin/sh\nprintf "%s\\n" "$@" > "$(dirname "$0")/prettier-args.txt"\n', encoding="utf-8")
        stub.chmod(0o755)
        screen = [sys.executable, str(script("fk-frontend/screen", "new_screen.py")), "order_item", "--root", str(root)]
        screen += ["--en", "order item", "--en-plural", "order items", "--vi", "mục đơn hàng"]
        result = subprocess.run(screen, capture_output=True, text=True, check=False)
        assert result.returncode == 0, result.stdout + result.stderr
        args = (bin_dir / "prettier-args.txt").read_text(encoding="utf-8").split("\n")
        assert args[:2] == ["--write", "--ignore-unknown"]
        assert str(root / "src" / "features" / "order_item" / "dal.ts") in args
        assert "run `npm run format` yourself" not in result.stdout

    def test_should_pass_nextguard_when_screen_is_generated(self, run: Runner, web: Path) -> None:
        run("fk-frontend/security", "nextguard.py", str(web), expect=0)

    def test_should_ship_container_and_dependency_rules_when_project_is_generated(self, web: Path) -> None:
        for name in ("Dockerfile", ".dockerignore", ".dependency-cruiser.cjs", "public/.gitkeep"):
            assert (web / name).is_file(), name
        assert 'output: "standalone"' in (web / "next.config.ts").read_text(encoding="utf-8")

    @requires("npm")
    @requires("uv")
    def test_should_pass_lint_types_and_dependency_rules_when_screen_is_generated(
        self, web: Path, py_project: Path
    ) -> None:
        # The documented flow: the screen's types come from the generated backend's OpenAPI.
        schema = web.parent / "openapi.json"  # outside the project: not a file of the app
        dump = uv(
            py_project,
            "python",
            "-c",
            "import json; from app.core.config import Settings; from app.main import create_app; "
            "print(json.dumps(create_app(Settings(database_url='postgresql+asyncpg://localhost/db')).openapi()))",
        )
        assert dump.returncode == 0, dump.stderr
        schema.write_text(dump.stdout, encoding="utf-8")

        def npm(*args: str) -> subprocess.CompletedProcess[str]:
            env = {**os.environ, "API_SCHEMA_URL": str(schema)}
            return subprocess.run(
                ["npm", *args], cwd=web, env=env, capture_output=True, text=True, timeout=900, check=False
            )

        install = npm("install", "--no-audit", "--no-fund", "--loglevel=error")
        assert install.returncode == 0, install.stdout[-2000:] + install.stderr[-2000:]
        # The screen was generated before npm install, so the generator printed "run `npm run format`".
        assert npm("run", "--silent", "format").returncode == 0
        for script_name in ("api:types", "lint", "format:check", "typecheck", "deps"):
            result = npm("run", "--silent", script_name)
            assert result.returncode == 0, f"{script_name}: {result.stdout[-3000:]}{result.stderr[-2000:]}"
