#!/usr/bin/env python3
"""Build bold black set-launch styles D/E/F/G for TRK + BO1 spotlight."""

from __future__ import annotations

import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from lib_cards import card_anchor, card_face, card_fan, load_cardmap  # noqa: E402

SUMMARY = json.loads((ROOT / "docs" / "data" / "trk" / "summary.json").read_text())
META = SUMMARY["meta"]
CM = load_cardmap("trk")
STD_CM = json.loads((ROOT / "docs" / "data" / "standard" / "2026-12-17" / "cardmap.json").read_text())
EDITION = "2026-12-17"
GENERATED = META["generated_at"][:10]
BASELINE = META["baseline"]["win_rate"] * 100
GAMES = META["baseline"]["games"]

HERO = "Seven of Nine"
HERO_ART = (CM.get(HERO) or {}).get("art_crop") or ""
HERO_URI = (CM.get(HERO) or {}).get("uri") or "https://scryfall.com/sets/trk"
SPOT_HERO = "Ajani Resolute"
SPOT_ART = (STD_CM.get(SPOT_HERO) or {}).get("art_crop") or ""
SPOT_URI = (STD_CM.get(SPOT_HERO) or {}).get("uri") or "#"

LABELS = {
    "d": "Cinematic",
    "e": "Arcade HUD",
    "f": "Gallery wall",
    "g": "Notebook (charcoal)",
    "g-cool": "Notebook (cool page)",
}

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


def tilt_face(cardmap: dict, name: str, *, glow: str = "") -> str:
    meta = cardmap.get(name) or {}
    uri = meta.get("uri") or "#"
    normal = meta.get("normal") or meta.get("small") or ""
    cls = f"card-tilt {glow}".strip()
    return (
        f'<a class="{cls}" href="{html.escape(uri)}" target="_blank" rel="noopener" '
        f'data-cname="{html.escape(name)}" data-normal="{html.escape(normal)}">'
        f'<span class="foil"><img src="{html.escape(normal)}" alt="{html.escape(name)}" '
        f'loading="lazy" decoding="async" width="244" height="340"/></span>'
        f"<span>{html.escape(name)}</span></a>"
    )


def sleeved(cardmap: dict, name: str, *, label: str | None = None) -> str:
    """Physically sleeved card sitting on the notebook page."""
    meta = cardmap.get(name) or {}
    uri = meta.get("uri") or "#"
    normal = meta.get("normal") or meta.get("small") or ""
    text = html.escape(label or name)
    return (
        f'<a class="sleeved card-tilt" href="{html.escape(uri)}" target="_blank" rel="noopener" '
        f'data-cname="{html.escape(name)}" data-normal="{html.escape(normal)}" title="{text}">'
        f'<img src="{html.escape(normal)}" alt="{text}" loading="lazy" decoding="async" width="244" height="340"/>'
        f'<span class="cap">{text}</span></a>'
    )


def sleeve_row(names: list[str], cm: dict | None = None) -> str:
    cmap = cm or CM
    return '<div class="sleeve-row">' + "".join(sleeved(cmap, n) for n in names) + "</div>"


def sleeve_cluster(names: list[str], cm: dict | None = None) -> str:
    cmap = cm or CM
    return '<div class="sleeve-cluster">' + "".join(sleeved(cmap, n) for n in names) + "</div>"


def art_bg(name: str) -> str:
    return html.escape((CM.get(name) or {}).get("art_crop") or (CM.get(name) or {}).get("normal") or "")


def sources_block() -> str:
    return """
<ul>
  <li>Gavin Verhey — <a href="https://magic.wizards.com/en/news/feature/trekking-through-design" target="_blank" rel="noopener">Trekking Through Design</a> (Oct 23, 2026).</li>
  <li><a href="https://www.17lands.com/" target="_blank" rel="noopener">17Lands</a> public ratings · <a href="https://scryfall.com/sets/trk" target="_blank" rel="noopener">Scryfall TRK</a>.</li>
  <li>NerdSnack / MTG Arena Zone archetype guides (summarize + link).</li>
  <li>Community: <a href="https://www.reddit.com/r/lrcast/" target="_blank" rel="noopener">r/lrcast</a>, <a href="https://www.reddit.com/r/magicTCG/" target="_blank" rel="noopener">r/magicTCG</a>.</li>
</ul>
"""


