# Enforcing dependency rules (pick the one that matches the stack)

| Stack | Tool | What it checks | Where to configure |
|---|---|---|---|
| JS/TS | `dependency-cruiser` | forbidden paths, cycles, orphans; can render a graph | `.dependency-cruiser.cjs`: a `forbidden` rule `{from: {path: '^src/features/([^/]+)/'}, to: {path: '^src/features/(?!$1)[^/]+/(?!index)'}}` |
| JS/TS | `eslint-plugin-boundaries` or `eslint-plugin-import` (`no-restricted-paths`) | element types and allowed imports, in the editor | eslint config |
| TS monorepo | Nx `enforce-module-boundaries`, Turborepo package boundaries | tags and scopes per package | `project.json` tags |
| Python | `import-linter` | layers, forbidden and independence contracts | `.importlinter`: `[importlinter:contract:layers] type=layers layers= app.api / app.service / app.domain` |
| Python | `tach` | module boundaries and public interfaces | `tach.toml` |
| Java/Kotlin | ArchUnit | layered architecture and cycle rules as unit tests | a test class |
| Go | `depguard` (golangci-lint), internal packages | denied imports; `internal/` visibility | `.golangci.yml` |
| .NET | NetArchTest, ArchUnitNET | layering as tests | a test project |
| Rust | crate boundaries, `pub(crate)`, `cargo-deny` | visibility; banned crates | `Cargo.toml`, `deny.toml` |
| Any | `deps.py --metrics` (fk-diagram) | cycles, fan-in and fan-out trends | run in CI and compare |

Rules:
- Add the check to CI in the same change that introduces the rule.
- When adopting a rule in an existing codebase, start in report-only mode, fix the
  existing violations or baseline them, then make the rule blocking.
- Prefer language visibility (`internal/`, `pub(crate)`, package `index` exports) over
  tooling where it is enough.
