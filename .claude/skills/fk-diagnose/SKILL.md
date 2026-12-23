---
name: fk-diagnose
description: Diagnose the root cause of a bug, failure, regression or slowdown by building a feedback loop that goes red, minimising it, testing ranked falsifiable hypotheses one variable at a time, then handing off the cause and fix. Use when something is broken, failing, flaky or slow and the cause is unknown.
---

# fk-diagnose

**No proposed fix until evidence backs the root cause.** Redact secrets (`<REDACTED>`) in every
command and output you show.

1. **Feedback loop.** Find one command, run by you with its output shown, that goes **red** on the
   user's exact symptom: a failing test, a curl script, a CLI run with fixture input, a headless
   browser script, a replayed trace, a bisect, an old-versus-new run. It should be fast and
   deterministic. For a flaky bug, loop the trigger until it fails often enough to debug. If no loop
   is possible, stop: list what you tried and ask for access, a redacted artifact or permission to add
   instrumentation.
2. **Minimise.** Cut inputs, configuration and steps one at a time until every remaining part
   matters. Check what changed recently (`git log -p`, dependency bumps, environment), and compare
   with a similar case that works.
3. **Hypotheses.** Write 3-5, ranked, as "if X is the cause, changing Y makes it disappear". Report
   them before testing: the caller may re-rank them.
4. **Probe** one variable at a time. At component boundaries log what enters and leaves each layer.
   Tag temporary logs `[DEBUG-xxxx]` so one grep removes them. For slowness, measure a baseline first.
5. **Hand off;** you do not write the fix. Return the root cause with evidence, the minimal repro
   command, where a regression test belongs (or "no correct seam exists", itself a finding), the
   proposed fix, and what to clean up.

**Escalate** when three hypotheses have failed, or each fix reveals a new problem elsewhere: question
the architecture and tell the caller.

**Done when** a probe whose prediction held confirms the cause, or you escalated with everything you
tried.
