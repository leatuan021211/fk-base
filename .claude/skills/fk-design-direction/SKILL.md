---
name: fk-design-direction
description: Turn an app's requirements and the user's style words (minimal, bold, dynamic, youthful, focused, calm, premium, playful; tối giản, nổi bật, năng động, trẻ trung, tập trung...) into 2-3 distinct, buildable visual directions, each with a palette, type pairing, layout skeleton, icon and image choices and a signature element, shown side by side in an HTML style board with sample components and a sample screen, recorded in specs/design/style/DS-*.md. Use when a product needs a visual identity or restyle, when the user asks for design options, a moodboard, a palette or a style, or before hi-fi UI work.
---

# fk-design-direction

A direction is a set of **decisions taken from the product's subject**, not a mood. It
fixes colour, type, layout, shape, motion, icons and imagery tightly enough that two
people would build the same screen from it. Follow the `fk-workspace` conventions; the
output is a `DS` doc (`specs/design/style/DS-xxx-<slug>.md`) plus its style board
(`DS-xxx-<slug>.html`).

Companion skills: `fk-design-tokens` (palette and scales), `fk-assets` (icons, images,
fonts), `fk-anti-slop` (review). Screens and states stay in `fk-ui-design`; layout
in `fk-wireframe`.

## Locate scripts

```bash
for b in .claude/skills ../.claude/skills "$HOME/.claude/skills"; do [ -d "$b/fk-design-tokens" ] && SK="$b" && break; done
TOK="$SK/fk-design-tokens/scripts/tokens.py"; AST="$SK/fk-assets/scripts/assets.py"
SLOP="$SK/fk-anti-slop/scripts/slopscan.py"; BOARD="$SK/fk-design-direction/template.html"
```

## Steps

1. **Facts first.** From the REQ, UI doc, RES and the existing codebase write down:
   - the product, its audience and their context (device, place, mood, how often);
   - the one job of the main screen, and its primary action;
   - the subject's own world: materials, objects, places, colours, lettering and
     vocabulary (a clinic, a rice farm, a bus route, a kids' maths game);
   - constraints: an existing brand or design system, framework, VI and EN copy,
     dark mode, accessibility level.
   An existing brand or design system wins over everything here: then directions vary
   only layout, density and imagery inside it.
2. **Translate the style words.** Map every adjective the user gave through
   [references/directions.md](references/directions.md):
   - first the **five dials** (energy, finish, density, weight, seriousness), each set
     with a reason from the facts;
   - then concrete decisions: colour strategy, type, layout, shape, motion, imagery.
   Vague words ("modern", "clean", "premium", "hiện đại", "sang") must become
   observable decisions. Two adjectives that conflict (calm + bold) are resolved by
   saying where each applies (calm ground, bold one signature element).
3. **Draft 2-3 directions** (the user's count wins; default 3). Fill one **direction
   card** each (see the [template](template.md)):
   - name and a one-sentence north star;
   - the dial values;
   - seed colour plus preset, run through `tokens.py`;
   - a type pair, checked for Vietnamese diacritics with `assets.py fonts`;
   - a layout skeleton as ASCII, and the **signature**: the one memorable element;
   - icon set, imagery source and treatment, motion;
   - what it deliberately avoids, risks, and which REQ/UI needs it serves best.
4. **Difference test.** Each pair of directions must differ on at least 3 of: palette
   strategy, type voice, layout skeleton, shape language, imagery, density. A
   direction that is "the same but blue" is cut. Then the **mirror test**: would a
   neighbouring product in the same category get this exact card? If yes, change one
   decision and say which.
5. **Slop check the plan** against [fk-anti-slop](../fk-anti-slop/SKILL.md)'s plan-time
   list before building anything. Fix the card, not the board.
6. **Tokens.** For each direction:
   ```bash
   python3 "$TOK" palette --seed '#0f766e' --preset focused --scope .dir-a --format css
   python3 "$TOK" palette --seed '#0f766e' --preset focused --format md   # contrast table for the DS doc
   ```
   The script exits 1 on a contrast failure and warns when the seed is a model-default
   colour. Fix both before going on.
7. **Style board.** Copy `$BOARD` to `specs/design/style/DS-xxx-<slug>.html`.
   - Paste each direction's `--scope .dir-x` CSS into its slot.
   - Fill the type pairs (Google Fonts link with `subset=vietnamese`).
   - Fill the icon sprite: `assets.py sprite lucide:search ... --out` file, then
     inline it.
   - Fill the sample screen: the product's real main screen, with real sample data in
     EN and VI.
   The board shows per direction: palette roles, type specimen with diacritics,
   button/input/list/card in their states, a sample screen, light and dark. It is
   static and offline except for fonts.
8. **Verify.** Run `python3 "$SLOP" specs/design/style/DS-xxx-*.html --min P2`, then
   `python3 "$TOK" check specs/design/style/DS-xxx-*.html`.
   - Fix every P1. Each P2 is either fixed or justified in the DS doc.
   - Open the board once if a browser is available; otherwise say "not visually
     checked".
9. **Recommend one** with the reason tied to the facts, and the flip condition ("pick B
   if the audience is mostly teenagers"). Set `status: review`. When the user picks,
   mark the others `rejected` in the doc (keep them), put the chosen tokens in the
   "Chosen system" section, and link the DS from UI and WF docs. A brand-level choice
   that is costly to reverse also gets an ADR (`fk-adr`).

## Rules

- Three is a ceiling, not a target: when the facts pin the tone, all directions stay
  in that tone and differ on layout, colour identity and signature instead. No
  "safe beige" filler option.
- One dominant colour, one supporting, one sharp accent; neutrals tinted toward the
  dominant hue. Boldness is spent in one place per screen.
- Every font must cover Vietnamese when any copy is Vietnamese (check, don't assume).
- Real content only: no invented metrics, quotes or logos on the board; sample data is
  marked once as sample.
- The board is a comparison, not the product: no scroll animations, no hero slogans.
