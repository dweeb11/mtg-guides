#!/usr/bin/env python3
"""Build docs/index.html as the site notebook homepage."""

from __future__ import annotations

import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from lib_notebook import (  # noqa: E402
    active_limited_sets,
    format_long_date,
    last_updated_label,
    latest_offbeat_edition,
    latest_offbeat_href,
    lede,
    load_current_set,
    load_limited_archives,
    notebook_close,
    notebook_head,
    notebook_open,
    page_tools,
    photo_clip,
    site_nav_links,
)

OUT = ROOT / "docs" / "index.html"
DATA = ROOT / "docs" / "data"

# Owner copy: plain, factual, never personalized.
HOME_H1 = "Weekly Magic Arena Guides"
HOME_STAND = (
    "A Limited set tutor and weekly Standard BO1 off-meta spotlight, "
    "researched from public sources, graded on 17Lands data, with real Scryfall card images."
)


def pick_hero(cards: list[dict], cardmap: dict) -> tuple[str, str, str]:
    """Choose a taped-in art_crop from current set data (no hardcoded card names)."""

    def art_for(card: dict) -> str:
        name = card.get("name") or ""
        return (
            card.get("image_art_crop")
            or (cardmap.get(name) or {}).get("art_crop")
            or ""
        )

    ranked: list[tuple[int, str, str, str]] = []
    for card in cards:
        name = card.get("name") or ""
        art = art_for(card)
        if not name or not art:
            continue
        type_line = (card.get("type_line") or "").lower()
        rarity = (card.get("rarity") or "").lower()
        score = 0
        if rarity == "mythic":
            score += 40
        elif rarity == "rare":
            score += 20
        elif rarity == "uncommon":
            score += 5
        if "legendary" in type_line:
            score += 15
        if "creature" in type_line:
            score += 5
        tier = card.get("tier") or ""
        if tier in ("S", "A"):
            score += 3
        uri = card.get("scryfall_uri") or (cardmap.get(name) or {}).get("uri") or ""
        ranked.append((score, name, art, uri))

    if not ranked:
        for name, meta in cardmap.items():
            art = meta.get("art_crop") or ""
            if art:
                return name, art, meta.get("uri") or ""
        raise SystemExit("no art_crop available for homepage hero")

    ranked.sort(key=lambda row: (-row[0], row[1]))
    _score, name, art, uri = ranked[0]
    return name, art, uri


def load_set_payload(data_dir: str) -> tuple[dict, list[dict], dict]:
    """Return (meta, cards, cardmap) for a data_dir under docs/data/."""
    path = DATA / data_dir
    cards_payload = json.loads((path / "cards.json").read_text(encoding="utf-8"))
    cardmap = json.loads((path / "cardmap.json").read_text(encoding="utf-8"))
    meta = cards_payload.get("meta") or json.loads((path / "meta.json").read_text(encoding="utf-8"))
    cards = cards_payload.get("cards") or []
    return meta, cards, cardmap


def limited_home_links(current: dict, depth: int = 0) -> str:
    """One or two Limited home-link tiles (single-active or dual-active)."""
    rows = active_limited_sets()
    dual = bool(current.get("dual_active")) and len(rows) >= 2
    blocks: list[str] = []
    for row in rows:
        slug = row.get("guide_slug") or "star-trek"
        href = f"./{slug}/" if depth == 0 else f"{'../' * depth}{slug}/"
        name = html.escape(str(row.get("set_name") or row.get("set_code") or "Limited"))
        role = row.get("role") or "primary"
        if dual and role == "primary":
            kicker = "Limited · incoming (default)"
            desc = (
                "New set tutor for Draft and Sealed. Default Limited landing while "
                "spoilers finish and Arena launches."
            )
        elif dual and role == "outgoing":
            kicker = "Limited · still on Arena"
            desc = (
                "Outgoing set remains active until the new Premier Draft launches. "
                "Draft and Sealed strategy with 17Lands grades."
            )
        else:
            kicker = "Limited · current"
            desc = (
                "Draft and Sealed strategy, color-pair chart, and a cheat sheet "
                "graded from 17Lands."
            )
        blocks.append(
            f"""          <a class="home-link" href="{html.escape(href)}">
            <span class="kicker">{html.escape(kicker)}</span>
            <strong>{name} · Draft &amp; Sealed</strong>
            <span class="desc">{html.escape(desc)}</span>
          </a>"""
        )
    return "\n".join(blocks)


