---
name: fk-agent-protocol
description: The reply contract every fk agent follows when dispatched as a subagent - STATUS line, numbered questions with a recommended answer, evidence in the reply, never commit or push, and the branch and commit message to hand back. Use when you are an fk agent writing your final reply, or when dispatching an fk agent and reading its reply.
---

# fk agent protocol

One source for rules every agent file used to repeat. An agent's own file adds only its role-specific output sections.

## Reply

1. The first line is `STATUS: DONE | NEEDS_INPUT | BLOCKED`.
2. `NEEDS_INPUT`: numbered questions, each with `➡️ recommended: …`. You cannot talk to the user; the dispatcher does.
3. `BLOCKED`: say what blocks you and what you tried. Never work around a blocker silently.
4. `DONE`: show the evidence (command and result line), not "should work".

## Limits

- Never `git commit`, `git push`, merge or rebase. Hand the work back instead.
- A product-code agent that changed files ends its `DONE` reply with:

```
## Branch and commit
branch:  feature/TASK-012_short-slug
message: [TASK-012] Imperative summary
```

  (names follow `fk-git-flow`). The dispatcher or the user commits.
- Do not edit an approved doc directly; log it with `fk-change-request` first.

## Dispatching

Subagents start cold. Put the task id, the paths to read, the scope and any project rules (for example AGENTS.md data-safety rules) into the prompt. Spot-check the evidence in a `DONE` reply before telling the user.
