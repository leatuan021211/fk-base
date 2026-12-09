---
name: fk-sec-scan
description: Run automated security scanning with one command and get one normalised, deduplicated finding list (severity, CWE, OWASP Top 10:2025, stable fingerprint). Built-in engines need no installs and cover hard-coded secrets (with redaction) and Python AST rules (injection, eval, unsafe deserialisation, TLS off, weak crypto or random for secrets, wildcard CORS with credentials, unverified JWT, XXE, secrets in logs). When installed, or through `uvx`, it also runs semgrep, bandit, gitleaks, trufflehog, osv-scanner, trivy, npm audit and pip-audit. Accepted risks go in a baseline with reason, decider and expiry, and a CI gate fails on high severity. Use for SAST, secret or dependency scanning, CI security gates, or the automated step of a security audit.
---

# fk-sec-scan

```bash
for b in .claude/skills ../.claude/skills "$HOME/.claude/skills"; do [ -d "$b/fk-sec-scan" ] && SK="$b" && break; done
python3 "$SK/fk-sec-scan/scripts/secscan.py" scan .                         # all engines that are available
python3 "$SK/fk-sec-scan/scripts/secscan.py" scan . --uvx                   # + semgrep, bandit, pip-audit via uvx (no install)
python3 "$SK/fk-sec-scan/scripts/secscan.py" scan backend --engines secrets,python --fail-on medium
python3 "$SK/fk-sec-scan/scripts/secscan.py" scan . --md /tmp/findings.md   # table for the SEC doc
python3 "$SK/fk-sec-scan/scripts/secscan.py" accept 1a2b3c4d5e6f7a8b --reason "..." --by user --expires 2027-03-01
```

Exit code 1 means an open finding at or above `--fail-on` (default `high`). Missing tools are listed as `NOTE`, never silently skipped: report them to the user. `--uvx` fetches tools into the uv cache. Ask the user before using it the first time on their machine.

## Engines

| Engine | Finds | Needs |
|---|---|---|
| `secrets` | private keys, AWS/GitHub/GitLab/Slack/Stripe/Google/Anthropic/OpenAI tokens, JWTs, passwords in URLs, high-entropy values assigned to secret-like names. **Low** severity in `.env.example`, compose files, docs and tests (dev defaults); **high** elsewhere | built in |
| `python` | SPY001 shell/command injection · SPY002 eval/exec · SPY003 pickle/marshal/`yaml.load` · SPY004 SQL from formatted strings into `text()`/`execute()` · SPY005 `verify=False`, unverified SSL · SPY006 md5/sha1 · SPY007 `random` for tokens/OTP/secrets · SPY008 `debug=True`, CORS `*` + credentials · SPY009 JWT without verification or algorithm allow-list · SPY010 `mktemp` · SPY011 XXE-prone XML parsers · SPY012 secrets in log calls | built in |
| `deps` | `npm audit --omit=dev` per `package-lock.json`; `pip-audit` on `uv export` per `uv.lock` | npm; pip-audit or `--uvx` |
| `semgrep` | `p/default` rules (multi-language, incl. TS/React) | semgrep or `--uvx` |
| `bandit` | Python SAST | bandit or `--uvx` |
| `gitleaks`, `trufflehog` | secrets (trufflehog verifies live keys: **critical**) | binary |
| `osv`, `trivy` | dependency CVEs; trivy also covers IaC/Docker misconfig and secrets | binary |

Tests are skipped unless `--include-tests` is passed. Silence one line with `# secscan: ignore <reason>` (or `nosec`). Every silence is reviewed in the audit.

## Triage (each finding)

1. **Real and reachable?** Read the code path. Built-in rules are patterns: a `text(f"...")` with only constants is not injection. If it is not real, it is a false positive. Fix the code to the safe pattern anyway when that is cheap; otherwise accept it with the reason "not reachable: …".
2. **Secret found:**
   - it is compromised from the moment it was committed;
   - the user must **rotate** it; deleting it is not enough, because git history keeps it;
   - then move it to env or a secret store;
   - never paste the value anywhere.
3. **Dependency CVE:** upgrade to the fixed version. If no fix exists, check reachability and record it as an accepted risk with an expiry.
4. **Accept** only with the user's decision (`accept --by user`). Entries expire after 90 days by default, and then the finding comes back.

## CI gate

```bash
python3 "$SK/fk-sec-scan/scripts/secscan.py" scan . --fail-on high       # blocks merge on new high/critical
```

Commit `.secscan-baseline.json`. Each entry records a reason, who decided, and an expiry.
