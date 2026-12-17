#!/usr/bin/env python3
"""Validate an Arena-import decklist: card count + Standard legality via Scryfall."""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

USER_AGENT = "mtg-guides/1.0 (https://github.com/dweeb11/mtg-guides; fan project)"
LINE_RE = re.compile(r"^(\d+)\s+(.+?)(?:\s+\([A-Z0-9]+\).*)?$")


def parse_arena(text: str) -> list[tuple[int, str]]:
    cards: list[tuple[int, str]] = []
    in_deck = False
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.lower() in ("deck", "maindeck", "main deck"):
            in_deck = True
            continue
        if line.lower() in ("sideboard", "side board"):
            break
        if not in_deck and LINE_RE.match(line):
            in_deck = True
        if not in_deck:
            continue
        m = LINE_RE.match(line)
        if not m:
            raise ValueError(f"Unparseable line: {line}")
        cards.append((int(m.group(1)), m.group(2).strip()))
    return cards


def scryfall_named(name: str) -> dict:
    for key in ("exact", "fuzzy"):
        url = f"https://api.scryfall.com/cards/named?{key}={urllib.parse.quote(name)}"
        req = urllib.request.Request(
            url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"}
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            if exc.code == 404 and key == "exact":
                continue
            raise
        finally:
            time.sleep(0.11)
    raise RuntimeError(f"Card not found: {name}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("path", type=Path, help="Arena decklist text file")
    ap.add_argument("--format", default="standard", help="Scryfall legality key")
    ap.add_argument("--min-cards", type=int, default=60)
    args = ap.parse_args()
    text = args.path.read_text(encoding="utf-8")
    cards = parse_arena(text)
    total = sum(n for n, _ in cards)
    issues: list[str] = []
    if total < args.min_cards:
        issues.append(f"count {total} < {args.min_cards}")
    if total > args.min_cards and args.min_cards == 60:
        issues.append(f"count {total} > 60 (trim extras)")

    results = []
    for n, name in cards:
        card = scryfall_named(name)
        leg = card.get("legalities", {}).get(args.format)
        ok = leg == "legal"
        results.append(
            {
                "qty": n,
                "query": name,
                "resolved": card.get("name"),
                "set": card.get("set"),
                "legality": leg,
                "ok": ok,
            }
        )
        if not ok:
            issues.append(f"{name} → {card.get('name')} legality={leg}")
        print(f"{'OK' if ok else 'BAD':3} {n} {card.get('name')} [{str(card.get('set')).upper()}] {leg}")

    print(json.dumps({"total": total, "unique": len(cards), "ok": not issues, "issues": issues}, indent=2))
    return 0 if not issues else 1


if __name__ == "__main__":
    raise SystemExit(main())
