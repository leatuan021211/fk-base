#!/usr/bin/env python3
"""Find icons and fonts with their licences. Stdlib only; needs network.

  assets.py sets [--filter TEXT]                    icon sets on Iconify: prefix, count, licence
  assets.py icons QUERY [--sets lucide,tabler] [-n 20]
                                                    search icon names across sets
  assets.py get SET:NAME [...] --out DIR [--color C] download SVGs (currentColor by default)
  assets.py sprite SET:NAME [...] --out FILE.svg    one <symbol> sprite; use <svg><use href="FILE.svg#name"/></svg>
  assets.py fonts [--subset vietnamese] [--category serif|sans-serif|display|handwriting|monospace]
                  [--variable] [--exclude-defaults] [-n 30] [--name TEXT]
                                                    Google Fonts families, by popularity

Iconify API: https://api.iconify.design (public, no key). Google Fonts metadata is cached
in ~/.cache/fk-assets/ for 7 days.
"""
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

API = "https://api.iconify.design"
UA = {"User-Agent": "fk-assets/1.0"}
CACHE = os.path.expanduser("~/.cache/fk-assets")
DEFAULT_FONTS = {"Inter", "Roboto", "Arial", "Open Sans", "Poppins", "Montserrat", "Lato",
                 "Space Grotesk", "Bricolage Grotesque", "Geist", "Instrument Serif", "Playfair Display"}
UI_SETS = "lucide,tabler,ph,heroicons,material-symbols,iconoir,fluent,radix-icons,bi,hugeicons,ri,mdi"


def fetch(url, binary=False):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read()
    return data if binary else data.decode("utf-8")


def opt(argv, name, default=None):
    if name in argv:
        i = argv.index(name)
        v = argv[i + 1]
        del argv[i:i + 2]
        return v
    return default


def cmd_sets(argv):
    flt = (opt(argv, "--filter") or "").lower()
    data = json.loads(fetch(f"{API}/collections"))
    rows = []
    for prefix, c in data.items():
        lic = (c.get("license") or {}).get("spdx") or (c.get("license") or {}).get("title", "?")
        line = f"{prefix:22} {c.get('total', 0):>6}  {lic:14} {c.get('category', ''):18} {c.get('name', '')}"
        if not flt or flt in line.lower():
            rows.append((c.get("total", 0), line))
    print(f"{'prefix':22} {'icons':>6}  {'licence':14} {'category':18} name")
    for _, line in sorted(rows, reverse=True):
        print(line)


def cmd_icons(argv):
    sets = opt(argv, "--sets", UI_SETS)
    n = int(opt(argv, "-n", "20"))
    q = " ".join(a for a in argv if not a.startswith("-"))
    if not q:
        sys.exit("usage: assets.py icons QUERY [--sets a,b] [-n 20]")
    url = f"{API}/search?query={urllib.parse.quote(q)}&limit={max(32, n)}&prefixes={sets}"
    d = json.loads(fetch(url))
    cols = d.get("collections", {})
    for name in d.get("icons", [])[:n]:
        pre = name.split(":")[0]
        lic = (cols.get(pre, {}).get("license") or {}).get("spdx", "?")
        print(f"{name:40} {lic:12} {API}/{pre}/{name.split(':', 1)[1]}.svg")
    print(f"\n{d.get('total', 0)} matches; licences per set: " +
          ", ".join(f"{p}={(c.get('license') or {}).get('spdx', '?')}" for p, c in cols.items()))


def _svg(icon, color=None):
    pre, name = icon.split(":", 1)
    url = f"{API}/{pre}/{name}.svg" + (f"?color={urllib.parse.quote(color)}" if color else "")
    svg = fetch(url)
    if not svg.lstrip().startswith("<svg"):
        raise ValueError(f"{icon}: not found")
    return pre, name, svg


