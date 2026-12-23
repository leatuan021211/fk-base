---
name: fk-ui-design
description: Analyse and design the UI in specs/design/ui/UI-*.md, covering screen inventory, navigation, layout regions, components, data bindings to API and DB fields, actions linked to flows, all states (empty, loading, error, partial, success), validation, copy, accessibility and responsive behaviour. Use when a REQ has user-facing parts, before or alongside wireframes, or when screens, components or UX behaviour must be specified.
---

# fk-ui-design

A UI doc specifies **what each screen shows, does, and how it behaves in every state**,
so that the wireframe, the frontend code and the tests agree. Visual polish (colour,
brand) is out of scope unless the REQ asks for it. Follow the `fk-workspace`
conventions.

## Steps

1. **Inventory.** From the REQ user stories and the FLOW docs, list the screens, modals
   and key components. Give each an ID: `S-1`, `S-2` for screens and `C-1` for shared
   components. Draw the navigation map as a Mermaid `flowchart LR`, with screens as
   nodes and the actions that move between them as edges.
2. **Per screen** (see the [template](template.md)):
   - **Purpose**: the user's job on this screen and its entry points.
   - **Layout regions**: header, main and side panels, top to bottom. Link the
     wireframe `WF-xxx`.
   - **Data shown**: each field and its source (TS endpoint field or DB column),
     format, and truncation and empty handling.
   - **Actions**: control → what happens → FLOW step → API call. Include destructive
     actions and their confirmation.
   - **States**: empty, loading, error (one per error code in the TS), partial or
     paginated, success, no permission. Say what the user sees in each.
   - **Validation**: field rules (from BR and TS), when they fire (blur or submit), and
     the message copy.
   - **Copy**: titles, button labels and messages in both EN and VI.
3. **Shared components.** Specify the props or inputs, variants, states and usage
   rules for each, once, and reference them everywhere.
4. **Accessibility.** Cover keyboard order, focus management in modals, labels and ARIA
   for custom controls, contrast (WCAG 2.2 AA), and announcements for errors. Aim for
   44 px touch targets; 24 px is the AA minimum (SC 2.5.8).
5. **Responsive.** List the breakpoints and what changes at each (stack, hide or
   collapse).
6. **Cross-check.** Every action maps to a FLOW step and a TS interface. Every field
   maps to a source. Every TS error code has a UI state.

## Diagrams

Write them with `fk-diagram`, then run `mmdlint.py` on the doc; it must report 0 errors.

## Completion criterion

- Every screen has its purpose, data sources, actions and all relevant states.
- Every TS error code has a user-visible state.
- Copy exists in EN and VI.
- The VI twin is in sync, and `check.py` reports 0 errors.
