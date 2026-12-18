#!/usr/bin/env python3
"""Build three visual directions (A magazine / B binder / C field guide) for TRK + BO1 spotlight."""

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

DEPTH = {
    "a": {"css": "../style.css", "js": "../../shared/guide-cards.js", "data": "../../../../data"},
    "b": {"css": "../style.css", "js": "../../shared/guide-cards.js", "data": "../../../../data"},
    "c": {"css": "../style.css", "js": "../../shared/guide-cards.js", "data": "../../../../data"},
}
# Archive previews live under docs/archive/styles/ (not linked from site nav).
# star-trek: docs/archive/styles/<x>/star-trek/ → data is ../../../../data
# spotlight: …/standard-bo1-offbeat/<date>/ → data is ../../../../../data


def C(name: str, label: str | None = None) -> str:
    return card_anchor(CM, name, label)


def face(name: str, **kw) -> str:
    return card_face(CM, name, **kw)


def wr(colors: str) -> str:
    for p in SUMMARY["color_pairs"]:
        if p["colors"] == colors or set(p["colors"]) == set(colors):
            return f'{p["win_rate"] * 100:.1f}% WR · {p["games"]:,} games'
    return ""


# tags, wr_colors, title, plan, signpost_a, signpost_b, short
ARCHETYPES = [
    ("aggro mid", "BR", "Klingons & Dies", "Hasty tokens that attack, then die for value.", "L'Rell, Fierce Visionary", "The Duras Sisters", "L'Rell"),
    ("mid", "BG", "Archaeology Graveyard", "Value when cards leave the graveyard.", "Vash, Freelance Archaeologist", "Daniels, Temporal Agent", "Vash"),
    ("mid aggro", "RG", "Away Team Landfall", "Extra land drops into tokens and mana.", "Cleveland Booker, Empath", "Dal R'El, Augment Orphan", "Booker"),
    ("aggro", "WR", "Command (8+ power)", "Go wide or grow, then cash attacks at 8 power.", "Kirk, Commanding Officer", "Worf, Honor-Bound Warrior", "Kirk"),
    ("mid", "UR", "Scientists & Spells", "Noncreature spells and Spacecraft trigger Scientists.", "Spock, Always Your Friend", "Gray and Adira, Forever Joined", "Spock"),
    ("mid control", "UG", "Strange New Worlds", "Differently named lands scale your payoffs.", "The Traveler", "D'Vana Tendi, Optimistic Ensign", "Traveler"),
    ("mid", "WB", "Borg Artifacts", "Artifact creatures go wide; sacrifice for the Collective.", "Locutus, the One Who Speaks", "Zero, Incorporeal Sensate", "Locutus"),
    ("mid", "WU", "Spacecraft & Artificers", "Station big fliers and protect them.", "Hemmer, Fixing What Is Broken", "Constable Odo", "Hemmer"),
    ("mid aggro", "WG", "Doctors & Counters", "Stack +1/+1 counters and turn sideways.", "Phlox, Unorthodox Doctor", "The Doctor, EMH", "Phlox"),
    ("control", "UB", "Dilemma Control", "Modal spells plus dilemma payoffs. Only force when payoffs are real.", "Seven of Nine", "Lore, Positronic Provocateur", "Seven"),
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
    ("Spacecraft tax", "Oberth-Class Starship", "Every creature tapped to station is not attacking. Two ships are a plan; five ships are a museum."),
    ("Modal for modal’s sake", "Seven of Nine", "UB loses when it fills the deck with mediocre modal cards to enable dilemmas. The card has to be good alone."),
    (
        "Hyped commons",
        "Malfunctioning Holodeck",
        C("Malfunctioning Holodeck")
        + " and "
        + C("He's Dead, Jim")
        + " get taken highly; "
        + C("Oberth-Class Starship")
        + " and several green commons often win more.",
    ),
]


def scryfall_credit(art_name: str) -> str:
    return (
        f'Card images © Wizards of the Coast · served via <a href="https://scryfall.com/docs/api" target="_blank" rel="noopener">Scryfall</a>. '
        f'Hero art: {html.escape(art_name)}. Do not crop or cover artist credit on card faces.'
    )


def foot_html(rel_home: str) -> str:
    return f"""
<footer class="foot">
  <p>Unofficial Fan Content under the <a href="https://company.wizards.com/en/legal/fancontentpolicy" target="_blank" rel="noopener">Wizards Fan Content Policy</a>. Not approved/endorsed by Wizards. Portions © Wizards of the Coast LLC.</p>
  <p>{scryfall_credit(HERO)} · Win-rate data © <a href="https://www.17lands.com/" target="_blank" rel="noopener">17Lands</a>.</p>
  <p><a href="{rel_home}">Style archive</a> · <a href="{rel_home}../../">mtg-guides home</a></p>
</footer>
"""


