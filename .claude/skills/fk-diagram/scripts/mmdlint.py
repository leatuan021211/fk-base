#!/usr/bin/env python3
"""Offline Mermaid linter: catches the syntax pitfalls that break rendering most often.

Usage: mmdlint.py <file.md|file.mmd|dir> [...]   (dirs: scans *.md, *.mmd recursively)
Output: path:line: ERROR|WARN message.  Exit 1 if any ERROR.  Stdlib only.
Not a full parser — a clean lint is necessary, not sufficient; render with mmdc when available.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

TYPES = {
    "flowchart", "graph", "sequenceDiagram", "stateDiagram", "stateDiagram-v2", "erDiagram",
    "classDiagram", "mindmap", "timeline", "gantt", "pie", "journey", "gitGraph", "quadrantChart",
    "requirementDiagram", "C4Context", "C4Container", "C4Component", "C4Dynamic", "C4Deployment",
    "sankey-beta", "xychart-beta", "block-beta", "packet-beta", "architecture-beta", "kanban", "radar-beta",
}
SPECIAL = set('()[]{}:;#<>|"')
# flowchart node shapes: opener -> closer (longest openers first)
SHAPES = [("[[", "]]"), ("[(", ")]"), ("([", "])"), ("((", "))"), ("{{", "}}"), ("[/", "/]"),
          ("[\\", "\\]"), ("[/", "\\]"), ("[\\", "/]"), ("[", "]"), ("(", ")"), ("{", "}"), (">", "]")]
NODE_RE = re.compile(r"(?<![\w-])([A-Za-z_][\w-]*)\s*(\[\[|\[\(|\(\[|\(\(|\{\{|\[/|\[\\|\[|\(|\{|>)")
EDGE_O_X = re.compile(r"(--|==|-\.)([ox])([A-Za-z_]\w*)")
SEQ_BLOCKS = ("alt", "opt", "loop", "par", "critical", "break", "rect", "box")


def blocks(path: Path):
    text = path.read_text(encoding="utf-8", errors="replace")
    if path.suffix == ".mmd":
        yield 1, text.splitlines()
        return
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        if re.match(r"^\s*(```|~~~)\s*mermaid\s*$", lines[i]):
            fence = lines[i].strip()[:3]
            start = i + 2
            body = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith(fence):
                body.append(lines[i])
                i += 1
            yield start, body
        i += 1


def label_issue(line: str) -> list[str]:
    out = []
    for m in NODE_RE.finditer(line):
        opener = m.group(2)
        closer = dict(SHAPES)[opener] if opener in dict(SHAPES) else "]"
        rest = line[m.end():]
        if rest.startswith('"'):
            # quoted label: require closing quote then closer
            q = rest.find('"', 1)
            if q == -1:
                out.append(f"unterminated quoted label for node '{m.group(1)}'")
            continue
        end = rest.find(closer)
        if end == -1:
            continue
        label = re.sub(r"<br\s*/?>", " ", rest[:end], flags=re.I)
        bad = sorted({c for c in label if c in SPECIAL})
        if bad and label.strip():
            out.append(f"node '{m.group(1)}' label has unquoted {' '.join(bad)} → use {m.group(1)}{opener}\"…\"{closer}")
    return out


def lint_block(lines: list[str]) -> list[tuple[int, str, str]]:
    issues: list[tuple[int, str, str]] = []
    body = [(n, l) for n, l in enumerate(lines) if l.strip() and not l.strip().startswith("%%")]
    if not body:
        return [(0, "ERROR", "empty mermaid block")]
    # frontmatter
    first_n, first = body[0]
    if first.strip() == "---":
        if lines[0].strip() != "---":
            issues.append((first_n, "ERROR", "frontmatter '---' must be the very first line"))
        close = next((n for n, l in body[1:] if l.strip() == "---"), None)
        body = [(n, l) for n, l in body if close is None or n > close]
        if not body:
            return issues + [(0, "ERROR", "no diagram after frontmatter")]
        first_n, first = body[0]
    kw = first.strip().split()[0] if first.strip() else ""
    if kw not in TYPES:
        issues.append((first_n, "ERROR", f"unknown diagram type '{kw}'"))
        return issues
    if kw == "graph":
        issues.append((first_n, "WARN", "use 'flowchart' instead of legacy 'graph'"))

    for n, l in enumerate(lines):
        s = l.strip()
        if s.startswith("%") and not s.startswith("%%"):
            issues.append((n, "ERROR", "comments need '%%', not '%'"))

    is_flow = kw in ("flowchart", "graph")
    is_seq = kw == "sequenceDiagram"
    depth, nodes = 0, set()
    for n, l in body[1:]:
        s = l.strip()
        word = s.split()[0] if s else ""
        if is_flow:
            if word == "subgraph":
                depth += 1
            elif s == "end":
                depth -= 1
                if depth < 0:
                    issues.append((n, "ERROR", "'end' without matching 'subgraph'"))
                    depth = 0
            else:
                if re.search(r"(-->|---|==>|-\.->|--\s*[^->]+-->)\s*end\s*(;|$)", s) or re.match(r"^end\s*(-->|---|==>)", s):
                    issues.append((n, "ERROR", "node id 'end' is reserved → use e.g. done[\"end\"]"))
                for msg in label_issue(s):
                    issues.append((n, "ERROR", msg))
                for m in EDGE_O_X.finditer(s):
                    issues.append((n, "WARN", f"'{m.group(0)}' parses as a circle/cross edge; add a space or rename node '{m.group(2)}{m.group(3)}'"))
                for m in NODE_RE.finditer(s):
                    nodes.add(m.group(1))
                for m in re.finditer(r"(?:^|-->|---|==>|-\.->|&)\s*([A-Za-z_][\w-]*)\s*(?=$|-->|---|==>|-\.->|&|;)", s):
                    nodes.add(m.group(1))
            if word == "classDef" and "color" not in re.sub(r"(fill|stroke)", "", s):
                issues.append((n, "WARN", "classDef without 'color:' — text may be unreadable in dark mode"))
            if word == "linkStyle" and re.search(r"#[0-9a-fA-F]{3,6}\s*;?\s*$", s):
                issues.append((n, "WARN", "linkStyle ending in a hex colour can fail to parse; put the colour first"))
        if is_seq:
            if word in SEQ_BLOCKS:
                depth += 1
            elif s == "end":
                depth -= 1
                if depth < 0:
                    issues.append((n, "ERROR", "'end' without matching alt/opt/loop/par/critical/rect/box"))
                    depth = 0
            elif ":" in s and ";" in s.split(":", 1)[1]:
                issues.append((n, "WARN", "';' in a message ends the statement; write #59; for a literal semicolon"))
    if depth > 0:
        issues.append((len(lines) - 1, "ERROR", f"{depth} block(s) not closed with 'end'"))
    if is_flow and len(nodes) > 20:
        issues.append((first_n, "WARN", f"{len(nodes)} nodes — consider splitting (aim ≤ 15-20)"))
    return issues


def main() -> int:
    if "-h" in sys.argv or "--help" in sys.argv:
        print(__doc__.strip())
        return 0
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    files: list[Path] = []
    for a in sys.argv[1:]:
        p = Path(a)
        if p.is_dir():
            files += sorted(x for x in p.rglob("*") if x.suffix in (".md", ".mmd") and "node_modules" not in x.parts)
        elif p.exists():
            files.append(p)
        else:
            print(f"{a}: not found")
            return 2
    errors = warns = nblocks = 0
    for f in files:
        for start, lines in blocks(f):
            nblocks += 1
            for n, level, msg in lint_block(lines):
                print(f"{f}:{start + n}: {level} {msg}")
                errors += level == "ERROR"
                warns += level == "WARN"
    print(f"# {nblocks} mermaid block(s), {errors} error(s), {warns} warning(s)", file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
