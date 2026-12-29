#!/usr/bin/env python3
"""Scan HTML/CSS/JSX/TSX/Vue/Svelte for AI-slop design tells.

Hits are signals, not verdicts: confirm each in context. Stdlib only.

usage: slopscan.py PATH [PATH...] [--json] [--min P1|P2|P3] [--fail-on P1|P2|P3]
                     [--only id,id] [--skip id,id] [--list]

P1  misleads users or screams "generated" (fake proof, emoji icons, invisible focus)
P2  template look (purple gradients, glass, eyebrow labels, filler copy)
P3  polish / token discipline (too many radii, literal colours, transition: all)
"""
import json
import os
import re
import sys
from collections import Counter

EXT = {".html", ".htm", ".css", ".scss", ".sass", ".less", ".jsx", ".tsx", ".js", ".ts",
       ".vue", ".svelte", ".astro", ".mdx"}
NOISE = {"node_modules", ".git", "dist", "build", ".next", ".nuxt", "out", "coverage",
         "vendor", ".venv", "venv", "__pycache__", ".turbo", ".cache", "storybook-static"}
SEV = {"P1": 1, "P2": 2, "P3": 3}

R = lambda p, f=re.I: re.compile(p, f)
RULES = [
    # id, severity, regex, fix
    ("emoji-icon", "P1", R("[\U0001F300-\U0001FAFF☀-➿⭐✅❌✨]", 0),
     "emoji used as UI icon -> one line-icon set (fk-visual-design/assets); emoji are fine inside user content"),
    ("fake-proof", "P1", R(r">\s*(\d{1,3}(,\d{3})*[kKmM]?\+|\d{2,3}(\.\d)?%|4\.\d/5|5\.0|24/7|10x)\s*<|"
                           r"\b(10k\+|50k\+|100k\+|1M\+|99\.9+%|trusted by \d|loved by \d)"),
     "number or claim nobody supplied -> real figure with source, or remove"),
    ("fake-testimonial", "P1", R(r"★★★★★|testimonial|\brating\s*[:=]\s*5\b|stars?\s*=\s*\{?5"),
     "testimonial / 5-star block -> only real quotes with a name the user gave"),
    ("placeholder", "P1", R(r"lorem ipsum|john doe|jane doe|nguyễn văn a\b|acme( corp| inc)?\b|your company|"
                            r"via\.placeholder|placehold\.co|picsum\.photos|unsplash\.it"),
     "placeholder content -> realistic sample content, labelled once as sample"),
    ("focus-removed", "P1", R(r"outline:\s*(none|0)\b|\boutline-none\b|focus:outline-none"),
     "focus ring removed -> keep a visible :focus-visible style"),
    ("fake-urgency", "P1", R(r"only \d+ (left|spots)|offer ends in|countdown|chỉ còn \d+ suất|sắp hết hạn"),
     "invented urgency -> remove unless backed by real data"),
    ("purple-gradient", "P2", R(r"(from|via|to)-(purple|violet|indigo|fuchsia)-\d{3}|"
                                r"linear-gradient\([^)]*(#6366f1|#8b5cf6|#7c3aed|#a855f7|#4f46e5|purple|violet|indigo)"),
     "purple/indigo gradient -> one flat committed colour from the subject"),
    ("default-purple", "P2", R(r"#(6366f1|8b5cf6|a855f7|7c3aed|9333ea|4f46e5|818cf8|d97757)\b|\bbg-(indigo|violet)-[56]00\b"),
     "model-default accent (indigo/violet/terracotta) -> accent derived from the subject (fk-visual-design/tokens)"),
    ("cream-ground", "P2", R(r"#(f4f1ea|faf8f4|f5f0e8|fbf7f0|f7f3ea)\b"),
     "AI cream ground -> pure white, a real tinted neutral or a deep tone"),
    ("gradient-text", "P2", R(r"bg-clip-text|background-clip:\s*text|-webkit-text-fill-color:\s*transparent"),
     "gradient-clipped heading -> solid ink"),
    ("glass", "P2", R(r"backdrop-blur|backdrop-filter:\s*blur"),
     "glassmorphism -> solid surface (fine on a sticky header over content)"),
    ("blob-decor", "P2", R(r"\bblur-3xl\b|\bblob\b|mesh-gradient|aurora|bg-\[radial-gradient|bg-grid|dot-pattern"),
     "decorative blobs / mesh / dotted grid -> remove or replace with real imagery"),
    ("eyebrow-caps", "P2", R(r"\buppercase\b[^\"'\n]*\btracking-(wide|wider|widest|\[)|"
                             r"text-transform:\s*uppercase[^}]*letter-spacing|letter-spacing:[^;}]*;[^}]*text-transform:\s*uppercase"),
     "tracked ALL-CAPS label / eyebrow -> sentence case, body face, a step smaller"),
    ("hero-pill", "P2", R(r"rounded-full[^\"'\n]*(px-3|px-4)[^\"'\n]*(text-xs|text-sm)[^\"'\n]*(bg-|border)|✨\s*new|new\s*✨"),
     "pill badge above the hero -> let the headline lead"),
    ("dot-meta", "P2", R(r"\w\s+·\s+\w[^<\n]*\s·\s"),
     "middle-dot meta string 'A · B · C' -> separate fields or one plain sentence"),
    ("arrow-cta", "P2", R(r"[\w)]\s*(→|->|&rarr;)\s*</(a|button)>|>\s*(Get started|Learn more|Bắt đầu ngay|Tìm hiểu thêm)\s*<"),
     "arrow glued to link text / generic CTA -> name the action ('Save changes', 'Đặt lịch')"),
    ("numbered-markers", "P2", R(r">\s*0[1-9]\s*[./]?\s*<"),
     "01/02/03 markers -> only when the content really is a sequence"),
    ("scroll-reveal", "P2", R(r"data-aos=|\bfadeInUp\b|fade-up|scroll-?reveal|reveal-on-scroll|whileInView|ScrollReveal\("),
     "fade-up on every section -> content visible at load; at most one orchestrated moment"),
    ("decor-animation", "P2", R(r"\banimate-(bounce|ping|pulse)\b|count-?up|marquee"),
     "decorative motion / count-up / marquee -> motion only in answer to user action"),
    ("hover-scale", "P2", R(r"hover:scale-1[0-1]\d|:hover[^{]*\{[^}]*transform:\s*scale\(1\.0[3-9]|hover:-translate-y"),
     "every card lifts on hover -> hover only on things that are clickable, subtle"),
    ("slop-font", "P2", R(r"font-family:[^;]*\b(Inter|Roboto|Arial|Space Grotesk|Bricolage Grotesque|Geist|Poppins)\b|"
                          r"family=(Inter|Roboto|Space\+Grotesk|Bricolage\+Grotesque|Geist|Poppins)\b|\bfont-(inter|geist)\b"),
     "default font -> a face chosen for the subject, with Vietnamese subset if VI copy (fk-visual-design/assets)"),
    ("slop-copy", "P2", R(r"\b(unlock|unleash|supercharge|seamless(ly)?|elevate your|revolutioni[sz]e|game[- ]chang|"
                          r"next[- ]level|cutting[- ]edge|empower|effortless(ly)?|delve|tapestry|in today's (fast|digital)|"
                          r"all-in-one|world-class|best-in-class)"),
     "filler marketing copy -> plain, specific words for what it does"),
    ("slop-copy-vi", "P2", R(r"(nâng tầm|đột phá|vượt trội|toàn diện|tối ưu hóa trải nghiệm|trải nghiệm tuyệt vời|"
                             r"giải pháp hàng đầu|khai phá tiềm năng|bứt phá|hoàn hảo cho mọi|thế giới số|kỷ nguyên số|"
                             r"liền mạch|không giới hạn)"),
     "cụm từ quảng cáo rỗng -> nói rõ sản phẩm làm gì, cho ai"),
    ("em-dash-copy", "P3", R(r"\w\s—\s\w"),
     "spaced em-dash aside in copy -> two sentences or a comma"),
    ("transition-all", "P3", R(r"\btransition-all\b|transition:\s*all\b"),
     "transition: all -> list properties; animate transform/opacity only"),
    ("animate-layout", "P3", R(r"transition(-property)?:[^;]*\b(width|height|top|left|margin)\b"),
     "animating layout properties -> transform/opacity"),
    ("big-radius", "P3", R(r"\brounded-(2xl|3xl)\b|border-radius:\s*(2[4-9]|[3-9]\d)px"),
     "large radius everywhere -> one radius per nesting level from tokens"),
    ("heavy-shadow", "P3", R(r"\bshadow-(xl|2xl)\b|box-shadow:[^;]*\b(2[4-9]|[3-9]\d)px[^;]*rgba\(0,\s*0,\s*0,\s*0?\.[1-3]"),
     "big soft grey shadow -> one elevation recipe tinted to the neutral, or a border"),
    ("card-in-card", "P3", R(r"class=\"[^\"]*\bcard\b[^\"]*\"[^>]*>\s*<[^>]+class=\"[^\"]*\bcard\b"),
     "card inside card -> flatten one level"),
    ("left-accent-border", "P3", R(r"\bborder-l-4\b|border-left:\s*[3-6]px\s+solid"),
     "coloured accent bar on cards -> remove; let hierarchy come from type and space"),
]

