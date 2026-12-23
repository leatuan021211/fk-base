---
name: fk-ui-design
description: Analyse and design the UI in specs/design/ui/UI-*.md, covering screen inventory, navigation, regions, components, data bindings, actions linked to flows, all states (empty, loading, error, partial, success), validation, copy, accessibility and responsive behaviour. Use when a REQ has user-facing parts, before or alongside wireframes, or when screens, components or UX behaviour must be specified.
---

# fk-ui-design

A UI doc says **what each screen shows and does in every state**, so that the wireframe, the code and
the tests agree. Visual style belongs to `fk-design-direction`. Copy the [template](template.md).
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

**Done when** every action maps to a FLOW step and an interface, every field to a source, every TS
error code to a visible state, and copy exists in both languages. Lint diagrams with `mmdlint.py`
(`fk-diagram`).
