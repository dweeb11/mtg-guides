#!/usr/bin/env python3
"""Dry-run checks for single-active, dual-active, and post-launch archive transitions.

Uses a temporary directory so live docs/data/current-set.json and
docs/data/limited-archives.json (including Star Trek) are never mutated.

Run:
  python3 scripts/test_set_lifecycle.py
"""

from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from lib_set_state import (  # noqa: E402
    active_set_rows,
    enter_dual_active,
    finalize_launch,
    load_current_set,
    load_limited_archives,
    normalize_current_set,
    save_current_set,
    set_pointer_fields,
    update_active_pointer_meta,
)


class SetLifecycleTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="mtg-set-lifecycle-"))
        self.current_path = self.tmp / "current-set.json"
        self.archives_path = self.tmp / "limited-archives.json"
        # Seed archives like production (FRA + HOB), without touching live files.
        live_archives = json.loads(
            (ROOT / "docs" / "data" / "limited-archives.json").read_text(encoding="utf-8")
        )
        self.archives_path.write_text(
            json.dumps(live_archives, indent=2) + "\n", encoding="utf-8"
        )
        # Seed single-active TRK matching production shape.
        save_current_set(
            {
                "set_code": "TRK",
                "data_dir": "trk",
                "set_name": "Star Trek",
                "guide_slug": "star-trek",
                "guide_href": "./star-trek/",
                "start_date": "2026-11-10",
            },
            self.current_path,
        )

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_single_active_shape(self) -> None:
        current = load_current_set(self.current_path)
        self.assertEqual(current["set_code"], "TRK")
        self.assertEqual(current["start_date"], "2026-11-10")
        self.assertFalse(current.get("dual_active"))
        self.assertIsNone(current.get("outgoing_set"))
        rows = active_set_rows(current)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["role"], "primary")
        self.assertEqual(rows[0]["set_code"], "TRK")

    def test_enter_dual_active(self) -> None:
        pointer = enter_dual_active(
            incoming=set_pointer_fields(
                set_code="NAU",
                data_dir="nau",
                set_name="Nauctis: The Sunken Realm",
                guide_slug="nauctis",
                start_date="2027-02-05",
            ),
            current_path=self.current_path,
        )
        self.assertTrue(pointer["dual_active"])
        self.assertEqual(pointer["set_code"], "NAU")
        self.assertEqual(pointer["guide_slug"], "nauctis")
        self.assertEqual(pointer["start_date"], "2027-02-05")
        outgoing = pointer["outgoing_set"]
        assert isinstance(outgoing, dict)
        self.assertEqual(outgoing["set_code"], "TRK")
        self.assertEqual(outgoing["start_date"], "2026-11-10")
        rows = active_set_rows(pointer)
        self.assertEqual([r["set_code"] for r in rows], ["NAU", "TRK"])
        # Archives untouched during dual-active entry.
        archives = load_limited_archives(self.archives_path)
        codes = {str(r.get("set_code")).upper() for r in archives.get("archives") or []}
        self.assertIn("FRA", codes)
        self.assertIn("HOB", codes)
        self.assertNotIn("TRK", codes)

    def test_finalize_launch_freezes_outgoing(self) -> None:
        enter_dual_active(
            incoming=set_pointer_fields(
                set_code="NAU",
                data_dir="nau",
                set_name="Nauctis: The Sunken Realm",
                guide_slug="nauctis",
                start_date="2027-02-05",
            ),
            current_path=self.current_path,
        )
        pointer = finalize_launch(
            freeze_date="2027-02-05",
            current_path=self.current_path,
            archives_path=self.archives_path,
        )
        self.assertFalse(pointer.get("dual_active"))
        self.assertIsNone(pointer.get("outgoing_set"))
        self.assertEqual(pointer["set_code"], "NAU")
        archives = load_limited_archives(self.archives_path)
        rows = archives.get("archives") or []
        trk = next(r for r in rows if str(r.get("set_code")).upper() == "TRK")
        self.assertEqual(trk["freeze_date"], "2027-02-05")
        self.assertEqual(trk["guide_slug"], "star-trek")
        self.assertEqual(trk["title"], "Star Trek")
        self.assertEqual(trk["href"], "./star-trek/")
        # Existing archives preserved (never rewritten).
        fra = next(r for r in rows if str(r.get("set_code")).upper() == "FRA")
        self.assertEqual(fra["freeze_date"], "2026-10-07")
        hob = next(r for r in rows if str(r.get("set_code")).upper() == "HOB")
        self.assertEqual(hob["freeze_date"], "2026-08-12")

    def test_finalize_does_not_rewrite_existing_archive(self) -> None:
        # Pretend TRK was already archived, then try finalize again.
        enter_dual_active(
            incoming=set_pointer_fields(
                set_code="NAU",
                data_dir="nau",
                set_name="Nauctis",
                guide_slug="nauctis",
                start_date="2027-02-05",
            ),
            current_path=self.current_path,
        )
        finalize_launch(
            freeze_date="2027-02-05",
            current_path=self.current_path,
            archives_path=self.archives_path,
        )
        # Re-seed dual-active incorrectly pointing at TRK again and finalize.
        save_current_set(
            {
                "set_code": "NAU",
                "data_dir": "nau",
                "set_name": "Nauctis",
                "guide_slug": "nauctis",
                "start_date": "2027-02-05",
                "dual_active": True,
                "outgoing_set": {
                    "set_code": "TRK",
                    "data_dir": "trk",
                    "set_name": "Star Trek CHANGED",
                    "guide_slug": "star-trek",
                    "start_date": "2026-11-10",
                },
            },
            self.current_path,
        )
        finalize_launch(
            freeze_date="2027-02-06",
            current_path=self.current_path,
            archives_path=self.archives_path,
        )
        rows = load_limited_archives(self.archives_path).get("archives") or []
        trk_rows = [r for r in rows if str(r.get("set_code")).upper() == "TRK"]
        self.assertEqual(len(trk_rows), 1)
        self.assertEqual(trk_rows[0]["freeze_date"], "2027-02-05")
        self.assertEqual(trk_rows[0]["title"], "Star Trek")

    def test_update_active_pointer_preserves_dual(self) -> None:
        enter_dual_active(
            incoming=set_pointer_fields(
                set_code="NAU",
                data_dir="nau",
                set_name="Nauctis",
                guide_slug="nauctis",
                start_date="2027-02-05",
            ),
            current_path=self.current_path,
        )
        update_active_pointer_meta(
            set_code="TRK",
            as_of_label="2026-12-18",
            generated_at="2026-12-18T12:00:00Z",
            current_path=self.current_path,
        )
        current = load_current_set(self.current_path)
        self.assertTrue(current["dual_active"])
        self.assertEqual(current["set_code"], "NAU")
        outgoing = current["outgoing_set"]
        assert isinstance(outgoing, dict)
        self.assertEqual(outgoing["as_of_label"], "2026-12-18")

    def test_normalize_accepts_legacy_single_pointer(self) -> None:
        legacy = {
            "set_code": "TRK",
            "data_dir": "trk",
            "set_name": "Star Trek",
            "guide_href": "./star-trek/",
            "guide_slug": "star-trek",
        }
        normalized = normalize_current_set(legacy)
        self.assertFalse(normalized["dual_active"])
        self.assertIsNone(normalized["outgoing_set"])