def foot(rel_styles: str) -> str:
    return f"""
<footer class="foot">
  <p>Unofficial Fan Content under the <a href="https://company.wizards.com/en/legal/fancontentpolicy" target="_blank" rel="noopener">Wizards Fan Content Policy</a>. Not approved/endorsed by Wizards. © Wizards of the Coast LLC.</p>
  <p>Card images © Wizards · served via <a href="https://scryfall.com/docs/api" target="_blank" rel="noopener">Scryfall</a> (<code>art_crop</code> heroes, <code>normal</code> faces — never crop the credit line). Win rates © <a href="https://www.17lands.com/" target="_blank" rel="noopener">17Lands</a>.</p>
  <p><a href="{rel_styles}">Style archive</a> · <a href="{rel_styles}../../">mtg-guides home</a></p>
</footer>
"""


def cheat_hits() -> str:
    return f"""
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


def face_row(names: list[str], cm: dict | None = None) -> str:
    cmap = cm or CM
    return '<div class="face-row tilt-scene">' + "".join(tilt_face(cmap, n) for n in names) + "</div>"


def arch_panel(style: str, tags: str, colors: str, title: str, plan: str, a: str, b: str, note: str) -> str:
    search = html.escape(f"{colors} {title}".lower())
    wr_line = wr(colors)
    if style in ("g", "g-cool"):
        pops = f'<div class="pops">{sleeved(CM, a)}{sleeved(CM, b)}</div>'
        return f"""
<article class="arch-panel reveal" data-tags="{tags}" data-search="{search}">
  {pops}
  <div>
    <p class="note note-pin">{html.escape(note)}</p>
    <h3>{html.escape(title)}</h3>
    <p class="wr">{wr_line}</p>
    <p class="plan">{html.escape(plan)}</p>
    <p class="plan">Signposts: {C(a)} · {C(b)}</p>
  </div>
</article>"""
    pops = f'<div class="pops tilt-scene"><div class="pop">{tilt_face(CM, a)}</div><div class="pop">{tilt_face(CM, b)}</div></div>'
    bg = art_bg(a)
    return f"""
<article class="arch-panel reveal" data-tags="{tags}" data-search="{search}">
  <img class="backdrop" src="{bg}" alt="" aria-hidden="true"/>
  <div class="shade" aria-hidden="true"></div>
  <div class="inner">
    <div>
      <h3>{html.escape(title)}</h3>
      <p class="wr">{wr_line}</p>
      <p class="plan">{html.escape(plan)}</p>
    </div>
    {pops}
  </div>
</article>"""

def traps_html() -> str:
    bits = []
    for title, card, body in TRAPS:
        bits.append(
            f'<div class="reveal" data-search="{html.escape(title.lower())}" style="display:grid;gap:10px;grid-template-columns:minmax(90px,120px) 1fr;align-items:start;margin:0 0 14px">'
            f'<div class="tilt-scene">{tilt_face(CM, card)}</div>'
            f"<div><h3 style=\"margin:0 0 4px;font-family:var(--display);font-size:1rem\">{html.escape(title)}</h3>"
            f"<p style=\"margin:0;color:var(--mute)\">{html.escape(body)}</p></div></div>"
        )
    return "".join(bits)


def head(style: str, title: str, storage: str, data_prefix: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en" data-storage-key="{storage}" data-cardmap="{data_prefix}/trk/cardmap.json" data-summary="{data_prefix}/trk/summary.json">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>{html.escape(title)}</title>
<meta name="description" content="Star Trek Limited tutor — style {style.upper()} ({LABELS[style]}). Hard black, set-themed, Scryfall card images."/>
<link rel="stylesheet" href="../style.css"/>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
"""


def scripts() -> str:
    return """
<script src="../../shared/guide-cards.js" defer></script>
<script src="../../shared/fx.js" defer></script>
"""


