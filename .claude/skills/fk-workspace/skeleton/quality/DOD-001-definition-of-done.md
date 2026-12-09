---
id: DOD-001
type: dod
title: Project-wide definition of done
status: draft
version: 1
updated: {{DATE}}
lang: en
links: []
---

# DOD-001 Project-wide definition of done

Applies to every TASK unless the task's own *Definition of done* overrides a line (and says why).

## Definition of done

- [ ] Every acceptance criterion of the linked REQ(s) verified with evidence (command output, screenshot, test name)
- [ ] Automated tests added/updated; full suite green (`<test command>`)
- [ ] Lint + type check clean (`<lint command>`)
- [ ] Build succeeds (`<build command>`)
- [ ] No new TODO/FIXME without a linked TASK
- [ ] Affected specs updated (TS/DB/FLOW/UI) and `check.py` = 0 errors
- [ ] CHANGELOG line added if an approved doc changed
- [ ] Reviewed by: TBD(who reviews?)

## Open questions

- TBD(fill the real commands for this project)
