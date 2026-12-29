#!/usr/bin/env python3
"""Find duplicated code blocks across files (copy-paste detection). Stdlib only.

Usage: dupes.py [root] [--min-lines 6] [--top 20] [--ext py,ts,...]
Normalises lines (strips whitespace, comments, string/number literals), hashes sliding windows of
--min-lines, merges overlapping hits into maximal blocks. Reports clone groups ranked by size × copies.
A clone is a LEAD, not a verdict: identical text can encode different business rules (DRY = knowledge).
"""
from __future__ import annotations

import hashlib
import os
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

CODE_EXT = {"py", "js", "jsx", "ts", "tsx", "mjs", "cjs", "go", "rs", "java", "kt", "swift", "rb", "php",
            "cs", "c", "cc", "cpp", "h", "hpp", "scala", "dart", "vue", "svelte"}
MAX_LINES = 8000
NOISE = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build", ".next", "coverage",
         "vendor", "target"}
TRIVIAL = re.compile(r"^[\s{}()\[\];,]*$|^(import|from|#include|using|package|export \{|\}\)?;?$)")
STR = re.compile(r"(\"(?:[^\"\\]|\\.)*\"|'(?:[^'\\]|\\.)*'|`(?:[^`\\]|\\.)*`)")
NUM = re.compile(r"\b\d+(\.\d+)?\b")
COMMENT = re.compile(r"(//.*$|#(?!include).*$|/\*.*?\*/)")


def files_of(root: Path, exts: set[str]) -> list[Path]:
    r = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=root, capture_output=True, text=True)
    if r.returncode == 0 and r.stdout.strip():
        fs = [root / l for l in r.stdout.splitlines()]
    else:
        fs = []
        for dp, dns, fns in os.walk(root):
            dns[:] = [d for d in dns if d not in NOISE and not d.startswith(".")]
            fs += [Path(dp) / f for f in fns]
    return [f for f in fs if f.suffix.lstrip(".") in exts and not re.search(r"(\.min\.|generated|\.pb\.|_pb2\.|\.d\.ts$)", f.name) and f.is_file()
            and not NOISE.intersection(f.relative_to(root).parts)]


def normalise(text: str) -> list[tuple[int, str]]:
    out = []
    for n, l in enumerate(text.splitlines(), 1):
        s = COMMENT.sub("", l).strip()
        if not s or TRIVIAL.match(s):
            continue
        s = NUM.sub("0", STR.sub('""', s))
        out.append((n, re.sub(r"\s+", " ", s)))
    return out


def main() -> int:
    a = sys.argv[1:]
    opt = {"--min-lines": "6", "--top": "20", "--ext": ""}
    pos, i = [], 0
    while i < len(a):
        if a[i] in opt:
            opt[a[i]] = a[i + 1]; i += 2
        elif a[i] in ("-h", "--help"):
            print(__doc__); return 0
        else:
            pos.append(a[i]); i += 1
    root = Path(pos[0] if pos else ".").resolve()
    k = int(opt["--min-lines"])
    exts = set(opt["--ext"].split(",")) if opt["--ext"] else CODE_EXT

    norm: dict[Path, list[tuple[int, str]]] = {}
    skipped: list[str] = []
    index: dict[str, list[tuple[Path, int]]] = defaultdict(list)
    for f in files_of(root, exts):
        try:
            raw = f.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if raw.count("\n") > MAX_LINES:
            skipped.append(str(f.relative_to(root)))
            continue  # bundles / generated files dominate otherwise
        lines = normalise(raw)
        norm[f] = lines
        for j in range(len(lines) - k + 1):
            win = [s for _, s in lines[j:j + k]]
            if len(set(win)) < max(3, k // 2) or sum(any(c.isalpha() for c in s) for s in win) < k // 2:
                continue  # data tables / repetitive literals are not logic clones
            h = hashlib.blake2b("\n".join(win).encode(), digest_size=10).hexdigest()
            index[h].append((f, j))

    # extend matches: for each pair of locations sharing a window, grow forward; dedupe by start
    groups: dict[tuple, dict] = {}
    seen: set[tuple[Path, int]] = set()
    for h, locs in index.items():
        if len(locs) < 2:
            continue
        locs = [l for l in locs if l not in seen]
        kept, last = [], {}
        for f, j in sorted(locs, key=lambda x: (str(x[0]), x[1])):
            if f in last and j < last[f] + k:
                continue  # overlapping window in the same file
            kept.append((f, j)); last[f] = j
        locs = kept
        if len(locs) < 2:
            continue
        f0, j0 = locs[0]
        length = k
        while True:
            nxt = j0 + length
            if nxt >= len(norm[f0]):
                break
            line = norm[f0][nxt][1]
            if all(j + length < len(norm[f]) and norm[f][j + length][1] == line for f, j in locs[1:]):
                length += 1
            else:
                break
        for f, j in locs:
            for d in range(length - k + 1):
                seen.add((f, j + d))
        sites = tuple(sorted((str(f.relative_to(root)), norm[f][j][0], norm[f][min(j + length - 1, len(norm[f]) - 1)][0])
                             for f, j in locs))
        groups[sites] = {"lines": length, "copies": len(locs), "sites": sites,
                         "sample": norm[f0][j0][1][:80]}

    ranked = sorted(groups.values(), key=lambda g: -(g["lines"] * (g["copies"] - 1)))
    total_dup = sum(g["lines"] * (g["copies"] - 1) for g in ranked)
    total = sum(len(v) for v in norm.values()) or 1
    print(f"# Duplicates in {root.name}: {len(ranked)} clone group(s), ~{total_dup} duplicated logical lines "
          f"({100 * total_dup / total:.1f}% of {total}) · window={k}")
    if skipped:
        print(f"Skipped {len(skipped)} file(s) > {MAX_LINES} lines (likely bundled/generated): {', '.join(skipped[:5])}")
    for n, g in enumerate(ranked[: int(opt["--top"])], 1):
        print(f"\n{n}. {g['lines']} lines × {g['copies']} copies — `{g['sample']}`")
        for path, s, e in g["sites"][:6]:
            print(f"   - {path}:{s}-{e}")
        if len(g["sites"]) > 6:
            print(f"   - … {len(g['sites']) - 6} more")
    return 0


if __name__ == "__main__":
    sys.exit(main())
