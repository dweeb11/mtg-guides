#!/usr/bin/env python3
"""Unit tests for the no-em-dash writing-style check (MTG-6).

Run:
  python3 scripts/test_em_dashes.py
"""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from check_em_dashes import (  # noqa: E402
    EM_DASH,
    find_violations,
    find_violations_in_text,
    is_excluded,
    main,
)


class EmDashPatternTests(unittest.TestCase):
    def test_detects_unicode_em_dash(self) -> None:
        self.assertIsNotNone(EM_DASH.search("hello — world"))

    def test_detects_html_entities(self) -> None:
        for token in ("&mdash;", "&MDASH;", "&#8212;", "&#x2014;", "&#X2014;"):
            self.assertIsNotNone(EM_DASH.search(f"x {token} y"), token)

    def test_allows_en_dash_and_hyphen(self) -> None:
        # En dash (U+2013) and ASCII hyphen are outside this rule's scope.
        self.assertIsNone(EM_DASH.search("score 2–3"))
        self.assertIsNone(EM_DASH.search("Best-of-One"))
        self.assertIsNone(EM_DASH.search("spaced - hyphen"))
        self.assertIsNone(EM_DASH.search("Unicode U+2014 named without the glyph"))


class EmDashScanTests(unittest.TestCase):
    def test_reports_file_and_line(self) -> None:
        path = Path("sample.html")
        text = "ok line\nbad — here\nalso ok\n"
        hits = find_violations_in_text(text, path)
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].line, 2)
        self.assertEqual(hits[0].column, 5)
        self.assertIn("sample.html:2:5:", hits[0].format(Path(".")))

    def test_excludes_cards_json_only(self) -> None:
        cards = ROOT / "docs" / "data" / "trk" / "cards.json"
        self.assertTrue(cards.is_file())
        self.assertTrue(is_excluded(cards))
        other = ROOT / "docs" / "data" / "current-set.json"
        self.assertTrue(other.is_file())
        self.assertFalse(is_excluded(other))

    def test_repo_guide_copy_is_clean(self) -> None:
        violations = find_violations(ROOT)
        self.assertEqual(
            violations,
            [],
            "\n".join(v.format(ROOT) for v in violations),
        )

    def test_main_fails_when_docs_introduce_em_dash(self) -> None:
        with tempfile.TemporaryDirectory(prefix="mtg-em-dash-") as tmp:
            root = Path(tmp)
            docs = root / "docs" / "star-trek"
            docs.mkdir(parents=True)
            skill_dir = root / "skills" / "mtg-guide"
            skill_dir.mkdir(parents=True)
            (skill_dir / "SKILL.md").write_text("# clean\n", encoding="utf-8")
            bad = docs / "index.html"
            bad.write_text("<p>Draft — Sealed</p>\n", encoding="utf-8")
            # cards.json with em dash must not count
            data = root / "docs" / "data" / "trk"
            data.mkdir(parents=True)
            (data / "cards.json").write_text(
                '{"type_line": "Creature — Human"}\n',
                encoding="utf-8",
            )

            violations = find_violations(root)
            self.assertEqual(len(violations), 1)
            self.assertEqual(violations[0].path, bad)
            self.assertEqual(violations[0].line, 1)

    def test_main_exit_code_on_clean_repo(self) -> None:
        self.assertEqual(main(), 0)


if __name__ == "__main__":
    unittest.main()
