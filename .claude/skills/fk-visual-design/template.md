---
id: DS-001
type: design-system
title: <product> visual direction
status: draft
version: 1
updated: YYYY-MM-DD
lang: en
links: [REQ-001]
---

# DS-001 <product> visual direction

Style board: [DS-001-<slug>.html](DS-001-<slug>.html) (open in a browser; EN/VI and
light/dark toggles).

## Facts
- **Product / audience / context:** <who, where, device, how often>
- **Main screen's job and primary action:** <...>
- **Subject's world:** <materials, objects, places, colours, lettering, vocabulary>
- **Constraints:** <existing brand or design system, framework, VI + EN copy, dark
  mode, WCAG AA>
- **Style words from the user:** <e.g. trẻ trung, tập trung> → translated in each card

## Directions

### A. <name>: <one-sentence north star>
| Item | Decision |
|---|---|
| Dials (energy, finish, density, weight, seriousness) | <low/high> with reason each |
| Colour | seed `#xxxxxx`, preset `<preset>`, strategy <mono / analogous / complementary>; dominant / support / accent |
| Type | display <Family> / text <Family>; scale ratio <1.25>; VI subset ✓ |
| Layout skeleton | see ASCII below; alignment <left / centre> |
| Shape | radius <sm/md/lg px>; elevation <none / flat / soft> |
| Signature | <the one memorable element, from the subject> |
| Icons | <set> (<licence>), <stroke/weight>, 20/24 px |
| Imagery | <source> (<licence>), treatment <crop, grade, duotone…> |
| Motion | <calm / snappy / lively>; the one orchestrated moment: <...> |
| Avoids | <the defaults this direction refuses> |
| Best for | <REQ/UI needs it serves>; risk: <...> |

```
+--------------------------------------+
| logo        nav            [action]  |
|--------------------------------------|
| <first screen skeleton>              |
+--------------------------------------+
```

### B. <name>: <north star>
<same table and skeleton>

### C. <name>: <north star>
<same table and skeleton>

## Comparison
| | A | B | C |
|---|---|---|---|
| Fits the audience | | | |
| Serves the main job | | | |
| Distinctive in its category | | | |
| Build cost / risk | | | |
| Accessibility (contrast, targets) | | | |

**Recommendation:** <A>, because <reason from the facts>. Pick <B> if <flip condition>.

## Checks
- Difference test: A/B differ on <…>; A/C on <…>; B/C on <…>
- Mirror test: <what changed so this is not the category default>
- `tokens.py` contrast: <all pass / fixed …>
- `slopscan.py --min P2`: <P1 0 · P2 n (justified: …)>
- Visual check: <done in browser / not visually checked>

## Chosen system
<filled after the user picks: final tokens table (light and dark roles), type scale,
radius, spacing, shadow, motion, icon set, image rules, asset licence ledger>

| Asset | Source | Licence | Attribution needed | Where used |
|---|---|---|---|---|
