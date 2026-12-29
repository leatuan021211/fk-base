#!/usr/bin/env python3
"""Design tokens from one seed colour: OKLCH ramps, semantic light/dark roles,
WCAG contrast checks, type scale, spacing, radius, shadow and motion.

Stdlib only. Subcommands:
  palette   --seed #hex [--preset NAME] [--harmony H] [--tint C] [--ratio R]
            [--radius R] [--shadow S] [--motion M] [--ground G]
            [--format css|json|md] [--scope SEL] [--html FILE]
  contrast  FG BG                 WCAG 2 ratio and AA/AAA verdicts
  check     FILE.css [...]        contrast of conventional pairs in CSS custom props
  presets                         list presets (adjective -> token defaults)
"""
import argparse
import json
import math
import re
import sys

# ---------- colour maths (Ottosson OKLab) ----------

def hex_to_rgb(h):
    h = h.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if not re.fullmatch(r"[0-9a-fA-F]{6}", h):
        raise ValueError(f"not a hex colour: {h!r}")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def rgb_to_hex(rgb):
    return "#" + "".join(f"{round(max(0, min(1, c)) * 255):02x}" for c in rgb)


def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _gam(c):
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def rgb_to_oklab(rgb):
    r, g, b = (_lin(c) for c in rgb)
    l = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l, m, s = (math.copysign(abs(x) ** (1 / 3), x) for x in (l, m, s))
    return (0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
            1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
            0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s)


def oklab_to_linear(L, a, b):
    l = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    return (4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
            -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
            -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s)


def to_oklch(hexc):
    L, a, b = rgb_to_oklab(hex_to_rgb(hexc))
    return L, math.hypot(a, b), math.degrees(math.atan2(b, a)) % 360


def oklch_to_hex(L, C, H):
    """Clip into sRGB by reducing chroma (keeps lightness and hue)."""
    L = max(0.0, min(1.0, L))
    lo, hi = 0.0, max(C, 0.0)

    def lin(c):
        hr = math.radians(H)
        return oklab_to_linear(L, c * math.cos(hr), c * math.sin(hr))

    if all(-1e-4 <= x <= 1 + 1e-4 for x in lin(hi)):
        lo = hi
    else:
        for _ in range(30):
            mid = (lo + hi) / 2
            if all(-1e-4 <= x <= 1 + 1e-4 for x in lin(mid)):
                lo = mid
            else:
                hi = mid
    return rgb_to_hex(tuple(_gam(max(0, min(1, x))) for x in lin(lo)))


def luminance(hexc):
    r, g, b = (_lin(c) for c in hex_to_rgb(hexc))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def delta_e(a, b):
    return math.dist(rgb_to_oklab(hex_to_rgb(a)), rgb_to_oklab(hex_to_rgb(b)))


def oklch_str(hexc):
    L, C, H = to_oklch(hexc)
    return f"oklch({L:.3f} {C:.3f} {H:.1f})"

# ---------- presets: adjective -> token defaults (list them with `tokens.py presets`) ----------

