---
name: fk-anti-slop
description: Stop UI from looking AI-generated, by checking a design plan against common model defaults before building, and scanning HTML, CSS, JSX, Vue and Svelte for slop tells (emoji icons, invented stats and testimonials, purple gradients, glassmorphism, tracked-caps eyebrows, default fonts, filler copy in EN and VI, removed focus rings), ranked P1-P3 with fixes. Use when designing or reviewing a UI, when something looks generic or templated, or before shipping front-end work.
---

# fk-anti-slop

Slop is **uniformity plus unconsidered defaults**. The cure is decisions taken from the product's
subject (`fk-design-direction`).

## 1. Plan, before any code

Reject any of these without a reason from the brief:
- cream ground + serif display + terracotta accent; near-black + one neon accent; purple-to-blue
  gradients; indigo or violet primary;
- identical rounded cards with one soft grey shadow; a centred hero with eyebrow pill, headline,
  subhead, two equal buttons and a screenshot; a stats row, logo wall or testimonials nobody supplied;
- tracked ALL-CAPS eyebrows, `A · B · C` meta, `→` glued to links, 01/02/03 on things that are not a
  sequence, one coloured word in a headline;
- Inter, Roboto, Poppins, Geist or Space Grotesk by reflex; mono for decorative labels;
- fade-up on every section, hover-lift on every card, count-ups, marquees;
- emoji or model-drawn icons, blobs, mesh, dotted grids.

**Mirror test:** if a neighbouring product would get the same plan, change one decision.

## 2. Scan the code

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/slopscan.py" src/ --min P2
python3 "${CLAUDE_SKILL_DIR}/scripts/slopscan.py" src/ --json --fail-on P1   # CI gate; --list shows every rule
```

Hits are signals: confirm each in context (a sticky header may justify blur).

## 3. Look at it, at 1440 and 390 px

Is the main job visible on the first mobile screen, with one primary action? Is everything centred? Do
the sections repeat one rhythm? Is anything hidden until scroll? Are focus rings visible, and does the
contrast pass (`tokens.py check`, `fk-design-tokens`)?

## 4. Report, then fix

Table `# | P | where | what | fix`, plus what to keep. **P1** misleads users or screams "generated"
(fake proof, emoji icons, no focus), **P2** is a template look, **P3** is polish and token sprawl.

Fix the token layer first, then components. Ask before changing copy, and list invented numbers and
quotes for the user before deleting them: they may be real. Re-scan until P1 is 0.