def cmd_get(argv):
    out = opt(argv, "--out", "icons")
    color = opt(argv, "--color")
    os.makedirs(out, exist_ok=True)
    for icon in (a for a in argv if ":" in a):
        try:
            pre, name, svg = _svg(icon, color)
        except Exception as e:  # report and continue with the rest
            print(f"skip {icon}: {e}", file=sys.stderr)
            continue
        path = os.path.join(out, f"{pre}-{name}.svg")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(svg)
        print(path)


def cmd_sprite(argv):
    out = opt(argv, "--out", "icons.svg")
    symbols = []
    for icon in (a for a in argv if ":" in a):
        try:
            pre, name, svg = _svg(icon)
        except Exception as e:
            print(f"skip {icon}: {e}", file=sys.stderr)
            continue
        vb = re.search(r'viewBox="([^"]+)"', svg)
        inner = re.sub(r"^.*?<svg[^>]*>|</svg>\s*$", "", svg, flags=re.S)
        symbols.append(f'<symbol id="{name}" viewBox="{vb.group(1) if vb else "0 0 24 24"}">{inner}</symbol>')
    if not symbols:
        raise ValueError("no icon to put in the sprite; pass SET:NAME, e.g. lucide:search")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write('<svg xmlns="http://www.w3.org/2000/svg" style="display:none">\n' + "\n".join(symbols) + "\n</svg>\n")
    print(f"{out}: {len(symbols)} symbols. Inline the file in the page (an external <use> needs same-origin http).")


def font_meta():
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, "gfonts.json")
    if not os.path.exists(path) or time.time() - os.path.getmtime(path) > 7 * 86400:
        raw = fetch("https://fonts.google.com/metadata/fonts")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(raw[raw.find("{"):])
    with open(path, encoding="utf-8") as fh:
        d = json.load(fh)
    return d.get("familyMetadataList", [])


def cmd_fonts(argv):
    subset = opt(argv, "--subset", "vietnamese")
    cat = (opt(argv, "--category") or "").lower().replace("-", " ")
    n = int(opt(argv, "-n", "30"))
    name = (opt(argv, "--name") or "").lower()
    variable = "--variable" in argv
    excl = "--exclude-defaults" in argv
    rows = []
    for f in font_meta():
        if subset and subset not in f.get("subsets", []):
            continue
        if cat and f.get("category", "").lower() != cat:
            continue
        if name and name not in f["family"].lower():
            continue
        if variable and not f.get("axes"):
            continue
        if excl and f["family"] in DEFAULT_FONTS:
            continue
        rows.append(f)
    rows.sort(key=lambda f: f.get("popularity", 10 ** 6))
    print(f"{'family':28} {'category':12} {'pop':>5} {'weights':18} axes")
    for f in rows[:n]:
        weights = sorted({k.rstrip("i") for k in f.get("fonts", {})})
        axes = ",".join(a["tag"] for a in f.get("axes", []))
        print(f"{f['family']:28} {f.get('category', ''):12} {f.get('popularity', ''):>5} "
              f"{weights[0] + '-' + weights[-1] if weights else '':18} {axes}")
    print(f"\n{len(rows)} families match (subset={subset or 'any'}). Licence: Google Fonts are OFL/Apache; "
          f"check https://fonts.google.com/specimen/<Family>/license. CSS: "
          f"https://fonts.googleapis.com/css2?family=<Family>:wght@400;700&subset={subset}&display=swap")


def main(argv):
    if not argv or {"-h", "--help"} & set(argv):
        print(__doc__)
        return 0
    cmd, rest = argv[0], argv[1:]
    fn = {"sets": cmd_sets, "icons": cmd_icons, "get": cmd_get, "sprite": cmd_sprite, "fonts": cmd_fonts}.get(cmd)
    if not fn:
        print(__doc__)
        return 2
    try:
        fn(rest)
    except OSError as e:
        print(f"network error: {e}. Offline: pick from the tables in fk-visual-design/assets/guide.md.", file=sys.stderr)
        return 3
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
