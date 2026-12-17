#!/usr/bin/env python3
"""Build docs/star-trek/index.html as the site notebook (charcoal default, cool toggle)."""

from __future__ import annotations

import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from lib_cards import card_anchor, load_cardmap  # noqa: E402
from lib_notebook import (  # noqa: E402
    lede,
    notebook_close,
    notebook_head,
    notebook_open,
    page_tools,
    photo_clip,
    site_nav_links,
)

OUT = ROOT / "docs" / "star-trek" / "index.html"
SUMMARY = json.loads((ROOT / "docs" / "data" / "trk" / "summary.json").read_text())
META = SUMMARY["meta"]
CM = load_cardmap("trk")

GENERATED = META["generated_at"][:10]
BASELINE = META["baseline"]["win_rate"] * 100
GAMES = META["baseline"]["games"]
HERO = "Seven of Nine"
HERO_ART = (CM.get(HERO) or {}).get("art_crop") or ""

ARCHETYPES = [
    ("aggro mid", "BR", "Klingons & Dies", "Hasty tokens that attack, then die for value.", "L'Rell, Fierce Visionary", "The Duras Sisters", "keep BR open"),
    ("mid", "BG", "Archaeology Graveyard", "Value when cards leave the graveyard.", "Vash, Freelance Archaeologist", "Daniels, Temporal Agent", "graveyard keepers"),
    ("mid aggro", "RG", "Away Team Landfall", "Extra land drops into tokens and mana.", "Cleveland Booker, Empath", "Dal R'El, Augment Orphan", "lands matter"),
    ("aggro", "WR", "Command (8+ power)", "Go wide or grow, then cash attacks at 8 power.", "Kirk, Commanding Officer", "Worf, Honor-Bound Warrior", "hit 8"),
    ("mid", "UR", "Scientists & Spells", "Noncreature spells and Spacecraft trigger Scientists.", "Spock, Always Your Friend", "Gray and Adira, Forever Joined", "spell payoffs"),
    ("mid control", "UG", "Strange New Worlds", "Differently named lands scale your payoffs.", "The Traveler", "D'Vana Tendi, Optimistic Ensign", "name your lands"),
    ("mid", "WB", "Borg Artifacts", "Artifact creatures go wide; sacrifice for the Collective.", "Locutus, the One Who Speaks", "Zero, Incorporeal Sensate", "artifacts"),
    ("mid", "WU", "Spacecraft & Artificers", "Station big fliers and protect them.", "Hemmer, Fixing What Is Broken", "Constable Odo", "2–3 ships max"),
    ("mid aggro", "WG", "Doctors & Counters", "Stack +1/+1 counters and turn sideways.", "Phlox, Unorthodox Doctor", "The Doctor, EMH", "counters"),
    ("control", "UB", "Dilemma Control", "Modal spells plus dilemma payoffs — only when payoffs are real.", "Seven of Nine", "Lore, Positronic Provocateur", "don't force"),
]

REMOVAL = [
    "Khaaaaaaaaaaaannn!",
    "Transporter Malfunction",
    "Plasma Cascade",
    "Malfunctioning Holodeck",
    "He's Dead, Jim",
    "Common Goal",
    "Oberth-Class Starship",
    "Class-F Shuttlecraft",
]

TRAPS = [
    ("Spacecraft tax", "Oberth-Class Starship", "Two ships are a plan. Five ships are a museum."),
    ("Modal bait", "Seven of Nine", "UB loses when mediocre modals 'enable' dilemmas. The card must be good alone."),
    ("Hyped commons", "Malfunctioning Holodeck", "Holodeck / He's Dead, Jim get taken highly; Oberth often wins more."),
]


def C(name: str, label: str | None = None) -> str:
    return card_anchor(CM, name, label)


def wr(colors: str) -> str:
    for p in SUMMARY["color_pairs"]:
        if p["colors"] == colors or set(p["colors"]) == set(colors):
            return f'{p["win_rate"] * 100:.1f}% WR · {p["games"]:,} games'
    return ""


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


def sleeve_row(names: list[str]) -> str:
    return '<div class="sleeve-row">' + "".join(sleeved(n) for n in names) + "</div>"


def cheat_hits() -> str:
    return """
<div class="cheat-punch">
  <div class="hit reveal">
    <h3>Default plan</h3>
    <ol>
      <li>Prioritize <strong>red</strong>.</li>
      <li>Take clean interaction early.</li>
      <li>Stay open through pack 1.</li>
      <li>Play Planet duals.</li>
    </ol>
  </div>
  <div class="hit reveal">
    <h3>Prefer</h3>
    <ul>
      <li><strong>BR</strong> Klingons</li>
      <li><strong>BG</strong> / <strong>RG</strong> next</li>
      <li>RW when open</li>
    </ul>
  </div>
  <div class="hit reveal">
    <h3>Do not</h3>
    <ul>
      <li>Station every ship</li>
      <li>Force UB without payoffs</li>
      <li>Splash double-pips</li>
    </ul>
  </div>
</div>
"""


def arch_panel(tags: str, colors: str, title: str, plan: str, a: str, b: str, note: str) -> str:
    search = html.escape(f"{colors} {title}".lower())
    return f"""
<article class="arch-panel reveal" data-tags="{tags}" data-search="{search}">
  <div class="pops">{sleeved(a)}{sleeved(b)}</div>
  <div>
    <p class="note note-pin">{html.escape(note)}</p>
    <h3>{html.escape(title)}</h3>
    <p class="wr">{wr(colors)}</p>
    <p class="plan">{html.escape(plan)}</p>
    <p class="plan">Signposts: {C(a)} · {C(b)}</p>
  </div>
</article>"""