COMMENTISH = re.compile(r"^\s*(//|/\*|\*|<!--)")


def files(paths):
    for p in paths:
        if os.path.isfile(p):
            yield p
            continue
        for root, dirs, fs in os.walk(p):
            dirs[:] = [d for d in dirs if d not in NOISE and not d.startswith(".")]
            for f in fs:
                if os.path.splitext(f)[1].lower() in EXT and ".min." not in f:
                    yield os.path.join(root, f)


def metrics(path, text):
    """File-level token discipline: few radii, sizes, shadows, families; colours via tokens."""
    out = []
    if not path.endswith((".css", ".scss", ".sass", ".less", ".html", ".htm", ".vue", ".svelte", ".astro")):
        return out
    body = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    radii = set(re.findall(r"border-radius:\s*([^;}\"]+)", body))
    sizes = set(re.findall(r"font-size:\s*([\d.]+(?:px|rem|em))", body))
    shadows = set(s.strip() for s in re.findall(r"box-shadow:\s*([^;}\"]+)", body) if "var(" not in s)
    fams = set(f.split(",")[0].strip(" '\"") for f in re.findall(r"font-family:\s*([^;}\"]+)", body) if "var(" not in f)
    # a token block is any rule whose declarations are all custom properties (:root, .dir-a, [data-theme])
    def _strip_tokens(m):
        decls = [d.strip() for d in m.group(2).split(";") if d.strip()]
        return "" if decls and all(d.startswith("--") for d in decls) else m.group(0)
    outside = re.sub(r"([^{}]+)\{([^{}]*)\}", _strip_tokens, body)
    outside = re.sub(r"<svg.*?</svg>", "", outside, flags=re.S)   # inline icon sprites
    literal = re.findall(r"(?<![\w-])(#[0-9a-fA-F]{3,8}\b|rgba?\([^)]*\)|hsla?\([^)]*\)|oklch\([^)]*\))", outside)
    animated = re.search(r"@keyframes|animation:|transition:", body)
    reduced = "prefers-reduced-motion" in body
    has_hover = ":hover" in body
    has_focus = re.search(r":focus(-visible)?", body)
    checks = [
        (len(radii) > 4, "P3", "radius-sprawl", f"{len(radii)} distinct border-radius values -> 2-3 from tokens"),
        (len(sizes) > 8, "P3", "type-sprawl", f"{len(sizes)} distinct font sizes -> a 4-6 step scale"),
        (len(shadows) > 2, "P3", "shadow-sprawl", f"{len(shadows)} distinct shadow recipes -> 1-2 elevation tokens"),
        (len(fams) > 3, "P3", "font-sprawl", f"{len(fams)} font families -> 1-2 (3 with one outlier role)"),
        (len(literal) > 6, "P3", "literal-colours", f"{len(literal)} literal colours outside the token block -> var(--role)"),
        (bool(animated) and not reduced, "P2", "no-reduced-motion", "motion without a prefers-reduced-motion fallback"),
        (has_hover and not has_focus, "P1", "hover-no-focus", ":hover styles but no :focus/:focus-visible -> keyboard users see nothing"),
    ]
    for bad, sev, rid, msg in checks:
        if bad:
            out.append(dict(file=path, line=0, rule=rid, sev=sev, fix=msg, text=""))
    return out


