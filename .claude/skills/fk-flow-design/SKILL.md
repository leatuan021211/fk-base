---
name: fk-flow-design
description: Analyse and design action flows in specs/design/flows/FLOW-*.md, covering user flows (Mermaid flowchart), system interactions (sequenceDiagram) and entity lifecycles (stateDiagram), with actors, triggers, pre- and postconditions, main, alternative and error paths. Use when describing how a user completes a goal, how components interact for a feature, or how an entity changes state.
---

# fk-flow-design

A flow makes behaviour over **time** explicit: who does what, in which order, and what
happens when it goes wrong. Follow the `fk-workspace` conventions.

## Pick the right diagram (a FLOW doc may hold several)

| Question | Diagram | Mermaid |
|---|---|---|
| How does a user reach their goal across screens and decisions? | User flow | `flowchart TD` |
| Which components call which, in what order, sync or async? | Sequence | `sequenceDiagram` |
| What states can an entity be in, and what moves it between them? | State machine | `stateDiagram-v2` |
| Which business process spans roles or teams? | Swimlane | `flowchart` with one subgraph per role |

## Steps

1. **Frame.** Give the goal, the actors, the trigger, the preconditions and the
   postconditions (success and failure). Link the REQ FRs it realises.
2. **Main flow.** Write numbered steps first (`1. User …`, `2. System …`), then draw
   them. The steps are the source; the diagram mirrors them. Number the decision
   points.
3. **Alternative flows.** Branch from a main step (`2a. If the email is unverified
   …`) and say where each rejoins or ends.
4. **Error flows.** For each external call or validation, cover timeout, rejection,
   duplicate and concurrent edit. Name the user-visible outcome and the system's
   recovery. Align these with the error table in the TS.
5. **State machines.** List every state and every transition as event [guard] /
   action. Mark the terminal states. Every state must be reachable, and every
   non-terminal state needs a way out.
6. **Cross-check.** Every screen named in the flow exists or is listed for
   `fk-ui-design`. Every call matches a TS interface. Every persisted change matches a
   DB entity.
7. Use the [template](template.md). Keep each diagram under about 15 nodes; split the
   flow if it grows past that.

## Diagrams

Write them with `fk-diagram`, then run `mmdlint.py` on the doc; it must report 0 errors.

## Completion criterion

- The main, alternative and error paths all end in a defined postcondition.
- No state is unreachable or a dead end.
- Every step maps to a UI screen, TS interface or DB change that exists or is
  flagged.
- The VI twin is in sync, and `check.py` reports 0 errors.
