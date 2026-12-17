#!/usr/bin/env python3
"""Build the weekly Standard BO1 offbeat spotlight edition page."""

from __future__ import annotations

import html
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EDITION = "2026-12-17"
DATA = ROOT / "docs" / "data" / "standard" / EDITION
OUT_DIR = ROOT / "docs" / "standard-bo1-offbeat" / EDITION
INDEX_OUT = ROOT / "docs" / "standard-bo1-offbeat" / "index.html"


def load(name: str) -> str:
    return (DATA / name).read_text(encoding="utf-8").strip() + "\n"


def deck_block(
    *,
    slug: str,
    title: str,
    colors: str,
    why: str,
    wins: str,
    evidence: str,
    keys: list[str],
    deck_file: str,
    source_note: str,
) -> str:
    deck = html.escape(load(deck_file))
    keys_html = "".join(f"<li>{k}</li>" for k in keys)
    return f"""
<article class="deck" id="{slug}" data-search="{html.escape(title.lower())}">
  <div class="deck-head">
    <h3>{html.escape(title)}</h3>
    <span class="badge">{html.escape(colors)}</span>
  </div>
  <p class="deck-why">{why}</p>
  <div class="deck-meta">
    <span>{wins}</span>
    <span>·</span>
    <span>{evidence}</span>
  </div>
  <div class="deck-cols">
    <div>
      <h4 style="margin:0 0 8px;font-family:var(--font-display);font-size:13px;letter-spacing:.08em;text-transform:uppercase;color:var(--accent)">How it wins</h4>
      <p class="prose" style="margin:0 0 12px">{source_note}</p>
      <h4 style="margin:0 0 8px;font-family:var(--font-display);font-size:13px;letter-spacing:.08em;text-transform:uppercase;color:var(--accent)">Key cards</h4>
      <ul class="key-cards">{keys_html}</ul>
    </div>
    <div class="decklist-box">
      <pre data-deck>{deck}</pre>
      <button type="button" class="copy-btn" onclick="copyDeck(this)">Copy for Arena</button>
    </div>
  </div>
</article>
"""


DECKS = [
    deck_block(
        slug="abzan-superfriends",
        title="Abzan Lifegain Superfriends",
        colors="WBG · off-meta control",
        why="Creatureless planeswalker pile that loops loyalty into life and life into loyalty. The oddball control deck that makes people scoop.",
        wins="How it wins: stall with Authority / High Noon / Starcage, grow walkers via Way of the Mentor + Way of the Paradox, then tokens or ultimate pressure.",
        evidence='Evidence: Adriano MTG Abzan list ~16–11 on Arena (Dec 2026) · PowrDragn Abzan Superfriends feature (Dec 15) · related Naya 5–1 (MtGDvd, Dec 16)',
        keys=[
            "<strong>Way of the Mentor</strong> + <strong>Way of the Paradox</strong> — the engine; every activation pays itself back.",
            "<strong>Ajani Resolute</strong> / <strong>Ajani Unrelenting</strong> — life and counters that snowball the Ways.",
            "<strong>United Battlefront</strong> — tutors nearly every permanent in the deck.",
            "<strong>Pinnacle Starcage</strong> / <strong>Authority of the Consuls</strong> — buy time against aggro.",
        ],
        deck_file="abzan-superfriends.txt",
        source_note=(
            "Composite 60 for current Standard, rebuilt from Adriano’s Abzan lifegain-superfriends "
            "line and PowrDragn’s Dec 15 list (Ways + Ajani package). Manabase updated to "
            "Standard-legal duals only. Verified 60 cards, all Standard-legal on Dec 17, 2026."
        ),
    ),
    deck_block(
        slug="temur-kona",
        title="Temur Kona Omniscience",
        colors="URG · combo",
        why="Rescue Beastie cheats huge threats — and eventually Omniscience — into play. Not a fair midrange deck; a one-card combo that still posts Challenge results.",
        wins="How it wins: land Kona, put Omniscience (or a fatty) onto the battlefield from hand, then bury them in free spells / dragons.",
        evidence='Evidence: Mindartis 6–2 (#2 of 27) — Standard Challenge 16, Dec 3, 2026 (MTGO)',
        keys=[
            "<strong>Kona, Rescue Beastie</strong> — the cheat engine.",
            "<strong>Omniscience</strong> — the dream put-into-play target.",
            "<strong>Formidable Speaker</strong> / <strong>Stock Up</strong> — find the pieces.",
            "<strong>Cavern of Souls</strong> + <strong>Starting Town</strong> — uncounterable Kona / mana.",
        ],
        deck_file="temur-kona.txt",
        source_note=(
            "Maindeck copied from Mindartis’s Dec 3 Challenge list (magicmeta.net). "
            "Sideboard omitted for BO1. Verified 60 cards, all Standard-legal on Dec 17, 2026."
        ),
    ),
    deck_block(
        slug="azorius-theorist",
        title="Azorius Theorist Control",
        colors="WU · quirky control",
        why="Not the default white aggro pile — a Jace-theorist control deck that wins with Countersculpt loops, Machinations, and The Theorist as a card-advantage engine.",
        wins="How it wins: answer everything cheaply, sculpt the stack, then bury midrange under Theorist value and wraths.",
        evidence='Evidence: AetherHub Azorius meta sample (~3.5% share) with multiple BO1 lists clearing 60%+ in mid–large samples (e.g. 101–54, 43–19)',
        keys=[
            "<strong>The Theorist, Jace Beleren</strong> — the namesake planeswalker.",
            "<strong>Countersculpt</strong> + <strong>Jace's Machinations</strong> — FRA interaction suite.",
            "<strong>No More Lies</strong> / <strong>Consult the Star Charts</strong> — cheap answers and selection.",
            "<strong>Day of Judgment</strong> — the reset button.",
        ],
        deck_file="azorius-theorist.txt",
        source_note=(
            "Maindeck from AetherHub Standard BO1 Azorius sample "
            "(aetherhub.com/Metagame/Standard-BO1/Deck/azorius-1442485/). "
            "Verified 60 cards, all Standard-legal on Dec 17, 2026."
        ),
    ),
]

