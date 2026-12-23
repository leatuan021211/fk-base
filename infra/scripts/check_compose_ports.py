#!/usr/bin/env python3
"""Rule D1 (SYS-001): in the merged production config only nginx publishes ports,
and the app and data networks are internal.

usage: check_compose_ports.py [EXTRA_COMPOSE_FILE ...]

Runs `docker compose -f compose.yaml -f compose.prod.yaml [-f EXTRA ...] config` with
placeholder env files, so it works on any machine. Exit 1 lists every violation.
"""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE_FILES = ("compose.yaml", "compose.prod.yaml")
PUBLIC_SERVICES = frozenset({"nginx"})
INTERNAL_NETWORKS = ("app", "data")
ENV_FILES = ("db.prod.env", "api.prod.env")


def merged_config(extra: list[str]) -> dict:
    with tempfile.TemporaryDirectory() as env_dir:
        for name in ENV_FILES:
            Path(env_dir, name).touch()
        files = [arg for path in (*BASE_FILES, *extra) for arg in ("-f", path)]
        env = {**os.environ, "ENV_DIR": env_dir, "DOMAIN": os.environ.get("DOMAIN", "example.invalid")}
        result = subprocess.run(
            ["docker", "compose", *files, "config", "--format", "json"],
            cwd=ROOT,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
    if result.returncode != 0:
        sys.exit(f"docker compose config failed:\n{result.stderr}")
    return json.loads(result.stdout)


def violations(config: dict) -> list[str]:
    found = [
        f"service '{name}' publishes ports {[p.get('published') for p in service['ports']]}"
        for name, service in sorted(config.get("services", {}).items())
        if service.get("ports") and name not in PUBLIC_SERVICES
    ]
    networks = config.get("networks", {})
    found += [
        f"network '{name}' is not internal" for name in INTERNAL_NETWORKS if not networks.get(name, {}).get("internal")
    ]
    return found


def main(argv: list[str]) -> int:
    problems = violations(merged_config(argv))
    for problem in problems:
        print(f"D1 FAIL  {problem}")
    print(f"check_compose_ports: {len(problems)} violation(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
