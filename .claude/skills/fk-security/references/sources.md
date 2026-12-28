# Sources (researched 2026-12-09)

These sources were used for fk-security, fk-security/threat-model, fk-security/review, fk-security/scan, fk-security/dast and the security-auditor agent.

## Standards
- OWASP Top 10:2025, with the final list published January 2026:
  - A01 Broken Access Control (now includes SSRF)
  - A02 Security Misconfiguration
  - A03 Software Supply Chain Failures
  - A04 Cryptographic Failures
  - A05 Injection
  - A06 Insecure Design
  - A07 Authentication Failures
  - A08 Software or Data Integrity Failures
  - A09 Security Logging & Alerting Failures
  - A10 Mishandling of Exceptional Conditions

  Pages: https://owasp.org/Top10/2025/0x00_2025-Introduction/ , https://top10.owasp.org/2025/
- OWASP ASVS 5.0.0 (May 2025): 17 chapters V1-V17 and levels L1-L3. https://github.com/OWASP/ASVS/tree/master/5.0/en , https://owasp.org/www-project-application-security-verification-standard/
- OWASP API Security Top 10 (BOLA, BFLA, mass assignment), already used in fk-test/api.
- Threat modelling (STRIDE per element, the four questions): Shostack, *Threat Modeling: Designing for Security*; OWASP Threat Modeling Cheat Sheet.

## Agent prior art
- anthropics/claude-code-security-review:
  - three-phase method: repository context, comparative analysis, vulnerability assessment;
  - HIGH, MEDIUM and LOW severity definitions;
  - report only at confidence of 0.8 or more;
  - hard exclusions such as DoS, rate limiting, resource leaks, Markdown files and memory safety outside C/C++;
  - per-finding fields: file, line, severity, category, description, exploit_scenario, recommendation, confidence.

  https://github.com/anthropics/claude-code-security-review (claudecode/prompts.py, findings_filter.py)
- trailofbits/skills: static-analysis (CodeQL, Semgrep, SARIF), differential-review, variant-analysis, insecure-defaults, sharp-edges, supply-chain-risk-auditor, fp-check, cvss-scoring. https://github.com/trailofbits/skills
- Community audit skills (multi-agent scoring, STRIDE subagents). Surveyed, not adopted: https://skills.sh/notque/claude-code-toolkit/security-threat-model , https://skills.sh/catlog22/claude-code-workflow/security-audit

## Tools
- Semgrep, Bandit, gitleaks, trufflehog, osv-scanner, Trivy, npm audit and pip-audit are used through secscan.py when they are present.
- Schemathesis: https://schemathesis.readthedocs.io/
- ZAP baseline scan: https://www.zaproxy.org/docs/docker/baseline-scan/
