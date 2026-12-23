---
name: fk-assets
description: Choose and fetch icons, images, illustrations and fonts with their licences, by searching icon sets via the Iconify API, downloading SVGs or building a sprite, and filtering Google Fonts by Vietnamese subset. Use when a design or UI needs an icon set, specific icons, photos, illustrations or typefaces, or when asked which icon library, image source or font to use and whether it may be used commercially.
---

# fk-assets

```bash
AST="${CLAUDE_SKILL_DIR}/scripts/assets.py"                # set it again in each Bash call
python3 "$AST" icons calendar --sets lucide,tabler -n 10   # names + licence + SVG URL
python3 "$AST" get lucide:calendar lucide:search --out public/icons
python3 "$AST" sprite lucide:search lucide:user --out icons.svg   # inline into the page
python3 "$AST" sets --filter "ui 24"                       # all sets with licence
python3 "$AST" fonts --category serif --exclude-defaults -n 15   # Vietnamese subset by default
```

## Icons: one set per product

| Set (Iconify prefix) | Licence | Size | Fits |
|---|---|---|---|
| Lucide (`lucide`) | ISC | ~2.2k, stroke | default for component apps |
| Tabler (`tabler`) | MIT | ~7k, stroke + filled | dashboards, technical |
| Phosphor (`ph`) | MIT | 6 weights | thin for premium, bold or fill for youthful |
| Heroicons (`heroicons`) | MIT | ~300 | Tailwind projects, small UIs |
| Material Symbols (`material-symbols`) | Apache-2.0 | variable fill/weight | Material/Android look |
| Iconoir, Fluent, Radix, Bootstrap | MIT | varied | alternates |
| Remix (`ri`) | own licence v1.0 (2026) | ~3k | read upstream terms; Iconify metadata may still say Apache-2.0 |

One stroke width that matches the body weight, sizes 16/20/24, `currentColor`. Never emoji, and never
SVG icons you drew yourself.

## Images and illustrations

| Source | Licence summary (check the asset's page before shipping) |
|---|---|
| Unsplash, Pexels | free commercial use, no attribution; no resale as-is or competing service |
| Pixabay | free commercial use; no standalone redistribution |
| Open Peeps | CC0 |
| unDraw | free, no attribution; no packs, redistribution or competing service |
| Storyset (Freepik) | attribution required on the free tier |
| Humaaans | sources disagree on CC0: check the official site |

Real product screenshots and the user's own photos beat stock. Give all images one treatment. Never
present a generated person, logo or chart as real.

## Fonts

Google Fonts are OFL or Apache. When any copy is Vietnamese the font **must** list the `vietnamese`
subset: Sora, Outfit, DM Sans, Figtree, Instrument Sans/Serif, Rubik and Bebas Neue do not.
`--exclude-defaults` drops reflex picks (Inter, Roboto, Poppins…). Use 1-2 families.

**Ledger:** record every third-party asset in the DS doc's *Chosen system* table: asset, source,
licence, attribution, where used.
