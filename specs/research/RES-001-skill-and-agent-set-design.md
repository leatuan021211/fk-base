---
id: RES-001
type: research
title: "How to organise the fk skills and agents"
status: review
version: 2
updated: 2026-12-28
lang: en
links: [ADR-0006, SYS-001]
---

# RES-001 How to organise the fk skills and agents

## Summary
The user chose fewer skills: 50 became 22 (TASK-023). Descriptions had to be short in any case, because the old ones did not fit Claude Code's listing. Split work by context, not by job title: the evidence supports parallel work and an independent check, not a chain of planner, implementer and tester. The kit lacked the independent check. Fewer agents may be better still, but that is a decision for the user (see *Open decisions*).

## How much does Claude Code show of a large skill set?
### Takeaway
A set of 50 needs short descriptions, or some are dropped without a visible warning.
### Cited findings
- The listing gets 1% of the context window. Every name stays; descriptions are dropped from the least-used skill first. A warning goes only to the debug log — [Skills docs](https://code.claude.com/docs/en/skills)
- The names and descriptions here took 20,200 characters. At 200k tokens the budget is about 8,000 characters, going by a [third-party study](https://jamesyong-42.github.io/claude-code-skills-study/); the official page gives only the percentage.
### Inferences
- The routing test of TASK-017 gave the model every description, which a real 200k session does not.

## Does a larger set make Claude choose worse?
### Takeaway
Yes in studies, mostly at 100 skills and more. No loss was measured here at 50.
### Cited findings
- Pass rate fell by .10, .22 and .26 for Haiku 4.5 at 52, 102 and 202 skills. For Sonnet 4.6 only the .15 drop at 202 was clear of noise — [Skill shadowing](https://arxiv.org/html/2605.24050)
- Open-weight models loaded 73.6% of the needed skills with no extra skills, 53.3% with 100 more and 27.4% with 1,000 more — [Implicit routing](https://arxiv.org/pdf/2610.18522)
### Measured here (2026-12-28)
Sonnet, one blind run per listing, the 158 prompts of `tests/kit/trigger/prompts.json`:

| Listing | Characters | Right |
|---|---|---|
| Old descriptions, all shown | 20,403 | 157 |
| New descriptions | 6,904 | 157 |
| Old descriptions cut to 8,000 characters (18 of 50 kept, chosen at random) | about 8,000 | 157 |

All three missed the same prompt. The skill names alone carry most of the routing, so the gain is context, about 3,400 tokens per session, not accuracy. The prompt set no longer separates good descriptions from bad ones.

## When does a subagent pay?
### Takeaway
For parallel work, noisy output and independent checks. Not for passing one feature through a line of roles.
### Cited findings
- Anthropic calls a split by type of work often counterproductive, reports 3-10 times the tokens, and recommends that whoever builds a feature also tests it. A verification subagent works well, because it needs little context; its usual failure is to stop at the first passing test — [Building multi-agent systems](https://claude.com/resources/articles/building-multi-agent-systems-when-and-how-to-use-them)
- In repository-building tasks, parallel subagents added about 1-5 points for 2.6-3.8 times the cost; at equal cost a single agent matched or beat them. Most setups had 1-3 runs — [Parallel subagents](https://arxiv.org/pdf/2611.33893)
- Superpowers merged its two reviewers into one that gives two verdicts, sends fix rounds to the same implementer, passes files instead of pasted diffs, and names a model for each dispatch — [Release notes](https://raw.githubusercontent.com/obra/superpowers/HEAD/RELEASE-NOTES.md)

## What was wrong in this kit?
| Finding | Evidence | Change (TASK-022) |
|---|---|---|
| Descriptions over the listing budget | 20,200 characters | 6,699, with a test at 8,000 |
| No independent check in the delivery flow | `fk-deliver` did not name `verifier`; the author ran `fk-code-guard` on their own diff | step 5 calls `verifier`, which gives two verdicts |
| Answers and fixes went to a new agent | `fk-agent-protocol`: "dispatch again with the answers" | the same agent goes on |
| `check.py` not found in a plugin install | `$FKW` empty, exit 2 | the locator also looks in the plugin folder |
| The uploaded plugin was behind | no agents, no `fk-deliver`, 10 skills older than the repo | `build_plugin.py` builds it from the repo |

## Rejected
- **Cutting the bodies again.** TASK-019 took 40%; the longest is about 900 words.

## Merging skills
Version 1 advised against it: routing showed no confusion, and short descriptions fixed the size. The user decided to merge (CR-006). The gain is a shorter list (4,073 characters) that is easier to know and maintain. The cost is one more file read per task, and 154 of 158 prompts right instead of 157, in one run each.

## Open decisions
1. Fold `planner` and `analyst` into the main session. Both need answers from the user, whom an agent cannot ask. Recommended, after comparing two or three real tasks each way.
2. Lower the model of some agents. All 11 are fixed to `opus`. Nothing was measured, so only a rule for mechanical work was added.

## Gaps
- No live test: whether Claude invokes a skill, and whether the result is better than without it. The next step is with-and-without runs for the most-used skills.
- The two papers on large sets did not test the models used here.