PRESETS = {
    "minimal":   dict(vi="tối giản",     harmony="mono",          tint=0.006, ratio=1.2,   radius="sharp", shadow="none", motion="calm",   ground="white"),
    "bold":      dict(vi="nổi bật",      harmony="complementary", tint=0.012, ratio=1.414, radius="sharp", shadow="flat", motion="snappy", ground="tinted"),
    "dynamic":   dict(vi="năng động",    harmony="split",         tint=0.014, ratio=1.333, radius="soft",  shadow="flat", motion="lively", ground="white"),
    "youthful":  dict(vi="trẻ trung",    harmony="analogous",     tint=0.018, ratio=1.25,  radius="round", shadow="soft", motion="lively", ground="tinted"),
    "focused":   dict(vi="tập trung",    harmony="mono",          tint=0.008, ratio=1.2,   radius="soft",  shadow="none", motion="calm",   ground="white"),
    "calm":      dict(vi="yên tĩnh",     harmony="analogous",     tint=0.010, ratio=1.2,   radius="soft",  shadow="soft", motion="calm",   ground="tinted"),
    "premium":   dict(vi="sang trọng",   harmony="mono",          tint=0.008, ratio=1.5,   radius="sharp", shadow="none", motion="calm",   ground="deep"),
    "friendly":  dict(vi="thân thiện",   harmony="analogous",     tint=0.016, ratio=1.25,  radius="round", shadow="soft", motion="lively", ground="tinted"),
    "trust":     dict(vi="tin cậy",      harmony="mono",          tint=0.008, ratio=1.2,   radius="soft",  shadow="flat", motion="calm",   ground="white"),
    "technical": dict(vi="kỹ thuật",     harmony="mono",          tint=0.004, ratio=1.125, radius="sharp", shadow="none", motion="snappy", ground="white"),
    "playful":   dict(vi="vui nhộn",     harmony="triadic",       tint=0.020, ratio=1.333, radius="round", shadow="flat", motion="lively", ground="tinted"),
    "editorial": dict(vi="biên tập",     harmony="mono",          tint=0.006, ratio=1.5,   radius="sharp", shadow="none", motion="calm",   ground="white"),
}
VI_ALIAS = {v["vi"]: k for k, v in PRESETS.items()}
HARMONY = {"mono": None, "analogous": 35, "complementary": 180, "split": 150, "triadic": 120}
RADIUS = {"sharp": (0, 2, 4), "soft": (6, 10, 16), "round": (12, 20, 999)}
MOTION = {"calm": (120, 200, "cubic-bezier(.2,0,0,1)"),
          "snappy": (80, 140, "cubic-bezier(.3,0,0,1)"),
          "lively": (140, 280, "cubic-bezier(.34,1.4,.64,1)")}
STEPS = (50, 100, 200, 300, 400, 500, 600, 700, 800, 900, 950)
STEP_L = (0.975, 0.94, 0.885, 0.805, 0.715, 0.625, 0.545, 0.465, 0.385, 0.305, 0.225)
TYPE_NAMES = ("xs", "sm", "base", "lg", "xl", "2xl", "3xl", "4xl")
SPACE = (4, 8, 12, 16, 24, 32, 48, 64, 96)

# colours that read as model defaults (frontend-design, hallmark, unslop catalogues)
SLOP = {
    "#6366f1": "Tailwind indigo-500", "#4f46e5": "indigo-600", "#8b5cf6": "violet-500 'vibe-code purple'",
    "#7c3aed": "violet-600", "#a855f7": "purple-500", "#d97757": "Claude terracotta",
    "#f4f1ea": "AI cream ground", "#faf8f4": "AI cream ground", "#3b82f6": "Tailwind blue-500 default",
    "#0b0b0b": "tinted near-black stand-in", "#22c55e": "Tailwind green-500 default",
}

# ---------- builders ----------

def ramp(H, C, chroma_floor=0.0):
    out = {}
    for step, L in zip(STEPS, STEP_L):
        bell = 1 - 0.8 * ((L - 0.62) / 0.4) ** 2
        out[step] = oklch_to_hex(L, max(chroma_floor, C * max(bell, 0.12)), H)
    return out


def fit(H, C, against, target, start, darker):
    """Walk lightness until contrast vs `against` reaches target."""
    L = start
    for _ in range(80):
        hx = oklch_to_hex(L, C, H)
        if contrast(hx, against) >= target:
            return hx
        L += -0.01 if darker else 0.01
        if not 0 < L < 1:
            break
    return oklch_to_hex(0.2 if darker else 0.95, C, H)


def on_colour(bg, light, dark):
    return light if contrast(light, bg) >= contrast(dark, bg) else dark


