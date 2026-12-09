---
name: fk-change-request
description: Record proposed changes to agreed scope, requirements, designs or wireframes, and the user's decision on each (accepted, rejected, deferred, withdrawn, implemented), in a bilingual change-request register (specs/change-requests.md and .vi.md) that keeps rejected items with their reason. It covers impact analysis, decision capture, linking accepted changes to doc versions and the changelog, and checks that the EN and VI twins agree. Use when the user or an agent proposes changing something already approved, when the implementation must deviate from a wireframe or spec, when the user accepts or rejects a change, or when asked what was agreed or refused and why.
---

# fk-change-request

**Why:**
- Approved docs are the contract.
- Every proposal to change them, and especially every **rejected** one, is kept, so nobody
  re-litigates it and agents do not re-introduce it.
- `CHANGELOG` records what changed in a doc. The CR register records what was **asked**,
  and the decision.

```bash
for b in .claude/skills ../.claude/skills "$HOME/.claude/skills"; do [ -d "$b/fk-change-request" ] && CRK="$b/fk-change-request" && break; done
python3 "$CRK/scripts/cr.py" add --source user|analysis|design|implementation|review|qa|ops --affects "REQ-001,WF-002" \
  --title "..." --title-vi "..." --why "..." --why-vi "..."
python3 "$CRK/scripts/cr.py" decide CR-004 accepted --by user
python3 "$CRK/scripts/cr.py" decide CR-005 rejected --by user --reason "..." --reason-vi "..."
python3 "$CRK/scripts/cr.py" implemented CR-004 --docs "UI-002 v3, WF-002 v2"
python3 "$CRK/scripts/cr.py" list --status proposed
python3 "$CRK/scripts/cr.py" check          # also run by fk-workspace check.py
```

## When to raise a CR

- The user asks for something that contradicts or extends an **approved** REQ, UI, WF, DS,
  TS or DB doc. Docs still in `draft` or `review` are simply edited.
- Implementation finds the approved design infeasible, inaccessible or clearly worse. Raise
  a CR with `source implementation` **before** building the deviation.
- QA or review finds that the spec itself is wrong, not the code.
- Do not raise CRs for bugs, meaning code that does not match the spec. Those are fixed
  against the spec.

## Flow

1. **Analyse the impact** before asking:
   - the affected docs and IDs;
   - the ACs that change;
   - the effort, as a range;
   - the risks;
   - what happens if it is rejected.
   Put the short version in `--why`. Put detail in the conversation, or a RES/ADR if the
   choice is hard.
2. **Add** the CR as `proposed`, then ask the user: "accept, reject or defer?", with your
   recommendation and its reason.
3. **Record the user's words** with `decide`:
   - only the user decides; agents never mark their own CR accepted;
   - `rejected`, `deferred` and `withdrawn` need a reason in EN and VI.
4. **Accepted:**
   1. update the affected docs (new version, `fk-changelog` line citing the CR id);
   2. re-run the affected design, test (TC) and task work;
   3. mark the CR `implemented`, naming the doc versions.
5. **Rejected:** the row stays. If the same idea comes back, point to it. Re-opening it
   means a new CR that cites the old one and says what has changed.

## Rules

- Rows are never deleted or rewritten, only appended to or moved through statuses:
  `proposed → accepted → implemented`, or `proposed → rejected | deferred | withdrawn`.
  A deferred CR can come back as a new CR.
- Both twins (EN and VI) are written by `cr.py` together. `check.py` fails if their IDs or
  statuses differ.
- Before changing an approved doc, agents read `cr.py list`. A **rejected** CR covering the
  same change means: do not do it.
