"""Tiny helpers for embedding Scryfall card links from cardmap JSON."""

from __future__ import annotations

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_cardmap(set_code: str) -> dict:
    path = ROOT / "docs" / "data" / set_code.lower() / "cardmap.json"
    return json.loads(path.read_text(encoding="utf-8"))


def card_anchor(cardmap: dict, name: str, label: str | None = None) -> str:
    meta = cardmap.get(name) or {}
    uri = meta.get("uri") or f"https://scryfall.com/search?q={html.escape(name)}"
    small = meta.get("small") or ""
    normal = meta.get("normal") or ""
    text = html.escape(label or name)
    return (
        f'<a class="c" href="{html.escape(uri)}" target="_blank" rel="noopener" '
        f'data-cname="{html.escape(name)}" data-small="{html.escape(small)}" '
        f'data-normal="{html.escape(normal)}">{text}</a>'
    )
