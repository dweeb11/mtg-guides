#!/usr/bin/env python3
"""Deterministic Limited set-status checker for mtg-guides.

Queries Scryfall's public /sets API and compares against
docs/data/current-set.json and docs/data/limited-archives.json.

Reports JSON plus a short human summary:
  - active set(s) (primary + optional outgoing)
  - upcoming Premier Draft (expansion) sets that appear fully spoiled
  - whether an active incoming set has reached launch (released_at <= today)
    so the outgoing set should be archived via --finalize-launch

Usage:
  python3 scripts/check_set_status.py
  python3 scripts/check_set_status.py --json-only
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from lib_set_state import (  # noqa: E402
    active_set_rows,
    archived_codes,
    load_current_set,
    load_limited_archives,
)

USER_AGENT = (
    "mtg-guides/1.0 (https://github.com/dweeb11/mtg-guides; "
    "fan project; contact via GitHub issues)"
)
REQUEST_PAUSE_S = 0.12
# Modern Premier Draft expansions usually land 250+ unique printings on Scryfall
# once spoilers wrap (treatments inflate card_count further).
FULLY_SPOILED_MIN_CARDS = 250
# Look ahead this many days for "upcoming" expansion sets.
UPCOMING_HORIZON_DAYS = 120


def today_utc() -> dt.date:
    return dt.datetime.now(dt.timezone.utc).date()


def parse_ymd(value: str | None) -> dt.date | None:
    if not value or len(value) < 10:
        return None
    try:
        return dt.date.fromisoformat(value[:10])
    except ValueError:
        return None


def http_get_json(url: str, *, retries: int = 4) -> Any:
    last_err: Exception | None = None
    for attempt in range(retries):
        req = urllib.request.Request(
            url,
            headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                raw = resp.read()
            time.sleep(REQUEST_PAUSE_S)
            return json.loads(raw.decode("utf-8"))
        except urllib.error.HTTPError as exc:
            last_err = exc
            if exc.code in (429, 500, 502, 503, 504) and attempt < retries - 1:
                time.sleep(2 ** attempt)
                continue
            raise
        except Exception as exc:  # noqa: BLE001
            last_err = exc
            if attempt < retries - 1:
                time.sleep(2 ** attempt)
                continue
            raise
    raise RuntimeError(f"GET failed for {url}: {last_err}")


def fetch_scryfall_sets() -> list[dict[str, Any]]:
    payload = http_get_json("https://api.scryfall.com/sets")
    data = payload.get("data") if isinstance(payload, dict) else None
    if not isinstance(data, list):
        raise RuntimeError("Unexpected Scryfall /sets payload")
    return data


def appears_fully_spoiled(row: dict[str, Any]) -> tuple[bool, str]:
    """Heuristic: spoiled enough to stand up a pre-launch Limited landing page."""
    card_count = int(row.get("card_count") or 0)
    printed_size = row.get("printed_size")
    reasons: list[str] = []

    if isinstance(printed_size, int) and printed_size > 0:
        # Scryfall card_count includes extras; require near printed_size floor.
        if card_count >= printed_size:
            reasons.append(
                f"card_count {card_count} >= printed_size {printed_size}"
            )
        else:
            return False, f"card_count {card_count} < printed_size {printed_size}"

    if card_count >= FULLY_SPOILED_MIN_CARDS:
        reasons.append(f"card_count {card_count} >= {FULLY_SPOILED_MIN_CARDS}")
    else:
        if not reasons:
            return (
                False,
                f"card_count {card_count} below fully-spoiled threshold "
                f"({FULLY_SPOILED_MIN_CARDS})",
            )

    return True, "; ".join(reasons)


def classify_sets(
    scry_sets: list[dict[str, Any]],
    *,
    today: dt.date,
) -> dict[str, Any]:
    current = load_current_set()
    active = active_set_rows(current)
    active_codes = {row["set_code"] for row in active}
    archived = archived_codes()
    archives = load_limited_archives().get("archives") or []

    horizon = today + dt.timedelta(days=UPCOMING_HORIZON_DAYS)
    expansions: list[dict[str, Any]] = []
    for row in scry_sets:
        if row.get("set_type") != "expansion":
            continue
        code = str(row.get("code") or "").upper()
        if not code:
            continue
        released = parse_ymd(row.get("released_at"))
        expansions.append(
            {
                "set_code": code,
                "name": row.get("name"),
                "released_at": row.get("released_at"),
                "card_count": row.get("card_count"),
                "printed_size": row.get("printed_size"),
                "scryfall_uri": row.get("scryfall_uri"),
                "released_date": released,
            }
        )

    upcoming_spoiled: list[dict[str, Any]] = []
    for row in expansions:
        released = row["released_date"]
        code = row["set_code"]
        if code in active_codes or code in archived:
            continue
        # Upcoming or just-released within the lookback window (spoilers wrap early).
        if released is None:
            continue
        if released > horizon:
            continue
        # Already long past: not "incoming".
        if released < today - dt.timedelta(days=14):
            continue
        spoiled, reason = appears_fully_spoiled(row)
        if not spoiled:
            continue
        upcoming_spoiled.append(
            {
                "set_code": code,
                "name": row["name"],
                "released_at": row["released_at"],
                "card_count": row["card_count"],
                "printed_size": row["printed_size"],
                "scryfall_uri": row["scryfall_uri"],
                "fully_spoiled": True,
                "reason": reason,
                "suggested_action": (
                    "enter-dual-active"
                    if released > today
                    else "enter-dual-active-or-finalize"
                ),
            }
        )

    upcoming_spoiled.sort(key=lambda r: r.get("released_at") or "")

    launch_archive_due = False
    launch_notes: list[str] = []
    if current.get("dual_active"):
        primary_code = str(current.get("set_code") or "").upper()
        primary_row = next(
            (e for e in expansions if e["set_code"] == primary_code), None
        )
        released = None
        if primary_row:
            released = primary_row["released_date"]
        # Prefer start_date on the pointer when present (Arena Premier Draft day).
        start = parse_ymd(current.get("start_date"))
        launch_day = start or released
        if launch_day is not None and launch_day <= today:
            launch_archive_due = True
            outgoing = (current.get("outgoing_set") or {}).get("set_code")
            launch_notes.append(
                f"Incoming {primary_code} launch day reached "
                f"({launch_day.isoformat()}); archive outgoing {outgoing} via "
                f"--finalize-launch"
            )

    return {
        "ok": True,
        "as_of": today.isoformat(),
        "active": [
            {
                "role": row["role"],
                "set_code": row["set_code"],
                "set_name": row.get("set_name"),
                "guide_slug": row.get("guide_slug"),
                "start_date": row.get("start_date"),
            }
            for row in active
        ],
        "dual_active": bool(current.get("dual_active")),
        "archived": [
            {
                "set_code": row.get("set_code"),
                "title": row.get("title"),
                "freeze_date": row.get("freeze_date"),
                "guide_slug": row.get("guide_slug"),
            }
            for row in archives
        ],
        "upcoming_fully_spoiled": upcoming_spoiled,
        "launch_archive_due": launch_archive_due,
        "launch_notes": launch_notes,
        "recommendations": _recommendations(
            dual_active=bool(current.get("dual_active")),
            upcoming_spoiled=upcoming_spoiled,
            launch_archive_due=launch_archive_due,
        ),
    }


def _recommendations(
    *,
    dual_active: bool,
    upcoming_spoiled: list[dict[str, Any]],
    launch_archive_due: bool,
) -> list[str]:
    tips: list[str] = []
    if launch_archive_due:
        tips.append(
            "Run: python3 scripts/refresh_data.py --finalize-launch"
        )
    for row in upcoming_spoiled:
        if dual_active:
            tips.append(
                f"Incoming candidate {row['set_code']} ({row['name']}) looks "
                f"fully spoiled, but dual-active mode is already on. Review manually."
            )
        else:
            tips.append(
                f"Incoming {row['set_code']} ({row['name']}) appears fully spoiled. "
                f"Run: python3 scripts/refresh_data.py --enter-dual-active "
                f"--incoming {row['set_code']}"
            )
    if not tips:
        tips.append("No set-rotation action required.")
    return tips


def format_summary(report: dict[str, Any]) -> str:
    lines: list[str] = []
    lines.append(f"Set status as of {report['as_of']} (UTC)")
    active = report.get("active") or []
    if report.get("dual_active") and len(active) >= 2:
        primary = active[0]
        outgoing = active[1]
        lines.append(
            f"Active (dual): primary {primary['set_code']} "
            f"({primary.get('set_name')}) · outgoing {outgoing['set_code']} "
            f"({outgoing.get('set_name')})"
        )
    elif active:
        row = active[0]
        lines.append(
            f"Active: {row['set_code']} ({row.get('set_name')}) "
            f"start {row.get('start_date') or 'n/a'}"
        )
    else:
        lines.append("Active: none")

    spoiled = report.get("upcoming_fully_spoiled") or []
    if spoiled:
        lines.append("Upcoming fully spoiled:")
        for row in spoiled:
            lines.append(
                f"  - {row['set_code']} {row.get('name')} "
                f"released_at={row.get('released_at')} "
                f"cards={row.get('card_count')} ({row.get('reason')})"
            )
    else:
        lines.append("Upcoming fully spoiled: none")

    if report.get("launch_archive_due"):
        for note in report.get("launch_notes") or []:
            lines.append(f"Launch archive due: {note}")
    else:
        lines.append("Launch archive due: no")

    lines.append("Recommendations:")
    for tip in report.get("recommendations") or []:
        lines.append(f"  - {tip}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--json-only",
        action="store_true",
        help="Print JSON report only (no human summary)",
    )
    parser.add_argument(
        "--as-of",
        default=None,
        help="Override today (YYYY-MM-DD) for deterministic tests",
    )
    args = parser.parse_args(argv)

    today = parse_ymd(args.as_of) or today_utc()
    scry_sets = fetch_scryfall_sets()
    report = classify_sets(scry_sets, today=today)

    print(json.dumps(report, indent=2, default=str))
    if not args.json_only:
        print(file=sys.stderr)
        print(format_summary(report), file=sys.stderr)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:  # noqa: BLE001
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