def build_trk_d() -> str:
    arches = "\n".join(arch_panel("d", *a) for a in ARCHETYPES)
    return head("d", "Star Trek · Cinematic | mtg-guides", "trk-style-d", "../../../../data") + f"""
<header class="cine-nav">
  <a class="brand" href="../../">TRK · <span>Style D</span></a>
  <nav>
    <a href="#primer">Cheat sheet</a>
    <a href="#archetypes">Archetypes</a>
    <a href="#cards">Keepers</a>
    <button type="button" class="tab path-btn" data-path="both">Both</button>
    <button type="button" class="tab path-btn" data-path="draft">Draft</button>
    <button type="button" class="tab path-btn" data-path="sealed">Sealed</button>
  </nav>
</header>
<section class="cine-hero" id="top">
  <img class="bleed" src="{html.escape(HERO_ART)}" alt="Art from {html.escape(HERO)}" width="1600" height="900"/>
  <div class="veil" aria-hidden="true"></div>
  <div class="copy">
    <h1>Star Trek<br/>Limited</h1>
    <p class="stand">Ten minutes before you sit down: which pairs win, which commons to keep, which shiny traps to pass.</p>
    <p class="credit">art_crop · <a href="{html.escape(HERO_URI)}" target="_blank" rel="noopener">{html.escape(HERO)}</a> · via Scryfall · data {GENERATED} · {GAMES:,} games · baseline {BASELINE:.1f}%</p>
  </div>
</section>
<div class="reel" id="main">
  <section class="beat" id="primer">
    <h2 class="reveal">Pre-draft</h2>
    <p class="line reveal">Punchy and scannable. Then draft.</p>
    {cheat_hits()}
    <div class="reveal">{face_row(REMOVAL)}</div>
  </section>
  <section class="beat" id="overview">
    <h2 class="reveal">The set</h2>
    <p class="line reveal">Build-up Limited with red pairs that punish hesitation. Planet duals fix and feed Strange New Worlds. Cap Spacecraft at two or three.</p>
  </section>
  <section class="beat" id="archetypes">
    <h2 class="reveal">Ten pairs</h2>
    <p class="line reveal">Art-backed panels. Signposts pop. Rates vs {BASELINE:.1f}% baseline.</p>
    <div class="controls reveal">
      <button type="button" class="tab active" data-arch="all" onclick="filtArch('all')">All</button>
      <button type="button" class="tab" data-arch="aggro" onclick="filtArch('aggro')">Aggro</button>
      <button type="button" class="tab" data-arch="mid" onclick="filtArch('mid')">Mid</button>
      <button type="button" class="tab" data-arch="control" onclick="filtArch('control')">Control</button>
      <div class="search"><input id="q" placeholder="Search…" autocomplete="off"/></div>
    </div>
    <div class="arch-stack">{arches}</div>
    <div id="live-pair-wrs" class="reveal" style="margin-top:16px"></div>
  </section>
  <section class="beat" id="cards">
    <h2 class="reveal">Top commons</h2>
    <p class="line reveal">Tap or hover a face. Foil sheen stays above the credit line.</p>
    <div id="live-color-tops" data-gallery="gallery"></div>
  </section>
  <section class="beat" id="draft" data-path="draft">
    <h2>Draft</h2>
    <p class="line">Bombs → removal → efficient threats → fixers → signposts. Prefer BR / BG / RG when blue is contested.</p>
  </section>
  <section class="beat" id="sealed" data-path="sealed">
    <h2>Sealed</h2>
    <div class="checklist">
      <label class="check"><input type="checkbox" data-key="s1"/> Removal counted</label>
      <label class="check"><input type="checkbox" data-key="s2"/> 23/17 locked</label>
      <label class="check"><input type="checkbox" data-key="s3"/> Ships capped at 2–3</label>
    </div>
  </section>
  <section class="beat" id="traps">
    <h2 class="reveal">Pass these</h2>
    {traps_html()}
  </section>
  <section class="beat sources" id="sources">
    <h2>Sources</h2>
    {sources_block()}
    <p>Researched Dec 17, 2026 · data <span id="data-stamp">{GENERATED}</span></p>
  </section>
</div>
{foot("../../")}
{scripts()}
</body></html>"""


