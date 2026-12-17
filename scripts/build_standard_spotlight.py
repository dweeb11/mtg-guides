#!/usr/bin/env python3
"""Build weekly Standard BO1 offbeat spotlight as the site notebook."""

from __future__ import annotations

import html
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

EDITION = "2026-12-17"
DATA = ROOT / "docs" / "data" / "standard" / EDITION
OUT_DIR = ROOT / "docs" / "standard-bo1-offbeat" / EDITION
INDEX_OUT = ROOT / "docs" / "standard-bo1-offbeat" / "index.html"
CM = json.loads((DATA / "cardmap.json").read_text(encoding="utf-8"))

SPOT_HERO = "Ajani Resolute"
SPOT_ART = (CM.get(SPOT_HERO) or {}).get("art_crop") or ""


def load(name: str) -> str:
    return (DATA / name).read_text(encoding="utf-8").strip() + "\n"


def sleeved(name: str) -> str:
    meta = CM.get(name) or {}
    uri = meta.get("uri") or "#"
    normal = meta.get("normal") or meta.get("small") or ""
    text = html.escape(name)
    return (
        f'<a class="sleeved card-tilt" href="{html.escape(uri)}" target="_blank" rel="noopener" '
        f'data-cname="{text}" data-normal="{html.escape(normal)}" title="{text}">'
        f'<img src="{html.escape(normal)}" alt="{text}" loading="lazy" decoding="async" width="244" height="340"/>'
        f'<span class="cap">{text}</span></a>'
    )


def sleeve_cluster(names: list[str]) -> str:
    return '<div class="sleeve-cluster">' + "".join(sleeved(n) for n in names) + "</div>"


DECKS = [
    {
        "slug": "abzan-superfriends",
        "title": "Abzan Lifegain Superfriends",
        "colors": "WBG",
        "why": "Creatureless planeswalker pile that loops loyalty into life.",
        "plan": "Stall → grow walkers → tokens / ultimates.",
        "evidence": (
            '<a href="https://www.youtube.com/watch?v=FOyyAtjdDmY" target="_blank" rel="noopener">Adriano</a> · '
            '<a href="https://www.youtube.com/watch?v=VwUAyYGHi7U" target="_blank" rel="noopener">PowrDragn</a>'
        ),
        "keys": [
            "Way of the Mentor",
            "Way of the Paradox",
            "Ajani Resolute",
            "United Battlefront",
            "Pinnacle Starcage",
        ],
        "file": "abzan-superfriends.txt",
        "note": "odd control that scoops people",
    },
    {
        "slug": "temur-kona",
        "title": "Temur Kona Omniscience",
        "colors": "URG",
        "why": "Kona cheats Omniscience into play — unfair, and it posts finishes.",
        "plan": "Kona → Omniscience → free spells.",
        "evidence": (
            '<a href="https://magicmeta.net/formats/standard/archetypes/temur-kona/decks/mindartis-2026-12-03-2" '
            'target="_blank" rel="noopener">Mindartis 6–2</a>'
        ),
        "keys": ["Kona, Rescue Beastie", "Omniscience", "Formidable Speaker", "Stock Up"],
        "file": "temur-kona.txt",
        "note": "Challenge-proven combo",
    },
    {
        "slug": "azorius-theorist",
        "title": "Azorius Theorist Control",
        "colors": "WU",
        "why": "Jace-theoretic control — Countersculpt and The Theorist, not white aggro.",
        "plan": "Cheap answers → Theorist value → wraths.",
        "evidence": (
            '<a href="https://aetherhub.com/Metagame/Standard-BO1/Deck/azorius-1442485/" '
            'target="_blank" rel="noopener">AetherHub</a>'
        ),
        "keys": [
            "The Theorist, Jace Beleren",
            "Countersculpt",
            "Jace's Machinations",
            "No More Lies",
            "Day of Judgment",
        ],
        "file": "azorius-theorist.txt",
        "note": "quirky control lane",
    },
]


