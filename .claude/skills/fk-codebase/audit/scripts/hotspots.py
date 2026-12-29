#!/usr/bin/env python3
"""Rank code hotspots: files that change often AND are big/complex are where improvement pays most.

Usage: hotspots.py [root] [--since 6.months] [--top 20] [--ext py,ts,...] [--json]
Score = churn (commits touching file, from git log) × complexity proxy.
Complexity proxy (language-agnostic): decision keywords + max nesting depth × 2 + LOC/50.
Without git history, churn = 1 (ranks by complexity only) and says so. Stdlib only.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

CODE_EXT = {"py", "js", "jsx", "ts", "tsx", "mjs", "cjs", "go", "rs", "java", "kt", "kts", "swift", "rb",
            "php", "cs", "c", "cc", "cpp", "h", "hpp", "scala", "dart", "vue", "svelte", "lua", "ex", "exs"}
NOISE = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build", ".next", "coverage",
         "vendor", "target", ".turbo", "Pods"}
DECISION = re.compile(r"\b(if|elif|else if|for|foreach|while|case|catch|except|when|guard|unless)\b|&&|\|\||\?[^:?.]")
GENERATED = re.compile(r"(\.min\.|\.lock$|generated|\.bundle\.|_pb2\.py$|\.pb\.go$|\.d\.ts$)")


def sh(args: list[str], cwd: Path) -> str:
    r = subprocess.run(args, cwd=cwd, capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else ""


def list_files(root: Path, exts: set[str]) -> list[str]:
    out = sh(["git", "ls-files", "-co", "--exclude-standard"], root)
    files = out.splitlines() if out else []
    if not files:
        for dp, dns, fns in os.walk(root):
            dns[:] = [d for d in dns if d not in NOISE and not d.startswith(".")]
            files += [str((Path(dp) / f).relative_to(root)) for f in fns]
    return [f for f in files if f.rsplit(".", 1)[-1] in exts and not GENERATED.search(f)
            and not NOISE.intersection(Path(f).parts)]


def complexity(path: Path) -> tuple[int, int, int]:
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return 0, 0, 0
    loc, decisions, depth = 0, 0, 0
    indents = []
    for l in lines:
        s = l.strip()
        if not s or s.startswith(("#", "//", "*", "/*")):
            continue
        loc += 1
        decisions += len(DECISION.findall(s))
        indents.append(len(l) - len(l.lstrip(" \t").replace("\t", "    ")) if "\t" not in l[:1] else (len(l) - len(l.lstrip("\t"))) * 4)
    if indents:
        unit = min([i for i in indents if i > 0] or [4])
        unit = 2 if unit <= 2 else 4
        depth = max(indents) // unit
    return loc, decisions, depth


def main() -> int:
    a = sys.argv[1:]
    opt = {"--since": "12.months", "--top": "20", "--ext": ""}
    flags, pos, i = set(), [], 0
    while i < len(a):
        if a[i] in opt:
            opt[a[i]] = a[i + 1]; i += 2
        elif a[i].startswith("--"):
            flags.add(a[i]); i += 1
        else:
            pos.append(a[i]); i += 1
    if "--help" in flags:
        print(__doc__); return 0
    root = Path(pos[0] if pos else ".").resolve()
    exts = set(opt["--ext"].split(",")) if opt["--ext"] else CODE_EXT
    files = list_files(root, exts)

    log = sh(["git", "log", f"--since={opt['--since']}", "--name-only", "--format=@@%an"], root)
    churn, authors = Counter(), {}
    prefix = sh(["git", "rev-parse", "--show-prefix"], root).strip()
    author = None
    for line in log.splitlines():
        if line.startswith("@@"):
            author = line[2:]
        elif line.strip():
            f = line[len(prefix):] if prefix and line.startswith(prefix) else line
            churn[f] += 1
            authors.setdefault(f, set()).add(author)
    commits = int(sh(["git", "rev-list", "--count", f"--since={opt['--since']}", "HEAD"], root) or 0)
    has_history = commits > 1

    rows = []
    for f in files:
        loc, dec, depth = complexity(root / f)
        if loc == 0:
            continue
        cx = dec + depth * 2 + loc // 50
        ch = churn.get(f, 0) if has_history else 1
        rows.append({"file": f, "score": ch * cx if has_history else cx, "churn": ch, "loc": loc,
                     "decisions": dec, "depth": depth, "authors": len(authors.get(f, ())) if has_history else 0})
    rows.sort(key=lambda r: (-r["score"], -r["loc"]))
    top = rows[: int(opt["--top"])]

    if "--json" in flags:
        for r in top:
            print(json.dumps(r))
        return 0
    note = (f"churn from {commits} commits since {opt['--since']}" if has_history
            else "NO usable git history → ranked by complexity only")
    print(f"# Hotspots in {root.name}: {len(rows)} code files · {note}")
    print("| # | File | Score | Churn | LOC | Decisions | Max depth | Authors |")
    print("|---|---|---|---|---|---|---|---|")
    for n, r in enumerate(top, 1):
        print(f"| {n} | `{r['file']}` | {r['score']} | {r['churn']} | {r['loc']} | {r['decisions']} | {r['depth']} | {r['authors']} |")
    big = [r for r in rows if r["loc"] > 400]
    deep = [r for r in rows if r["depth"] >= 6]
    print(f"\nFlags: {len(big)} file(s) > 400 LOC · {len(deep)} file(s) nesting ≥ 6 · "
          f"single-author hotspots (bus factor) in top: {sum(1 for r in top if r['authors'] == 1)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
