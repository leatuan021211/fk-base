#!/usr/bin/env bash
# Render Mermaid to SVG/PNG with mermaid-cli (mmdc) if installed. Never installs anything.
# Usage: render.sh <file.mmd|file.md> [svg|png]
#   .mmd → <file>.<fmt>      .md → <file>-mermaid-<n>.<fmt> per block
# Exit: 0 ok · 1 render error · 3 mmdc not installed (lint-only)
set -uo pipefail

IN="${1:?usage: render.sh <file.mmd|file.md> [svg|png]}"
FMT="${2:-svg}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

python3 "$HERE/mmdlint.py" "$IN" || { echo "lint failed — fix errors before rendering" >&2; exit 1; }

if ! command -v mmdc >/dev/null 2>&1; then
  cat >&2 <<'EOF'
mmdc (mermaid-cli) not installed → lint-only. Ask the user to install it if rendering is needed:
  npm install -g @mermaid-js/mermaid-cli      (downloads a headless Chromium, ~150 MB)
Or preview: paste the block at https://mermaid.live, or view the .md on GitHub.
EOF
  exit 3
fi

render_one() { # in out
  if mmdc -q -i "$1" -o "$2" -b transparent 2>/tmp/mmdc.err.$$; then echo "$2"; else
    grep -v '^\s*at ' /tmp/mmdc.err.$$ | head -15 >&2; rm -f /tmp/mmdc.err.$$; return 1; fi
  rm -f /tmp/mmdc.err.$$
}

case "$IN" in
  *.mmd) render_one "$IN" "${IN%.*}.$FMT" ;;
  *.md)
    TMP="$(mktemp -d)"; n=0; status=0
    python3 - "$IN" "$TMP" <<'PY'
import re, sys, pathlib
src, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
blocks = re.findall(r"^\s*```mermaid\s*\n(.*?)^\s*```", src.read_text(), re.S | re.M)
for i, b in enumerate(blocks, 1):
    (out / f"{i}.mmd").write_text(b)
PY
    for f in "$TMP"/*.mmd; do
      [ -e "$f" ] || { echo "no mermaid blocks in $IN" >&2; exit 1; }
      n=$((n+1)); render_one "$f" "${IN%.*}-mermaid-$n.$FMT" || status=1
    done
    rm -rf "$TMP"; exit $status ;;
  *) echo "expected .mmd or .md" >&2; exit 1 ;;
esac
