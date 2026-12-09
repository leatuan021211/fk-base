# Specs

Single source of truth for **what** we build, **why**, **how**, **who does what**, and **how we know it's done**.
Conventions: see the `fk-workspace` skill. Validate: `python3 "$FKW/scripts/check.py" specs --matrix`.

| Folder | Holds | ID |
|---|---|---|
| `requirements/` | Analysed requirements with acceptance criteria | REQ |
| `decisions/` | Architecture decision records | ADR |
| `quality/` | Definition of done, evaluation methods | DOD, EVAL |
| `tasks/` | Task cards + `board.md` | TASK |
| `research/` | Research notes with sources | RES |
| `design/system/` | System architecture | SYS |
| `design/tech-specs/` | Technical specifications | TS |
| `design/database/` | Database design | DB |
| `design/flows/` | Action / user / data flows | FLOW |
| `design/ui/` | UI: screens, components, states | UI |
| `design/wireframes/` | Wireframes (`.md` + `.html`) | WF |
| `CHANGELOG.md` | History of changes to approved docs | — |
| `glossary.md` | Domain terms | — |

Every doc has a Vietnamese twin `*.vi.md`.

## Status

_Run `check.py --matrix` and paste the traceability table here when reporting progress._
