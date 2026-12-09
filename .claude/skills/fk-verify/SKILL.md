---
name: fk-verify
description: Verify claims and finished work with fresh evidence before calling anything done, fixed, passing or true, by checking requirements line by line, gating each claim on evidence, and reviewing reasoning for hidden assumptions and edge cases. Use before reporting completion, approving a task, trusting another agent's report, or accepting a factual claim.
---

# VERIFY protocol

**Iron law:** no claim of done, fixed, passing or true without fresh evidence that you
produced in this run.

## Gate (for every claim)

1. **Identify** the command, file or source that would prove the claim.
2. **Run** it in full and fresh. A previous run does not count.
3. **Read** the whole output: exit code, failure counts, warnings.
4. **Verdict.** If the claim is confirmed, state it with the evidence. If not, state the
   actual status with the evidence.

## Claim → required evidence

| Claim | Required | Not enough |
|---|---|---|
| Tests pass | test command output showing 0 failures | "should pass", an earlier run |
| Build OK | build exits 0 | the linter passing |
| Bug fixed | the original symptom re-tested and gone | the code changed |
| Regression test valid | red → green, and red again when the fix is reverted | passing once |
| Requirements met | line-by-line checklist against the spec | the tests passing |
| Agent finished | diff or files inspected | the agent's own report |
| Fact true | primary source, or 2 independent sources | one blog post, memory |

## Requirements check

Re-read the original request or spec and list each requirement. Mark each one ✅
(with evidence), ❌ (with the gap) or ⚠️ (unverifiable, and why).

## Correctness of reasoning (for analysis rather than code)

- **Steelman.** What is the strongest case that this conclusion is wrong?
- **Hidden assumptions.** What would have to be true for this to hold? Check each one.
- **Edge cases.** Empty input, maximum input, concurrent access, failure path, the
  unhappy user.
- **Re-derive** key numbers independently.

Red-flag words that signal unverified claims: *should, probably, seems, looks fine,
I'm confident.*

**Done when** every claim in the brief carries a ✅, ❌ or ⚠️ with evidence.