# Fix evidence/why - I mixed wins into wrong fields. Let me clean in the HTML template instead.
# Actually looking at my deck_block - `wins` field is used as first meta line and I put "How it wins:" there.
# And `why` is the fun blurb. Let me restructure the template usage.

EDITION_HTML = f"""<!DOCTYPE html>
<html lang="en" data-storage-key="std-offbeat-{EDITION}">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>Standard BO1 Offbeat — {EDITION} | mtg-guides</title>
<meta name="description" content="Weekly Standard Best-of-One spotlight: 3 off-meta decks that still win — Superfriends, Temur Kona, Azorius Theorist."/>
<link rel="preconnect" href="https://fonts.googleapis.com"/>
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin/>
<link href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;600;700&family=IBM+Plex+Mono:wght@400;600&family=Syne:wght@600;700&display=swap" rel="stylesheet"/>
<link rel="stylesheet" href="../../assets/guide.css"/>
<link rel="stylesheet" href="../../assets/themes/standard.css"/>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="topbar">
  <a class="brand" href="../../"><div class="brand-mark">BO1</div><div class="brand-text"><strong>Off the beaten path</strong><span>Standard Best-of-One · weekly</span></div></a>
  <div class="topbar-meta">
    <span class="status-pill">Week of Dec 17, 2026</span>
    <button type="button" class="ghost-btn" onclick="window.print()">Print</button>
  </div>
</header>

<div class="page">
  <header class="hero" id="top">
    <div class="hero-inner">
      <div class="eyebrow">Not the meta report · three decks worth trying</div>
      <h1>Oddball decks that still <em>win games.</em></h1>
      <p class="lede">Each week: 3–4 Standard BO1 decks that are not the top of the meta chart — but have public results, a clear plan, and a full Arena import list. Built for the player who already knows Mono-White exists.</p>
      <div class="hero-actions">
        <a class="btn btn-primary" href="#abzan-superfriends">Jump to Superfriends</a>
        <a class="btn btn-secondary" href="../">All editions</a>
      </div>
      <div class="data-banner">
        <strong>How this edition was built.</strong>
        Deck picks and prose are agent-authored. Each list was checked with
        <code>scripts/validate_decklist.py</code> against Scryfall Standard legality (60 cards).
        Evidence links to public ladder / Challenge results or credited creators — not invented win rates.
        Past editions stay archived under this folder.
      </div>
    </div>
  </header>

  <div class="primer" id="primer">
    <div class="primer-head">
      <h2>This week’s shortlist</h2>
      <p>Dec 17, 2026</p>
    </div>
    <div class="primer-grid">
      <div class="primer-block">
        <h3>1 · Abzan Superfriends</h3>
        <ul><li>Creatureless loyalty engine</li><li>Best “make them concede” vibe</li></ul>
      </div>
      <div class="primer-block">
        <h3>2 · Temur Kona</h3>
        <ul><li>Omniscience cheat</li><li>Challenge top-finish proof</li></ul>
      </div>
      <div class="primer-block">
        <h3>3 · Azorius Theorist</h3>
        <ul><li>Jace control, not white weenie</li><li>Solid mid-meta BO1 samples</li></ul>
      </div>
    </div>
  </div>

  <main id="main">
    <section class="section">
      <div class="section-head"><h2>Featured decks</h2><span class="badge">Copy → Arena</span></div>
      {"".join(DECKS)}
    </section>

    <section class="section" id="sources">
      <div class="section-head"><h2>Sources</h2></div>
      <div class="sources">
        <ul>
          <li>Adriano MTG — Abzan Lifegain Superfriends (Dec 9, 2026) — <a href="https://www.youtube.com/watch?v=FOyyAtjdDmY" target="_blank" rel="noopener">match video</a></li>
          <li>PowrDragn — Abzan Superfriends (Dec 15, 2026) — <a href="https://www.youtube.com/watch?v=VwUAyYGHi7U" target="_blank" rel="noopener">feature</a></li>
          <li>MtGDvd — Naya Superfriends 5–1 (Dec 16, 2026) — <a href="https://mtgdecks.net/Standard/naya-superfriends-decklist-by-mtgdvd-3225896" target="_blank" rel="noopener">deck page</a></li>
          <li>Mindartis — Temur Kona 6–2, Standard Challenge 16 (Dec 3, 2026) — <a href="https://magicmeta.net/formats/standard/archetypes/temur-kona/decks/mindartis-2026-12-03-2" target="_blank" rel="noopener">list</a></li>
          <li>AetherHub — Azorius BO1 sample — <a href="https://aetherhub.com/Metagame/Standard-BO1/Deck/azorius-1442485/" target="_blank" rel="noopener">metagame deck</a></li>
          <li>Scryfall — Standard legality checks</li>
        </ul>
      </div>
    </section>
  </main>
</div>

<footer class="foot">
  <p>Unofficial Fan Content permitted under the <a href="https://company.wizards.com/en/legal/fancontentpolicy" target="_blank" rel="noopener">Fan Content Policy</a>. Not approved/endorsed by Wizards. Portions of the materials used are property of Wizards of the Coast. ©Wizards of the Coast LLC.</p>
  <p><a href="../../#how">How these guides are made</a></p>
</footer>
<script src="../../assets/guide.js" defer></script>
</body>
</html>
"""