def arch_block(style: str, tags: str, colors: str, title: str, plan: str, a: str, b: str, short: str) -> str:
    search = html.escape(f"{colors} {title} {short}".lower())
    faces = f'<div class="faces">{face(a)}{face(b)}</div>'
    wr_line = wr(colors)
    if style == "a":
        return f"""
<article class="arch-feature" data-tags="{tags}" data-search="{search}">
  {faces}
  <div>
    <h3>{html.escape(title)}</h3>
    <p class="wr">{wr_line}</p>
    <p class="plan">{html.escape(plan)}</p>
    <p class="meta-line">Signposts: {C(a)} · {C(b)}</p>
  </div>
</article>"""
    if style == "b":
        return f"""
<article class="arch-slot" data-tags="{tags}" data-search="{search}">
  {faces}
  <h3>{html.escape(title)}</h3>
  <p class="wr">{wr_line}</p>
  <p class="plan">{html.escape(plan)}</p>
</article>"""
    return f"""
<article class="arch-entry" data-tags="{tags}" data-search="{search}">
  {faces}
  <div>
    <h3>{html.escape(title)}</h3>
    <p class="wr">{wr_line}</p>
    <p class="plan">{html.escape(plan)}</p>
    <p class="meta-line">Signposts: {C(a)} · {C(b)}</p>
  </div>
</article>"""


def shared_sources() -> str:
    return """
<ul>
  <li>Gavin Verhey - <a href="https://magic.wizards.com/en/news/feature/trekking-through-design" target="_blank" rel="noopener">Trekking Through Design</a> (Oct 23, 2026).</li>
  <li>Wizards - <a href="https://magic.wizards.com/en/news/mtg-arena/star-trek-event-schedule" target="_blank" rel="noopener">Star Trek Arena event schedule</a>.</li>
  <li><a href="https://www.17lands.com/" target="_blank" rel="noopener">17Lands</a> public ratings (not affiliated).</li>
  <li><a href="https://scryfall.com/sets/trk" target="_blank" rel="noopener">Scryfall TRK</a> - card data &amp; images.</li>
  <li>NerdSnack - <a href="https://nerdsnack.com/mtg-star-trek-draft-guide/" target="_blank" rel="noopener">Star Trek draft guide</a> (Nov 29, 2026).</li>
  <li>MTG Arena Zone - <a href="https://mtgazone.com/star-trek-trk-limited-archetypes-guide-and-example-decks/" target="_blank" rel="noopener">Archetypes &amp; example decks</a>.</li>
  <li>Community threads (summarize only): <a href="https://www.reddit.com/r/lrcast/" target="_blank" rel="noopener">r/lrcast</a>, <a href="https://www.reddit.com/r/magicTCG/" target="_blank" rel="noopener">r/magicTCG</a>.</li>
</ul>
"""


