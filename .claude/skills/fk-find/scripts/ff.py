#!/usr/bin/env python3
"""ff — fast fuzzy finder for files AND folders. Stdlib only; uses ripgrep for listing when present.

Usage:
  ff.py [QUERY] [options]
  ff.py --tree [PATH] [--depth N]

Query: space-separated terms, all must match (fuzzy subsequence on the path).
  "usr ctrl"      → src/users/user_controller.ts
  "/api/ route"   → a term with '/' matches the path literally (substring)
  "^read"         → basename starts with   "ts$" → path ends with   "'exact" → literal substring

Options:
  -t f|d          files or directories only (default both)
  -e EXT          extension filter, repeatable (-e ts -e tsx)
  -p PATH         search root (default .), repeatable
  -d N            max depth below root
  --changed N     modified within N (e.g. 30m, 6h, 2d)
  --hidden        include dotfiles;  --no-ignore  also include .gitignored + noise dirs
  -n N            max results (default 30)
  --json          JSON lines output (path, type, size, mtime, score)
  --tree          print a directory tree (respects ignore rules) with file counts
  --spotlight     macOS: search whole disk by name via mdfind (QUERY = name fragment)
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

NOISE = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build", ".next",
         ".cache", "target", ".idea", ".DS_Store", "coverage", ".pytest_cache", ".mypy_cache",
         ".turbo", ".gradle", "Pods", "vendor"}
LISTER = ["?"]  # which lister ran: rg | git | walk


def parse_age(s: str) -> float:
    m = re.fullmatch(r"(\d+)([smhdw])", s)
    if not m:
        sys.exit(f"bad --changed '{s}' (use 30m, 6h, 2d, 1w)")
    return int(m.group(1)) * {"s": 1, "m": 60, "h": 3600, "d": 86400, "w": 604800}[m.group(2)]


def list_files(root: Path, hidden: bool, no_ignore: bool, depth: int | None) -> list[str]:
    """Relative file paths under root. rg respects .gitignore; fallback walks with a noise prune."""
    rg = shutil.which("rg")
    if rg:
        LISTER[0] = "rg"
        cmd = [rg, "--files", "--no-messages"]
        if hidden:
            cmd.append("--hidden")
        if no_ignore:
            cmd.append("--no-ignore")
        if depth is not None:
            cmd += ["--max-depth", str(depth)]
        if not no_ignore:
            cmd += ["-g", "!.git"]
        r = subprocess.run(cmd, cwd=root, capture_output=True, text=True)
        return [l for l in r.stdout.splitlines() if l]
    if not no_ignore and shutil.which("git"):
        r = subprocess.run(["git", "ls-files", "-co", "--exclude-standard", "--full-name", "."],
                           cwd=root, capture_output=True, text=True)
        if r.returncode == 0:
            top = subprocess.run(["git", "rev-parse", "--show-prefix"], cwd=root,
                                 capture_output=True, text=True).stdout.strip()
            files = [l[len(top):] if top and l.startswith(top) else l for l in r.stdout.splitlines() if l]
            if not hidden:
                files = [f for f in files if not any(p.startswith(".") for p in Path(f).parts)]
            if depth is not None:
                files = [f for f in files if len(Path(f).parts) <= depth]
            LISTER[0] = "git"
            return files
    LISTER[0] = "walk"
    out = []
    base = len(root.parts)
    for dp, dns, fns in os.walk(root):
        d = Path(dp)
        lvl = len(d.parts) - base
        dns[:] = [n for n in dns if (no_ignore or n not in NOISE) and (hidden or not n.startswith("."))]
        if depth is not None and lvl >= depth:
            dns[:] = []
        for f in fns:
            if hidden or not f.startswith("."):
                out.append(str((d / f).relative_to(root)))
    return out


def dirs_from(files: list[str]) -> list[str]:
    ds = set()
    for f in files:
        p = Path(f).parent
        while str(p) not in (".", ""):
            if str(p) in ds:
                break
            ds.add(str(p))
            p = p.parent
    return sorted(ds)


def fuzzy(term: str, text: str) -> int | None:
    """Subsequence match; returns score (higher = better) or None. Rewards contiguous runs and boundaries."""
    ti, score, run, prev, first = 0, 0, 0, -2, -1
    for i, ch in enumerate(text):
        if ti == len(term):
            break
        if ti < len(term) and ch == term[ti]:
            bonus = 1
            if i == prev + 1:
                run += 1
                bonus += 2 * run
            else:
                run = 0
            if i == 0 or text[i - 1] in "/_-. ":
                bonus += 4
            score += bonus
            if first < 0:
                first = i
            prev = i
            ti += 1
    if ti < len(term):
        return None
    span_gap = (prev - first + 1) - len(term)  # scattered matches score lower
    return max(1, score - span_gap // 2)


def score_path(terms: list[str], path: str) -> int | None:
    low = path.lower()
    base = low.rsplit("/", 1)[-1]
    total = 0
    for t in terms:
        t = t.lower()
        if t.startswith("'"):
            if t[1:] not in low:
                return None
            total += 20
        elif t.startswith("^"):
            if not base.startswith(t[1:]):
                return None
            total += 30
        elif t.endswith("$"):
            if not low.endswith(t[:-1]):
                return None
            total += 20
        elif "/" in t:
            if t not in low:
                return None
            total += 15
        else:
            s_base = fuzzy(t, base)
            s_path = fuzzy(t, low)
            if s_path is None:
                return None
            total += max(s_path, (s_base or 0) * 2 + (25 if t in base else 0))
    return total * 100 // (10 + len(low))  # shorter paths win ties


def tree(root: Path, files: list[str], depth: int) -> None:
    counts: dict[str, int] = {}
    for f in files:
        p = Path(f).parent
        while True:
            counts[str(p)] = counts.get(str(p), 0) + 1
            if str(p) in (".", ""):
                break
            p = p.parent
    children: dict[str, set[str]] = {}
    for f in files:
        parts = Path(f).parts
        for i in range(len(parts)):
            parent = str(Path(*parts[:i])) if i else "."
            children.setdefault(parent, set()).add(str(Path(*parts[: i + 1])))
    print(f"{root}/  ({counts.get('.', 0)} files)")

    def walk(node: str, prefix: str, lvl: int) -> None:
        kids = sorted(children.get(node, ()), key=lambda k: (k not in children, k.lower()))
        for i, k in enumerate(kids):
            last = i == len(kids) - 1
            name = Path(k).name
            is_dir = k in children
            label = f"{name}/  ({counts.get(k, 0)})" if is_dir else name
            print(f"{prefix}{'└── ' if last else '├── '}{label}")
            if is_dir and lvl + 1 < depth:
                walk(k, prefix + ("    " if last else "│   "), lvl + 1)

    walk(".", "", 0)


def main() -> int:
    a = sys.argv[1:]
    opts = {"t": None, "e": [], "p": [], "d": None, "changed": None, "n": 30}
    flags = set()
    query: list[str] = []
    i = 0
    while i < len(a):
        x = a[i]
        if x in ("-t", "-e", "-p", "-d", "-n", "--changed", "--depth"):
            v = a[i + 1]; i += 2
            k = {"--depth": "d", "--changed": "changed"}.get(x, x.lstrip("-"))
            if k in ("e", "p"):
                opts[k].append(v.lstrip("."))
            elif k in ("d", "n"):
                opts[k] = int(v)
            else:
                opts[k] = v
            continue
        if x in ("-h", "--help"):
            print(__doc__); return 0
        if x.startswith("--"):
            flags.add(x); i += 1; continue
        query.append(x); i += 1

    if "--spotlight" in flags:
        if not shutil.which("mdfind"):
            sys.exit("mdfind not available (macOS only)")
        name = " ".join(query)
        cmd = ["mdfind", "-name", name] + sum((["-onlyin", p] for p in opts["p"]), [])
        r = subprocess.run(cmd, capture_output=True, text=True)
        lines = [l for l in r.stdout.splitlines() if not any(f"/{n}/" in l for n in NOISE)]
        for l in lines[: opts["n"]]:
            print(l)
        print(f"# {len(lines)} match(es) via Spotlight", file=sys.stderr)
        return 0

    roots = [Path(p) for p in (opts["p"] or ["."])]
    hidden, no_ignore = "--hidden" in flags, "--no-ignore" in flags

    if "--tree" in flags:
        root = Path(query[0]) if query else roots[0]
        files = list_files(root, hidden, no_ignore, None)
        tree(root, files, opts["d"] or 3)
        return 0

    terms = [term for arg in query for term in arg.split()]  # "usr ctrl" quoted = two terms
    t0 = time.time()
    cutoff = time.time() - parse_age(opts["changed"]) if opts["changed"] else None
    results = []
    for root in roots:
        files = list_files(root, hidden, no_ignore, opts["d"])
        cands = []
        if opts["t"] in (None, "f"):
            cands += [(f, "f") for f in files]
        if opts["t"] in (None, "d"):
            cands += [(d, "d") for d in dirs_from(files)]
        for path, kind in cands:
            if opts["e"] and (kind == "d" or not any(path.endswith("." + e) for e in opts["e"])):
                continue
            s = score_path(terms, path) if terms else 0
            if s is None:
                continue
            full = root / path if str(root) != "." else Path(path)
            if cutoff is not None:
                try:
                    if full.stat().st_mtime < cutoff:
                        continue
                except OSError:
                    continue
            results.append((s, str(full) + ("/" if kind == "d" else ""), kind, full))

    results.sort(key=lambda r: (-r[0], len(r[1]), r[1]))
    shown = results[: opts["n"]]
    for s, p, kind, full in shown:
        if "--json" in flags:
            try:
                st = full.stat()
                meta = {"size": st.st_size, "mtime": int(st.st_mtime)}
            except OSError:
                meta = {}
            print(json.dumps({"path": p, "type": kind, "score": s, **meta}))
        else:
            print(p)
    more = len(results) - len(shown)
    print(f"# {len(shown)} shown{f', {more} more (raise -n or narrow query)' if more > 0 else ''} · "
          f"{(time.time() - t0) * 1000:.0f} ms · lister={LISTER[0]}",
          file=sys.stderr)
    return 0 if shown else 1


if __name__ == "__main__":
    sys.exit(main())
