#!/usr/bin/env python3
"""Build Star Trek Limited hub + dedicated Draft and Sealed pages (notebook skin)."""

from __future__ import annotations

import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from lib_cards import card_anchor, load_cardmap  # noqa: E402
from lib_notebook import (  # noqa: E402
    dual_active_cross_link,
    lede,
    notebook_close,
    notebook_head,
    notebook_open,
    page_tools,
    photo_clip,
    site_nav_links,
)

OUT_HUB = ROOT / "docs" / "star-trek" / "index.html"
OUT_DRAFT = ROOT / "docs" / "star-trek" / "draft" / "index.html"
OUT_SEALED = ROOT / "docs" / "star-trek" / "sealed" / "index.html"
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
    ("mid aggro", "WU", "Spacecraft & Artificers", "Station big fliers and protect them.", "Hemmer, Fixing What Is Broken", "Constable Odo", "2-3 ships max"),
    ("mid aggro", "WG", "Doctors & Counters", "Stack +1/+1 counters and turn sideways.", "Phlox, Unorthodox Doctor", "The Doctor, EMH", "counters"),
    ("control", "UB", "Dilemma Control", "Modal spells plus dilemma payoffs (only when payoffs are real).", "Seven of Nine", "Lore, Positronic Provocateur", "don't force"),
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


def format_tabs(*, active: str, depth: int) -> str:
    """In-guide Draft / Sealed tabs (not site nav). depth: 1 hub, 2 draft/sealed."""
    if depth == 1:
        hrefs = {"hub": "./", "draft": "./draft/", "sealed": "./sealed/"}
    else:
        hrefs = {"hub": "../", "draft": "../draft/", "sealed": "../sealed/"}
    items = [
        ("hub", "Limited", hrefs["hub"]),
        ("draft", "Draft", hrefs["draft"]),
        ("sealed", "Sealed", hrefs["sealed"]),
    ]
    links = []
    for key, label, href in items:
        cls = "format-tab active" if key == active else "format-tab"
        aria = ' aria-current="page"' if key == active else ""
        links.append(
            f'<a class="{cls}" href="{html.escape(href)}"{aria}>{html.escape(label)}</a>'
        )
    return (
        '<nav class="format-tabs" aria-label="Limited format">'
        + "".join(links)
        + "</nav>"
    )


def sources_block() -> str:
    return f"""
      <section class="sheet sources" id="sources">
        <h2>Sources</h2>
        <ul>
          <li>Gavin Verhey: <a href="https://magic.wizards.com/en/news/feature/trekking-through-design" target="_blank" rel="noopener">Trekking Through Design</a> (Oct 23, 2026).</li>
          <li><a href="https://www.17lands.com/" target="_blank" rel="noopener">17Lands</a> public ratings · <a href="https://scryfall.com/sets/trk" target="_blank" rel="noopener">Scryfall TRK</a>.</li>
          <li>NerdSnack / MTG Arena Zone archetype guides (summarize + link).</li>
          <li>Community: <a href="https://www.reddit.com/r/lrcast/" target="_blank" rel="noopener">r/lrcast</a>, <a href="https://www.reddit.com/r/magicTCG/" target="_blank" rel="noopener">r/magicTCG</a>.</li>
        </ul>
        <p style="color:var(--mute);font-size:12px">Researched Dec 17, 2026 · data <span id="data-stamp">{GENERATED}</span></p>
      </section>
"""


def shared_data_attrs(depth: int) -> dict:
    prefix = "../" * depth
    return {
        "cardmap": f"{prefix}data/trk/cardmap.json",
        "summary": f"{prefix}data/trk/summary.json",
    }