def build_trk_e() -> str:
    arches = "\n".join(arch_panel("e", *a) for a in ARCHETYPES)
    return head("e", "Star Trek · Arcade HUD | mtg-guides", "trk-style-e", "../../../../data") + f"""
<header class="hud-bar">
  <a class="brand" href="../../">TRK <b>MISSION SELECT</b> · E</a>
  <div class="slots">
    <button type="button" class="tab path-btn active" data-path="both">BOTH</button>
    <button type="button" class="tab path-btn" data-path="draft">DRAFT</button>
    <button type="button" class="tab path-btn" data-path="sealed">SEALED</button>
    <a class="slot" href="#archetypes">PAIRS</a>
    <a class="slot" href="#cards">KEEPERS</a>
  </div>
</header>
<div class="hud-stage" id="main">
  <div class="boot" id="top">
    <figure class="screen">
      <img src="{html.escape(HERO_ART)}" alt="Art from {html.escape(HERO)}" width="900" height="400"/>
      <div class="scan" aria-hidden="true"></div>
      <figcaption>art_crop · {html.escape(HERO)} · via Scryfall</figcaption>
    </figure>
    <div class="menu">
      <h1>Star Trek Limited</h1>
      <p>Loadout briefing for Premier Draft. {GAMES:,} games · baseline {BASELINE:.1f}% · data {GENERATED}</p>
      <div class="start">
        <a class="primary" href="#primer">START CHEAT SHEET</a>
        <a href="#archetypes">SELECT ARCHETYPE</a>
      </div>
    </div>
  </div>

  <section class="module" id="primer">
    <div class="module-head"><h2>01 · CHEAT SHEET</h2><span class="tag">read once</span></div>
    <div class="module-body">
      <div class="cheat-grid">
        <div class="cheat-cell reveal"><h3>PLAN</h3><ol><li>Prioritize red</li><li>Interaction early</li><li>Stay open P1</li><li>Play Planets</li></ol></div>
        <div class="cheat-cell reveal"><h3>LANES</h3><ul><li>BR first</li><li>BG / RG next</li><li>Skip forced UB</li></ul></div>
        <div class="cheat-cell reveal"><h3>LOCKOUT</h3><ul><li>No ship museums</li><li>No double-pip splash</li><li>Cap ships 2–3</li></ul></div>
      </div>
      {face_row(REMOVAL)}
    </div>
  </section>

  <section class="module" id="archetypes">
    <div class="module-head"><h2>02 · ARCHETYPE SELECT</h2><span class="tag">10 pairs</span></div>
    <div class="module-body">
      <div class="controls">
        <button type="button" class="tab active" data-arch="all" onclick="filtArch('all')">ALL</button>
        <button type="button" class="tab" data-arch="aggro" onclick="filtArch('aggro')">AGGRO</button>
        <button type="button" class="tab" data-arch="mid" onclick="filtArch('mid')">MID</button>
        <button type="button" class="tab" data-arch="control" onclick="filtArch('control')">CTRL</button>
        <div class="search"><input id="q" placeholder="FILTER…" autocomplete="off"/></div>
      </div>
      <div class="arch-menu">{arches}</div>
      <div id="live-pair-wrs" style="margin-top:12px"></div>
    </div>
  </section>

  <section class="module" id="cards">
    <div class="module-head"><h2>03 · TOP COMMONS</h2><span class="tag">live data</span></div>
    <div class="module-body"><div id="live-color-tops" data-gallery="gallery"></div></div>
  </section>

  <section class="module" id="draft" data-path="draft">
    <div class="module-head"><h2>04 · DRAFT ROUTE</h2></div>
    <div class="module-body"><p style="color:var(--mute);margin:0">Bombs → removal → threats → fixers → signposts. Cut opposite lane in P2.</p></div>
  </section>

  <section class="module" id="sealed" data-path="sealed">
    <div class="module-head"><h2>05 · SEALED CHECK</h2></div>
    <div class="module-body">
      <div class="checklist">
        <label class="check"><input type="checkbox" data-key="s1"/> Removal / bombs</label>
        <label class="check"><input type="checkbox" data-key="s2"/> 23/17</label>
        <label class="check"><input type="checkbox" data-key="s3"/> Ships ≤ 3</label>
      </div>
    </div>
  </section>

  <section class="module" id="traps">
    <div class="module-head"><h2>06 · TRAP LIST</h2></div>
    <div class="module-body">{traps_html()}</div>
  </section>

  <section class="module sources" id="sources">
    <div class="module-head"><h2>07 · SOURCES</h2></div>
    <div class="module-body">{sources_block()}<p style="color:var(--mute)">Data <span id="data-stamp">{GENERATED}</span></p></div>
  </section>
</div>
{foot("../../")}
{scripts()}
</body></html>"""


