---
name: fk-change-request
description: Record proposed changes to agreed scope, requirements, designs or wireframes, and the user's decision on each (accepted, rejected, deferred, withdrawn, implemented), in a bilingual register that keeps rejected items with their reason. Use when the user or an agent proposes changing something already approved, when the implementation must deviate from a wireframe or spec, when the user accepts or rejects a change, or when asked what was agreed or refused and why.
---

# fk-change-request

Approved docs are the contract. The register (`specs/change-requests.md` and `.vi.md`) keeps what was
**asked** and what the user **decided**, above all the rejections, so nobody re-introduces them.
`CHANGELOG` records what changed in a doc.

```bash
CR="${CLAUDE_SKILL_DIR}/scripts/cr.py"    # shell variables do not survive to the next Bash call
python3 "$CR" add --source user|analysis|design|implementation|review|qa|ops --affects "REQ-001,WF-002" \
  --title "..." --title-vi "..." --why "..." --why-vi "..."
python3 "$CR" decide CR-004 accepted --by user
python3 "$CR" decide CR-005 rejected --by user --reason "..." --reason-vi "..."
python3 "$CR" implemented CR-004 --docs "UI-002 v3, WF-002 v2"
python3 "$CR" list --status proposed
python3 "$CR" check          # also run by fk-workspace check.py
```

## When

- Before changing an approved doc, run `list`. A **rejected** CR for the same change means: do not do
  it.
- Raise a CR when a request contradicts or extends an **approved** doc, when the approved design turns
  out infeasible, inaccessible or clearly worse (`--source implementation`, **before** building the
  deviation), or when the spec itself is wrong.
- No CR for a `draft` or `review` doc (just edit it), nor for code that does not match the spec (a
  bug).

## Flow

1. **Impact first:** affected docs and ACs, effort as a range, risks, and what happens if it is
   rejected. The short version goes in `--why`.
2. **Add** it as `proposed`, then ask "accept, reject or defer?" with your recommendation.
3. **Record the user's words** with `decide`. Only the user decides. `rejected`, `deferred` and
   `withdrawn` need a reason in EN and VI.
4. **Accepted:** update the docs (new version, `fk-changelog` line citing the CR), redo the affected
   design, test and task work, then mark it `implemented` with the doc versions.
5. **Rejected:** the row stays. Re-opening the idea means a new CR that cites the old one and says
   what has changed.

Rows only move through statuses; never delete or rewrite one. `cr.py` writes both twins.
