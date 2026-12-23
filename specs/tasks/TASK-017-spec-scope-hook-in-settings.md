---
id: TASK-017
type: task
title: "Move the spec-scope hook from agents to project settings"
status: review
version: 1
updated: 2026-12-22
lang: en
links: [SYS-001, DOD-001]
state: review
owner: refactorer
estimate: S
depends_on: []
parallel: false
---

# TASK-017 Move the spec-scope hook from agents to project settings

## Summary
Agents with `hooks` in their frontmatter are refused by a session started outside their repository, so analyst, architect, planner and ux-designer disappeared from multi-repo cloud sessions. Move the hook to `.claude/settings.json`, filter on `agent_type`, and test that no agent carries `hooks`, `mcpServers` or `permissionMode`. Replace the seed trigger prompts with a measured set. Skill merges and body splits are dropped: routing shows no confusion between families and every body is within the 500-line and 5,000-token limits.

## Files
- Modify: `spec_scope.py`, `sync_kit.py`, `install.sh`, the four agents, `AGENTS.MD`, `README.md`/`.vi.md`
- Create: `.claude/settings.json`, `tests/kit/test_spec_scope.py`
- Test: `tests/kit/test_structure.py`, `tests/kit/trigger/prompts.json`

## Definition of done
- [x] No agent frontmatter has `hooks`, `mcpServers` or `permissionMode` (test)
- [x] The hook blocks the four agents outside `specs/` and nobody else (test)
- [x] The four agents load again in a new multi-repo cloud session

## Evidence (2026-12-22)
- Cause: Claude Code 2.1.355 says "this session takes agents with hooks, MCP servers or a wider permission mode only from its launch folders"
- `pytest tests/kit -m "not slow"` passes
- Routing by name and description only, old against new descriptions, two runs each: 120 clear cases (108 from this set, 12 for Learning skills) 120/120 in all runs; 48 short vague prompts 47 and 47 old, 48 and 47 new. A proxy, not live invocation; the clear set's key was on disk, so only the hard set is blind
- 2026-12-23: a multi-repo cloud session on the merged change lists analyst, architect, planner and ux-designer among its agents
