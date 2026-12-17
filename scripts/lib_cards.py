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
    art = meta.get("art_crop") or ""
    text = html.escape(label or name)
    return (
        f'<a class="c" href="{html.escape(uri)}" target="_blank" rel="noopener" '
        f'data-cname="{html.escape(name)}" data-small="{html.escape(small)}" '
        f'data-normal="{html.escape(normal)}" data-art="{html.escape(art)}">{text}</a>'
    )


def card_face(
    cardmap: dict,
    name: str,
    *,
    size: str = "normal",
    label: str | None = None,
    extra_class: str = "",
) -> str:
    """Full card face (normal) or art_crop for heroes — never crop normal faces in CSS."""
    meta = cardmap.get(name) or {}
    uri = meta.get("uri") or f"https://scryfall.com/search?q={html.escape(name)}"
    if size == "art_crop":
        src = meta.get("art_crop") or meta.get("normal") or meta.get("small") or ""
    else:
        src = meta.get("normal") or meta.get("small") or ""
    alt = html.escape(label or name)
    cls = ("card-face " + extra_class).strip()
    return (
        f'<a class="{cls}" href="{html.escape(uri)}" target="_blank" rel="noopener" '
        f'data-cname="{html.escape(name)}" data-normal="{html.escape(meta.get("normal") or "")}" '
        f'title="{alt}">'
        f'<img src="{html.escape(src)}" alt="{alt}" loading="lazy" decoding="async" width="488" height="680"/>'
        f"<span>{alt}</span></a>"
    )


def card_fan(cardmap: dict, names: list[str], *, extra_class: str = "card-fan") -> str:
    parts = [card_face(cardmap, n, extra_class="fan-card") for n in names if n in cardmap or True]
    return f'<div class="{extra_class}">{"".join(parts)}</div>'
