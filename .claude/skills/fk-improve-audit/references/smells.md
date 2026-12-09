# Smell catalogue: signal → check → usual fix

| Smell | Signal (how to spot it) | Confirm by reading | Usual fix (see fk-refactor) |
|---|---|---|---|
| **Hotspot god file** | top of `hotspots.py`, > 400 LOC, many authors | several unrelated reasons to change it | split by responsibility (Extract Module), behind its existing interface |
| **Shallow module / pass-through** | many tiny files that each forward a call; interface ≈ body | the deletion test: does deleting it lose anything? | Inline Module, merge into a deeper one |
| **Leaky module** | callers repeat the same setup, defaults or error handling | the same 3+ lines around every call | pull the complexity down into the module |
| **Duplicated knowledge** | `dupes.py` clone groups; the same constant or rule in code, docs and schema | the copies *must* change together (same business rule) | extract one owner; the others call it |
| **Coincidental look-alike** | a clone group whose copies encode different rules | they would evolve separately | **keep them separate**; name each rule. Not a finding |
| **Wrong abstraction** | a shared helper with flags or branches per caller (`if caller == …`, boolean params) | every caller uses a different subset | inline it back into the callers, delete the dead branches, re-abstract later if needed |
| **Cycle** | `deps.py` `%% CYCLE` or the metrics ⚠ | neither module can change or test alone | invert one edge (a port in the lower module), or merge them |
| **Unstable core** | high fan-in plus instability > 0.5 | widely used *and* depends on much | move the dependencies out behind ports; stabilise the interface |
| **Feature envy / wrong home** | a function mostly touches another module's data | count the references | Move Function |
| **Long function / deep nesting** | nesting ≥ 5, > 50 lines, many decisions | — | guard clauses, Extract Function, a decision table |
| **Primitive obsession / long params** | 5+ params, repeated `(lat, lng)`-style tuples, boolean flags | — | Introduce Parameter Object or a value type; split the function per flag |
| **Speculative generality** | interfaces with one implementation, unused options, `enable_*`/`*_v2` flags | no present-day caller | Inline, delete |
| **Dead code** | dead-code tool output, no references found | check dynamic use (reflection, string dispatch, routes, exports, consumers in other repos) | delete with proof; otherwise mark it unresolved |
| **Swallowed errors** | `catch {}`, `except: pass`, catch-and-return-null or empty | is recovery real? | catch the specific error, or let it propagate; type the errors |
| **Missing boundary validation** | external input used directly | the trust boundary is identified | validate at the boundary with one schema; trust the contract inside |
| **Defensive noise** | null checks on values that types already guarantee | not reachable from untrusted data | remove them |
| **Test gap at a hotspot** | a hotspot without tests, or with tests only on internals | — | characterisation tests at the interface first |
| **Brittle tests** | tests break on refactors; snapshot churn; mocks of internals | they assert implementation, not outcome | test through the interface; assert on outcomes |
| **AI-generated residue** | hard-coded success returns, unused helpers, inconsistent second patterns, imports of non-existent APIs | the code is contradicted by spec or runtime | replace with the real implementation or an explicit "unimplemented"; unify on the existing pattern |
| **Config sprawl** | env vars read in many places | — | one typed config module, read once |