def build(a):
    sL, sC, sH = to_oklch(a.seed)
    brand = ramp(sH, sC)
    neutral = ramp(sH, a.tint, chroma_floor=min(a.tint, 0.004))
    rot = HARMONY[a.harmony]
    support = ramp((sH + rot) % 360, max(sC * 0.85, 0.06)) if rot is not None else None
    triad2 = ramp((sH + 240) % 360, max(sC * 0.85, 0.06)) if a.harmony == "triadic" else None
    white = "#ffffff"

    # "light" is the default theme, "dark" the alternate. ground=deep makes the
    # default theme a deep tone (premium/atmospheric) and the alternate a light one.
    pale = {"bg": white if a.ground == "white" else neutral[50], "surface": white,
            "ink": neutral[950], "ink-muted": neutral[700],
            "border": neutral[200], "border-strong": neutral[400]}
    deep = {"bg": neutral[950], "surface": neutral[900], "ink": neutral[50],
            "ink-muted": neutral[300], "border": neutral[800], "border-strong": neutral[600]}
    light, dark = pale, deep    # ground=deep only flips which one is the default theme

    for mode in (light, dark):
        is_dark = luminance(mode["bg"]) < 0.2
        # input/control borders need 3:1 against the ground (WCAG 1.4.11)
        mode["border-strong"] = fit(sH, a.tint, mode["bg"], 3.0, 0.72 if not is_dark else 0.5, darker=not is_dark)
        acc = fit(sH, sC, mode["bg"], 4.5, sL, darker=not is_dark)
        mode["accent"] = acc
        mode["accent-hover"] = oklch_to_hex(to_oklch(acc)[0] + (0.06 if is_dark else -0.06), sC, sH)
        mode["on-accent"] = on_colour(acc, white, neutral[950])
        mode["accent-subtle"] = brand[900] if is_dark else brand[100]
        mode["focus"] = acc
        if support:
            sh = (sH + rot) % 360
            mode["support"] = fit(sh, max(sC * 0.85, 0.06), mode["bg"], 3.0, 0.62, darker=not is_dark)
        for name, h in (("success", 150), ("warning", 70), ("danger", 27), ("info", 245)):
            mode[name] = fit(h, 0.14, mode["bg"], 4.5, 0.62, darker=not is_dark)

    base, r = a.base, a.ratio
    type_scale = {n: max(12.0, round(base * r ** (i - 2), 1)) for i, n in enumerate(TYPE_NAMES)}  # nothing below 12px
    rs, rm, rl = RADIUS[a.radius]
    d1, d2, ease = MOTION[a.motion]
    shadow_rgb = ",".join(str(round(c * 255)) for c in hex_to_rgb(neutral[950]))
    shadows = {"none": ("none", "none"),
               "flat": (f"0 1px 0 rgba({shadow_rgb},.12)", f"0 2px 0 rgba({shadow_rgb},.16)"),
               "soft": (f"0 1px 2px rgba({shadow_rgb},.08)", f"0 8px 24px -8px rgba({shadow_rgb},.22)")}[a.shadow]

    warnings = []
    for hx, why in SLOP.items():
        if delta_e(a.seed, hx) < 0.05:
            warnings.append(f"seed {a.seed} is within ΔE {delta_e(a.seed, hx):.3f} of {hx} ({why}): "
                            "reads as a model default; justify it from the subject or shift hue/chroma")
    if sC < 0.03:
        warnings.append("seed is near-grey (chroma < 0.03): accent will be weak; pick a real colour")

    return dict(seed=a.seed, seed_oklch=oklch_str(a.seed), settings={k: getattr(a, k) for k in
                ("preset", "harmony", "tint", "ratio", "base", "radius", "shadow", "motion", "ground")},
                brand=brand, neutral=neutral, support=support, support2=triad2,
                light=light, dark=dark, type=type_scale, space=SPACE,
                radius={"sm": rs, "md": rm, "lg": rl}, shadow={"sm": shadows[0], "md": shadows[1]},
                motion={"fast": d1, "base": d2, "ease": ease}, warnings=warnings)

