#!/usr/bin/env python3
"""Project rules ruff and mypy cannot express, for fk-backend/scaffold projects.

usage: pyguard.py [ROOT] [--json] [--only RULE,...] [--skip RULE,...] [--changed BASE_REF]

Rules (prefix = group):
  LAYER   import direction between router / service / repository / models / schemas / core
  MAGIC   magic numbers and magic strings outside constants modules
  ERR     HTTPException, bare or blind except, swallowed errors, builtin exceptions in features
  OOP     services and repositories are classes; repositories expose a Protocol
  CLEAN   function length, parameter count, nesting depth, print, mutable defaults, global
  TEST    test classes `Test*`, functions `test_should_<expectation>_when_<conditions>`
  SYNC    --changed BASE_REF: changed source modules without a changed test that imports them

Settings come from [tool.pyguard] in pyproject.toml. Silence one line with
`# pyguard: ignore[RULE]` and give the reason after it. Exit code 1 when anything is
found, 2 when there was nothing to check.
Stdlib only (Python 3.11+).
"""

import ast
import json
import re
import subprocess
import sys
import tomllib
from collections.abc import Iterator
from dataclasses import asdict, dataclass
from pathlib import Path

DEFAULTS = {
    "package": "app",
    "constants_files": ["constants.py", "config.py", "i18n.py"],
    "max_function_lines": 40,
    "max_params": 5,
    "max_nesting": 3,
}
ALLOWED_NUMBERS = {0, 1, -1}
TEST_NAME = re.compile(r"^test_should_[a-z0-9]+(_[a-z0-9]+)*_when_[a-z0-9]+(_[a-z0-9]+)*$")
IGNORE = re.compile(r"#\s*pyguard:\s*ignore\[([A-Z0-9_, ]+)\]")
BUILTIN_ERRORS = {"Exception", "ValueError", "RuntimeError", "KeyError", "TypeError",
                  "LookupError", "IndexError", "AttributeError", "NotImplementedError"}
MESSAGE_KWARGS = {"detail", "message", "msg"}  # description= is OpenAPI docs
LOG_METHODS = {"debug", "info", "warning", "error", "exception", "critical", "log"}
NESTING_NODES = (ast.If, ast.For, ast.AsyncFor, ast.While, ast.With, ast.AsyncWith, ast.Try, ast.Match)

# role of a module (by file name inside app/features/<feature>/) -> import prefixes it must not use.
# "{f}" means any feature module of that role, e.g. app.features.*.repository.
LAYER_RULES: dict[str, tuple[str, ...]] = {
    "router": ("sqlalchemy", "app.db", "{f}.repository", "{f}.models"),
    "service": ("fastapi", "starlette", "sqlalchemy", "app.api", "{f}.router", "{f}.dependencies"),
    "repository": ("fastapi", "starlette", "app.api", "{f}.service", "{f}.router", "{f}.schemas"),
    "models": ("fastapi", "starlette", "app.api", "{f}.service", "{f}.router", "{f}.repository", "{f}.schemas"),
    "schemas": ("sqlalchemy", "app.db", "{f}.models", "{f}.repository", "{f}.service", "{f}.router"),
    "errors": ("fastapi", "starlette", "{f}.service", "{f}.router", "{f}.repository"),
}
CORE_FORBIDDEN = ("{p}.features", "{p}.api", "{p}.db")


@dataclass(frozen=True)
class Finding:
    file: str
    line: int
    rule: str
    message: str


def load_settings(root: Path) -> dict[str, object]:
    settings = dict(DEFAULTS)
    pyproject = root / "pyproject.toml"
    if pyproject.exists():
        settings.update(tomllib.loads(pyproject.read_text(encoding="utf-8")).get("tool", {}).get("pyguard", {}))
    return settings


def module_name(path: Path, src: Path) -> str:
    return ".".join(path.relative_to(src).with_suffix("").parts).removesuffix(".__init__")


def imported_modules(tree: ast.AST, current: str) -> Iterator[tuple[int, str]]:
    package = current.rsplit(".", 1)[0]
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                yield node.lineno, alias.name
        elif isinstance(node, ast.ImportFrom):
            base = node.module or ""
            if node.level:
                parts = package.split(".")
                base = ".".join(parts[: len(parts) - node.level + 1] + ([base] if base else []))
            yield node.lineno, base
            for alias in node.names:
                yield node.lineno, f"{base}.{alias.name}"


