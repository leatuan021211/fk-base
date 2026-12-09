#!/usr/bin/env python3
"""Module dependency diagram (Mermaid flowchart) from Python and JS/TS imports. Stdlib only.

Usage: deps.py [root] [--depth N] [--lang py|js] [--max-nodes N] [--external] [--dir LR|TD] [--metrics]
  --metrics      print fan-in/fan-out/instability table instead of a diagram
  --depth N      group files into folders N levels below root (default 2; 0 = per file)
  --external     also show third-party packages (top-level name)
Prints Mermaid to stdout; cycles and dropped nodes are listed in a leading %% comment.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

NOISE = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build", ".next", "coverage",
         ".cache", "target", "vendor", ".turbo", ".pytest_cache", ".mypy_cache"}
PY = {".py"}
JS = {".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".mts", ".cts"}
JS_RES = [".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".mts", ".cts"]
PY_IMPORT = re.compile(r"^\s*(?:from\s+(\.*[\w.]*)\s+import\s+([\w*, ()]+)|import\s+([\w., ]+))", re.M)
JS_IMPORT = re.compile(r"""(?:import\s[^'"]*?from\s*|import\s*\(?\s*|require\s*\(\s*|export\s[^'"]*?from\s*)['"]([^'"]+)['"]""")


def list_files(root: Path) -> list[Path]:
    r = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=root, capture_output=True, text=True)
    if r.returncode == 0 and r.stdout.strip():
        return [root / l for l in r.stdout.splitlines() if l]
    out = []
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in NOISE and not d.startswith(".")]
        out += [Path(dp) / f for f in fns]
    return out


def resolve_py(src: Path, mod: str, root: Path, files: set[Path]) -> Path | None:
    dots = len(mod) - len(mod.lstrip("."))
    name = mod.lstrip(".")
    if dots:
        base = src.parent
        for _ in range(dots - 1):
            base = base.parent
    else:
        base = None
    parts = name.split(".") if name else []
    bases = [base] if base is not None else [root, root / "src"]
    for b in bases:
        for k in range(len(parts), -1, -1):
            p = b.joinpath(*parts[:k]) if k else b
            for cand in (p.with_suffix(".py") if k else None, p / "__init__.py"):
                if cand is not None and cand.resolve() in files:
                    return cand.resolve()
    return None


def resolve_js(src: Path, spec: str, files: set[Path]) -> Path | None:
    if not spec.startswith("."):
        return None
    p = (src.parent / spec)
    cands = [p] + [Path(str(p) + e) for e in JS_RES] + [p / ("index" + e) for e in JS_RES]
    if p.suffix in (".js", ".mjs", ".cjs"):  # TS projects import './x.js' meaning x.ts
        cands += [p.with_suffix(e) for e in (".ts", ".tsx", ".mts", ".cts")]
    for c in cands:
        c = c.resolve()
        if c in files:
            return c
    return None


def group(path: Path, root: Path, depth: int) -> str:
    rel = path.relative_to(root)
    if depth == 0:
        return str(rel)
    parts = rel.parent.parts[:depth]
    return "/".join(parts) if parts else "(root)"


def sccs(graph: dict[str, set[str]]) -> list[list[str]]:
    index, low, stack, on, out, i = {}, {}, [], set(), [], [0]

    def strong(v):
        index[v] = low[v] = i[0]; i[0] += 1; stack.append(v); on.add(v)
        for w in graph.get(v, ()):
            if w not in index:
                strong(w); low[v] = min(low[v], low[w])
            elif w in on:
                low[v] = min(low[v], index[w])
        if low[v] == index[v]:
            comp = []
            while True:
                w = stack.pop(); on.discard(w); comp.append(w)
                if w == v:
                    break
            if len(comp) > 1:
                out.append(sorted(comp))
    sys.setrecursionlimit(10000)
    for v in list(graph):
        if v not in index:
            strong(v)
    return out


def nid(s: str) -> str:
    return "n_" + re.sub(r"\W", "_", s)