# ---------- checks ----------

PAIRS = [("ink", "bg", 4.5), ("ink", "surface", 4.5), ("ink-muted", "bg", 4.5),
         ("ink-muted", "surface", 4.5), ("accent", "bg", 4.5), ("on-accent", "accent", 4.5),
         ("border-strong", "bg", 3.0), ("focus", "bg", 3.0), ("support", "bg", 3.0),
         ("success", "bg", 4.5), ("warning", "bg", 4.5), ("danger", "bg", 4.5), ("info", "bg", 4.5)]


def check_roles(roles):
    rows = []
    for fg, bg, need in PAIRS:
        if fg in roles and bg in roles:
            cr = contrast(roles[fg], roles[bg])
            rows.append((fg, bg, cr, need, cr >= need))
    return rows

# ---------- output ----------

def css(t, scope):
    def block(sel, roles, extra=True):
        lines = [f"{sel} {{"]
        if extra:
            for k, v in t["brand"].items():
                lines.append(f"  --brand-{k}: {v};")
            for k, v in t["neutral"].items():
                lines.append(f"  --neutral-{k}: {v};")
            for n, rmp in (("support", t["support"]), ("support2", t["support2"])):
                if rmp:
                    for k, v in rmp.items():
                        lines.append(f"  --{n}-{k}: {v};")
        for k, v in roles.items():
            lines.append(f"  --{k}: {v}; /* {oklch_str(v)} */")
        if extra:
            for k, v in t["type"].items():
                lines.append(f"  --text-{k}: {v / 16:.4g}rem;")
            for i, v in enumerate(t["space"], 1):
                lines.append(f"  --space-{i}: {v}px;")
            for k, v in t["radius"].items():
                lines.append(f"  --radius-{k}: {v}px;")
            for k, v in t["shadow"].items():
                lines.append(f"  --shadow-{k}: {v};")
            lines.append(f"  --dur-fast: {t['motion']['fast']}ms;")
            lines.append(f"  --dur-base: {t['motion']['base']}ms;")
            lines.append(f"  --ease: {t['motion']['ease']};")
        lines.append("}")
        return "\n".join(lines)

    s = t["settings"]
    head = (f"/* fk-visual-design/tokens: seed {t['seed']} {t['seed_oklch']} | preset {s['preset'] or '-'} | "
            f"harmony {s['harmony']} | ratio {s['ratio']} | radius {s['radius']} | shadow {s['shadow']} | "
            f"motion {s['motion']} | ground {s['ground']} */")
    sel = scope or ":root"
    default, alt = ("dark", "light") if s["ground"] == "deep" else ("light", "dark")
    alt_sel = f"html[data-theme={alt}]" + (f" {scope}" if scope else "")
    out = [head, f"/* default theme: {default}; alternate via data-theme={alt} or prefers-color-scheme: {alt} */",
           block(sel, t[default]), block(alt_sel, t[alt], extra=False)]
    if not scope:
        inner = block(f"html:not([data-theme={default}])", t[alt], extra=False)
        out.append(f"@media (prefers-color-scheme: {alt}) {{\n  " + inner.replace("\n", "\n  ") + "\n}")
    out.append("@media (prefers-reduced-motion: reduce) {\n  " + sel +
               " { --dur-fast: 0ms; --dur-base: 0ms; }\n}")
    return "\n".join(out)