# Clean up the awkward wins/evidence fields in deck_block - the current DECKS already have content
# but `wins` was misused. Looking at deck_block template:
# deck-why = why
# deck-meta = wins · evidence
# That's fine if wins is a short tag. Let me fix DECKS to have cleaner meta.

INDEX_HTML = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>Standard BO1 Offbeat — editions | mtg-guides</title>
<link rel="preconnect" href="https://fonts.googleapis.com"/>
<link href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;600;700&family=Syne:wght@700&display=swap" rel="stylesheet"/>
<link rel="stylesheet" href="../assets/guide.css"/>
<link rel="stylesheet" href="../assets/themes/standard.css"/>
</head>
<body>
<header class="topbar">
  <a class="brand" href="../"><div class="brand-mark">BO1</div><div class="brand-text"><strong>Off the beaten path</strong><span>Standard Best-of-One · archive</span></div></a>
</header>
<div class="page">
  <header class="hero">
    <div class="hero-inner">
      <div class="eyebrow">Weekly editions</div>
      <h1>Off-meta Standard, <em>on purpose.</em></h1>
      <p class="lede">A rotating spotlight of 3–4 competitive-enough oddballs for Arena Best-of-One — with Arena import lists and sources.</p>
      <div class="edition-nav">
        <a class="current" href="./{EDITION}/">Dec 17, 2026 — current</a>
      </div>
    </div>
  </header>
</div>
<footer class="foot">
  <p>Unofficial Fan Content permitted under the <a href="https://company.wizards.com/en/legal/fancontentpolicy" target="_blank" rel="noopener">Fan Content Policy</a>. Not approved/endorsed by Wizards.</p>
