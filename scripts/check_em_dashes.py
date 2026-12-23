#!/usr/bin/env python3
"""Fail if guide copy contains an em dash (writing-style hard rule #6).

Scans docs/ (site pages, assets, prose) and skills/mtg-guide/SKILL.md for:
  - Unicode em dash U+2014 (—)
  - HTML entities &mdash;, &#8212;, &#x2014;

En dashes (U+2013) and ASCII hyphens are allowed. Scryfall card dumps under
docs/data/**/cards.json are excluded: oracle text and type lines use em dashes
as official card punctuation, not our writing.

Run:
  python3 scripts/check_em_dashes.py
"""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
SKILL = ROOT / "skills" / "mtg-guide" / "SKILL.md"

# Em dash only (skill rule #6). Do not match en dash or hyphen.
EM_DASH = re.compile(
    r"(?:\u2014)|(?:&mdash;)|(?:&#8212;)|(?:&#x2014;)",
    re.IGNORECASE,
)

TEXT_SUFFIXES = {
    ".html",
    ".md",
    ".css",
    ".js",
    ".json",
    ".txt",
    ".yml",
    ".yaml",
    ".svg",
}


@dataclass(frozen=True)
class Violation:
    path: Path
    line: int
    column: int
    snippet: str

    def format(self, root: Path = ROOT) -> str:
        try:
            rel = self.path.relative_to(root)
        except ValueError:
            rel = self.path
        return f"{rel}:{self.line}:{self.column}: em dash (U+2014 / HTML mdash entity) forbidden in guide copy"


def is_excluded(path: Path) -> bool:
    """Skip Scryfall card JSON (official type lines / oracle use em dashes)."""
    parts = path.parts
    if "docs" in parts and "data" in parts and path.name == "cards.json":
        return True
    return False


def iter_check_paths(root: Path = ROOT) -> list[Path]:
    docs = root / "docs"
    skill = root / "skills" / "mtg-guide" / "SKILL.md"
    paths: list[Path] = []
    if docs.is_dir():
        for path in sorted(docs.rglob("*")):
            if not path.is_file():
                continue
            if path.suffix.lower() not in TEXT_SUFFIXES:
                continue
            if is_excluded(path):
                continue
            paths.append(path)
    if skill.is_file():
        paths.append(skill)
    return paths


def find_violations_in_text(text: str, path: Path) -> list[Violation]:
    found: list[Violation] = []
    for line_no, line in enumerate(text.splitlines(), start=1):
        for match in EM_DASH.finditer(line):
            snippet = line.strip()
            if len(snippet) > 100:
                snippet = snippet[:97] + "..."
            found.append(
                Violation(
                    path=path,
                    line=line_no,
                    column=match.start() + 1,
                    snippet=snippet,
                )
            )
    return found


def find_violations(root: Path = ROOT) -> list[Violation]:
    violations: list[Violation] = []
    for path in iter_check_paths(root):
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        violations.extend(find_violations_in_text(text, path))
    return violations


def main() -> int:
    violations = find_violations(ROOT)
    if not violations:
        checked = len(iter_check_paths(ROOT))
        print(f"OK: no em dashes in {checked} guide content file(s).")
        return 0

    for item in violations:
        print(item.format(ROOT), file=sys.stderr)
        if item.snippet:
            print(f"  | {item.snippet}", file=sys.stderr)
    print(
        f"{len(violations)} em dash violation(s). "
        "Use periods, colons, commas, parentheses, or a spaced hyphen ( - ).",
        file=sys.stderr,
    )
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
