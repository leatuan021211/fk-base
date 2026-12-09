---
name: fk-design-tokens
description: Generate a design token set from one seed colour and a style preset, covering OKLCH brand, neutral and support ramps, semantic light and dark roles (bg, surface, ink, accent, on-accent, border, focus, success, warning, danger, info), WCAG contrast checks, type scale, spacing, radius, shadow and motion, output as CSS custom properties, JSON or a Markdown table. It also checks contrast in an existing CSS file. Use when a palette, colour scheme, dark mode, type scale or design tokens are needed, or to audit colour contrast.
---

# fk-design-tokens

```bash
for b in .claude/skills ../.claude/skills "$HOME/.claude/skills"; do [ -d "$b/fk-design-tokens" ] && TOK="$b/fk-design-tokens/scripts/tokens.py" && break; done
python3 "$TOK" presets                                   # adjective presets (EN + VI names)
python3 "$TOK" palette --seed '#0f766e' --preset 'tập trung' --format md   # table + contrast for the DS doc
python3 "$TOK" palette --seed '#0f766e' --preset focused > tokens.css      # :root + dark theme
python3 "$TOK" palette --seed '#0f766e' --scope .dir-a                     # scoped, for style boards
python3 "$TOK" palette --seed '#0f766e' --html preview.html                # swatch preview
python3 "$TOK" contrast '#55555f' '#ffffff'              # one pair, AA/AAA verdict
python3 "$TOK" check app.css                             # role pairs found in existing CSS
```

Override any preset field: `--harmony mono|analogous|complementary|split|triadic`,
`--tint 0-0.03`, `--ratio`, `--base`, `--radius sharp|soft|round`,
`--shadow none|flat|soft`, `--motion calm|snappy|lively`, `--ground white|tinted|deep`.

## Rules

- **Seed from the subject**, not from habit. The script warns when the seed is near a
  model-default colour (indigo/violet, Claude terracotta, AI cream, Tailwind blue-500).
  Justify the seed or change it.
- Token graph: reference ramps (`--brand-500`) → semantic roles (`--accent`, `--ink`)
  → components. Components use **roles only**, so dark mode and rebrands touch one
  layer.
- Exit code 1 means a role pair fails WCAG AA (text 4.5:1, borders, focus and UI 3:1).
  Fix it before shipping; do not hand-tune hex values without re-running `check`.
- Neutrals are tinted toward the seed hue. One accent; status colours are only for
  status.
- Type: nothing below 12 px; body 16 px. Ratio 1.125-1.2 for dense apps, 1.25-1.333
  general, 1.414-1.5 for editorial or bold.
- Motion tokens collapse to 0 under `prefers-reduced-motion`.
- For Tailwind, map roles in the config (`colors: { accent: 'var(--accent)' }`); for
  DTCG JSON, use `--format json` and rename keys to `$value`.
