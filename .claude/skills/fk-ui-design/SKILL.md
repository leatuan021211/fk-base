---
name: fk-ui-design
description: "Specify what each screen contains and does in every state, with an HTML design, or sketch grey-box wireframes to compare layouts. Use to design a screen before coding it."
---

# fk-ui-design

## Guides

Read only the guide you need. In a guide, `<fk-ui-design>` stands for this folder: `${CLAUDE_SKILL_DIR}`.

| Work | Guide |
|---|---|
| Grey-box layouts while the layout is open | [wireframe/guide.md](wireframe/guide.md) |

The md says **what each screen shows and does in every state**; the html **shows it** as it will be
built, so that the user approves what they have seen and the code and the tests have one reference.
Choosing the visual style belongs to `fk-visual-design`. Copy the [template](template.md).
IDs, frontmatter, VI twin and `check.py`: `fk-workspace`.

1. **Inventory:** list screens (`S-1`…) and shared components (`C-1`…) from the user stories and FLOW
   docs, with a navigation `flowchart LR`.
2. **Each screen:** purpose and entry points, regions, data (each field with its TS or DB source and
   its empty or overflow handling), actions (control → effect → FLOW step → API call, with
   confirmation for destructive ones), states, validation (rule, when it fires, message) and copy in
   EN **and** VI.
3. **States:** empty, loading, error (one per TS error code), partial, success, no permission. Say
   what the user sees in each.
4. **Shared components** are specified once and referenced.
5. **Accessibility:** keyboard order, focus in modals, labels for custom controls, error
   announcements, WCAG 2.2 AA contrast. Aim for 44 px touch targets; 24 px is the AA minimum
   (SC 2.5.8).
6. **Responsive:** what changes at each breakpoint.
7. **HTML design:** copy [template.html](template.html) to `UI-xxx-<slug>.html` (one file for both
   languages).
   - Put the real tokens between the markers: the chosen DS, else the `:root` block of the app's
     `globals.css`. Style with tokens only, and `@container` for the breakpoints.
   - One `<section data-screen="S-1" data-state="empty">` per screen and state of the md, with real
     controls (`button`, `label`, `table`) and links between screens, so the flow can be clicked.
   - Every visible string has `data-en` and `data-vi`. Sample data is realistic and includes a long
     Vietnamese name; no invented metrics or quotes.
   - No CDN or external file: it opens offline. Icons come from `fk-visual-design/assets` as an inline sprite.
8. **Check the design,** then open the screenshots and look at them:

   ```bash
   S="${CLAUDE_SKILL_DIR}/.."; UI=specs/design/ui/UI-001-orders.html
   python3 "$S/fk-visual-design/tokens/scripts/tokens.py" check "$UI"      # contrast, light and dark
   python3 "$S/fk-visual-design/anti-slop/scripts/slopscan.py" "$UI" --min P2
   (cd frontend && node "$S/fk-test/ui/scripts/look.mjs" "../$UI" --out /tmp/look)   # 360, 768, 1440 px, EN and VI; again with --dark
   ```

**Done when** every action maps to a FLOW step and an interface, every field to a source, every TS
error code to a visible state, copy exists in both languages, and the html shows every screen and state
(`check.py` compares them). Lint diagrams with `mmdlint.py` (`fk-diagram`).