def scan(path, only, skip):
    try:
        text = open(path, encoding="utf-8", errors="replace").read()
    except OSError:
        return []
    if text.count("\n") > 20000:
        return []
    hits = []
    for i, line in enumerate(text.splitlines(), 1):
        if len(line) > 2000 or COMMENTISH.match(line):
            continue
        for rid, sev, rx, fix in RULES:
            if (only and rid not in only) or rid in skip:
                continue
            if rx.search(line):
                hits.append(dict(file=path, line=i, rule=rid, sev=sev, fix=fix, text=line.strip()[:140]))
    hits += [h for h in metrics(path, text) if (not only or h["rule"] in only) and h["rule"] not in skip]
    return hits


def main(argv):
    if "-h" in argv or "--help" in argv:
        print(__doc__.strip())
        return 0
    if "--list" in argv:
        for rid, sev, _, fix in RULES:
            print(f"{sev} {rid:20} {fix}")
        for rid in ("radius-sprawl", "type-sprawl", "shadow-sprawl", "font-sprawl", "literal-colours",
                    "no-reduced-motion", "hover-no-focus"):
            print(f"-- {rid:20} (file-level metric)")
        return 0

    def opt(name, default=None):
        if name in argv:
            i = argv.index(name)
            v = argv[i + 1]
            del argv[i:i + 2]
            return v
        return default

    min_sev = SEV[opt("--min", "P3")]
    fail_on = opt("--fail-on")
    only = set(filter(None, (opt("--only", "") or "").split(",")))
    skip = set(filter(None, (opt("--skip", "") or "").split(",")))
    as_json = "--json" in argv
    paths = [a for a in argv if not a.startswith("--")] or ["."]

    missing = [p for p in paths if not os.path.exists(p)]
    scanned = [] if missing else list(files(paths))
    if missing or not scanned:
        reason = f"{', '.join(missing)} not found" if missing else f"no UI files in {' '.join(paths)}"
        print(f"slopscan: {reason}; nothing was checked", file=sys.stderr)
        return 2
    hits = [h for f in scanned for h in scan(f, only, skip) if SEV[h["sev"]] <= min_sev]
    hits.sort(key=lambda h: (SEV[h["sev"]], h["file"], h["line"]))
    if as_json:
        print(json.dumps(hits, ensure_ascii=False, indent=2))
    else:
        for h in hits:
            loc = f"{h['file']}:{h['line']}" if h["line"] else h["file"]
            print(f"{h['sev']} {h['rule']:18} {loc}\n     {h['text']}\n     -> {h['fix']}" if h["text"]
                  else f"{h['sev']} {h['rule']:18} {loc}\n     -> {h['fix']}")
        c = Counter(h["sev"] for h in hits)
        print(f"\n{len(hits)} hits: P1 {c['P1']} · P2 {c['P2']} · P3 {c['P3']}  (signals, not verdicts)")
    if fail_on and any(SEV[h["sev"]] <= SEV[fail_on] for h in hits):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
