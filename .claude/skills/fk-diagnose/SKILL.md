---
name: fk-diagnose
description: Diagnose the root cause of a bug, failure, regression or slowdown by building a feedback loop that goes red, reproducing and minimising, testing ranked falsifiable hypotheses and probing one variable at a time, then handing off the cause and fix. Use when something is broken, failing, flaky or slow and the cause is unknown.
---

# DIAGNOSE protocol

**Iron law:** no proposed fix until the root cause is backed by evidence.
Redact secrets (`<REDACTED>`) in every command and output you show.

## Phase 1: Feedback loop (the core of this protocol)

Find one command, already run by you and with its output shown, that goes **red** on
the user's exact symptom. It should be deterministic, fast, and runnable without a
person. Options, roughly in order: a failing test, a curl script, a CLI run with
fixture input and a diff, a headless browser script, replaying a captured trace, a
minimal harness, a fuzz loop, a bisect harness, a differential run (old version
against new).

For a flaky bug, loop the trigger and raise the reproduction rate until it is
debuggable.

If no loop is possible, stop. List what you tried and ask for access, a redacted
artifact, or permission to add instrumentation.

## Phase 2: Reproduce and minimise

- Confirm the loop fails with the **user's** symptom, not a neighbouring failure.
- Cut inputs, configuration and steps one at a time until every remaining element is
  load-bearing.
- Check recent changes: `git log -p`, dependency bumps, configuration or environment
  differences.
- Find a similar case that works, and list every difference from the broken one.

## Phase 3: Hypotheses

Write **3-5 ranked, falsifiable hypotheses** in the form "If X is the cause, changing Y
makes the bug disappear." Include them in the brief before testing, because the caller
may re-rank them.

## Phase 4: Probe

- Each probe tests one prediction and changes one variable.
- Tag temporary logs with `[DEBUG-xxxx]` so that one grep removes them.
- For a performance problem, measure a baseline first, then bisect.
- At component boundaries, log what enters and leaves each layer to find **where** it
  breaks.

## Phase 5: Hand off

You don't write the fix. Return:
- the root cause with its evidence,
- the minimal repro command,
- the regression-test seam (or "no correct seam exists", which is itself a finding),
- the proposed fix,
- the cleanup checklist.

**Escalate** if three hypotheses have failed, or if each fix reveals a new problem
elsewhere. Question the architecture and tell the caller.

**Done when** the root cause is confirmed by a probe whose prediction held, or the
search is escalated with everything that was tried.