def build_trk(style: str) -> str:
    arches = "\n".join(arch_block(style, *a) for a in ARCHETYPES)
    removal_faces = "".join(face(n) for n in REMOVAL)
    trap_html = ""
    for title, card, body in TRAPS:
        trap_html += f"""
<div class="trap-row" data-search="{html.escape(title.lower())}">
  {face(card)}
  <div><h3>{html.escape(title)}</h3><p>{body}</p></div>
</div>"""

    data = "../../../../data"
    storage = f"trk-style-{style}"
    common_head = f"""<!DOCTYPE html>
<html lang="en" data-storage-key="{storage}" data-cardmap="{data}/trk/cardmap.json" data-summary="{data}/trk/summary.json">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>Star Trek Limited - Style {style.upper()} | mtg-guides</title>
<meta name="description" content="Star Trek (TRK) Limited tutor with real Scryfall card images. Visual direction {style.upper()}."/>
<link rel="stylesheet" href="../style.css"/>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
"""

    primer_bits = f"""
<p><strong>Default plan:</strong> prioritize red; take clean interaction early ({C("Plasma Cascade")}, {C("He's Dead, Jim")}, {C("Malfunctioning Holodeck")}, {C("Common Goal")}); stay open through pack 1; play Planet duals.</p>
<p><strong>Pairs to prefer:</strong> BR Klingons, then BG Archaeology / RG Landfall. Avoid forcing UB Dilemmas unless payoffs are absurd.</p>
<p><strong>Do not:</strong> station every Spacecraft; splash double-pipped cards; take hyped commons on vibe alone when {C("Oberth-Class Starship")} wins more.</p>
"""

    if style == "a":
        body = f"""
<header class="masthead">
  <a class="issue" href="../../">mtg-guides · <em>Style A · Magazine</em></a>
  <nav>
    <a href="#primer">Cheat sheet</a>
    <a href="#archetypes">Archetypes</a>
    <a href="#cards">Top cards</a>
    <a href="#traps">Traps</a>
    <button type="button" class="path-btn tab" data-path="both" style="border:0;background:transparent;cursor:pointer;color:inherit;font:inherit">Both</button>
    <button type="button" class="path-btn tab" data-path="draft" style="border:0;background:transparent;cursor:pointer;color:inherit;font:inherit">Draft</button>
    <button type="button" class="path-btn tab" data-path="sealed" style="border:0;background:transparent;cursor:pointer;color:inherit;font:inherit">Sealed</button>
  </nav>
</header>
<figure class="feature-hero">
  <img class="art" src="{html.escape(HERO_ART)}" alt="Art from {html.escape(HERO)}" width="1200" height="600"/>
  <figcaption>Feature art (art_crop): <a href="{html.escape(HERO_URI)}" target="_blank" rel="noopener">{html.escape(HERO)}</a> · {scryfall_credit(HERO)}</figcaption>
</figure>
<div class="lede-block" id="top">
  <p class="kicker">Star Trek · TRK · Arena Nov 10, 2026 · data {GENERATED}</p>
  <h1>Know the set before you <em>engage</em></h1>
  <p class="standfirst">The ten-minute version of what a strong Limited player would tell you before a Star Trek draft or sealed: which pairs are winning, which commons punch up, and which shiny traps to leave.</p>
  <div class="byline">
    <span>{GAMES:,} Premier Draft games · baseline {BASELINE:.1f}%</span>
    <a class="cta" href="#primer">Open the cheat sheet</a>
  </div>
</div>
<div class="page has-rail">
  <nav class="rail" aria-label="Contents">
    <h3>In this issue</h3>
    <a href="#primer">Cheat sheet</a>
    <a href="#overview">Overview</a>
    <a href="#mechanics">Mechanics</a>
    <a href="#archetypes">Archetypes</a>
    <a href="#cards">Top cards</a>
    <div data-path="draft"><a href="#draft">Draft</a></div>
    <div data-path="sealed"><a href="#sealed">Sealed</a></div>
    <a href="#traps">Traps</a>
    <a href="#sources">Sources</a>
  </nav>
  <main id="main">
    <section class="chapter" id="primer" data-search="primer cheat sheet">
      <h2>Pre-draft cheat sheet</h2>
      <p class="deck">Read this once. Then draft.</p>
      <div class="prose">{primer_bits}</div>
      <div class="card-gallery">{removal_faces}</div>
    </section>
    <section class="chapter" id="overview">
      <h2>Overview</h2>
      <p class="deck">Build-up Limited with classic aggro still supported.</p>
      <div class="prose">
        <p><strong>Magic: The Gathering | Star Trek (TRK)</strong> drafts on Arena since <strong>Nov 10, 2026</strong> (tabletop Nov 13). Premier Draft through <strong>Feb 2, 2027</strong>. Design lead Gavin Verhey aimed at games that escalate - with red pairs still punishing hesitation.</p>
        <p class="pull">Speed sits mid-to-slow if both players station ships, but BR Klingons will not wait for your museum.</p>
        <ul>
          <li>Boosters: Play Boosters - Draft 3, Sealed 6.</li>
          <li>Skeleton: 40 cards, ~23 spells / 17 lands.</li>
          <li>Fixing: Planet duals + {C("Class-F Shuttlecraft")}.</li>
        </ul>
      </div>
    </section>
    <section class="chapter" id="mechanics">
      <h2>Mechanics</h2>
      <p class="deck">Limited translation of the official design notes.</p>
      <div class="prose">
        <p><strong>Station</strong> - tap creatures to charge Spacecraft; over-stationing loses races. <strong>Face a dilemma</strong> - modal engines for UB; cards must be good alone ({C("Seven of Nine")} is a payoff, not an excuse). <strong>Strange new worlds</strong> - differently named lands; Planet duals and Anomalies matter ({C("The Traveler")}).</p>
      </div>
    </section>
    <section class="chapter" id="archetypes">
      <h2>Archetypes</h2>
      <p class="deck">Ten Wizards pairs with live 17Lands win rates vs {BASELINE:.1f}% baseline.</p>
      <div class="controls">
        <button type="button" class="tab active" data-arch="all" onclick="filtArch('all')">All</button>
        <button type="button" class="tab" data-arch="aggro" onclick="filtArch('aggro')">Aggro</button>
        <button type="button" class="tab" data-arch="mid" onclick="filtArch('mid')">Mid</button>
        <button type="button" class="tab" data-arch="control" onclick="filtArch('control')">Control</button>
        <div class="search"><input id="q" placeholder="Search…" autocomplete="off"/></div>
      </div>
      <div class="arch-spread">{arches}</div>
      <div id="live-pair-wrs"></div>
    </section>
    <section class="chapter" id="cards">
      <h2>Top commons &amp; uncommons</h2>
      <p class="deck">Graded from 17Lands (GIH preferred). Faces are Scryfall <code>normal</code> - tap or hover to enlarge.</p>
      <div id="live-color-tops" data-gallery="gallery"></div>
    </section>
    <section class="chapter" id="draft" data-path="draft">
      <h2>Draft</h2>
      <div data-pane-group="draft">
        <div class="controls">
          <button type="button" class="tab active" data-pane="p1">P1 Stay open</button>
          <button type="button" class="tab" data-pane="p2">P2 Commit</button>
          <button type="button" class="tab" data-pane="p3">P3 Fix</button>
        </div>
        <div class="pane active" id="draft-p1"><div class="prose"><p>Bombs → removal → efficient threats ({C("Oberth-Class Starship")}, {C("Interstellar Effigy")}) → fixers → signposts.</p></div></div>
        <div class="pane" id="draft-p2"><div class="prose"><p>Commit when you have a clear pair. Prefer BR / BG / RG if blue is contested.</p></div></div>
        <div class="pane" id="draft-p3"><div class="prose"><p>Planet duals, trim the 24th spell, splash only single-pip cards.</p></div></div>
      </div>
    </section>
    <section class="chapter" id="sealed" data-path="sealed">
      <h2>Sealed</h2>
      <div class="prose">
        <ol>
          <li>Sort by removal and bombs first.</li>
          <li>Play Planets.</li>
          <li>Cap Spacecraft at 2–3.</li>
          <li>Landcyclers can support 16 lands.</li>
        </ol>
        <div class="checklist">
          <label class="check"><input type="checkbox" data-key="s1"/> Count unconditional removal</label>
          <label class="check"><input type="checkbox" data-key="s2"/> Build 23/17 (or 24/16)</label>
          <label class="check"><input type="checkbox" data-key="s3"/> Splash only single-pip</label>
        </div>
      </div>
    </section>
    <section class="chapter" id="traps">
      <h2>Traps</h2>
      <p class="deck">Leave these for the table.</p>
      {trap_html}
    </section>
    <section class="chapter sources" id="sources">
      <h2>Sources</h2>
      {shared_sources()}
      <p>Researched Dec 17, 2026 · data generated <span id="data-stamp">{GENERATED}</span>.</p>
    </section>
  </main>
</div>
{foot_html("../../")}
<script src="../../shared/guide-cards.js" defer></script>
</body></html>"""
        return common_head + body

    if style == "b":
        body = f"""
<header class="binder-bar">
  <a class="brand" href="../../">Style B · Binder</a>
  <div class="tabs">
    <button type="button" class="tab path-btn active" data-path="both">Both</button>
    <button type="button" class="tab path-btn" data-path="draft">Draft</button>
    <button type="button" class="tab path-btn" data-path="sealed">Sealed</button>
    <a href="#cards">Top cards</a>
    <a href="#archetypes">Pairs</a>
  </div>
</header>
<div class="binder" id="main">
  <div class="intro-strip" id="top">
    <figure class="banner">
      <img src="{html.escape(HERO_ART)}" alt="Art from {html.escape(HERO)}" width="900" height="400"/>
      <figcaption>art_crop · {html.escape(HERO)} · via Scryfall</figcaption>
    </figure>
    <div class="intro-copy">
      <h1>Star Trek Limited binder</h1>
      <p>Flip the pages: archetypes, best commons, traps. Short notes under the cards. Data {GENERATED} · {GAMES:,} games · baseline {BASELINE:.1f}%.</p>
      <p class="meta">Premier Draft through Feb 2, 2027 · Prefer BR / BG / RG · Cap ships at 2–3</p>
    </div>
  </div>

  <section class="pocket" id="primer" data-search="primer">
    <div class="pocket-head"><h2>Cheat sheet cards</h2><span class="note">Interaction first</span></div>
    <div class="pocket-body">
      <p class="annot">{primer_bits}</p>
      <div class="page-grid">{removal_faces}</div>
    </div>
  </section>

  <section class="pocket" id="archetypes">
    <div class="pocket-head"><h2>Ten pairs</h2><span class="note">Signpost faces + live WR</span></div>
    <div class="pocket-body">
      <div class="controls">
        <button type="button" class="tab active" data-arch="all" onclick="filtArch('all')">All</button>
        <button type="button" class="tab" data-arch="aggro" onclick="filtArch('aggro')">Aggro</button>
        <button type="button" class="tab" data-arch="mid" onclick="filtArch('mid')">Mid</button>
        <button type="button" class="tab" data-arch="control" onclick="filtArch('control')">Control</button>
        <div class="search"><input id="q" placeholder="Filter…" autocomplete="off"/></div>
      </div>
      <div class="arch-binder">{arches}</div>
      <div id="live-pair-wrs" style="margin-top:12px"></div>
    </div>
  </section>

  <section class="pocket" id="cards">
    <div class="pocket-head"><h2>Top C / U by color</h2><span class="note">Tap a face to preview</span></div>
    <div class="pocket-body"><div id="live-color-tops" data-gallery="gallery"></div></div>
  </section>

  <section class="pocket" id="draft" data-path="draft">
    <div class="pocket-head"><h2>Draft notes</h2></div>
    <div class="pocket-body prose">
      <p>P1 stay open on removal and flexible threats. P2 commit to BR/BG/RG when blue is contested. P3 fix with Planets; splash single-pip only.</p>
    </div>
  </section>

  <section class="pocket" id="sealed" data-path="sealed">
    <div class="pocket-head"><h2>Sealed checklist</h2></div>
    <div class="pocket-body">
      <div class="checklist">
        <label class="check"><input type="checkbox" data-key="s1"/> Removal / bombs per color</label>
        <label class="check"><input type="checkbox" data-key="s2"/> 23/17 or 24/16 with cyclers</label>
        <label class="check"><input type="checkbox" data-key="s3"/> Max 2–3 Spacecraft</label>
      </div>
    </div>
  </section>

  <section class="pocket" id="traps">
    <div class="pocket-head"><h2>Trap page</h2></div>
    <div class="pocket-body">{trap_html}</div>
  </section>

  <section class="pocket sources" id="sources">
    <div class="pocket-head"><h2>Sources</h2></div>
    <div class="pocket-body">{shared_sources()}<p>Data <span id="data-stamp">{GENERATED}</span></p></div>
  </section>
</div>
{foot_html("../../")}
<script src="../../shared/guide-cards.js" defer></script>
</body></html>"""
        return common_head + body

    # style C
    body = f"""
<div class="journal">
  <header class="journal-top">
    <a class="brand" href="../../">Field guide · Style C<small>Star Trek · TRK · Limited</small></a>
    <div class="tools">
      <button type="button" class="tab path-btn" data-path="both">Both</button>
      <button type="button" class="tab path-btn" data-path="draft">Draft</button>
      <button type="button" class="tab path-btn" data-path="sealed">Sealed</button>
      <button type="button" onclick="window.print()">Print</button>
      <button type="button" onclick="resetProg()">Reset</button>
    </div>
  </header>
  <figure class="field-plate">
    <img class="art" src="{html.escape(HERO_ART)}" alt="Art from {html.escape(HERO)}" width="1200" height="500"/>
    <figcaption>
      <span>Specimen plate · art_crop · <a href="{html.escape(HERO_URI)}" target="_blank" rel="noopener">{html.escape(HERO)}</a></span>
      <span>via Scryfall</span>
    </figcaption>
  </figure>
  <div class="entry" id="top">
    <div class="stamp">ENTRY · {GENERATED}</div>
    <h1>Star Trek field notes</h1>
    <p class="standfirst">A planeswalker’s almanac for Premier Draft: which pairs hold up, which commons earn their sleeve, which museum pieces to pass.</p>
    <p class="log">{GAMES:,} games logged · baseline {BASELINE:.1f}% · through Feb 2, 2027</p>
  </div>

  <section class="chapter" id="primer" data-search="primer">
    <h2>Opening brief</h2>
    <p class="deck">Before you sit down.</p>
    <div class="ruled">{primer_bits}</div>
    <div class="specimen-grid">{"".join(f'<div class="specimen">{face(n)}</div>' for n in REMOVAL)}</div>
  </section>

  <section class="chapter" id="overview">
    <h2>Set terrain</h2>
    <div class="ruled">
      <p>Universes Beyond Limited that wants to escalate. Station ships if you must, but red pairs will race you. Planet duals fix and feed Strange New Worlds. Cap Spacecraft at two or three.</p>
    </div>
  </section>

  <section class="chapter" id="archetypes">
    <h2>Color-pair specimens</h2>
    <p class="deck">Signposts face-up; rates from 17Lands.</p>
    <div class="controls">
      <button type="button" class="tab active" data-arch="all" onclick="filtArch('all')">All</button>
      <button type="button" class="tab" data-arch="aggro" onclick="filtArch('aggro')">Aggro</button>
      <button type="button" class="tab" data-arch="mid" onclick="filtArch('mid')">Mid</button>
      <button type="button" class="tab" data-arch="control" onclick="filtArch('control')">Control</button>
      <div class="search"><input id="q" placeholder="Search the log…" autocomplete="off"/></div>
    </div>
    <div class="arch-log">{arches}</div>
    <div id="live-pair-wrs"></div>
  </section>

  <section class="chapter" id="cards">
    <h2>Commons cabinet</h2>
    <p class="deck">Best C/U by color - tap a specimen to preview the full face.</p>
    <div id="live-color-tops" data-gallery="specimen"></div>
  </section>

  <section class="chapter" id="draft" data-path="draft">
    <h2>Draft log</h2>
    <div class="ruled">
      <p>Pack 1: bombs, removal, efficient threats, fixers, then signposts. Pack 2: commit; cut the opposite lane. Pack 3: Planets and single-pip splashes.</p>
    </div>
  </section>

  <section class="chapter" id="sealed" data-path="sealed">
    <h2>Sealed kit</h2>
    <div class="checklist">
      <label class="check"><input type="checkbox" data-key="s1"/> Removal counted</label>
      <label class="check"><input type="checkbox" data-key="s2"/> 23/17 locked</label>
      <label class="check"><input type="checkbox" data-key="s3"/> Ships capped</label>
    </div>
  </section>

  <section class="chapter" id="traps">
    <h2>Warned specimens</h2>
    {trap_html}
  </section>

  <section class="chapter sources" id="sources">
    <h2>Citations</h2>
    {shared_sources()}
    <p>Field notes Dec 17, 2026 · data <span id="data-stamp">{GENERATED}</span></p>
  </section>

  {foot_html("../../")}
</div>
<script src="../../shared/guide-cards.js" defer></script>
</body></html>"""
    return common_head + body


