---
name: fk-verify
description: Verify claims and finished work with fresh evidence before calling anything done, fixed, passing or true, by checking requirements line by line and gating each claim on evidence. Use before reporting completion, approving a task, trusting another agent's report, or accepting a factual claim.
---

# fk-verify

**No claim of done, fixed, passing or true without evidence you produced in this run.** For each
claim: name the command, file or source that would prove it, run it in full, read the whole output
(exit code, failures, warnings), then state the actual result.

| Claim | Required | Not enough |
|---|---|---|
| Tests pass | output showing 0 failures | "should pass", an earlier run |
| Build OK | the build exits 0 | the linter passing |
| Bug fixed | the original symptom re-tested and gone | the code changed |
| Regression test valid | red without the fix, green with it | passing once |
| Requirements met | a line-by-line check against the spec | the tests passing |
| Agent finished | the diff or files inspected | the agent's own report |
| Fact true | a primary source, or 2 independent ones | one blog post, memory |

**Requirements:** re-read the original request and mark each item ✅ (evidence), ❌ (gap) or ⚠️
(cannot be checked, and why).

**Analysis rather than code:** make the strongest case that the conclusion is wrong, check what must
be true for it to hold, and re-derive the key numbers independently.

*Should, probably, seems, looks fine* in your own draft mark a claim you have not verified.

**Done when** every claim carries ✅, ❌ or ⚠️ with its evidence.