def build_trk_f() -> str:
    arches = "\n".join(arch_panel("f", *a) for a in ARCHETYPES)
    masonry = "".join(
        f'<a class="tile card-tilt reveal" href="{html.escape((CM.get(n) or {}).get("uri") or "#")}" target="_blank" rel="noopener" data-cname="{html.escape(n)}" data-normal="{html.escape((CM.get(n) or {}).get("normal") or "")}">'
        f'<span class="foil"><img src="{html.escape((CM.get(n) or {}).get("normal") or "")}" alt="{html.escape(n)}" loading="lazy" width="244" height="340"/></span>'
        f"<span>{html.escape(n)}</span></a>"
        for n in REMOVAL
    )
    return head("f", "Star Trek · Gallery wall | mtg-guides", "trk-style-f", "../../../../data") + f"""
<header class="wall-top">
  <a class="brand" href="../../">TRK <em>gallery</em> · F</a>
  <nav>
    <button type="button" class="tab path-btn active" data-path="both">Both</button>
    <button type="button" class="tab path-btn" data-path="draft">Draft</button>
    <button type="button" class="tab path-btn" data-path="sealed">Sealed</button>
    <a href="#archetypes">Pairs</a>
    <a href="#cards">Wall</a>
  </nav>
</header>
<figure class="hero-bleed" id="top">
  <img src="{html.escape(HERO_ART)}" alt="Art from {html.escape(HERO)}" width="1400" height="600"/>
  <figcaption>art_crop · <a href="{html.escape(HERO_URI)}" target="_blank" rel="noopener">{html.escape(HERO)}</a> · Scryfall · {GAMES:,} games · baseline {BASELINE:.1f}%</figcaption>
</figure>
<section class="block cyan" id="main">
  <h1 class="reveal">Star Trek Limited</h1>
  <p class="line reveal">A wall of the cards that matter — then the pairs, then the traps.</p>
</section>
<section class="block gold" id="primer">
  <h2 class="reveal">Cheat sheet</h2>
  <p class="line reveal">Three blocks. No fluff.</p>
  {cheat_hits()}
</section>
<section class="block violet" id="cards">
  <h2 class="reveal">Interaction wall</h2>
  <p class="line reveal">Masonry of the removal and fixers you actually take.</p>
  <div class="masonry tilt-scene">{masonry}</div>
  <div id="live-color-tops" data-gallery="gallery" style="margin-top:18px"></div>
</section>
<section class="block red" id="archetypes">
  <h2 class="reveal">Archetype panels</h2>
  <div class="controls reveal">
    <button type="button" class="tab active" data-arch="all" onclick="filtArch('all')">All</button>
    <button type="button" class="tab" data-arch="aggro" onclick="filtArch('aggro')">Aggro</button>
    <button type="button" class="tab" data-arch="mid" onclick="filtArch('mid')">Mid</button>
    <button type="button" class="tab" data-arch="control" onclick="filtArch('control')">Control</button>
    <div class="search"><input id="q" placeholder="Search…" autocomplete="off"/></div>
  </div>
  <div class="arch-stack">{arches}</div>
  <div id="live-pair-wrs" style="margin-top:14px"></div>
</section>
<section class="block ink" id="draft" data-path="draft">
  <h2>Draft</h2>
  <p class="line">Stay open → commit → fix. Prefer BR / BG / RG when blue is contested.</p>
</section>
<section class="block ink" id="sealed" data-path="sealed">
  <h2>Sealed</h2>
  <div class="checklist">
    <label class="check"><input type="checkbox" data-key="s1"/> Removal</label>
    <label class="check"><input type="checkbox" data-key="s2"/> 23/17</label>
    <label class="check"><input type="checkbox" data-key="s3"/> Ships ≤ 3</label>
  </div>
</section>
<section class="block ink" id="traps">
  <h2 class="reveal">Traps</h2>
  {traps_html()}
</section>
<section class="block ink sources" id="sources">
  <h2>Sources</h2>
  {sources_block()}
  <p>Data <span id="data-stamp">{GENERATED}</span></p>
</section>
{foot("../../")}
{scripts()}
</body></html>"""


def notebook_traps() -> str:
    bits = []
    for title, card, body in TRAPS:
        bits.append(
            f'<div class="reveal" data-search="{html.escape(title.lower())}" '
            f'style="display:grid;gap:12px;grid-template-columns:minmax(96px,120px) 1fr;align-items:start;margin:0 0 16px">'
            f"{sleeved(CM, card)}"
            f"<div>"
            f'<p class="arrow-note"><span class="arr">→</span> {html.escape(title)}</p>'
            f'<p class="plan" style="margin:0;color:var(--mute)">{html.escape(body)}</p>'
            f"</div></div>"
        )
    return "".join(bits)


