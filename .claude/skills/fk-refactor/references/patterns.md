# Refactoring patterns (name the one you apply)

## Small, local (one step, run the tests after it)

| Pattern | Use when | Note |
|---|---|---|
| Rename (symbol, file) | a name doesn't say why the thing exists | use the IDE or LSP rename; grep for dynamic uses (strings, routes, config) |
| Extract Function | a block has a nameable purpose, or nesting is deep | the new name must not restate the body |
| Inline Function or Module | it is a pass-through and fails the deletion test | the reverse of Extract |
| Extract Variable or Constant | there is a magic number or a complex expression | one constant per *rule*, even when two rules share a value today |
| Replace Nested Conditional with Guard Clauses | nesting ≥ 3 | return early on the edge cases |
| Decompose Conditional or use a Decision Table | there are long `if/else` chains over data | a table plus a lookup is easier to test |
| Introduce Parameter Object or Value Type | there are 5+ params or repeated tuples | add validation inside the value type |
| Split Function by Flag | there is a boolean parameter | two functions with clear names |
| Separate Query from Modifier | a function returns a value *and* mutates | callers choose explicitly |
| Replace Conditional with Polymorphism or Registry | a type-switch is repeated across functions | only when a new variant keeps coming |
| Move Function or Field | there is feature envy | move it to the data it uses |
| Remove Dead Code | proven unreachable: no static or dynamic consumers | cite the proof (grep, tool output) |
| Replace Error Code or Null with Typed Error or Result | errors are swallowed or ambiguous | handle them at the boundary that can recover |

## Structural (several steps, each one green)

| Pattern | Use when | Sequence |
|---|---|---|
| Extract Module | a god file has several responsibilities | create the module → move one responsibility → re-export from the old location → migrate callers → delete the re-export |
| Deepen Module | there is a cluster of shallow pieces plus repeated caller setup | design via `fk-codebase/module` → new interface → adapt callers one by one → delete the shallow pieces and their tests |
| Break a Cycle | there is a `deps.py` cycle | find the weakest edge → introduce a port in the lower module or move the shared piece down → re-run `deps.py` |
| Introduce Seam (port + adapters) | testing needs a fake, or a second implementation is real | the interface lives with the consumer → production adapter → test adapter |

## Large or long-running (each intermediate state ships)

| Strategy | Use when | Shape |
|---|---|---|
| **Expand → migrate → contract** | renaming or reshaping an API, schema or field used widely | add the new form alongside the old → move consumers over gradually → remove the old form once the consumers reach 0 |
| **Branch by abstraction** | replacing an implementation that many callers use | introduce an interface over the old implementation → switch callers to the interface → build the new implementation behind it → flip → delete the old one |
| **Strangler fig** | replacing a subsystem or legacy module | route new behaviour to the new module at the entry point; move routes or features over one at a time; retire the old one when it is empty |
| **Parallel run** | the new implementation must match the old one exactly | run both and compare their outputs (logged diff) before switching |

Each strategy needs a **tracking list** of the remaining consumers. Make it a TASK
checklist and record its removal condition.
