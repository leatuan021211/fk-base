/** Dependency rules F1-F3 and F5 of SYS-001 (run: npm run deps). F4 is nextguard NG002.
 *  An exception needs an ADR, cited next to the rule it relaxes.
 *  @type {import("dependency-cruiser").IConfiguration} */
module.exports = {
  forbidden: [
    {
      name: "no-circular",
      comment: "F5: no import cycles.",
      severity: "error",
      from: {},
      to: { circular: true },
    },
    {
      name: "no-import-of-routes",
      comment: "F1: routes (src/app) stay thin; nothing outside them imports a route file.",
      severity: "error",
      from: { pathNot: "^src/app/" },
      to: { path: "^src/app/" },
    },
    {
      name: "ui-is-presentational",
      comment: "F2: UI primitives never reach features or server-only data access.",
      severity: "error",
      from: { path: "^src/components/ui/" },
      to: { path: ["^src/features/", "^src/lib/(api|auth|env)"] },
    },
    {
      name: "features-independent",
      comment: "F3: a feature never imports another feature; share via components/ or lib/.",
      severity: "error",
      from: { path: "^src/features/([^/]+)/" },
      to: { path: "^src/features/", pathNot: "^src/features/$1/" },
    },
    {
      name: "lib-is-shared",
      comment: "lib/ is shared infrastructure: it never imports features or components.",
      severity: "error",
      from: { path: "^src/lib/" },
      to: { path: ["^src/features/", "^src/components/"] },
    },
    {
      name: "not-to-unresolvable",
      comment: "Every import resolves (catches typos and missing packages).",
      severity: "error",
      from: {},
      to: { couldNotResolve: true },
    },
  ],
  options: {
    doNotFollow: { path: "node_modules" },
    exclude: { path: "\\.d\\.ts$" },
    tsPreCompilationDeps: true,
    tsConfig: { fileName: "tsconfig.json" },
    enhancedResolveOptions: {
      exportsFields: ["exports"],
      conditionNames: ["import", "require", "node", "default", "types"],
    },
  },
};
