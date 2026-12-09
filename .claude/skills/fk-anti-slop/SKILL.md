---
name: fk-anti-slop
description: Stop UI from looking AI-generated, by checking a design plan against the common model defaults before building, and scanning HTML, CSS, JSX, Vue and Svelte code for slop tells (emoji icons, invented stats and testimonials, purple gradients, gradient text, glassmorphism, tracked-caps eyebrows, dot-joined meta, arrow CTAs, fade-up everything, default fonts, filler copy in EN and VI, removed focus rings, radius, shadow and colour sprawl). Findings are ranked P1-P3, with fixes. Use when designing or reviewing a UI, when something looks generic or templated, or before shipping front-end work.
---

# fk-anti-slop

Slop is **uniformity plus unconsidered defaults**: the same font, accent, card and
centred hero on every subject. The cure is decisions taken from the product's subject
(see `fk-design-direction`), plus a floor of craft.

## 1. Plan-time check (before any code)

Reject the plan if it relies on any of these without a reason from the brief:
- cream ground + serif display + terracotta accent; near-black + one acid/neon accent;
  purple-to-blue gradients; indigo/violet primary;
- the SaaS-card kit: identical rounded cards, one soft grey shadow, gradient washes;
- centred hero with eyebrow pill, headline, subhead, two equal buttons, screenshot;
  a stats row; a logo wall; testimonials nobody supplied;
- tracked ALL-CAPS eyebrows, `A · B · C` meta, `Label — fragment`, `→` glued to links,
  01/02/03 on non-sequences, one italic or coloured word in a headline;
- Inter/Roboto/Poppins/Geist/Space Grotesk by reflex; mono for decorative labels;
- fade-up on every section, hover-lift on every card, count-ups, marquees;
- emoji or model-drawn icons; decorative blobs, mesh, dotted grids.
Mirror test: would a neighbouring product get the same plan? Change one decision.

## 2. Code scan

```bash
for b in .claude/skills ../.claude/skills "$HOME/.claude/skills"; do [ -d "$b/fk-anti-slop" ] && SLOP="$b/fk-anti-slop/scripts/slopscan.py" && break; done
python3 "$SLOP" src/ --min P2            # human report
python3 "$SLOP" src/ --json --fail-on P1 # CI gate
python3 "$SLOP" --list                   # all rules
```
Hits are signals: confirm each in context (a sticky header may justify blur).

## 3. Visual review

Look at 1440 px and 390 px: is the main job visible on the first mobile screen? Is
there one primary action? Is everything centred? Do the sections repeat one rhythm? Is
the text contrast AA (`fk-design-tokens check`)? Are focus rings visible? Is nothing
hidden until scroll?

## 4. Report, then fix

Table `# | P | where | what | fix`, plus what to keep.
- **P1** misleads users or screams "generated": fake proof, emoji icons, no focus.
- **P2** template look.
- **P3** polish and token sprawl.

Fix the token layer first (colour, type, radius, shadow), then components. List
invented numbers and quotes for the user before deleting them: they may be real. Copy
changes need permission. Re-scan until P1 is 0.