class HomepageDualActiveSmoke(unittest.TestCase):
    """Import build_home helpers and confirm dual-active link HTML without writing docs/."""

    def test_limited_home_links_single_and_dual(self) -> None:
        import build_home as bh

        single = {
            "set_code": "TRK",
            "set_name": "Star Trek",
            "guide_slug": "star-trek",
            "dual_active": False,
        }
        original = bh.active_limited_sets
        try:
            bh.active_limited_sets = lambda: [
                {
                    "role": "primary",
                    "set_code": "TRK",
                    "set_name": "Star Trek",
                    "guide_slug": "star-trek",
                }
            ]
            html_single = bh.limited_home_links(single)
            self.assertIn("Limited · current", html_single)
            self.assertIn("Star Trek", html_single)
            self.assertNotIn("incoming", html_single)
            self.assertNotIn("still on Arena", html_single)

            bh.active_limited_sets = lambda: [
                {
                    "role": "primary",
                    "set_code": "NAU",
                    "set_name": "Nauctis",
                    "guide_slug": "nauctis",
                },
                {
                    "role": "outgoing",
                    "set_code": "TRK",
                    "set_name": "Star Trek",
                    "guide_slug": "star-trek",
                },
            ]
            dual = {
                "set_code": "NAU",
                "set_name": "Nauctis",
                "guide_slug": "nauctis",
                "dual_active": True,
                "outgoing_set": {"set_code": "TRK", "set_name": "Star Trek"},
            }
            html_dual = bh.limited_home_links(dual)
            self.assertIn("Limited · incoming (default)", html_dual)
            self.assertIn("Limited · still on Arena", html_dual)
            self.assertIn("./nauctis/", html_dual)
            self.assertIn("./star-trek/", html_dual)
        finally:
            bh.active_limited_sets = original


class LiveDocsUntouched(unittest.TestCase):
    def test_live_current_set_still_trk_single(self) -> None:
        live = json.loads(
            (ROOT / "docs" / "data" / "current-set.json").read_text(encoding="utf-8")
        )
        self.assertEqual(live.get("set_code"), "TRK")
        self.assertNotEqual(live.get("dual_active"), True)
        self.assertFalse(live.get("outgoing_set"))
        self.assertEqual(live.get("start_date"), "2026-11-10")

    def test_live_archives_unchanged_codes(self) -> None:
        live = json.loads(
            (ROOT / "docs" / "data" / "limited-archives.json").read_text(encoding="utf-8")
        )
        codes = {str(r.get("set_code")).upper() for r in live.get("archives") or []}
        self.assertEqual(codes, {"FRA", "HOB"})


if __name__ == "__main__":
    unittest.main()