def md(t):
    out = [f"## Tokens: seed `{t['seed']}` ({t['seed_oklch']})", ""]
    s = t["settings"]
    out.append("Settings: " + ", ".join(f"{k} `{v}`" for k, v in s.items()))
    out += ["", "| Role | Light | Dark |", "|---|---|---|"]
    for k in t["light"]:
        out.append(f"| {k} | `{t['light'][k]}` | `{t['dark'].get(k, '')}` |")
    out += ["", "| Pair | Light | Dark | Need |", "|---|---|---|---|"]
    lr = {(f, b): (c, ok) for f, b, c, n, ok in check_roles(t["light"])}
    dr = {(f, b): (c, ok) for f, b, c, n, ok in check_roles(t["dark"])}
    for fg, bg, need in PAIRS:
        if (fg, bg) in lr:
            fmt = lambda x: f"{x[0]:.2f} {'✓' if x[1] else '✗'}" if x else "—"
            out.append(f"| {fg} / {bg} | {fmt(lr.get((fg, bg)))} | {fmt(dr.get((fg, bg)))} | {need} |")
    out += ["", "Type scale (px): " + ", ".join(f"{k} {v}" for k, v in t["type"].items()),
            f"Radius: {t['radius']} · Spacing: {list(t['space'])} · Motion: {t['motion']}"]
    for w in t["warnings"]:
        out.append(f"\n> ⚠ {w}")
    return "\n".join(out)


def html(t):
    def sw(name, rmp):
        return "<div class=row><b>%s</b>%s</div>" % (name, "".join(
            f'<div class=sw style="background:{v};color:{on_colour(v, "#fff", "#111")}"><span>{k}</span><code>{v}</code></div>'
            for k, v in rmp.items()))

    def roles(name, r):
        return f"<section style='background:{r['bg']};color:{r['ink']}'><h3>{name}</h3>" + "".join(
            f"<div class=role><i style='background:{v}'></i>{k} <code>{v}</code></div>" for k, v in r.items()) + \
            f"<p><button style='background:{r['accent']};color:{r['on-accent']};border-radius:{t['radius']['md']}px'>Primary</button> " \
            f"<span style='color:{r['ink-muted']}'>Muted text sample</span></p></section>"

    ramps = sw("brand", t["brand"]) + sw("neutral", t["neutral"])
    if t["support"]:
        ramps += sw("support", t["support"])
    sizes = "".join(f"<div style='font-size:{v}px;line-height:1.2'>{k} {v}px Áo dài ưu tiên</div>" for k, v in reversed(list(t["type"].items())))
    return f"""<!DOCTYPE html><html lang=en><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Tokens {t['seed']}</title><style>
body{{margin:0;padding:16px;font:15px/1.5 system-ui,sans-serif;background:#fff;color:#111}}
.row{{display:flex;flex-wrap:wrap;gap:4px;align-items:stretch;margin:6px 0}}.row b{{width:72px}}
.sw{{width:84px;padding:6px;border-radius:4px;font-size:11px;display:flex;flex-direction:column}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,320px),1fr));gap:12px;margin:12px 0}}
section{{padding:16px;border-radius:6px;border:1px solid #8884}}.role{{display:flex;gap:8px;align-items:center;font-size:13px}}
.role i{{width:18px;height:18px;border-radius:3px;border:1px solid #8886}}button{{border:0;padding:10px 16px;font:inherit}}
</style></head><body><h2>Seed {t['seed']} · {t['seed_oklch']}</h2>{ramps}
<div class=grid>{roles('Light', t['light'])}{roles('Dark', t['dark'])}</div>{sizes}
{''.join(f'<p>⚠ {w}</p>' for w in t['warnings'])}</body></html>"""

# ---------- css check ----------

def parse_css_vars(text):
    blocks = {}
    for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", re.sub(r"/\*.*?\*/", "", text, flags=re.S)):
        vars_ = dict(re.findall(r"--([\w-]+)\s*:\s*(#[0-9a-fA-F]{3,6})\b", body))
        if vars_:
            blocks.setdefault(sel.strip(), {}).update(vars_)
    return blocks


