---
name: fk-architecture
description: "Design how software gets built: services and components (SYS), API contracts and tech specs (TS), database tables, indexes and migrations (DB), step-by-step flows and state machines (FLOW). Use before coding, when a system, endpoint, schema or process must be designed."
---

# fk-architecture

Order: `SYS` if it changes, then `DB` and `TS`, then `FLOW`. Each doc follows `fk-workspace`; a choice that is
hard to reverse gets an ADR (`fk-adr`). A small change needs only the docs whose subject it touches.

## Guides

Read only the guide you need. In a guide, `<fk-architecture>` stands for this folder: `${CLAUDE_SKILL_DIR}`.

| Work | Guide |
|---|---|
| Services, components and how they connect (`SYS`) | [system/guide.md](system/guide.md) |
| One feature: API contract, logic, errors, rollout (`TS`) | [tech-spec/guide.md](tech-spec/guide.md) |
| Tables, keys, indexes, migrations (`DB`) | [database/guide.md](database/guide.md) |
| User flows, sequences, state machines (`FLOW`) | [flow/guide.md](flow/guide.md) |