def std_face(name: str) -> str:
    return card_face(STD_CM, name)


def load_deck(name: str) -> str:
    return (ROOT / "docs" / "data" / "standard" / EDITION / name).read_text(encoding="utf-8").strip() + "\n"


DECKS = [
    {
        "slug": "abzan-superfriends",
        "title": "Abzan Lifegain Superfriends",
        "colors": "WBG · off-meta",
        "why": "Creatureless planeswalker pile that loops loyalty into life - the oddball control deck that makes people scoop.",
        "plan": "Stall with Authority / High Noon / Starcage, grow walkers via Way of the Mentor + Way of the Paradox, then bury them under tokens or ultimates.",
        "evidence": '<a href="https://www.youtube.com/watch?v=FOyyAtjdDmY" target="_blank" rel="noopener">Adriano ~16–11</a> · <a href="https://www.youtube.com/watch?v=VwUAyYGHi7U" target="_blank" rel="noopener">PowrDragn Dec 15</a>',
        "keys": ["Way of the Mentor", "Way of the Paradox", "Ajani Resolute", "United Battlefront", "Pinnacle Starcage"],
        "file": "abzan-superfriends.txt",
        "note": "Composite 60 from Adriano / PowrDragn lines. Verified Standard-legal, 60 cards (Dec 17, 2026).",
    },
    {
        "slug": "temur-kona",
        "title": "Temur Kona Omniscience",
        "colors": "URG · combo",
        "why": "Kona cheats Omniscience into play. Unfair by design - and it still posts Challenge finishes.",
        "plan": "Land Kona, put Omniscience onto the battlefield from hand, then bury them in free spells.",
        "evidence": '<a href="https://magicmeta.net/formats/standard/archetypes/temur-kona/decks/mindartis-2026-12-03-2" target="_blank" rel="noopener">Mindartis 6–2 Challenge</a> (Dec 3, 2026)',
        "keys": ["Kona, Rescue Beastie", "Omniscience", "Formidable Speaker", "Stock Up"],
        "file": "temur-kona.txt",
        "note": "Maindeck from Mindartis Dec 3 Challenge 16. Sideboard omitted for BO1. Verified 60 + Standard-legal.",
    },
    {
        "slug": "azorius-theorist",
        "title": "Azorius Theorist Control",
        "colors": "WU · quirky control",
        "why": "Jace-theoretic control with Countersculpt and The Theorist - oddball answers, not white aggro.",
        "plan": "Answer cheaply, sculpt the stack, bury midrange under Theorist value and wraths.",
        "evidence": '<a href="https://aetherhub.com/Metagame/Standard-BO1/Deck/azorius-1442485/" target="_blank" rel="noopener">AetherHub Azorius sample</a>',
        "keys": ["The Theorist, Jace Beleren", "Countersculpt", "Jace's Machinations", "No More Lies", "Day of Judgment"],
        "file": "azorius-theorist.txt",
        "note": "From AetherHub Standard BO1 Azorius sample. Verified 60 + Standard-legal (Dec 17, 2026).",
    },
]


