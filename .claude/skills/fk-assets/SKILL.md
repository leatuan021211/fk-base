---
name: fk-assets
description: Choose and fetch icons, images, illustrations and fonts with their licences, by searching icon sets via the Iconify API, downloading SVGs or building an SVG sprite, and filtering Google Fonts by Vietnamese subset, category and popularity. It also records a licence ledger. Use when a design or UI needs an icon set, specific icons, photos, illustrations or typefaces, or when asked which icon library, image source or font to use and whether it may be used commercially.
---

# fk-assets

```bash
for b in .claude/skills ../.claude/skills "$HOME/.claude/skills"; do [ -d "$b/fk-assets" ] && AST="$b/fk-assets/scripts/assets.py" && break; done
python3 "$AST" icons calendar --sets lucide,tabler -n 10   # names + licence + SVG URL
python3 "$AST" get lucide:calendar lucide:search --out public/icons
python3 "$AST" sprite lucide:search lucide:user --out icons.svg   # inline into the page
python3 "$AST" sets --filter "ui 24"                       # all sets with licence
python3 "$AST" fonts --category serif --exclude-defaults -n 15   # Vietnamese subset by default
```

## Icons: pick one set per product

| Set (Iconify prefix) | Licence | Size | Fits |
|---|---|---|---|
| Lucide (`lucide`) | ISC | ~2.2k, stroke | default for component apps; minimal, focused |
| Tabler (`tabler`) | MIT | ~6.9k, stroke + filled | largest free set; dashboards, technical |
| Phosphor (`ph`) | MIT | 6 weights | weight matches the type: thin for premium, bold/fill for youthful |
| Heroicons (`heroicons`) | MIT | ~300 | Tailwind projects, small UIs |
| Material Symbols (`material-symbols`) | Apache-2.0 | variable fill/weight | Material/Android look |
| Iconoir, Fluent, Radix, Bootstrap | MIT | varied | alternates |
| Remix (`ri`) | own licence v1.0 (2026) | ~3k | read upstream terms; Iconify metadata may still say Apache-2.0 |

Rules: one set, one stroke width matching the body weight, sizes 16/20/24, `currentColor`.
Never emoji as icons, never hand-drawn or model-generated SVG icons. Icons label actions; they do not decorate every heading.

## Images and illustrations

| Source | Licence summary (verify the asset's page before shipping) |
|---|---|
| Unsplash, Pexels | free commercial use, no attribution required; no resale as-is or competing service |
| Pixabay | free commercial use; no standalone redistribution |
| Open Peeps | CC0 |
| unDraw | free, no attribution; no packs, redistribution or competing service |
| Storyset (Freepik) | attribution required on the free tier |
| Humaaans | sources disagree on CC0: check the official site |

Real product screenshots and the user's own photos beat stock. Give all images one treatment
(crop, grade, duotone). Never invent people, logos or charts with generated images
presented as real. Placeholder slots say what belongs there.

## Fonts

Google Fonts are OFL/Apache. When any copy is Vietnamese, the font **must** list the
`vietnamese` subset (`fonts` filters it by default; Sora, Outfit, DM Sans, Figtree,
Instrument Sans/Serif, Rubik and Bebas Neue do not have it). Use `--exclude-defaults`
to drop reflex picks (Inter, Roboto, Poppins, Montserrat, Space Grotesk…). Use 1-2
families, plus a third only for a single outlier role.

## Licence ledger

Record every third-party asset in the DS doc's "Chosen system" table: asset, source,
licence, whether attribution is needed, where it is used.