def build_hub() -> str:
    data = shared_data_attrs(1)
    return (
        notebook_head(
            title="Star Trek Limited | Draft & Sealed | mtg-guides",
            description="Star Trek Limited strategies for draft and sealed based on research.",
            depth=1,
            storage_key="trk",
            cardmap=data["cardmap"],
            summary=data["summary"],
        )
        + notebook_open()
        + page_tools(
            depth=1,
            section="Limited",
            nav_html=site_nav_links(depth=1),
        )
        + photo_clip(
            src=HERO_ART,
            alt=f"Art from {HERO}",
            caption=f"taped-in art_crop · {HERO} · Scryfall",
        )
        + lede(
            title="Star Trek Limited",
            stand="Strategies for draft and sealed based on research.",
            meta=f"{GAMES:,} games · baseline {BASELINE:.1f}% · data {GENERATED} · Premier Draft through Feb 2, 2027",
        )
        + dual_active_cross_link(depth=1, current_slug="star-trek")
        + format_tabs(active="hub", depth=1)
        + f"""
      <section class="sheet" id="primer">
        <h2>Cheat sheet</h2>
        <p class="note note-pin">red is dominant here.</p>
        {cheat_hits()}
        <p class="arrow-note"><span class="arr">↘</span> Strong interactions</p>
        {sleeve_row(REMOVAL)}
        <p class="note note-pin">Planet duals earn their slot every time</p>
      </section>

      <section class="sheet" id="overview">
        <h2>Set read</h2>
        <p class="deck">Red pairs punish hesitation. Cap Spacecraft at 2-3. Planet duals fix and feed Strange New Worlds.</p>
        <p class="deck">For pick orders, signaling, and archetype pages, open <a href="./draft/">Draft</a>. For pool building, open <a href="./sealed/">Sealed</a>.</p>
      </section>

      <section class="sheet" id="pairs">
        <h2>Color pairs</h2>
        <p class="deck">Win rate vs. games played. Dashed line is the {BASELINE:.1f}% format baseline.</p>
        <div id="live-pair-wrs" class="pair-chart-host"></div>
      </section>

      <section class="sheet" id="cards">
        <h2>Top cards by color</h2>
        <p class="deck">Top cards by win rate. Tap a card to preview.</p>
        <div id="live-color-tops" data-gallery="gallery"></div>
      </section>

      <section class="sheet" id="traps">
        <h2>Pass list</h2>
        <p class="deck">Leave these for someone else.</p>
        {traps_html()}
      </section>
"""
        + sources_block()
        + notebook_close(depth=1)
    )


def build_draft() -> str:
    arches = "\n".join(arch_panel(*a) for a in ARCHETYPES)
    data = shared_data_attrs(2)
    return (
        notebook_head(
            title="Star Trek Draft | mtg-guides",
            description="Star Trek draft strategy: pick order, open lanes, signaling, and archetypes.",
            depth=2,
            storage_key="trk-draft",
            cardmap=data["cardmap"],
            summary=data["summary"],
        )
        + notebook_open()
        + page_tools(
            depth=2,
            section="Limited",
            nav_html=site_nav_links(depth=2),
        )
        + lede(
            title="Star Trek Draft",
            stand="Pick order, reading open lanes, and the archetype pages for Premier Draft.",
            meta=f"Shared rankings live on the <a href=\"../\">Limited hub</a> · data {GENERATED}",
        )
        + format_tabs(active="draft", depth=2)
        + f"""
      <section class="sheet" id="draft">
        <h2>Draft route</h2>
        <p class="deck">Bombs → removal → efficient threats → fixers → signposts.</p>
        <p class="note note-pin">cut the opposite lane hard in pack 2</p>
        <div class="cheat-punch">
          <div class="hit reveal">
            <h3>Pack 1</h3>
            <ul>
              <li>Take clean interaction over speculative synergy.</li>
              <li>Stay open; red is the default priority.</li>
              <li>Planet duals are always playable.</li>
            </ul>
          </div>
          <div class="hit reveal">
            <h3>Reading lanes</h3>
            <ul>
              <li>BR / BG / RG coming back means stay.</li>
              <li>If red dries up, pivot early rather than force.</li>
              <li>UB needs real dilemma payoffs, not filler modals.</li>
            </ul>
          </div>
          <div class="hit reveal">
            <h3>Signaling</h3>
            <ul>
              <li>Passing premium red tells the table your lane.</li>
              <li>Cut the opposite pair hard in pack 2.</li>
              <li>Do not station every ship; cap Spacecraft at 2-3.</li>
            </ul>
          </div>
        </div>
        <p class="deck">Card rankings and the color-pair chart stay on the <a href="../#pairs">Limited hub</a>.</p>
      </section>

      <section class="sheet" id="archetypes">
        <div class="section-head">
          <div>
            <h2>Archetypes</h2>
            <p class="deck">Two signature cards per pair. Rates vs {BASELINE:.1f}% baseline.</p>
          </div>
          <div class="arch-filters" role="group" aria-label="Filter archetypes">
            <span class="filter-label">Filter archetypes:</span>
            <div class="controls">
              <button type="button" class="tab active" data-arch="all" onclick="filtArch('all')">All</button>
              <button type="button" class="tab" data-arch="aggro" onclick="filtArch('aggro')">Aggro</button>
              <button type="button" class="tab" data-arch="mid" onclick="filtArch('mid')">Mid</button>
              <button type="button" class="tab" data-arch="control" onclick="filtArch('control')">Control</button>
            </div>
          </div>
        </div>
        <div class="search" style="margin:0 0 12px"><input id="q" placeholder="Find a pair…" autocomplete="off"/></div>
        <div class="arch-stack">{arches}</div>
      </section>
"""
        + sources_block()
        + notebook_close(depth=2)
    )


