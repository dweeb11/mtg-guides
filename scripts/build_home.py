#!/usr/bin/env python3
"""Build docs/index.html as the site notebook homepage."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from lib_notebook import (  # noqa: E402
    lede,
    notebook_close,
    notebook_head,
    notebook_open,
    page_tools,
    photo_clip,
)

OUT = ROOT / "docs" / "index.html"
DATA = ROOT / "docs" / "data"
CURRENT_SET = DATA / "current-set.json"

# Owner copy: plain, factual, never personalized.
HOME_H1 = "Weekly Magic Arena Guides"
HOME_STAND = (
    "A Limited set tutor and weekly Standard BO1 offbeat spotlight, "
    "researched from public sources, graded on 17Lands data, with real Scryfall card images."
)


def load_current_set() -> dict:
    """Active Limited set pointer (written by refresh_data / ensure_current_set)."""
    if CURRENT_SET.exists():
        return json.loads(CURRENT_SET.read_text(encoding="utf-8"))
    # Bootstrap from trk if pointer missing (first run / older checkouts).
    meta_path = DATA / "trk" / "meta.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    set_info = meta.get("set") or {}
    pointer = {
        "set_code": set_info.get("code") or "TRK",
        "data_dir": "trk",
        "set_name": set_info.get("name") or "Star Trek",
        "guide_href": f"./{set_info.get('slug') or 'star-trek'}/",
        "guide_slug": set_info.get("slug") or "star-trek",
    }
    CURRENT_SET.write_text(json.dumps(pointer, indent=2) + "\n", encoding="utf-8")
    return pointer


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


def build() -> str:
    current = load_current_set()
    data_dir = DATA / current["data_dir"]
    cards_payload = json.loads((data_dir / "cards.json").read_text(encoding="utf-8"))
    cardmap = json.loads((data_dir / "cardmap.json").read_text(encoding="utf-8"))
    meta = cards_payload.get("meta") or json.loads((data_dir / "meta.json").read_text(encoding="utf-8"))
    cards = cards_payload.get("cards") or []
    hero_name, hero_art, _hero_uri = pick_hero(cards, cardmap)

    set_name = current.get("set_name") or (meta.get("set") or {}).get("name") or current["set_code"]
    as_of = meta.get("as_of_label") or (meta.get("generated_at") or "")[:10]
    guide_href = current.get("guide_href") or "./star-trek/"
    offbeat_href = "./standard-bo1-offbeat/2026-12-17/"

    nav = f"""
          <a class="tool" href="{guide_href}">{set_name}</a>
          <a class="tool" href="{offbeat_href}">Offbeat</a>
"""
    return (
        notebook_head(
            title="mtg-guides",
            description="Weekly Magic Arena guides: Limited set tutor and Standard BO1 offbeat spotlight.",
            depth=0,
            storage_key="mtg-home",
        )
        + notebook_open()
        + page_tools(brand_href="./", brand_html='mtg · <span>guides</span>', nav_html=nav)
        + photo_clip(
            src=hero_art,
            alt=f"Art from {hero_name}",
            caption=f"taped-in art_crop · {hero_name} · {set_name} · Scryfall",
        )
        + lede(
            title=HOME_H1,
            stand=HOME_STAND,
            meta=f"Current Limited set · {set_name} · data {as_of}",
        )
        + f"""
      <section class="sheet" id="now">
        <h2>Open now</h2>
        <p class="deck">Current set guide and this week’s offbeat spotlight.</p>
        <div class="home-links">
          <a class="home-link" href="{guide_href}">
            <span class="kicker">Limited · current</span>
            <strong>{set_name} · Draft &amp; Sealed</strong>
            <span class="desc">Archetypes, sleeved keepers, and a cheat sheet graded from 17Lands.</span>
          </a>
          <a class="home-link" href="{offbeat_href}">
            <span class="kicker">Standard BO1 · week of Dec 17</span>
            <strong>Off the beaten path</strong>
            <span class="desc">Abzan Superfriends · Temur Kona · Azorius Theorist — Arena lists included.</span>
          </a>
        </div>
      </section>

      <section class="sheet" id="archives">
        <h2>Archives</h2>
        <p class="deck">Older set tutors and Standard snapshots, same notebook.</p>
        <ul class="archive-list">
          <li><a href="./fracture/">Reality Fracture</a> · Limited archive · Oct 7, 2026</li>
          <li><a href="./hobbit/">The Hobbit</a> · Limited archive · Aug 12, 2026</li>
          <li><a href="./standard-bo1-2026-10-07/">Standard BO1 · Oct 7, 2026</a></li>
          <li><a href="./standard-bo1-2026-08-13/">Standard BO1 · Aug 13, 2026</a></li>
          <li><a href="./standard-bo1-offbeat/">Offbeat edition index</a></li>
        </ul>
      </section>

      <section class="sheet" id="how">
        <h2>How a guide is built</h2>
        <p class="deck prose-block">Refresh public data → research Wizards + community sources → grade with 17Lands → write the notebook → validate Standard lists. The recipe lives in <a href="https://github.com/dweeb11/mtg-guides/blob/main/skills/mtg-guide/SKILL.md">skills/mtg-guide/SKILL.md</a>.</p>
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