def build_trk_notebook(style: str) -> str:
    """Polished Moleskine notebook — style is 'g' (charcoal default) or 'g-cool'."""
    arches = "\n".join(arch_panel(style, *a) for a in ARCHETYPES)
    label = LABELS[style]
    other = "g-cool" if style == "g" else "g"
    other_label = "cool page" if style == "g" else "charcoal page"
    storage = f"trk-style-{style}"
    return f"""<!DOCTYPE html>
<html lang="en" data-storage-key="{storage}" data-cardmap="../../../../data/trk/cardmap.json" data-summary="../../../../data/trk/summary.json">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>Star Trek · Notebook ({html.escape(label)}) | mtg-guides</title>
<meta name="description" content="Star Trek Limited tutor as a player's notebook — sleeved cards on a dotted page. {html.escape(label)}."/>
<link rel="stylesheet" href="../style.css"/>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<div class="notebook">
  <div class="notebook-spread">
    <div class="facing-edge" aria-hidden="true"></div>
    <div class="spine" aria-hidden="true"></div>
    <div class="notebook-inner">
    <div class="bookmark" aria-hidden="true"></div>
    <div class="bookmark alt" aria-hidden="true"></div>
    <div class="washi washi-a" aria-hidden="true"></div>
    <div class="washi washi-b" aria-hidden="true"></div>
    <div class="page-pad" id="main">
      <div class="page-tools">
        <a class="brand" href="../../">TRK · <span>notebook</span></a>
        <nav>
          <button type="button" class="tab path-btn active" data-path="both">Both</button>
          <button type="button" class="tab path-btn" data-path="draft">Draft</button>
          <button type="button" class="tab path-btn" data-path="sealed">Sealed</button>
          <a class="tool" href="../../{other}/star-trek/">{other_label}</a>
          <a class="tool" href="../../">Style archive</a>
        </nav>
      </div>

      <div class="photo-clip reveal" id="top">
        <span class="tape" aria-hidden="true"></span>
        <figure class="photo">
          <img src="{html.escape(HERO_ART)}" alt="Art from {html.escape(HERO)}" width="1200" height="520"/>
          <figcaption>taped-in art_crop · {html.escape(HERO)} · Scryfall</figcaption>
        </figure>
      </div>

      <header class="lede reveal">
        <h1>Star Trek Limited notes</h1>
        <p class="stand">What a strong player would scribble before sitting down — keepers sleeved on the page, arrows where it matters.</p>
        <p class="meta">{GAMES:,} games · baseline {BASELINE:.1f}% · data {GENERATED} · Premier Draft through Feb 2, 2027</p>
      </header>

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
        {notebook_traps()}
      </section>

      <section class="sheet sources" id="sources">
        <h2>Sources</h2>
        {sources_block()}
        <p style="color:var(--mute);font-size:12px">Researched Dec 17, 2026 · data <span id="data-stamp">{GENERATED}</span></p>
      </section>

      {foot("../../")}
    </div>
    </div>
  </div>
</div>
{scripts()}
</body></html>"""


def build_trk_g() -> str:
    return build_trk_notebook("g")


def build_trk_g_cool() -> str:
    return build_trk_notebook("g-cool")


DECKS = [
    {
        "slug": "abzan-superfriends",
        "title": "Abzan Lifegain Superfriends",
        "colors": "WBG",
        "why": "Creatureless planeswalker pile that loops loyalty into life.",
        "plan": "Stall → grow walkers → tokens / ultimates.",
        "evidence": '<a href="https://www.youtube.com/watch?v=FOyyAtjdDmY" target="_blank" rel="noopener">Adriano</a> · <a href="https://www.youtube.com/watch?v=VwUAyYGHi7U" target="_blank" rel="noopener">PowrDragn</a>',
        "keys": ["Way of the Mentor", "Way of the Paradox", "Ajani Resolute", "United Battlefront", "Pinnacle Starcage"],
        "file": "abzan-superfriends.txt",
        "note": "odd control that scoops people",
    },
    {
        "slug": "temur-kona",
        "title": "Temur Kona Omniscience",
        "colors": "URG",
        "why": "Kona cheats Omniscience into play — unfair, and it posts finishes.",
        "plan": "Kona → Omniscience → free spells.",
        "evidence": '<a href="https://magicmeta.net/formats/standard/archetypes/temur-kona/decks/mindartis-2026-12-03-2" target="_blank" rel="noopener">Mindartis 6–2</a>',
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
        "evidence": '<a href="https://aetherhub.com/Metagame/Standard-BO1/Deck/azorius-1442485/" target="_blank" rel="noopener">AetherHub</a>',
        "keys": ["The Theorist, Jace Beleren", "Countersculpt", "Jace's Machinations", "No More Lies", "Day of Judgment"],
        "file": "azorius-theorist.txt",
        "note": "quirky control lane",
    },
]


