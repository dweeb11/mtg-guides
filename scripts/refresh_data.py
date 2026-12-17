#!/usr/bin/env python3
"""Refresh public Limited data for mtg-guides.

Pulls Scryfall card data and 17Lands win-rate endpoints into versioned JSON
under docs/data/<set-code>/. Deterministic, re-runnable, no API keys required.

Usage:
  python3 scripts/refresh_data.py --set TRK
  python3 scripts/refresh_data.py --set TRK --format PremierDraft
  python3 scripts/refresh_data.py --set FRA --start-date 2026-09-29 --end-date 2026-10-07

Attribution / terms:
  - Scryfall: https://scryfall.com/docs/api (require User-Agent; respect rate limits)
  - 17Lands: public card_ratings / color_ratings JSON used by many fan tools;
    always attribute 17Lands on the guide page and in meta.json.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DATA_ROOT = ROOT / "docs" / "data"
DOCS_ROOT = ROOT / "docs"
CURRENT_SET_PATH = DATA_ROOT / "current-set.json"
LIMITED_ARCHIVES_PATH = DATA_ROOT / "limited-archives.json"
USER_AGENT = "mtg-guides/1.0 (https://github.com/dweeb11/mtg-guides; fan project; contact via GitHub issues)"
MIN_GAMES_FOR_RATE = 500
REQUEST_PAUSE_S = 0.12

# Future draft-coaching phase can hang pick logs / coaching features off this
# without reshaping the card + ratings schema.
DRAFT_SUPPORT_STUB = {
    "schema": "mtg-guides.draft_support.v0",
    "status": "reserved",
    "notes": (
        "Later phase: attach 17Lands/Arena draft-log pick sequences and "
        "coaching summaries here. Do not invent fields in CI."
    ),
    "pick_log_refs": [],
}


def iso_now() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def http_get_json(url: str, *, retries: int = 4) -> Any:
    last_err: Exception | None = None
    for attempt in range(retries):
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": USER_AGENT,
                "Accept": "application/json",
            },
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
        except Exception as exc:  # noqa: BLE001 - surface network errors to caller
            last_err = exc
            if attempt < retries - 1:
                time.sleep(2 ** attempt)
                continue
            raise
    raise RuntimeError(f"GET failed for {url}: {last_err}")


def fetch_scryfall_set(code: str) -> dict[str, Any]:
    return http_get_json(f"https://api.scryfall.com/sets/{urllib.parse.quote(code.lower())}")


def fetch_scryfall_cards(code: str) -> list[dict[str, Any]]:
    """Unique cards in set (not every printing/treatment)."""
    q = urllib.parse.quote(f"e:{code.lower()} unique:cards")
    url = f"https://api.scryfall.com/cards/search?q={q}&order=set"
    cards: list[dict[str, Any]] = []
    while url:
        page = http_get_json(url)
        cards.extend(page.get("data", []))
        url = page.get("next_page") if page.get("has_more") else None
    return cards


def fetch_17lands_card_ratings(
    expansion: str,
    fmt: str,
    start_date: str | None,
    end_date: str | None,
) -> list[dict[str, Any]]:
    params: dict[str, str] = {"expansion": expansion.upper(), "format": fmt}
    if start_date:
        params["start_date"] = start_date
    if end_date:
        params["end_date"] = end_date
    url = "https://www.17lands.com/card_ratings/data?" + urllib.parse.urlencode(params)
    data = http_get_json(url)
    if not isinstance(data, list):
        raise RuntimeError(f"Unexpected 17Lands card_ratings payload: {type(data)}")
    return data


def fetch_17lands_color_ratings(
    expansion: str,
    event_type: str,
    start_date: str | None,
    end_date: str | None,
    combine_splash: bool = True,
) -> list[dict[str, Any]]:
    params: dict[str, str] = {
        "expansion": expansion.upper(),
        "event_type": event_type,
        "combine_splash": "true" if combine_splash else "false",
    }
    if start_date:
        params["start_date"] = start_date
    if end_date:
        params["end_date"] = end_date
    url = "https://www.17lands.com/color_ratings/data?" + urllib.parse.urlencode(params)
    data = http_get_json(url)
    if not isinstance(data, list):
        raise RuntimeError(f"Unexpected 17Lands color_ratings payload: {type(data)}")
    return data


def scryfall_images(card: dict[str, Any]) -> tuple[str | None, str | None, str | None]:
    """Return (small, normal, art_crop) per Scryfall image guidelines.

    Use art_crop for heroes/banners; normal for full card faces. Never crop
    or cover the artist credit / copyright line on normal faces.
    """
    img = card.get("image_uris") or {}
    if not img and card.get("card_faces"):
        img = (card["card_faces"][0] or {}).get("image_uris") or {}
    return img.get("small"), img.get("normal"), img.get("art_crop")


def normalize_colors(colors: list[str] | None, color_identity: list[str] | None) -> str:
    src = colors if colors is not None else color_identity
    if not src:
        return ""
    order = "WUBRG"
    return "".join(c for c in order if c in src)


def grade_tier(wr: float | None, games: int | None, baseline: float) -> tuple[str, bool]:
    """Map a win rate to S/A/B/C/unrated. provisional when under sample."""
    if wr is None or games is None or games < MIN_GAMES_FOR_RATE:
        return "unrated", True
    delta = wr - baseline
    if delta >= 0.035:
        return "S", False
    if delta >= 0.015:
        return "A", False
    if delta >= -0.005:
        return "B", False
    return "C", False


def pick_grade_metric(row: dict[str, Any]) -> tuple[float | None, int | None, str]:
    """Prefer games-in-hand WR; fall back to deck WR when 17Lands omits GIH.

    17Lands often publishes ever_drawn_win_rate only for high-sample commons.
    Uncommons/rares still get deck win_rate (win_rate) once game_count clears
    the threshold - label the metric so guides can show it honestly.
    """
    gih = row.get("ever_drawn_win_rate")
    gih_n = row.get("ever_drawn_game_count")
    if gih is not None and (gih_n or 0) >= MIN_GAMES_FOR_RATE:
        return float(gih), int(gih_n), "ever_drawn_win_rate"
    deck = row.get("win_rate")
    deck_n = row.get("game_count")
    if deck is not None and (deck_n or 0) >= MIN_GAMES_FOR_RATE:
        return float(deck), int(deck_n), "deck_win_rate"
    return None, None, "none"


def slim_scryfall(card: dict[str, Any]) -> dict[str, Any]:
    small, normal, art_crop = scryfall_images(card)
    return {
        "name": card.get("name"),
        "scryfall_id": card.get("id"),
        "oracle_id": card.get("oracle_id"),
        "arena_id": card.get("arena_id"),
        "collector_number": card.get("collector_number"),
        "rarity": card.get("rarity"),
        "mana_cost": card.get("mana_cost")
        or (card.get("card_faces") or [{}])[0].get("mana_cost"),
        "cmc": card.get("cmc"),
        "type_line": card.get("type_line"),
        "oracle_text": card.get("oracle_text")
        or " // ".join(
            f.get("oracle_text") or "" for f in (card.get("card_faces") or []) if f.get("oracle_text")
        )
        or None,
        "colors": normalize_colors(card.get("colors"), card.get("color_identity")),
        "color_identity": "".join(card.get("color_identity") or []),
        "keywords": card.get("keywords") or [],
        "scryfall_uri": card.get("scryfall_uri"),
        "image_small": small,
        "image_normal": normal,
        "image_art_crop": art_crop,
    }

def index_ratings(ratings: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    for row in ratings:
        name = row.get("name")
        if not name:
            continue
        # Prefer the first row; duplicates are rare for unique card names.
        out.setdefault(name, row)
        # Also index front face of MDFC-style "A // B" if 17Lands uses full name.
        if " // " in name:
            out.setdefault(name.split(" // ", 1)[0], row)
    return out


def compute_baseline(color_rows: list[dict[str, Any]]) -> tuple[float, int, int]:
    for row in color_rows:
        if row.get("is_summary") and str(row.get("short_name")) == "All":
            games = int(row.get("games") or 0)
            wins = int(row.get("wins") or 0)
            if games:
                return wins / games, wins, games
    # Fallback: 17Lands user population historically ~55–56%.
    return 0.55, 0, 0


def pair_rows(color_rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    pairs: list[dict[str, Any]] = []
    for row in color_rows:
        if row.get("is_summary"):
            continue
        short = row.get("short_name")
        if not isinstance(short, str) or len(short) != 2:
            continue
        games = int(row.get("games") or 0)
        wins = int(row.get("wins") or 0)
        wr = (wins / games) if games else None
        pairs.append(
            {
                "colors": short,
                "name": row.get("color_name"),
                "wins": wins,
                "games": games,
                "win_rate": wr,
            }
        )
    pairs.sort(key=lambda p: (-(p["win_rate"] or 0), -p["games"]))
    return pairs


def top_by_color(
    merged: list[dict[str, Any]],
    rarity_filter: set[str],
    per_color: int = 5,
) -> dict[str, list[dict[str, Any]]]:
    buckets: dict[str, list[dict[str, Any]]] = {c: [] for c in list("WUBRG") + [""]}
    ranked = []
    for c in merged:
        if c.get("rarity") not in rarity_filter:
            continue
        ratings = c.get("ratings") or {}
        if ratings.get("grade_win_rate") is None:
            continue
        if (ratings.get("grade_games") or 0) < MIN_GAMES_FOR_RATE:
            continue
        ranked.append(c)
    ranked.sort(key=lambda c: (c.get("ratings") or {}).get("grade_win_rate") or 0, reverse=True)
    for card in ranked:
        color = card.get("colors") or ""
        # Mono or colorless only for the by-color primer lists.
        key = color if len(color) <= 1 else None
        if key is None:
            continue
        bucket = buckets.setdefault(key, [])
        if len(bucket) >= per_color:
            continue
        ratings = card["ratings"]
        bucket.append(
            {
                "name": card["name"],
                "rarity": card["rarity"],
                "tier": card["tier"],
                "win_rate": ratings.get("grade_win_rate"),
                "games": ratings.get("grade_games"),
                "metric": ratings.get("grade_metric"),
                "ever_drawn_win_rate": ratings.get("ever_drawn_win_rate"),
                "ever_drawn_game_count": ratings.get("ever_drawn_game_count"),
                "scryfall_uri": card.get("scryfall_uri"),
                "image_small": card.get("image_small"),
                "image_normal": card.get("image_normal"),
                "image_art_crop": card.get("image_art_crop"),
            }
        )
    return {k: v for k, v in buckets.items() if v}


def build_payload(
    *,
    set_code: str,
    fmt: str,
    start_date: str | None,
    end_date: str | None,
) -> dict[str, Any]:
    code = set_code.upper()
    scry_set = fetch_scryfall_set(code)
    scry_cards = fetch_scryfall_cards(code)
    ratings = fetch_17lands_card_ratings(code, fmt, start_date, end_date)
    colors = fetch_17lands_color_ratings(code, fmt, start_date, end_date)
    baseline, baseline_wins, baseline_games = compute_baseline(colors)
    rating_by_name = index_ratings(ratings)

    merged: list[dict[str, Any]] = []
    for raw in scry_cards:
        slim = slim_scryfall(raw)
        name = slim["name"] or ""
        front = name.split(" // ", 1)[0]
        row = rating_by_name.get(name) or rating_by_name.get(front)
        ratings_slim = None
        tier = "unrated"
        provisional = True
        grade_metric = "none"
        if row:
            wr, games, grade_metric = pick_grade_metric(row)
            tier, provisional = grade_tier(wr, games, baseline)
            ratings_slim = {
                "avg_seen": row.get("avg_seen"),
                "avg_pick": row.get("avg_pick"),
                "play_rate": row.get("play_rate"),
                "game_count": row.get("game_count"),
                "win_rate": row.get("win_rate"),
                "opening_hand_win_rate": row.get("opening_hand_win_rate"),
                "drawn_win_rate": row.get("drawn_win_rate"),
                "ever_drawn_win_rate": row.get("ever_drawn_win_rate"),
                "ever_drawn_game_count": row.get("ever_drawn_game_count"),
                "drawn_improvement_win_rate": row.get("drawn_improvement_win_rate"),
                "grade_win_rate": wr,
                "grade_games": games,
                "grade_metric": grade_metric,
                "seventeenlands_color": row.get("color"),
                "seventeenlands_rarity": row.get("rarity"),
            }
        slim["ratings"] = ratings_slim
        slim["tier"] = tier
        slim["provisional"] = provisional
        slim["grade_metric"] = grade_metric
        merged.append(slim)

    # Include 17Lands-only names (tokens rarely) skipped if absent from Scryfall unique:cards.
    known = {c["name"] for c in merged} | { (c["name"] or "").split(" // ", 1)[0] for c in merged }
    for name, row in rating_by_name.items():
        if name in known or name.split(" // ", 1)[0] in known:
            continue
        wr, games, grade_metric = pick_grade_metric(row)
        tier, provisional = grade_tier(wr, games, baseline)
        merged.append(
            {
                "name": name,
                "scryfall_id": None,
                "oracle_id": None,
                "arena_id": row.get("mtga_id"),
                "collector_number": None,
                "rarity": row.get("rarity"),
                "mana_cost": None,
                "cmc": None,
                "type_line": " // ".join(row.get("types") or []),
                "oracle_text": None,
                "colors": row.get("color") or "",
                "color_identity": row.get("color") or "",
                "keywords": [],
                "scryfall_uri": None,
                "image_small": None,
                "image_normal": None,
                "image_art_crop": None,
                "ratings": {
                    "avg_seen": row.get("avg_seen"),
                    "avg_pick": row.get("avg_pick"),
                    "play_rate": row.get("play_rate"),
                    "game_count": row.get("game_count"),
                    "win_rate": row.get("win_rate"),
                    "opening_hand_win_rate": row.get("opening_hand_win_rate"),
                    "drawn_win_rate": row.get("drawn_win_rate"),
                    "ever_drawn_win_rate": row.get("ever_drawn_win_rate"),
                    "ever_drawn_game_count": row.get("ever_drawn_game_count"),
                    "drawn_improvement_win_rate": row.get("drawn_improvement_win_rate"),
                    "grade_win_rate": wr,
                    "grade_games": games,
                    "grade_metric": grade_metric,
                    "seventeenlands_color": row.get("color"),
                    "seventeenlands_rarity": row.get("rarity"),
                },
                "tier": tier,
                "provisional": provisional,
                "grade_metric": grade_metric,
                "source": "seventeenlands_only",
            }
        )

    graded = [c for c in merged if c["tier"] != "unrated"]
    graded.sort(
        key=lambda c: (
            {"S": 0, "A": 1, "B": 2, "C": 3}.get(c["tier"], 9),
            -((c.get("ratings") or {}).get("grade_win_rate") or 0),
        )
    )

    generated_at = iso_now()
    date_label = end_date or generated_at[:10]

    meta = {
        "schema_version": 1,
        "generated_at": generated_at,
        "set": {
            "code": code,
            "name": scry_set.get("name"),
            "slug": scry_set.get("name", code).lower().replace(" ", "-").replace(":", ""),
            "released_at": scry_set.get("released_at"),
            "scryfall_uri": scry_set.get("scryfall_uri"),
            "card_count_scryfall": scry_set.get("card_count"),
            "unique_cards_fetched": len(scry_cards),
        },
        "format": fmt,
        "window": {
            "start_date": start_date,
            "end_date": end_date,
            "note": (
                "Omitting start/end uses 17Lands default window for the expansion."
                if not start_date and not end_date
                else "Explicit date window passed to 17Lands."
            ),
        },
        "baseline": {
            "win_rate": baseline,
            "wins": baseline_wins,
            "games": baseline_games,
            "explanation": (
                "17Lands users win more than 50%; compare cards and pairs to this "
                "baseline, not coin-flip. A card at baseline is average."
            ),
        },
        "grading": {
            "metric_primary": "ever_drawn_win_rate",
            "metric_fallback": "win_rate",
            "metric_label": "GIH win rate when published; else deck win rate",
            "min_games": MIN_GAMES_FOR_RATE,
            "tiers": {
                "S": ">= baseline + 3.5pp",
                "A": ">= baseline + 1.5pp",
                "B": ">= baseline - 0.5pp",
                "C": "< baseline - 0.5pp",
                "unrated": f"< {MIN_GAMES_FOR_RATE} games on the chosen metric, or null rate",
            },
        },
        "sources": {
            "scryfall": {
                "set_api": f"https://api.scryfall.com/sets/{code.lower()}",
                "cards_query": f"e:{code.lower()} unique:cards",
                "docs": "https://scryfall.com/docs/api",
            },
            "seventeenlands": {
                "card_ratings": "https://www.17lands.com/card_ratings/data",
                "color_ratings": "https://www.17lands.com/color_ratings/data",
                "site": "https://www.17lands.com/",
                "attribution": "Win-rate data © 17Lands. Not affiliated with 17Lands.",
            },
        },
        "counts": {
            "cards": len(merged),
            "graded": len(graded),
            "provisional_or_unrated": sum(1 for c in merged if c.get("provisional")),
        },
        "draft_support": DRAFT_SUPPORT_STUB,
        "as_of_label": date_label,
    }

    summary = {
        "generated_at": generated_at,
        "set_code": code,
        "format": fmt,
        "baseline_win_rate": baseline,
        "baseline_games": baseline_games,
        "color_pairs": pair_rows(colors),
        "top_commons_uncommons_by_color": top_by_color(merged, {"common", "uncommon"}),
        "top_overall_cu": [
            {
                "name": c["name"],
                "colors": c.get("colors"),
                "rarity": c.get("rarity"),
                "tier": c["tier"],
                "win_rate": (c.get("ratings") or {}).get("grade_win_rate"),
                "games": (c.get("ratings") or {}).get("grade_games"),
                "metric": (c.get("ratings") or {}).get("grade_metric"),
                "ever_drawn_win_rate": (c.get("ratings") or {}).get("ever_drawn_win_rate"),
                "ever_drawn_game_count": (c.get("ratings") or {}).get("ever_drawn_game_count"),
                "scryfall_uri": c.get("scryfall_uri"),
                "image_small": c.get("image_small"),
                "image_normal": c.get("image_normal"),
                "image_art_crop": c.get("image_art_crop"),
            }
            for c in graded
            if c.get("rarity") in ("common", "uncommon")
        ][:25],
        "tier_lists": {
            t: [
                {
                    "name": c["name"],
                    "colors": c.get("colors"),
                    "rarity": c.get("rarity"),
                    "win_rate": (c.get("ratings") or {}).get("grade_win_rate"),
                    "games": (c.get("ratings") or {}).get("grade_games"),
                    "metric": (c.get("ratings") or {}).get("grade_metric"),
                    "scryfall_uri": c.get("scryfall_uri"),
                }
                for c in graded
                if c["tier"] == t and c.get("rarity") in ("common", "uncommon", "rare")
            ][:40]
            for t in ("S", "A", "B", "C")
        },
    }

    return {
        "meta": meta,
        "cards": merged,
        "color_ratings_raw": colors,
        "summary": summary,
    }


def write_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(obj, indent=2, sort_keys=False, ensure_ascii=False) + "\n"
    path.write_text(text, encoding="utf-8")


def load_limited_archives() -> dict[str, Any]:
    if not LIMITED_ARCHIVES_PATH.exists():
        return {
            "schema": "mtg-guides.limited-archives.v1",
            "notes": (
                "Frozen Limited set guides. Weekly refresh must never rewrite these "
                "guide folders or their data_dir."
            ),
            "archives": [],
        }
    return json.loads(LIMITED_ARCHIVES_PATH.read_text(encoding="utf-8"))


def archived_codes() -> set[str]:
    return {
        str(row.get("set_code") or "").upper()
        for row in (load_limited_archives().get("archives") or [])
        if row.get("set_code")
    }


def archived_data_dirs() -> set[str]:
    return {
        str(row.get("data_dir") or "")
        for row in (load_limited_archives().get("archives") or [])
        if row.get("data_dir")
    }


def load_current_set_pointer() -> dict[str, Any] | None:
    if not CURRENT_SET_PATH.exists():
        return None
    return json.loads(CURRENT_SET_PATH.read_text(encoding="utf-8"))


def freeze_outgoing_set(outgoing: dict[str, Any], *, freeze_date: str) -> None:
    """Snapshot the outgoing Limited guide into the archives registry (folders stay put)."""
    code = str(outgoing.get("set_code") or "").upper()
    if not code:
        return
    payload = load_limited_archives()
    archives = payload.setdefault("archives", [])
    if any(str(row.get("set_code") or "").upper() == code for row in archives):
        return
    slug = outgoing.get("guide_slug") or outgoing.get("data_dir") or code.lower()
    archives.append(
        {
            "set_code": code,
            "data_dir": outgoing.get("data_dir"),
            "guide_slug": slug,
            "title": outgoing.get("set_name") or code,
            "freeze_date": freeze_date,
            "href": f"./{slug}/",
        }
    )
    write_json(LIMITED_ARCHIVES_PATH, payload)
    guide_dir = DOCS_ROOT / str(slug)
    if guide_dir.is_dir():
        print(
            f"froze Limited archive {code} → {guide_dir.relative_to(ROOT)} "
            f"(freeze_date {freeze_date})",
            file=sys.stderr,
        )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--set", required=True, help="Set code, e.g. TRK or FRA")
    parser.add_argument(
        "--format",
        default="PremierDraft",
        help="17Lands format / event_type (default: PremierDraft)",
    )
    parser.add_argument("--start-date", default=None, help="YYYY-MM-DD inclusive")
    parser.add_argument("--end-date", default=None, help="YYYY-MM-DD inclusive")
    parser.add_argument(
        "--out-dir",
        default=None,
        help="Override output directory (default: docs/data/<set>)",
    )
    args = parser.parse_args(argv)

    code = args.set.upper()
    out_dir = Path(args.out_dir) if args.out_dir else DATA_ROOT / code.lower()

    if code in archived_codes() or out_dir.name in archived_data_dirs():
        print(
            f"error: {code} is a frozen Limited archive. "
            "Weekly refresh must not rewrite archived set data or guide folders. "
            "See docs/data/limited-archives.json.",
            file=sys.stderr,
        )
        return 2

    current = load_current_set_pointer()
    rotating = bool(current and str(current.get("set_code") or "").upper() not in ("", code))

    print(f"Refreshing {code} ({args.format}) → {out_dir}", file=sys.stderr)
    payload = build_payload(
        set_code=code,
        fmt=args.format,
        start_date=args.start_date,
        end_date=args.end_date,
    )

    meta = payload["meta"]
    set_info = meta.get("set") or {}
    freeze_date = meta.get("as_of_label") or (meta.get("generated_at") or "")[:10]

    # New Premier Draft set: freeze the outgoing guide in place, then point current at the new set.
    if rotating and current:
        freeze_outgoing_set(current, freeze_date=freeze_date or iso_now()[:10])

    write_json(out_dir / "meta.json", payload["meta"])
    write_json(out_dir / "cards.json", {"meta": payload["meta"], "cards": payload["cards"]})
    write_json(out_dir / "summary.json", {"meta": payload["meta"], **payload["summary"]})
    write_json(
        out_dir / "color_ratings.json",
        {"meta": payload["meta"], "rows": payload["color_ratings_raw"]},
    )

    # Lightweight card map for Scryfall hover wiring in guides.
    cardmap = {
        c["name"]: {
            "uri": c.get("scryfall_uri"),
            "small": c.get("image_small"),
            "normal": c.get("image_normal"),
            "art_crop": c.get("image_art_crop"),
            "tier": c.get("tier"),
            "provisional": c.get("provisional"),
            "gih": (c.get("ratings") or {}).get("ever_drawn_win_rate") if c.get("ratings") else None,
            "gih_n": (c.get("ratings") or {}).get("ever_drawn_game_count") if c.get("ratings") else None,
        }
        for c in payload["cards"]
        if c.get("name")
    }
    write_json(out_dir / "cardmap.json", cardmap)

    # Pointer for homepage hero + current-guide links (rebuild home after refresh).
    write_json(
        CURRENT_SET_PATH,
        {
            "set_code": code,
            "data_dir": out_dir.name,
            "set_name": set_info.get("name") or code,
            "guide_slug": set_info.get("slug") or out_dir.name,
            "guide_href": f"./{set_info.get('slug') or out_dir.name}/",
            "generated_at": meta.get("generated_at"),
            "as_of_label": meta.get("as_of_label"),
        },
    )

    print(
        json.dumps(
            {
                "ok": True,
                "set": code,
                "generated_at": meta["generated_at"],
                "cards": meta["counts"]["cards"],
                "graded": meta["counts"]["graded"],
                "baseline_win_rate": round(meta["baseline"]["win_rate"], 4),
                "baseline_games": meta["baseline"]["games"],
                "out_dir": str(out_dir.relative_to(ROOT)),
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:  # noqa: BLE001
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