def build_sealed() -> str:
    data = shared_data_attrs(2)
    return (
        notebook_head(
            title="Star Trek Sealed | mtg-guides",
            description="Star Trek Sealed pool-building strategy: bombs, removal, fixing, and curve.",
            depth=2,
            storage_key="trk-sealed",
            cardmap=data["cardmap"],
            summary=data["summary"],
        )
        + notebook_open()
        + page_tools(
            depth=2,
            section="Limited",
            nav_html=site_nav_links(depth=2),
        )
        + lede(
            title="Star Trek Sealed",
            stand="Pool-building strategy for six-pack Sealed. Slower than Draft, still red-favored.",
            meta=f"Shared rankings live on the <a href=\"../\">Limited hub</a> · data {GENERATED}",
        )
        + format_tabs(active="sealed", depth=2)
        + f"""
      <section class="sheet" id="sealed">
        <h2>Pool building</h2>
        <p class="deck">Sealed is slower than Draft. You still prefer red pairs, but you build from the pool you open, not from signals.</p>
        <div class="cheat-punch">
          <div class="hit reveal">
            <h3>Evaluate the pool</h3>
            <ul>
              <li>Count bombs and clean removal first.</li>
              <li>Mark Planet duals; they fix and feed Strange New Worlds.</li>
              <li>Note Spacecraft density before you commit to ships.</li>
            </ul>
          </div>
          <div class="hit reveal">
            <h3>Pacing vs Draft</h3>
            <ul>
              <li>Games go longer; midrange value beats thin aggro more often.</li>
              <li>Curve still matters: avoid a top-heavy pile of five-drops.</li>
              <li>Splash only with real duals and single-pip payoffs.</li>
            </ul>
          </div>
          <div class="hit reveal">
            <h3>Spacecraft &amp; fixing</h3>
            <ul>
              <li>Cap Spacecraft at 2-3 playables.</li>
              <li>Planet duals earn their slot every time.</li>
              <li>Do not splash double-pips for a mediocre rare.</li>
            </ul>
          </div>
        </div>
      </section>

      <section class="sheet" id="checklist">
        <h2>Pool checks</h2>
        <p class="deck">Work through these before you lock the 40.</p>
        <div class="checklist">
          <label class="check"><input type="checkbox" data-key="s1"/> Removal and bombs counted (aim for enough answers to the bomb density you opened)</label>
          <label class="check"><input type="checkbox" data-key="s2"/> Manabase set (23/17, or 24/16 with cyclers / dual density)</label>
          <label class="check"><input type="checkbox" data-key="s3"/> Spacecraft capped at 2-3; rest cut for curve</label>
          <label class="check"><input type="checkbox" data-key="s4"/> Splashes need Planet duals and mostly single-pip cards</label>
          <label class="check"><input type="checkbox" data-key="s5"/> Curve checked: enough two- and three-drops for Sealed pace</label>
        </div>
        <p class="deck" style="margin-top:14px">Card rankings and the color-pair chart stay on the <a href="../#pairs">Limited hub</a>. Draft lane-reading does not apply here.</p>
      </section>
"""
        + sources_block()
        + notebook_close(depth=2)
    )


def main() -> None:
    OUT_HUB.parent.mkdir(parents=True, exist_ok=True)
    OUT_DRAFT.parent.mkdir(parents=True, exist_ok=True)
    OUT_SEALED.parent.mkdir(parents=True, exist_ok=True)
    hub = build_hub()
    draft = build_draft()
    sealed = build_sealed()
    OUT_HUB.write_text(hub, encoding="utf-8")
    OUT_DRAFT.write_text(draft, encoding="utf-8")
    OUT_SEALED.write_text(sealed, encoding="utf-8")
    print(f"wrote {OUT_HUB.relative_to(ROOT)} ({OUT_HUB.stat().st_size} bytes)")
    print(f"wrote {OUT_DRAFT.relative_to(ROOT)} ({OUT_DRAFT.stat().st_size} bytes)")
    print(f"wrote {OUT_SEALED.relative_to(ROOT)} ({OUT_SEALED.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