</footer>
</body>
</html>
"""

# Rebuild DECKS with cleaner fields
DECKS = [
    deck_block(
        slug="abzan-superfriends",
        title="Abzan Lifegain Superfriends",
        colors="WBG · off-meta",
        why="Creatureless planeswalker pile that loops loyalty into life and life into loyalty — the oddball control deck that makes people scoop.",
        wins="Stall → grow walkers → tokens / ultimates",
        evidence='<a href="https://www.youtube.com/watch?v=FOyyAtjdDmY" target="_blank" rel="noopener">Adriano ~16–11</a> · <a href="https://www.youtube.com/watch?v=VwUAyYGHi7U" target="_blank" rel="noopener">PowrDragn Dec 15</a> · <a href="https://mtgdecks.net/Standard/naya-superfriends-decklist-by-mtgdvd-3225896" target="_blank" rel="noopener">Naya 5–1</a>',
        keys=[
            "<strong>Way of the Mentor</strong> + <strong>Way of the Paradox</strong> — the engine.",
            "<strong>Ajani Resolute</strong> / <strong>Ajani Unrelenting</strong> — snowball loyalty.",
            "<strong>United Battlefront</strong> — tutors almost every permanent.",
            "<strong>Pinnacle Starcage</strong> / <strong>Authority of the Consuls</strong> — buy time.",
        ],
        deck_file="abzan-superfriends.txt",
        source_note=(
            "Composite 60 rebuilt from Adriano’s Abzan lifegain-superfriends line and PowrDragn’s Dec 15 "
            "feature (Ways + Ajani package). Manabase restricted to Standard-legal lands. "
            "Verified 60 cards, all Standard-legal on Dec 17, 2026 via Scryfall."
        ),
    ),
    deck_block(
        slug="temur-kona",
        title="Temur Kona Omniscience",
        colors="URG · combo",
        why="Kona cheats Omniscience (or a fatty) into play. Unfair by design — and it still posts Challenge finishes.",
        wins="Kona → Omniscience → free spells",
        evidence='<a href="https://magicmeta.net/formats/standard/archetypes/temur-kona/decks/mindartis-2026-12-03-2" target="_blank" rel="noopener">Mindartis 6–2 Challenge</a> (Dec 3, 2026)',
        keys=[
            "<strong>Kona, Rescue Beastie</strong> — the cheat engine.",
            "<strong>Omniscience</strong> — primary put-into-play target.",
            "<strong>Formidable Speaker</strong> / <strong>Stock Up</strong> — find pieces.",
            "<strong>Cavern of Souls</strong> — uncounterable Kona.",
        ],
        deck_file="temur-kona.txt",
        source_note=(
            "Maindeck from Mindartis’s Dec 3 Standard Challenge 16 list. Sideboard omitted for BO1. "
            "Verified 60 cards, all Standard-legal on Dec 17, 2026 via Scryfall."
        ),
    ),
    deck_block(
        slug="azorius-theorist",
        title="Azorius Theorist Control",
        colors="WU · quirky control",
        why="A Jace-theoretic control deck — Countersculpt, Machinations, and The Theorist — for when you want oddball control that isn’t just ‘play white aggro.’",
        wins="Cheap answers → Theorist value → wraths",
        evidence='<a href="https://aetherhub.com/Metagame/Standard-BO1/Deck/azorius-1442485/" target="_blank" rel="noopener">AetherHub Azorius sample</a> (~3.5% share; multiple 60%+ BO1 runs)',
        keys=[
            "<strong>The Theorist, Jace Beleren</strong> — card-advantage engine.",
            "<strong>Countersculpt</strong> + <strong>Jace's Machinations</strong> — FRA suite.",
            "<strong>No More Lies</strong> / <strong>Consult the Star Charts</strong> — interaction + selection.",
            "<strong>Day of Judgment</strong> — reset.",
        ],
        deck_file="azorius-theorist.txt",
        source_note=(
            "Maindeck from the AetherHub Standard BO1 Azorius sample linked above. "
            "Verified 60 cards, all Standard-legal on Dec 17, 2026 via Scryfall."
        ),
    ),
]

EDITION_HTML = f"""<!DOCTYPE html>
<html lang="en" data-storage-key="std-offbeat-{EDITION}">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>Standard BO1 Offbeat — {EDITION} | mtg-guides</title>
<meta name="description" content="Weekly Standard Best-of-One spotlight: Abzan Superfriends, Temur Kona Omniscience, and Azorius Theorist Control."/>
<link rel="preconnect" href="https://fonts.googleapis.com"/>
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin/>
<link href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;600;700&family=IBM+Plex+Mono:wght@400;600&family=Syne:wght@600;700&display=swap" rel="stylesheet"/>
<link rel="stylesheet" href="../../assets/guide.css"/>
<link rel="stylesheet" href="../../assets/themes/standard.css"/>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="topbar">
  <a class="brand" href="../../"><div class="brand-mark">BO1</div><div class="brand-text"><strong>Off the beaten path</strong><span>Standard Best-of-One · weekly</span></div></a>
  <div class="topbar-meta">
    <span class="status-pill">Week of Dec 17, 2026</span>
    <button type="button" class="ghost-btn" onclick="window.print()">Print</button>
  </div>