def cmd_check(files):
    fails = 0
    for f in files:
        blocks = parse_css_vars(open(f, encoding="utf-8").read())
        root = blocks.get(":root", {})
        for sel, vars_ in blocks.items():
            rows = check_roles(root | vars_)
            if not rows:
                continue
            print(f"{f} :: {sel}")
            for fg, bg, cr, need, ok in rows:
                fails += not ok
                print(f"  {'ok  ' if ok else 'FAIL'} {fg:>13} on {bg:<8} {cr:5.2f} (need {need})")
    if fails == 0:
        print("no contrast failures among known role pairs")
    return 1 if fails else 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    pa = sub.add_parser("palette")
    pa.add_argument("--seed", required=True)
    pa.add_argument("--preset", help="adjective preset (EN or VI): " + ", ".join(PRESETS))
    pa.add_argument("--harmony", choices=list(HARMONY))
    pa.add_argument("--tint", type=float, help="neutral chroma toward seed hue (0-0.03)")
    pa.add_argument("--ratio", type=float, help="type scale ratio (1.125-1.618)")
    pa.add_argument("--base", type=float, default=16)
    pa.add_argument("--radius", choices=list(RADIUS))
    pa.add_argument("--shadow", choices=["none", "flat", "soft"])
    pa.add_argument("--motion", choices=list(MOTION))
    pa.add_argument("--ground", choices=["white", "tinted", "deep"])
    pa.add_argument("--format", choices=["css", "json", "md"], default="css")
    pa.add_argument("--scope", help="CSS selector instead of :root, e.g. .dir-a (for style boards)")
    pa.add_argument("--html", help="also write a swatch preview HTML file")
    pc = sub.add_parser("contrast")
    pc.add_argument("fg")
    pc.add_argument("bg")
    pk = sub.add_parser("check")
    pk.add_argument("files", nargs="+")
    sub.add_parser("presets")
    a = p.parse_args()

    if a.cmd == "presets":
        print(f"{'preset':10} {'vi':12} harmony        tint   ratio  radius shadow motion ground")
        for k, v in PRESETS.items():
            print(f"{k:10} {v['vi']:12} {v['harmony']:14} {v['tint']:<6} {v['ratio']:<6} {v['radius']:6} "
                  f"{v['shadow']:6} {v['motion']:6} {v['ground']}")
        return 0
    if a.cmd == "contrast":
        cr = contrast(a.fg, a.bg)
        print(f"{a.fg} on {a.bg}: {cr:.2f}:1  text AA {'pass' if cr >= 4.5 else 'fail'} | "
              f"large/UI AA {'pass' if cr >= 3 else 'fail'} | AAA {'pass' if cr >= 7 else 'fail'}")
        return 0 if cr >= 4.5 else 1
    if a.cmd == "check":
        return cmd_check(a.files)

    preset = None
    if a.preset:
        preset = VI_ALIAS.get(a.preset.strip().lower(), a.preset.strip().lower())
        if preset not in PRESETS:
            p.error(f"unknown preset {a.preset!r}; see `presets`")
    defaults = PRESETS.get(preset, PRESETS["focused"])
    a.preset = preset
    for k in ("harmony", "tint", "ratio", "radius", "shadow", "motion", "ground"):
        if getattr(a, k) is None:
            setattr(a, k, defaults[k])
    a.seed = rgb_to_hex(hex_to_rgb(a.seed))
    t = build(a)
    if a.html:
        with open(a.html, "w", encoding="utf-8") as fh:
            fh.write(html(t))
    if a.format == "json":
        print(json.dumps(t | {"checks": {m: [dict(fg=f, bg=b, ratio=round(c, 2), need=n, ok=o)
                                             for f, b, c, n, o in check_roles(t[m])] for m in ("light", "dark")}},
                         ensure_ascii=False, indent=2))
    elif a.format == "md":
        print(md(t))
    else:
        print(css(t, a.scope))
    for w in t["warnings"]:
        print(f"warning: {w}", file=sys.stderr)
    bad = [r for m in ("light", "dark") for r in check_roles(t[m]) if not r[4]]
    for fg, bg, cr, need, _ in bad:
        print(f"contrast: {fg} on {bg} = {cr:.2f} < {need}", file=sys.stderr)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