def load_deck(name: str) -> str:
    return (ROOT / "docs" / "data" / "standard" / EDITION / name).read_text(encoding="utf-8").strip() + "\n"


def deck_block(style: str, d: dict) -> str:
    deck = html.escape(load_deck(d["file"]))
    if style in ("g", "g-cool"):
        fan_html = sleeve_cluster(d["keys"], STD_CM)
        note = f'<p class="note note-pin">{html.escape(d["note"])}</p>'
    else:
        faces = "".join(tilt_face(STD_CM, n) for n in d["keys"])
        fan_html = f'<div class="card-fan tilt-scene">{faces}</div>'
        note = ""
    return f"""
<article class="deck-cine reveal" id="{d["slug"]}" data-search="{html.escape(d["title"].lower())}">
  <h3>{html.escape(d["title"])}</h3>
  <p class="why"><strong>{html.escape(d["colors"])}</strong> · {html.escape(d["why"])} · {d["evidence"]}</p>
  {note}
  {fan_html}
  <div class="deck-cols">
    <div>
      <p style="color:var(--mute);margin:0 0 8px">{html.escape(d["plan"])}</p>
      <ul style="color:var(--mute)">{"".join(f"<li>{html.escape(k)}</li>" for k in d["keys"])}</ul>
    </div>
    <div class="decklist-box">
      <pre data-deck>{deck}</pre>
      <button type="button" class="copy-btn" onclick="copyDeck(this)">Copy for Arena</button>
    </div>
  </div>
</article>
"""


def spotlight_shell(style: str, body_inner: str) -> str:
    storage = f"std-offbeat-edition-{EDITION.replace('-', '')}-{style}"
    # docs/archive/styles/<style>/standard-bo1-offbeat/<date>/ → docs/data
    data = "../../../../../data"
    return f"""<!DOCTYPE html>
<html lang="en" data-storage-key="{storage}" data-cardmap="{data}/standard/{EDITION}/cardmap.json">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>BO1 Offbeat · Style {style.upper()} | mtg-guides</title>
<meta name="description" content="Standard BO1 offbeat spotlight — style {style.upper()} ({LABELS[style]})."/>
<link rel="stylesheet" href="../../style.css"/>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{body_inner}
{foot("../../../")}
<script src="../../../shared/guide-cards.js" defer></script>
<script src="../../../shared/fx.js" defer></script>
</body></html>
"""