def matches(module: str, pattern: str, package: str) -> bool:
    pattern = pattern.replace("{p}", package)
    if "{f}" in pattern:
        role = pattern.removeprefix("{f}.")
        parts = module.split(".")
        return len(parts) >= 4 and parts[:2] == [package, "features"] and parts[3] == role
    return module == pattern or module.startswith(pattern + ".")


class Checker(ast.NodeVisitor):
    def __init__(self, path: Path, rel: str, settings: dict[str, object], is_test: bool) -> None:
        self.path, self.rel, self.settings, self.is_test = path, rel, settings, is_test
        self.findings: list[Finding] = []
        self.is_constants = path.name in settings["constants_files"]  # type: ignore[operator]
        self.docstrings: set[int] = set()
        self._class_depth = 0

    def add(self, node: ast.AST, rule: str, message: str) -> None:
        self.findings.append(Finding(self.rel, getattr(node, "lineno", 0), rule, message))

    # ---------- docstrings are not magic strings ----------
    def collect_docstrings(self, tree: ast.AST) -> None:
        for node in ast.walk(tree):
            if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                body = node.body
                if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant):
                    self.docstrings.add(id(body[0].value))

    # ---------- MAGIC ----------
    def visit_Constant(self, node: ast.Constant) -> None:  # noqa: N802
        if self.is_test or self.is_constants:
            return
        value = node.value
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            return
        if value in ALLOWED_NUMBERS or getattr(node, "_module_constant", False):
            return
        hint = " (use http.HTTPStatus)" if isinstance(value, int) and 100 <= value <= 599 else ""
        self.add(node, "MAGIC001", f"magic number {value!r}{hint}: name it in a constants module")

    def visit_Assign(self, node: ast.Assign) -> None:  # noqa: N802
        self._mark_module_constant(node.targets, node.value)
        self.generic_visit(node)

    def visit_AnnAssign(self, node: ast.AnnAssign) -> None:  # noqa: N802
        if node.value is not None:
            self._mark_module_constant([node.target], node.value)
        self.generic_visit(node)

    def _mark_module_constant(self, targets: list[ast.expr], value: ast.expr) -> None:
        named = all(isinstance(t, ast.Name) and t.id.isupper() for t in targets)
        if named and self._class_depth == 0 and getattr(value, "_top_level", False):
            for child in ast.walk(value):
                child._module_constant = True  # type: ignore[attr-defined]

    def visit_Compare(self, node: ast.Compare) -> None:  # noqa: N802
        if not (self.is_test or self.is_constants):
            for operand in (node.left, *node.comparators):
                if isinstance(operand, ast.Constant) and isinstance(operand.value, str):
                    self.add(operand, "MAGIC002", f"comparison with string literal {operand.value!r}: use an Enum or constant")
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:  # noqa: N802
        name = node.func.attr if isinstance(node.func, ast.Attribute) else getattr(node.func, "id", "")
        if not self.is_test:
            if name == "HTTPException":
                self.add(node, "ERR001", "HTTPException: raise an AppError subclass with its own code")
            if name == "print":
                self.add(node, "CLEAN004", "print(): use logging")
            is_log = isinstance(node.func, ast.Attribute) and name in LOG_METHODS
            if not is_log and not self.is_constants:
                for keyword in node.keywords:
                    if keyword.arg in MESSAGE_KWARGS and isinstance(keyword.value, (ast.Constant, ast.JoinedStr)):
                        self.add(keyword.value, "MAGIC002", f"literal {keyword.arg}=: user text belongs in error/message classes")
        self.generic_visit(node)

    # ---------- ERR ----------
    def visit_Raise(self, node: ast.Raise) -> None:  # noqa: N802
        exc = node.exc.func if isinstance(node.exc, ast.Call) else node.exc
        name = getattr(exc, "id", None) or getattr(exc, "attr", None)
        if not self.is_test and "/features/" in self.rel and name in BUILTIN_ERRORS:
            self.add(node, "ERR005", f"raise {name} in a feature: raise an AppError subclass")
        self.generic_visit(node)

    def visit_ExceptHandler(self, node: ast.ExceptHandler) -> None:  # noqa: N802
        if node.type is None:
            self.add(node, "ERR002", "bare except: catch the specific error")
        else:
            names = [getattr(t, "id", "") for t in (node.type.elts if isinstance(node.type, ast.Tuple) else [node.type])]
            reraises = any(isinstance(child, ast.Raise) for child in ast.walk(node))
            if {"Exception", "BaseException"} & set(names) and not reraises and not self.is_test:
                self.add(node, "ERR003", "blind except Exception without re-raise: catch specific errors")
        if len(node.body) == 1 and isinstance(node.body[0], ast.Pass):
            self.add(node, "ERR004", "except ...: pass swallows the error")
        self.generic_visit(node)

    # ---------- CLEAN / TEST ----------
    def visit_ClassDef(self, node: ast.ClassDef) -> None:  # noqa: N802
        self._class_depth += 1
        self.generic_visit(node)
        self._class_depth -= 1

    def visit_FunctionDef(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> None:  # noqa: N802
        self._check_function(node)
        self.generic_visit(node)

    visit_AsyncFunctionDef = visit_FunctionDef  # noqa: N815

    def _check_function(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> None:
        if self.is_test:
            if node.name.startswith("test"):
                if not TEST_NAME.match(node.name):
                    self.add(node, "TEST001", f"{node.name}: name tests test_should_<expectation>_when_<conditions>")
                if self._class_depth == 0:
                    self.add(node, "TEST002", f"{node.name}: group tests in a `class Test<Subject>`")
            return
        length = (node.end_lineno or node.lineno) - node.lineno + 1
        if length > int(self.settings["max_function_lines"]):  # type: ignore[arg-type]
            self.add(node, "CLEAN001", f"{node.name} is {length} lines: extract smaller functions")
        params = [a for a in (*node.args.posonlyargs, *node.args.args, *node.args.kwonlyargs) if a.arg not in {"self", "cls"}]
        if len(params) > int(self.settings["max_params"]):  # type: ignore[arg-type]
            self.add(node, "CLEAN002", f"{node.name} takes {len(params)} parameters: pass a value object")
        depth = max_nesting(node)
        if depth > int(self.settings["max_nesting"]):  # type: ignore[arg-type]
            self.add(node, "CLEAN003", f"{node.name} nests {depth} levels: return early or extract")
        for default in (*node.args.defaults, *node.args.kw_defaults):
            if isinstance(default, (ast.List, ast.Dict, ast.Set)):
                self.add(default, "CLEAN005", f"{node.name}: mutable default argument")

    def visit_Global(self, node: ast.Global) -> None:  # noqa: N802
        self.add(node, "CLEAN006", "global statement: pass state explicitly")


def max_nesting(node: ast.AST, depth: int = 0) -> int:
    deepest = depth
    for child in ast.iter_child_nodes(node):
        if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
            continue
        step = 1 if isinstance(child, NESTING_NODES) else 0
        deepest = max(deepest, max_nesting(child, depth + step))
    return deepest


def check_layers(tree: ast.AST, module: str, rel: str, package: str) -> list[Finding]:
    parts = module.split(".")
    if len(parts) >= 3 and parts[1] == "features":
        forbidden = LAYER_RULES.get(parts[-1], ())
        own_feature = ".".join(parts[:3])
    elif len(parts) >= 2 and parts[1] == "core":
        forbidden, own_feature = CORE_FORBIDDEN, ""
    else:
        return []
    found: list[Finding] = []
    reported: set[int] = set()
    for line, imported in imported_modules(tree, module):
        if line in reported:
            continue
        for pattern in forbidden:
            if matches(imported, pattern, package):
                found.append(Finding(rel, line, "LAYER001", f"{parts[-1]} must not import {imported}"))
                reported.add(line)
                break
        else:
            other = imported.split(".")
            if own_feature and len(other) >= 4 and other[1] == "features" and ".".join(other[:3]) != own_feature \
                    and other[3] in {"repository", "models"}:
                found.append(Finding(rel, line, "LAYER002", f"reach into another feature's {other[3]}: call its service"))
    return found


def check_roles(tree: ast.Module, path: Path, rel: str) -> list[Finding]:
    if "/features/" not in rel:
        return []
    classes = [n for n in tree.body if isinstance(n, ast.ClassDef)]
    functions = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    found = []
    if path.name == "service.py":
        if not any(c.name.endswith("Service") for c in classes):
            found.append(Finding(rel, 1, "OOP001", "service.py must define a <Name>Service class"))
        found += [Finding(rel, f.lineno, "OOP002", f"module-level {f.name} in service.py: make it a method") for f in functions]
    if path.name == "repository.py":
        protocols = [c for c in classes if any(getattr(b, "id", "") == "Protocol" for b in c.bases)]
        if not protocols:
            found.append(Finding(rel, 1, "OOP003", "repository.py must declare a Protocol the service depends on"))
    return found


def mark_top_level(tree: ast.Module) -> None:
    for node in tree.body:
        value = getattr(node, "value", None)
        if value is not None:
            value._top_level = True  # type: ignore[attr-defined]


def scan_file(path: Path, root: Path, settings: dict[str, object], is_test: bool) -> list[Finding]:
    rel = path.relative_to(root).as_posix()
    source = path.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=rel)
    mark_top_level(tree)
    checker = Checker(path, rel, settings, is_test)
    checker.collect_docstrings(tree)
    checker.visit(tree)
    findings = list(checker.findings)
    if not is_test:
        module = module_name(path, root / "src")
        findings += check_layers(tree, module, rel, str(settings["package"]))
        findings += check_roles(tree, path, rel)
    lines = source.splitlines()
    kept = []
    for finding in findings:
        line = lines[finding.line - 1] if 0 < finding.line <= len(lines) else ""
        ignored = IGNORE.search(line)
        if ignored and finding.rule in {r.strip() for r in ignored.group(1).split(",")}:
            continue
        kept.append(finding)
    return kept


def check_sync(root: Path, base: str, package: str) -> list[Finding]:
    """Changed source modules need at least one changed test that imports them."""
    result = subprocess.run(["git", "diff", "--name-only", base, "--"], cwd=root,
                            capture_output=True, text=True, check=False)
    if result.returncode != 0:
        return [Finding("-", 0, "SYNC000", f"git diff against {base} failed: {result.stderr.strip()}")]
    untracked = subprocess.run(["git", "ls-files", "--others", "--exclude-standard"], cwd=root,
                               capture_output=True, text=True, check=False).stdout
    changed = {Path(p) for p in (result.stdout + untracked).split() if p.endswith(".py")}
    sources = [p for p in changed if p.parts[:2] == ("src", package) and p.name != "__init__.py"]
    tests = [root / p for p in changed if p.parts[0] == "tests" and (root / p).exists()]
    tested: set[str] = set()
    for test in tests:
        tree = ast.parse(test.read_text(encoding="utf-8"))
        tested.update(name for _, name in imported_modules(tree, "tests.x"))
    found = []
    for source in sources:
        module = module_name(root / source, root / "src")
        if not any(name == module or name.startswith(module + ".") for name in tested):
            found.append(Finding(source.as_posix(), 1, "SYNC001",
                                 f"{module} changed but no changed test imports it: update or add its tests"))
    return found


def main(argv: list[str]) -> int:
    if "-h" in argv or "--help" in argv:
        print(__doc__.strip())
        return 0
    def option(name: str) -> str | None:
        if name in argv:
            index = argv.index(name)
            value = argv[index + 1]
            del argv[index:index + 2]
            return value
        return None

    only = set(filter(None, (option("--only") or "").split(",")))
    skip = set(filter(None, (option("--skip") or "").split(",")))
    base = option("--changed")
    as_json = "--json" in argv
    root = Path(next((a for a in argv if not a.startswith("--")), ".")).resolve()
    settings = load_settings(root)
    package = str(settings["package"])

    if not (root / "src" / package).is_dir():
        print(f"pyguard: no src/{package}/ under {root}; nothing was checked. Pass the backend folder.", file=sys.stderr)
        return 2

    findings: list[Finding] = []
    for folder, is_test in ((root / "src" / package, False), (root / "tests", True)):
        for path in sorted(folder.rglob("*.py")) if folder.exists() else []:
            findings += scan_file(path, root, settings, is_test)
    if base:
        findings += check_sync(root, base, package)

    def wanted(rule: str) -> bool:
        group = rule.rstrip("0123456789")
        return (not only or rule in only or group in only) and rule not in skip and group not in skip

    findings = [f for f in findings if wanted(f.rule)]
    if as_json:
        print(json.dumps([asdict(f) for f in findings], indent=2))
    else:
        for f in findings:
            print(f"{f.file}:{f.line}: {f.rule} {f.message}")
        print(f"\npyguard: {len(findings)} finding(s)")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