def deck_section(style: str, d: dict) -> str:
    fan = card_fan(STD_CM, d["keys"])
    deck = html.escape(load_deck(d["file"]))
    keys = "".join(f"<li>{html.escape(k)}</li>" for k in d["keys"])
    if style == "a":
        cls = "deck-feature"
    elif style == "b":
        cls = "pocket deck-pocket"
    else:
        cls = "deck-entry"
    inner = f"""
  <h3>{html.escape(d["title"])}</h3>
  <p class="why">{html.escape(d["why"])}</p>
  <p class="evidence"><strong>{html.escape(d["colors"])}</strong> · {d["evidence"]}</p>
  {fan}
  <div class="deck-cols">
    <div>
      <p>{html.escape(d["plan"])}</p>
      <ul>{keys}</ul>
      <p style="font-size:12px;opacity:.8">{html.escape(d["note"])}</p>
    </div>
    <div class="decklist-box">
      <pre data-deck>{deck}</pre>
      <button type="button" class="copy-btn" onclick="copyDeck(this)">Copy for Arena</button>
    </div>
  </div>
"""
    if style == "b":
        return f'<section class="{cls}" id="{d["slug"]}" data-search="{html.escape(d["title"].lower())}"><div class="pocket-head"><h2>{html.escape(d["title"])}</h2><span class="note">{html.escape(d["colors"])}</span></div><div class="pocket-body">{inner}</div></section>'
    return f'<article class="{cls}" id="{d["slug"]}" data-search="{html.escape(d["title"].lower())}">{inner}</article>'