def build_spotlight(style: str) -> str:
    decks = "\n".join(deck_block(style, d) for d in DECKS)
    blurb = "Three off-meta decks that still hold up in Best-of-One."

    if style == "d":
        inner = f"""
<header class="cine-nav">
  <a class="brand" href="../../../">BO1 · <span>Style D</span></a>
  <nav>
    <a href="#abzan-superfriends">Superfriends</a>
    <a href="#temur-kona">Kona</a>
    <a href="#azorius-theorist">Theorist</a>
  </nav>
</header>
<section class="cine-hero">
  <img class="bleed" src="{html.escape(SPOT_ART)}" alt="{html.escape(SPOT_HERO)}" width="1600" height="900"/>
  <div class="veil"></div>
  <div class="copy">
    <h1>Off the<br/>beaten path</h1>
    <p class="stand">{blurb}</p>
    <p class="credit">art_crop · <a href="{html.escape(SPOT_URI)}" target="_blank" rel="noopener">{html.escape(SPOT_HERO)}</a> · week of Dec 17, 2026</p>
  </div>
</section>
<div class="reel" id="main">{decks}</div>
"""
    elif style == "e":
        inner = f"""
<header class="hud-bar">
  <a class="brand" href="../../../">BO1 <b>OFFBEAT</b> · E</a>
  <div class="slots">
    <a class="slot" href="#abzan-superfriends">WBG</a>
    <a class="slot" href="#temur-kona">URG</a>
    <a class="slot" href="#azorius-theorist">WU</a>
  </div>
</header>
<div class="hud-stage" id="main">
  <div class="boot">
    <figure class="screen">
      <img src="{html.escape(SPOT_ART)}" alt="{html.escape(SPOT_HERO)}"/>
      <div class="scan"></div>
      <figcaption>art_crop · {html.escape(SPOT_HERO)}</figcaption>
    </figure>
    <div class="menu">
      <h1>Offbeat BO1</h1>
      <p>{blurb}</p>
      <div class="start"><a class="primary" href="#abzan-superfriends">LOAD DECKS</a></div>
    </div>
  </div>
  {decks}
</div>
"""
    elif style == "f":
        inner = f"""
<header class="wall-top">
  <a class="brand" href="../../../">BO1 <em>gallery</em> · F</a>
  <nav>
    <a href="#abzan-superfriends">Superfriends</a>
    <a href="#temur-kona">Kona</a>
    <a href="#azorius-theorist">Theorist</a>
  </nav>
</header>
<figure class="hero-bleed">
  <img src="{html.escape(SPOT_ART)}" alt="{html.escape(SPOT_HERO)}"/>
  <figcaption>art_crop · {html.escape(SPOT_HERO)} · week of Dec 17, 2026</figcaption>
</figure>
<section class="block cyan" id="main">
  <h1>Off the beaten path</h1>
  <p class="line">{blurb}</p>
</section>
<section class="block gold">{decks}</section>
"""
    elif style in ("g", "g-cool"):
        other = "g-cool" if style == "g" else "g"
        other_label = "cool page" if style == "g" else "charcoal page"
        storage = f"std-offbeat-edition-{EDITION.replace('-', '')}-{style}"
        return f"""<!DOCTYPE html>
<html lang="en" data-storage-key="{storage}" data-cardmap="../../../../../data/standard/{EDITION}/cardmap.json">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>BO1 Offbeat · Notebook | mtg-guides</title>
<meta name="description" content="Standard BO1 offbeat spotlight as a player's notebook."/>
<link rel="stylesheet" href="../../style.css"/>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<div class="notebook">
  <div class="notebook-spread">
    <div class="facing-edge" aria-hidden="true"></div>
    <div class="spine" aria-hidden="true"></div>
    <div class="notebook-inner">
    <div class="bookmark" aria-hidden="true"></div>
    <div class="bookmark alt" aria-hidden="true"></div>
    <div class="washi washi-a" aria-hidden="true"></div>
    <div class="page-pad" id="main">
      <div class="page-tools">
        <a class="brand" href="../../../">BO1 · <span>notebook</span></a>
        <nav>
          <a class="tool" href="../../../{other}/standard-bo1-offbeat/{EDITION}/">{other_label}</a>
          <a class="tool" href="#abzan-superfriends">WBG</a>
          <a class="tool" href="#temur-kona">URG</a>
          <a class="tool" href="#azorius-theorist">WU</a>
        </nav>
      </div>
      <div class="photo-clip reveal">
        <span class="tape" aria-hidden="true"></span>
        <figure class="photo">
          <img src="{html.escape(SPOT_ART)}" alt="{html.escape(SPOT_HERO)}" width="1200" height="480"/>
          <figcaption>art_crop · {html.escape(SPOT_HERO)} · week of Dec 17, 2026</figcaption>
        </figure>
      </div>
      <header class="lede reveal">
        <h1>Off the beaten path</h1>
        <p class="stand">{blurb} Sleeved keepers with scribbled why-notes.</p>
      </header>
      {decks}
      {foot("../../../")}
    </div>
    </div>
  </div>
</div>
<script src="../../../shared/guide-cards.js" defer></script>
<script src="../../../shared/fx.js" defer></script>
</body></html>"""
    else:
        raise ValueError(f"unknown spotlight style: {style}")
    return spotlight_shell(style, inner)


BUILDERS = {
    "d": build_trk_d,
    "e": build_trk_e,
    "f": build_trk_f,
    "g": build_trk_g,
    "g-cool": build_trk_g_cool,
}


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    print(f"wrote {path.relative_to(ROOT)} ({path.stat().st_size} bytes)")


def main() -> None:
    for style, fn in BUILDERS.items():
        write(ROOT / "docs" / "archive" / "styles" / style / "star-trek" / "index.html", fn())
        write(
            ROOT / "docs" / "archive" / "styles" / style / "standard-bo1-offbeat" / EDITION / "index.html",
            build_spotlight(style),
        )


if __name__ == "__main__":
    main()
