#!/usr/bin/env python3
"""Parse every GitHub Actions workflow YAML under .github/workflows/.

Catches the class of failure where a multi-line `run: |` block has
continuation lines at column 0 and GitHub Actions refuses the workflow
with 0 jobs.

Requires PyYAML (`pip install pyyaml`).

Run:
  python3 scripts/lint_workflows.py
"""

from __future__ import annotations

import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover - environment tip only
    print(
        "error: PyYAML is required (pip install pyyaml)",
        file=sys.stderr,
    )
    sys.exit(2)

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / ".github" / "workflows"


def main() -> int:
    if not WORKFLOWS.is_dir():
        print(f"error: missing {WORKFLOWS}", file=sys.stderr)
        return 1

    paths = sorted(WORKFLOWS.glob("*.yml")) + sorted(WORKFLOWS.glob("*.yaml"))
    if not paths:
        print(f"error: no workflow files in {WORKFLOWS}", file=sys.stderr)
        return 1

    failed = 0
    for path in paths:
        rel = path.relative_to(ROOT)
        try:
            with path.open(encoding="utf-8") as fh:
                yaml.safe_load(fh)
        except yaml.YAMLError as exc:
            failed += 1
            print(f"FAIL {rel}: {exc}", file=sys.stderr)
        else:
            print(f"OK   {rel}")

    if failed:
        print(f"{failed} workflow file(s) failed YAML parse", file=sys.stderr)
        return 1
    print(f"Parsed {len(paths)} workflow file(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