def build_spotlight(style: str) -> str:
    decks = "\n".join(deck_section(style, d) for d in DECKS)
    data = "../../../../../data"
    storage = f"std-offbeat-edition-{EDITION.replace('-', '')}-{style}"
    hero = (STD_CM.get("Ajani Resolute") or {}).get("art_crop") or ""
    hero_uri = (STD_CM.get("Ajani Resolute") or {}).get("uri") or "#"
    common_head = f"""<!DOCTYPE html>
<html lang="en" data-storage-key="{storage}" data-cardmap="{data}/standard/{EDITION}/cardmap.json">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>Standard BO1 Offbeat - {EDITION} · Style {style.upper()} | mtg-guides</title>
<meta name="description" content="Weekly Standard Best-of-One offbeat spotlight with Arena lists and Scryfall card images."/>
<link rel="stylesheet" href="../../style.css"/>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
"""
    blurb = "Three off-meta decks that are still competitive in Best-of-One: Abzan Superfriends, Temur Kona, and Azorius Theorist."

    if style == "a":
        return common_head + f"""
<header class="masthead">
  <a class="issue" href="../../../">mtg-guides · <em>Style A · Offbeat</em></a>
  <nav>
    <a href="#abzan-superfriends">Superfriends</a>
    <a href="#temur-kona">Kona</a>
    <a href="#azorius-theorist">Theorist</a>
  </nav>
</header>
<figure class="feature-hero">
  <img class="art" src="{html.escape(hero)}" alt="Art from Ajani Resolute" width="1200" height="560"/>
  <figcaption>Feature art (art_crop): <a href="{html.escape(hero_uri)}" target="_blank" rel="noopener">Ajani Resolute</a> · via Scryfall</figcaption>
</figure>
<div class="lede-block" id="main">
  <p class="kicker">Standard BO1 · week of Dec 17, 2026</p>
  <h1>Off the beaten path</h1>
  <p class="standfirst">{blurb}</p>
  <div class="byline"><span>Oddball control &amp; combo · full Arena lists</span></div>
</div>
<div class="page" style="max-width:900px">
{decks}
  <section class="chapter sources" id="sources">
    <h2>Sources</h2>
    <ul>
      <li>YouTube brewers (linked per deck) - use descriptions/lists; summarize takes.</li>
      <li>Public meta: <a href="https://aetherhub.com/" target="_blank" rel="noopener">AetherHub</a>, MTGGoldfish / Untapped public pages, MTG Arena Zone.</li>
      <li>Community: <a href="https://www.reddit.com/r/spikes/" target="_blank" rel="noopener">r/spikes</a>, <a href="https://www.reddit.com/r/MagicArena/" target="_blank" rel="noopener">r/MagicArena</a>.</li>
    </ul>
  </section>
</div>
{foot_html("../../../")}
<script src="../../../shared/guide-cards.js" defer></script>
</body></html>"""

    if style == "b":
        return common_head + f"""
<header class="binder-bar">
  <a class="brand" href="../../../">Style B · Offbeat binder</a>
  <div class="tabs">
    <a href="#abzan-superfriends">Superfriends</a>
    <a href="#temur-kona">Kona</a>
    <a href="#azorius-theorist">Theorist</a>
  </div>
</header>
<div class="binder" id="main">
  <div class="intro-strip">
    <figure class="banner">
      <img src="{html.escape(hero)}" alt="Ajani Resolute art" width="900" height="360"/>
      <figcaption>art_crop · Ajani Resolute</figcaption>
    </figure>
    <div class="intro-copy">
      <h1>Offbeat BO1 pages</h1>
      <p>{blurb}</p>
      <p class="meta">Week of Dec 17, 2026 · Copy any list into Arena</p>
    </div>
  </div>
{decks}
</div>
{foot_html("../../../")}
<script src="../../../shared/guide-cards.js" defer></script>
</body></html>"""

    return common_head + f"""
<div class="journal">
  <header class="journal-top">
    <a class="brand" href="../../../">Field guide · Offbeat<small>Standard BO1 · {EDITION}</small></a>
    <div class="tools"><a class="tool" href="#abzan-superfriends">WBG</a><a class="tool" href="#temur-kona">URG</a><a class="tool" href="#azorius-theorist">WU</a></div>
  </header>
  <figure class="field-plate">
    <img class="art" src="{html.escape(hero)}" alt="Ajani Resolute" width="1200" height="480"/>
    <figcaption><span>Specimen · Ajani Resolute · art_crop</span><span>via Scryfall</span></figcaption>
  </figure>
  <div class="entry" id="main">
    <div class="stamp">WEEKLY · {EDITION}</div>
    <h1>Off the beaten path</h1>
    <p class="standfirst">{blurb}</p>
  </div>
  <div class="chapter">{decks}</div>
  {foot_html("../../../")}
</div>
<script src="../../../shared/guide-cards.js" defer></script>
</body></html>"""


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    print(f"wrote {path.relative_to(ROOT)} ({path.stat().st_size} bytes)")


