---
name: fk-design-tokens
description: Generate colour palettes, dark mode, type and spacing tokens, and check contrast. Use for a palette, tokens or a WCAG colour check.
---

# fk-design-tokens

```bash
TOK="${CLAUDE_SKILL_DIR}/scripts/tokens.py"              # set it again in each Bash call
python3 "$TOK" presets                                   # adjective presets (EN + VI names)
python3 "$TOK" palette --seed '#0f766e' --preset 'tập trung' --format md   # table + contrast for the DS doc
python3 "$TOK" palette --seed '#0f766e' --preset focused > tokens.css      # :root + dark theme
python3 "$TOK" palette --seed '#0f766e' --scope .dir-a                     # scoped, for style boards
python3 "$TOK" palette --seed '#0f766e' --html preview.html                # swatch preview
python3 "$TOK" contrast '#55555f' '#ffffff'              # one pair, AA/AAA verdict
python3 "$TOK" check app.css                             # role pairs found in existing CSS
```

`palette --help` lists the overrides for any preset field (harmony, tint, ratio, radius, shadow,
motion, ground).

- **Take the seed from the subject.** The script warns when it is near a model default (indigo/violet,
  terracotta, cream, Tailwind blue-500): justify it or change it.
- Ramps (`--brand-500`) → roles (`--accent`, `--ink`) → components. Components use **roles only**, so
  dark mode and a rebrand touch one layer. One accent; status colours are only for status.
- Exit code 1 means a role pair fails WCAG AA (text 4.5:1; borders, focus and UI 3:1). After a hand
  edit, run `check` again.
- Body text 16 px, nothing below 12 px. Ratio 1.125-1.2 for dense apps, 1.25-1.333 in general,
  1.414-1.5 for editorial or bold.
- Tailwind: map the roles (`colors: { accent: 'var(--accent)' }`). DTCG: `--format json`, and rename
  the keys to `$value`.
