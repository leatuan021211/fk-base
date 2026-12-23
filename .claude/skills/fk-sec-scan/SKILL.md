---
name: fk-sec-scan
description: Run automated security scanning with one command and get one deduplicated finding list (secrets, Python AST rules, plus semgrep, bandit, gitleaks, trivy, pip-audit and npm audit when available), with a baseline for accepted risks and a CI gate. Use for SAST, secret or dependency scanning, CI security gates, or as the automated step of fk-sec-audit.
---

# fk-sec-scan

```bash
SCAN="${CLAUDE_SKILL_DIR}/scripts/secscan.py"          # set it again in each Bash call
python3 "$SCAN" scan .                                  # every engine that is available
python3 "$SCAN" scan . --uvx                            # + semgrep, bandit, pip-audit via uvx (no install)
python3 "$SCAN" scan backend --engines secrets,python --fail-on medium
python3 "$SCAN" scan . --md /tmp/findings.md            # table for the SEC doc
python3 "$SCAN" scan . --fail-on high                   # CI gate
python3 "$SCAN" accept 1a2b3c4d5e6f7a8b --reason "..." --by user --expires 2027-03-01
```

- Exit code 1 means an open finding at or above `--fail-on` (default `high`).
- A missing tool is listed as `NOTE`: report it to the user. Ask before the first `--uvx` on their
  machine, since it fetches tools into the uv cache.
- `secrets` and `python` (SPY001-012, see `--help`) are built in. `deps`, `semgrep`, `bandit`,
  `gitleaks`, `trufflehog`, `osv` and `trivy` run when installed.
- Secrets are **low** in `.env.example`, compose files, docs and tests, and **high** elsewhere. Tests
  are skipped unless `--include-tests`.
- Silence one line with `# secscan: ignore <reason>`; the audit reviews every silence.

## Triage

1. **Real and reachable?** Read the code path: rules are patterns, and `text(f"...")` with only
   constants is not injection. If it is not real, move to the safe pattern when that is cheap;
   otherwise accept it with "not reachable: …".
2. **A secret is compromised from the moment it was committed.** The user must **rotate** it, since
   git history keeps it. Then move it to env or a secret store. Never paste the value anywhere.
3. **Dependency CVE:** upgrade. If there is no fix, check reachability and accept it with an expiry.
4. **Accept** only on the user's decision. Entries expire after 90 days by default, and the finding
   comes back. Commit `.secscan-baseline.json`.