def styles_index() -> str:
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>Visual directions - mtg-guides</title>
<style>
  body { margin: 0; background: #000; color: #e8eef5; font-family: system-ui, sans-serif; }
  main { max-width: 980px; margin: 0 auto; padding: 32px 20px 64px; }
  h1 { font-size: clamp(1.6rem, 4vw, 2.2rem); margin: 0 0 8px; }
  .lede { color: #8a9bb0; margin: 0 0 28px; max-width: 42em; }
  h2.group { font-size: 12px; letter-spacing: 0.12em; text-transform: uppercase; color: #4fd0e0; margin: 28px 0 12px; }
  .grid { display: grid; gap: 12px; }
  @media (min-width: 720px) { .grid { grid-template-columns: repeat(3, 1fr); } }
  @media (min-width: 900px) { .grid.four { grid-template-columns: repeat(2, 1fr); } }
  article { background: #0a0c10; border: 1px solid #1c2430; padding: 14px; }
  article.hot { border-color: #4fd0e0; }
  article h3 { margin: 0 0 6px; font-size: 1.05rem; }
  article p { margin: 0 0 10px; font-size: 0.9rem; color: #8a9bb0; }
  article a { display: inline-block; margin: 3px 10px 3px 0; color: #4fd0e0; }
  .back { margin-top: 28px; font-size: 0.9rem; }
  .back a { color: #8a9bb0; }
</style>
</head>
<body>
<main>
  <h1>Visual directions</h1>
  <p class="lede">Archived visual directions - not linked from the live site nav. The live site uses the notebook (charcoal default, cool toggle). <strong>D · Cinematic</strong> is kept as a reference for future sites. A–C and E–G remain as working previews.</p>

  <h2 class="group">New - bold on black</h2>
  <div class="grid four">
    <article class="hot">
      <h3>G · Notebook (charcoal · default)</h3>
      <p>Single right-hand page, spine at the left edge. Charcoal dot grid, sleeved cards, jotted notes.</p>
      <a href="g/star-trek/">Star Trek</a>
      <a href="g/standard-bo1-offbeat/2026-12-17/">BO1 Offbeat</a>
    </article>
    <article class="hot">
      <h3>G · Notebook (cool page)</h3>
      <p>Same notebook, cool off-white page toggle.</p>
      <a href="g-cool/star-trek/">Star Trek</a>
      <a href="g-cool/standard-bo1-offbeat/2026-12-17/">BO1 Offbeat</a>
    </article>
    <article>
      <h3>D · Cinematic</h3>
      <p>Huge art, scroll storytelling, sparse text, Trek command type.</p>
      <a href="d/star-trek/">Star Trek</a>
      <a href="d/standard-bo1-offbeat/2026-12-17/">BO1 Offbeat</a>
    </article>
    <article>
      <h3>E · Arcade HUD</h3>
      <p>Neon cyan/gold mission-select UI, chunky panels.</p>
      <a href="e/star-trek/">Star Trek</a>
      <a href="e/standard-bo1-offbeat/2026-12-17/">BO1 Offbeat</a>
    </article>
    <article>
      <h3>F · Gallery wall</h3>
      <p>Masonry faces, bold color-blocked sections.</p>
      <a href="f/star-trek/">Star Trek</a>
      <a href="f/standard-bo1-offbeat/2026-12-17/">BO1 Offbeat</a>
    </article>
  </div>

  <h2 class="group">Earlier round (kept)</h2>
  <div class="grid">
    <article>
      <h3>A · Magazine</h3>
      <p>Editorial serif feature.</p>
      <a href="a/star-trek/">Star Trek</a>
    </article>
    <article>
      <h3>B · Binder</h3>
      <p>Pocket-page gallery.</p>
      <a href="b/star-trek/">Star Trek</a>
    </article>
    <article>
      <h3>C · Field guide</h3>
      <p>Parchment almanac.</p>
      <a href="c/star-trek/">Star Trek</a>
    </article>
  </div>
  <p class="back"><a href="../../">← mtg-guides home</a> · unlisted archive</p>
</main>
</body>
</html>
"""


def main() -> None:
    base = ROOT / "docs" / "archive" / "styles"
    for style in ("a", "b", "c"):
        write(base / style / "star-trek" / "index.html", build_trk(style))
        write(
            base / style / "standard-bo1-offbeat" / EDITION / "index.html",
            build_spotlight(style),
        )
    write(base / "index.html", styles_index())


if __name__ == "__main__":
    main()
