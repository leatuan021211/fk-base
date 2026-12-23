---
name: fk-design-direction
description: Turn an app's requirements and the user's style words (minimal, bold, dynamic, youthful, focused, calm, premium, playful; tối giản, nổi bật, năng động, trẻ trung, tập trung...) into 2-3 distinct visual directions with palette, type, layout, icons, imagery and a signature element, shown side by side in an HTML style board and recorded in specs/design/style/DS-*.md. Use when a product needs a visual identity or restyle, when the user asks for design options, a moodboard, a palette or a style, or before hi-fi UI work.
---

# fk-design-direction

A direction is a set of **decisions taken from the product's subject**, tight enough that two people
would build the same screen from it. Output: `specs/design/style/DS-xxx-<slug>.md` with its VI twin
(`fk-workspace`), and a style board `DS-xxx-<slug>.html`.

```bash
S="${CLAUDE_SKILL_DIR}/.."                    # set it again in each Bash call
python3 "$S/fk-design-tokens/scripts/tokens.py" palette --seed '#0f766e' --preset focused --scope .dir-a --format css
python3 "$S/fk-design-tokens/scripts/tokens.py" palette --seed '#0f766e' --preset focused --format md   # contrast table
python3 "$S/fk-assets/scripts/assets.py" fonts --category serif --exclude-defaults -n 15               # Vietnamese subset
python3 "$S/fk-anti-slop/scripts/slopscan.py" specs/design/style/DS-xxx-*.html --min P2
python3 "$S/fk-design-tokens/scripts/tokens.py" check specs/design/style/DS-xxx-*.html
```

1. **Facts:** the product, its audience and where they use it; the one job of the main screen; the
   subject's own world (materials, places, colours, lettering, vocabulary); constraints. An existing
   brand or design system wins: then vary only layout, density and imagery inside it.
2. **Translate every style word** through [references/directions.md](references/directions.md): the
   five dials with a reason each, then concrete decisions. "Modern", "clean" or "sang" must become
   something observable. For conflicting words, say where each applies (calm ground, one bold
   element).
3. **Draft 2-3 directions** (the user's count wins; default 3), one card each from the
   [template](template.md). A type pair must cover Vietnamese when any copy is Vietnamese: check it.
4. **Test the set.** Each pair differs on at least 3 of palette strategy, type voice, layout skeleton,
   shape, imagery and density; "the same but blue" is cut. **Mirror test:** if a neighbouring product
   would get the same card, change one decision and say which.
5. **Check the cards** against the plan-time list in `fk-anti-slop`, before building.
6. **Build the board** from [template.html](template.html): each direction's scoped tokens, type
   specimen with diacritics, button, input, list and card in their states, an inlined icon sprite
   (`assets.py sprite`), and the product's real main screen in EN and VI, light and dark. It is
   static, with no invented metrics, quotes or logos; sample data is marked once.
7. **Verify** with the commands above. `tokens.py` exits 1 on a contrast failure and warns on a
   model-default seed: fix both. Fix every P1; fix or justify each P2. Open the board if a browser is
   available, otherwise say "not visually checked".
8. **Recommend one** with its reason and flip condition, at `status: review`. When the user picks, mark
   the others `rejected` (keep them), fill *Chosen system*, and link the DS from the UI and WF docs. A
   brand choice that is costly to reverse also gets an ADR.

When the facts fix the tone, all directions stay in it and differ on layout, colour identity and
signature; there is no "safe beige" filler. Boldness is spent in one place per screen.
