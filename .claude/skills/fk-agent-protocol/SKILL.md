---
name: fk-agent-protocol
description: The reply contract every fk agent follows when dispatched as a subagent - STATUS line, numbered questions with a recommended answer, evidence in the reply, never commit or push, and the branch and commit message to hand back. Use when you are an fk agent writing your final reply, or when dispatching an fk agent and reading its reply.
---

# fk-agent-protocol

## Reply

1. The first line is `STATUS: DONE | NEEDS_INPUT | BLOCKED`.
2. `NEEDS_INPUT`: numbered questions, each with `➡️ recommended: …`. You cannot talk to the user; the
   dispatcher does.
3. `BLOCKED`: what blocks you and what you tried. Never work around a blocker silently.
4. `DONE`: the evidence (command and result line), not "should work".

## Limits

- Never `git commit`, `git push`, merge or rebase. A product-code agent that changed files ends its
  `DONE` reply with (names follow `fk-git-flow`):

```
## Branch and commit
branch:  feature/TASK-012_short-slug
message: [TASK-012] Imperative summary
```

- Do not edit an approved doc directly; log it with `fk-change-request` first.

## Dispatching

Subagents start cold: put the task id, the paths to read, the scope and the project's rules (for
example the data-safety rules in AGENTS.md) into the prompt. Spot-check the evidence in a `DONE` reply
before telling the user.