def build() -> str:
    current = load_current_set()
    data_dir = str(current.get("data_dir") or "trk")
    meta, cards, cardmap = load_set_payload(data_dir)
    # If the primary (incoming) set has no art yet, fall back to outgoing for the hero.
    try:
        hero_name, hero_art, _hero_uri = pick_hero(cards, cardmap)
        set_name_for_hero = current.get("set_name") or (meta.get("set") or {}).get("name") or current["set_code"]
    except SystemExit:
        outgoing = current.get("outgoing_set") if current.get("dual_active") else None
        if isinstance(outgoing, dict) and outgoing.get("data_dir"):
            meta_out, cards_out, cardmap_out = load_set_payload(str(outgoing["data_dir"]))
            hero_name, hero_art, _hero_uri = pick_hero(cards_out, cardmap_out)
            set_name_for_hero = outgoing.get("set_name") or (meta_out.get("set") or {}).get("name") or outgoing.get("set_code")
        else:
            raise

    set_name = current.get("set_name") or (meta.get("set") or {}).get("name") or current["set_code"]
    as_of = meta.get("as_of_label") or (meta.get("generated_at") or "")[:10]
    offbeat_href = latest_offbeat_href(0)
    edition = latest_offbeat_edition() or as_of
    updated = last_updated_label()
    archive_items = "\n".join(
        (
            f'          <li><a href="{row.get("href") or ("./" + row.get("guide_slug", "") + "/")}">'
            f'{row.get("title") or row.get("set_code")}</a>'
            f' · frozen {format_long_date(row["freeze_date"]) if row.get("freeze_date") else "n/a"}</li>'
        )
        for row in load_limited_archives()
    )

    dual = bool(current.get("dual_active"))
    if dual:
        outgoing = current.get("outgoing_set") or {}
        meta_line = (
            f"Dual-active Limited · default {set_name} · "
            f"still on Arena {outgoing.get('set_name') or outgoing.get('set_code')} · "
            f"data {as_of}"
        )
        open_deck = "Incoming default set, outgoing Arena set, and this week’s Bo1 off-meta spotlight."
    else:
        meta_line = f"Current Limited set · {set_name} · data {as_of}"
        open_deck = "Current set guide and this week’s Bo1 off-meta spotlight."

    limited_links = limited_home_links(current, depth=0)

    return (
        notebook_head(
            title="mtg-guides",
            description="Weekly Magic Arena guides: Limited set tutor and Standard BO1 off-meta spotlight.",
            depth=0,
            storage_key="mtg-home",
        )
        + notebook_open()
        + page_tools(
            depth=0,
            nav_html=site_nav_links(depth=0),
        )
        + photo_clip(
            src=hero_art,
            alt=f"Art from {hero_name}",
            caption=f"taped-in art_crop · {hero_name} · {set_name_for_hero} · Scryfall",
        )
        + lede(
            title=HOME_H1,
            stand=HOME_STAND,
            meta=meta_line,
        )
        + f"""
      <section class="sheet" id="now">
        <h2>Open now</h2>
        <p class="deck">{open_deck}</p>
        <p class="updated"><em>{updated}</em></p>
        <div class="home-links">
{limited_links}
          <a class="home-link" href="{offbeat_href}">
            <span class="kicker">Standard BO1 · week of {edition}</span>
            <strong>Bo1 Off-Meta</strong>
            <span class="desc">Abzan Superfriends · Temur Kona · Azorius Theorist. Arena lists included.</span>
          </a>
        </div>
      </section>

      <section class="sheet" id="archives">
        <h2>Archives</h2>
        <p class="deck">Older set tutors, frozen at their last update before the next set.</p>
        <ul class="archive-list">
{archive_items}
        </ul>
      </section>
"""
        + notebook_close(depth=0)
    )


def main() -> None:
    text = build()
    OUT.write_text(text, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