def traps_html() -> str:
    bits = []
    for title, card, body in TRAPS:
        bits.append(
            f'<div class="reveal" data-search="{html.escape(title.lower())}" '
            f'style="display:grid;gap:12px;grid-template-columns:minmax(96px,120px) 1fr;align-items:start;margin:0 0 16px">'
            f"{sleeved(card)}"
            f"<div>"
            f'<p class="arrow-note"><span class="arr">→</span> {html.escape(title)}</p>'
            f'<p class="plan" style="margin:0;color:var(--mute)">{html.escape(body)}</p>'
            f"</div></div>"
        )
    return "".join(bits)


def build() -> str:
    arches = "\n".join(arch_panel(*a) for a in ARCHETYPES)
    path_extra = """
          <button type="button" class="tab path-btn active" data-path="both">Both</button>
          <button type="button" class="tab path-btn" data-path="draft">Draft</button>
          <button type="button" class="tab path-btn" data-path="sealed">Sealed</button>
"""
    body = (
        notebook_head(
            title="Star Trek Limited — Draft & Sealed | mtg-guides",
            description="Star Trek Limited tutor as a player's notebook — sleeved cards on a dotted page.",
            depth=1,
            storage_key="trk",
            cardmap="../data/trk/cardmap.json",
            summary="../data/trk/summary.json",
        )
        + notebook_open()
        + page_tools(
            brand_href="../",
            brand_html='TRK · <span>notebook</span>',
            nav_html=site_nav_links(depth=1, extra_html=path_extra),
        )
        + photo_clip(
            src=HERO_ART,
            alt=f"Art from {HERO}",
            caption=f"taped-in art_crop · {HERO} · Scryfall",
        )
        + lede(
            title="Star Trek Limited notes",
            stand="What a strong player would scribble before sitting down — keepers sleeved on the page, arrows where it matters.",
            meta=f"{GAMES:,} games · baseline {BASELINE:.1f}% · data {GENERATED} · Premier Draft through Feb 2, 2027",
        )
        + f"""
      <section class="sheet" id="primer">
        <h2>Cheat sheet</h2>
        <p class="deck">Read once. Then draft.</p>
        <p class="note note-pin">red first — trust the lanes</p>
        {cheat_hits()}
        <p class="arrow-note"><span class="arr">↘</span> interaction I'd actually take</p>
        {sleeve_row(REMOVAL)}
        <p class="note note-pin">Planet duals earn their slot every time</p>
      </section>

      <section class="sheet" id="overview">
        <h2>Set read</h2>
        <p class="deck">Build-up Limited. Red pairs punish hesitation. Cap Spacecraft at 2–3. Planet duals fix and feed Strange New Worlds.</p>
      </section>

      <section class="sheet" id="archetypes">
        <h2>Archetype pages</h2>
        <p class="deck">Two signature keepers per pair. Rates vs {BASELINE:.1f}% baseline.</p>
        <div class="controls">
          <button type="button" class="tab active" data-arch="all" onclick="filtArch('all')">All</button>
          <button type="button" class="tab" data-arch="aggro" onclick="filtArch('aggro')">Aggro</button>
          <button type="button" class="tab" data-arch="mid" onclick="filtArch('mid')">Mid</button>
          <button type="button" class="tab" data-arch="control" onclick="filtArch('control')">Control</button>
          <div class="search"><input id="q" placeholder="Find a pair…" autocomplete="off"/></div>
        </div>
        <div class="arch-stack">{arches}</div>
        <div id="live-pair-wrs" style="margin-top:12px"></div>
      </section>

      <section class="sheet" id="cards">
        <h2>Commons by color</h2>
        <p class="deck">Live tops — tap a face to preview.</p>
        <div id="live-color-tops" data-gallery="gallery"></div>
      </section>

      <section class="sheet" id="draft" data-path="draft">
        <h2>Draft route</h2>
        <p class="deck">Bombs → removal → efficient threats → fixers → signposts.</p>
        <p class="note note-pin">cut the opposite lane hard in pack 2</p>
      </section>

      <section class="sheet" id="sealed" data-path="sealed">
        <h2>Sealed checklist</h2>
        <div class="checklist">
          <label class="check"><input type="checkbox" data-key="s1"/> Removal / bombs counted</label>
          <label class="check"><input type="checkbox" data-key="s2"/> 23/17 (or 24/16 with cyclers)</label>
          <label class="check"><input type="checkbox" data-key="s3"/> Ships capped at 2–3</label>
        </div>
      </section>

      <section class="sheet" id="traps">
        <h2>Pass list</h2>
        <p class="deck">Leave these for someone else's sleeve.</p>
        {traps_html()}
      </section>

      <section class="sheet sources" id="sources">
        <h2>Sources</h2>
        <ul>
          <li>Gavin Verhey — <a href="https://magic.wizards.com/en/news/feature/trekking-through-design" target="_blank" rel="noopener">Trekking Through Design</a> (Oct 23, 2026).</li>
          <li><a href="https://www.17lands.com/" target="_blank" rel="noopener">17Lands</a> public ratings · <a href="https://scryfall.com/sets/trk" target="_blank" rel="noopener">Scryfall TRK</a>.</li>
          <li>NerdSnack / MTG Arena Zone archetype guides (summarize + link).</li>
          <li>Community: <a href="https://www.reddit.com/r/lrcast/" target="_blank" rel="noopener">r/lrcast</a>, <a href="https://www.reddit.com/r/magicTCG/" target="_blank" rel="noopener">r/magicTCG</a>.</li>
        </ul>
        <p style="color:var(--mute);font-size:12px">Researched Dec 17, 2026 · data <span id="data-stamp">{GENERATED}</span></p>
      </section>
"""
        + notebook_close(depth=1)
    )
    return body


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    text = build()
    OUT.write_text(text, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