def deck_block(d: dict) -> str:
    deck = html.escape(load(d["file"]))
    keys = "".join(f"<li>{html.escape(k)}</li>" for k in d["keys"])
    return f"""
<article class="deck-cine reveal" id="{d["slug"]}" data-search="{html.escape(d["title"].lower())}">
  <h3>{html.escape(d["title"])}</h3>
  <p class="why"><strong>{html.escape(d["colors"])}</strong> · {html.escape(d["why"])} · {d["evidence"]}</p>
  <p class="note note-pin">{html.escape(d["note"])}</p>
  {sleeve_cluster(d["keys"])}
  <div class="deck-cols">
    <div>
      <p style="color:var(--mute);margin:0 0 8px">{html.escape(d["plan"])}</p>
      <ul style="color:var(--mute)">{keys}</ul>
    </div>
    <div class="decklist-box">
      <pre data-deck>{deck}</pre>
      <button type="button" class="copy-btn" onclick="copyDeck(this)">Copy for Arena</button>
    </div>
  </div>
</article>
"""


def build_edition() -> str:
    decks = "\n".join(deck_block(d) for d in DECKS)
    nav = f"""
          <a class="tool" href="../">Editions</a>
          <a class="tool" href="#abzan-superfriends">WBG</a>
          <a class="tool" href="#temur-kona">URG</a>
          <a class="tool" href="#azorius-theorist">WU</a>
          <a class="tool" href="../../star-trek/">Star Trek</a>
"""
    return (
        notebook_head(
            title=f"Standard BO1 Offbeat — {EDITION} | mtg-guides",
            description="Standard BO1 offbeat spotlight as a player's notebook.",
            depth=2,
            storage_key=f"std-offbeat-edition-{EDITION.replace('-', '')}",
            cardmap=f"../../data/standard/{EDITION}/cardmap.json",
        )
        + notebook_open()
        + page_tools(brand_href="../../", brand_html='BO1 · <span>notebook</span>', nav_html=nav)
        + photo_clip(
            src=SPOT_ART,
            alt=SPOT_HERO,
            caption=f"art_crop · {SPOT_HERO} · week of Dec 17, 2026",
        )
        + lede(
            title="Off the beaten path",
            stand="Three off-meta decks that still hold up in Best-of-One. Sleeved keepers with scribbled why-notes.",
            meta="Week of Dec 17, 2026 · Arena import lists · Scryfall-validated",
        )
        + decks
        + """
      <section class="sheet sources" id="sources">
        <h2>Sources</h2>
        <ul>
          <li>Adriano MTG — Abzan Lifegain Superfriends (Dec 9, 2026)</li>
          <li>PowrDragn — Abzan Superfriends (Dec 15, 2026)</li>
          <li>MtGDvd — Naya Superfriends 5–1 (Dec 16, 2026)</li>
          <li>Mindartis — Temur Kona 6–2, Standard Challenge 16 (Dec 3, 2026)</li>
          <li>AetherHub — Azorius BO1 metagame sample</li>
          <li>Scryfall — Standard legality checks</li>
        </ul>
      </section>
"""
        + notebook_close(depth=2)
    )


def build_index() -> str:
    nav = """
          <a class="tool" href="./2026-12-17/">Current</a>
          <a class="tool" href="../star-trek/">Star Trek</a>
"""
    return (
        notebook_head(
            title="Standard BO1 Offbeat — editions | mtg-guides",
            description="Weekly Standard Best-of-One offbeat spotlight editions.",
            depth=1,
            storage_key="std-offbeat-index",
        )
        + notebook_open()
        + page_tools(brand_href="../", brand_html='BO1 · <span>editions</span>', nav_html=nav)
        + lede(
            title="Off-meta Standard, on purpose",
            stand="A rotating spotlight of competitive-enough oddballs for Arena Best-of-One — with Arena import lists and sources.",
        )
        + f"""
      <section class="sheet">
        <h2>Editions</h2>
        <ul class="archive-list">
          <li><a href="./{EDITION}/">Dec 17, 2026 — current</a> · Abzan Superfriends · Temur Kona · Azorius Theorist</li>
        </ul>
      </section>
"""
        + notebook_close(depth=1)
    )


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    edition = build_edition()
    index = build_index()
    (OUT_DIR / "index.html").write_text(edition, encoding="utf-8")
    INDEX_OUT.write_text(index, encoding="utf-8")
    print(f"wrote {OUT_DIR.relative_to(ROOT)}/index.html ({(OUT_DIR / 'index.html').stat().st_size} bytes)")
    print(f"wrote {INDEX_OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