</header>

<div class="page">
  <header class="hero" id="top">
    <div class="hero-inner">
      <div class="eyebrow">Not the meta report · three decks worth trying</div>
      <h1>Oddball decks that still <em>win games.</em></h1>
      <p class="lede">Each week: Standard BO1 decks that are not the top of the chart — but have public results, a clear plan, and a full Arena import list.</p>
      <div class="hero-actions">
        <a class="btn btn-primary" href="#abzan-superfriends">Jump to Superfriends</a>
        <a class="btn btn-secondary" href="../">All editions</a>
      </div>
      <div class="data-banner">
        <strong>How this edition was built.</strong>
        Deck picks and prose are agent-authored. Each list was checked with
        <code>scripts/validate_decklist.py</code> against Scryfall Standard legality (60 cards).
        Evidence links to public results or credited creators. Past editions stay archived here.
      </div>
    </div>
  </header>

  <div class="primer" id="primer">
    <div class="primer-head">
      <h2>This week’s shortlist</h2>
      <p>Dec 17, 2026</p>
    </div>
    <div class="primer-grid">
      <div class="primer-block">
        <h3>1 · Abzan Superfriends</h3>
        <ul><li>Creatureless loyalty engine</li><li>Best “make them concede” vibe</li></ul>
      </div>
      <div class="primer-block">
        <h3>2 · Temur Kona</h3>
        <ul><li>Omniscience cheat</li><li>Challenge top-finish proof</li></ul>
      </div>
      <div class="primer-block">
        <h3>3 · Azorius Theorist</h3>
        <ul><li>Jace control, not white weenie</li><li>Mid-meta BO1 samples</li></ul>
      </div>
    </div>
  </div>

  <main id="main">
    <section class="section">
      <div class="section-head"><h2>Featured decks</h2><span class="badge">Copy → Arena</span></div>
      {"".join(DECKS)}
    </section>

    <section class="section" id="sources">
      <div class="section-head"><h2>Sources</h2></div>
      <div class="sources">
        <ul>
          <li>Adriano MTG — Abzan Lifegain Superfriends (Dec 9, 2026)</li>
          <li>PowrDragn — Abzan Superfriends (Dec 15, 2026)</li>
          <li>MtGDvd — Naya Superfriends 5–1 (Dec 16, 2026)</li>
          <li>Mindartis — Temur Kona 6–2, Standard Challenge 16 (Dec 3, 2026)</li>
          <li>AetherHub — Azorius BO1 metagame sample</li>
          <li>Scryfall — Standard legality checks</li>
        </ul>
      </div>
    </section>
  </main>
</div>

<footer class="foot">
  <p>Unofficial Fan Content permitted under the <a href="https://company.wizards.com/en/legal/fancontentpolicy" target="_blank" rel="noopener">Fan Content Policy</a>. Not approved/endorsed by Wizards. Portions of the materials used are property of Wizards of the Coast. ©Wizards of the Coast LLC.</p>
  <p><a href="../../#how">How these guides are made</a></p>
</footer>
<script src="../../assets/guide.js" defer></script>
</body>
</html>
"""

OUT_DIR.mkdir(parents=True, exist_ok=True)
(OUT_DIR / "index.html").write_text(EDITION_HTML, encoding="utf-8")
INDEX_OUT.write_text(INDEX_HTML, encoding="utf-8")
print(f"wrote {OUT_DIR / 'index.html'} ({(OUT_DIR / 'index.html').stat().st_size} bytes)")
print(f"wrote {INDEX_OUT}")