def main() -> int:
    a = sys.argv[1:]
    opt = {"--depth": "2", "--lang": "", "--max-nodes": "40", "--dir": "LR"}
    flags, pos = set(), []
    i = 0
    while i < len(a):
        if a[i] in opt:
            opt[a[i]] = a[i + 1]; i += 2
        elif a[i].startswith("--"):
            flags.add(a[i]); i += 1
        else:
            pos.append(a[i]); i += 1
    if "--help" in flags or "-h" in pos:
        print(__doc__); return 0
    root = Path(pos[0] if pos else ".").resolve()
    depth, max_nodes = int(opt["--depth"]), int(opt["--max-nodes"])
    exts = PY if opt["--lang"] == "py" else JS if opt["--lang"] == "js" else PY | JS
    files = [f.resolve() for f in list_files(root) if f.suffix in exts and f.is_file()]
    fset = set(files)

    edges: Counter = Counter()
    ext_edges: Counter = Counter()
    nodes: set[str] = set()
    for f in files:
        try:
            text = f.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        g_src = group(f, root, depth)
        nodes.add(g_src)
        targets: list[tuple[Path | None, str]] = []
        if f.suffix in PY:
            for m in PY_IMPORT.finditer(text):
                if m.group(1) is not None:
                    mod = m.group(1)
                    if set(mod) == {"."}:  # from . import a, b
                        for name in re.findall(r"\w+", m.group(2)):
                            targets.append((resolve_py(f, mod + name, root, fset), name))
                    else:
                        targets.append((resolve_py(f, mod, root, fset), mod))
                else:
                    for mod in [x.strip().split(" as ")[0] for x in m.group(3).split(",")]:
                        targets.append((resolve_py(f, mod, root, fset), mod))
        else:
            for m in JS_IMPORT.finditer(text):
                targets.append((resolve_js(f, m.group(1), fset), m.group(1)))
        for tgt, spec in targets:
            if tgt is not None:
                g_t = group(tgt, root, depth)
                nodes.add(g_t)
                if g_t != g_src:
                    edges[(g_src, g_t)] += 1
            elif "--external" in flags and not spec.startswith("."):
                pkg = spec.split("/")[0] if not spec.startswith("@") else "/".join(spec.split("/")[:2])
                pkg = pkg.split(".")[0] if f.suffix in PY else pkg
                if pkg.startswith("node:"):
                    continue
                ext_edges[(g_src, pkg)] += 1

    if "--metrics" in flags:
        ca, ce = Counter(), Counter()
        for (s, t), c in edges.items():
            ce[s] += 1; ca[t] += 1
        graph_m = defaultdict(set)
        for (s, t) in edges:
            graph_m[s].add(t)
        in_cycle = {n for comp in sccs(graph_m) for n in comp}
        print(f"# Coupling metrics: {root.name} depth={depth} ({len(nodes)} groups, {len(edges)} edges)")
        print("| Group | Fan-in (Ca) | Fan-out (Ce) | Instability Ce/(Ca+Ce) | In cycle |")
        print("|---|---|---|---|---|")
        for n in sorted(nodes, key=lambda n: -(ca[n] + ce[n])):
            tot = ca[n] + ce[n]
            inst = f"{ce[n] / tot:.2f}" if tot else "—"
            print(f"| {n} | {ca[n]} | {ce[n]} | {inst} | {'⚠' if n in in_cycle else ''} |")
        print("\nRead: high fan-in + high instability = fragile core; cycles = groups that cannot change alone.")
        return 0

    degree: Counter = Counter()
    for (s, t), c in list(edges.items()) + list(ext_edges.items()):
        degree[s] += c; degree[t] += c
    for n in nodes:
        degree[n] += 0
    keep = {n for n, _ in degree.most_common(max_nodes)}
    dropped = len(degree) - len(keep)

    graph = defaultdict(set)
    for (s, t) in edges:
        graph[s].add(t)
    cycles = sccs(graph)
    ext_names = {t for _, t in ext_edges}

    print(f"%% deps.py root={root.name} depth={depth} files={len(files)} groups={len(nodes)} "
          f"edges={len(edges)}{' dropped=' + str(dropped) if dropped > 0 else ''}")
    for c in cycles:
        print(f"%% CYCLE: {' <-> '.join(c)}")
    print(f"flowchart {opt['--dir']}")
    for n in sorted(keep):
        label = n.replace('"', "'")
        if n in ext_names:
            print(f'  {nid(n)}["{label}"]:::ext')
        else:
            print(f'  {nid(n)}["{label}"]')
    cyc_nodes = {n for c in cycles for n in c}
    for (s, t), c in sorted(list(edges.items()) + list(ext_edges.items()), key=lambda x: -x[1]):
        if s in keep and t in keep:
            print(f"  {nid(s)} -->|{c}| {nid(t)}")
    print("  classDef ext fill:#f4f4f4,stroke:#999,color:#555,stroke-dasharray:4 3")
    print("  classDef cyc fill:#fde8e8,stroke:#d33,color:#611")
    shown_cyc = sorted(n for n in cyc_nodes if n in keep)
    if shown_cyc:
        print(f"  class {','.join(nid(n) for n in shown_cyc)} cyc")
    return 0


if __name__ == "__main__":
    sys.exit(main())
