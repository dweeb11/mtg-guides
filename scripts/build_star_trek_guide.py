#!/usr/bin/env python3
"""Build docs/star-trek/index.html from cardmap + researched prose."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from lib_cards import card_anchor, load_cardmap  # noqa: E402

OUT = ROOT / "docs" / "star-trek" / "index.html"
SUMMARY = json.loads((ROOT / "docs" / "data" / "trk" / "summary.json").read_text())
META = SUMMARY["meta"]
CM = load_cardmap("trk")


def C(name: str, label: str | None = None) -> str:
    return card_anchor(CM, name, label)


def wr_pill(colors: str) -> str:
    for p in SUMMARY["color_pairs"]:
        if p["colors"] == colors or set(p["colors"]) == set(colors):
            wr = p["win_rate"] * 100
            cls = ""
            if wr < 53:
                cls = "low"
            elif wr < 55.5:
                cls = "mid"
            return f'<span class="wr-pill {cls}">{wr:.1f}% WR</span>'
    return ""


GENERATED = META["generated_at"][:10]
BASELINE = META["baseline"]["win_rate"] * 100
GAMES = META["baseline"]["games"]

HTML = f"""<!DOCTYPE html>
<html lang="en" data-storage-key="trk" data-cardmap="../data/trk/cardmap.json" data-summary="../data/trk/summary.json">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>Star Trek Limited Guide — Draft &amp; Sealed | mtg-guides</title>
<meta name="description" content="Ten-minute Star Trek (TRK) Limited tutor: archetypes, traps, top commons, and 17Lands grades for Draft and Sealed."/>
<link rel="preconnect" href="https://fonts.googleapis.com"/>
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin/>
<link href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;600;700&family=IBM+Plex+Mono:wght@400;600&family=Orbitron:wght@600;700&display=swap" rel="stylesheet"/>
<link rel="stylesheet" href="../assets/guide.css"/>
<link rel="stylesheet" href="../assets/themes/trk.css"/>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="topbar">
  <a class="brand" href="../"><div class="brand-mark">TRK</div><div class="brand-text"><strong>Star Trek</strong><span>Limited · Draft &amp; Sealed</span></div></a>
  <div class="topbar-meta">
    <span class="status-pill">Data {GENERATED}</span>
    <button type="button" class="ghost-btn" onclick="window.print()">Print</button>
    <button type="button" class="ghost-btn" onclick="resetProg()">Reset</button>
  </div>
</header>

<div class="page">
  <header class="hero" id="top">
    <div class="hero-inner">
      <div class="eyebrow">Arena Nov 10 · Tabletop Nov 13 · Premier Draft through Feb 2, 2027</div>
      <h1>Know the set before you <em>engage.</em></h1>
      <p class="lede">The ten-minute version of what a strong Limited player would tell you before a Star Trek draft or sealed: which pairs are winning, which commons punch up, and which shiny traps to leave for the table.</p>
      <div class="hero-actions">
        <a class="btn btn-primary" href="#primer">Open the cheat sheet</a>
        <a class="btn btn-secondary" href="#archetypes">See the ten archetypes</a>
      </div>
      <div class="kpi-row">
        <div class="kpi"><b>10</b><span>Archetypes</span></div>
        <div class="kpi"><b>{GAMES:,}</b><span>17Lands games</span></div>
        <div class="kpi"><b>{BASELINE:.1f}%</b><span>Baseline WR</span></div>
        <div class="kpi"><b>BR</b><span>Best pair right now</span></div>
      </div>
      <div class="data-banner">
        <strong>Grades from public data.</strong>
        Card tiers and pair win rates come from 17Lands Premier Draft
        (<span id="data-stamp">generated {GENERATED} · {GAMES:,} games · baseline {BASELINE:.1f}%</span>).
        Prefer GIH win rate when published; otherwise deck win rate. Mythics and thin samples stay unrated.
        Strategy prose is agent-authored and should be re-checked weekly against a fresh data pull.
        Win-rate data © <a href="https://www.17lands.com/" target="_blank" rel="noopener">17Lands</a>.
      </div>
    </div>
  </header>

  <section class="primer" id="primer" data-search="primer cheat sheet mulligan splash">
    <div class="primer-head">
      <h2>Pre-draft cheat sheet</h2>
      <p>Read this once. Then draft.</p>
    </div>
    <div class="primer-grid">
      <div class="primer-block">
        <h3>Default plan</h3>
        <ol>
          <li>Prioritize <strong>red</strong> — it has the deepest removal and the best pair partners.</li>
          <li>Take clean interaction early: {C("Plasma Cascade")}, {C("He's Dead, Jim")}, {C("Malfunctioning Holodeck")}, {C("Common Goal")}.</li>
          <li>Stay open through pack 1; commit when a signpost uncommon or two strong gold cards appear.</li>
          <li>Play your Planet duals. They fix, gain life, and feed Strange New Worlds.</li>
        </ol>
      </div>
      <div class="primer-block">
        <h3>Pairs to prefer</h3>
        <ul>
          <li><strong>BR Klingons</strong> — best win rate; sacrifice tokens that attack now.</li>
          <li><strong>BG Archaeology</strong> / <strong>RG Landfall</strong> — close seconds; green bodies travel well.</li>
          <li><strong>RW Command</strong> — fine when open; attack for 8+ total power.</li>
          <li><strong>Avoid forcing UB Dilemmas</strong> unless the modal payoffs are absurd — lowest pair WR.</li>
        </ul>
      </div>
      <div class="primer-block">
        <h3>Do not</h3>
        <ul>
          <li>Station every Spacecraft. Two or three is plenty; tapping attackers to charge ships loses races.</li>
          <li>Take {C("Malfunctioning Holodeck")} / {C("He's Dead, Jim")} on vibe alone — both go early but win closer to average; {C("Oberth-Class Starship")} often wins more.</li>
          <li>Force Strange New Worlds without differently named lands (Planets, Anomalies, off-color basics).</li>
          <li>Splash double-pipped cards. Single-pip only.</li>
        </ul>
      </div>
    </div>
  </section>

  <div class="controls">
    <div class="tabs">
      <button type="button" class="tab" data-path="both">Both</button>
      <button type="button" class="tab" data-path="draft">Draft</button>
      <button type="button" class="tab" data-path="sealed">Sealed</button>
    </div>
    <div class="search"><span aria-hidden="true">⌕</span><input id="q" placeholder="Search cards, mechanics…" autocomplete="off"/><kbd>/</kbd></div>
  </div>

  <div class="shell">
    <nav class="toc" aria-label="Contents">
      <h3>Contents</h3>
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
      <section class="section" id="overview">
        <div class="section-head"><h2>Overview</h2><span class="badge">Start here</span></div>
        <div class="prose">
          <p><strong>Magic: The Gathering | Star Trek (TRK)</strong> is a Universes Beyond expansion drafted on Arena since <strong>Nov 10, 2026</strong> (tabletop Nov 13). Premier / Pick-Two / Traditional Draft run through <strong>Feb 2, 2027</strong>. Design lead Gavin Verhey aimed at “build-up” Limited — games that escalate — with classic aggro still supported (especially black-red Klingons).</p>
          <div class="callout">Speed sits mid-to-slow if both players station ships, but red pairs punish hesitation. Expect longer games than a pure aggro set, shorter than a pure control set.</div>
          <ul>
            <li><strong>Boosters:</strong> Play Boosters; Draft = 3, Sealed = 6.</li>
            <li><strong>Skeleton:</strong> 40 cards, ~23 spells / 17 lands (16 with landcyclers).</li>
            <li><strong>Fixing:</strong> Common Planet duals (enter tapped, gain 1) + artifacts like {C("Class-F Shuttlecraft")}.</li>
          </ul>
        </div>
      </section>

      <section class="section" id="mechanics">
        <div class="section-head"><h2>Mechanics</h2><span class="badge">Limited translation</span></div>
        <div class="prose">
          <p>Official design notes from <em>Trekking Through Design</em> (Gavin Verhey, Oct 23, 2026). Reminder text paraphrased for Limited — always defer to the card.</p>
        </div>
        <div class="mech-grid" style="margin-top:12px">
          <details class="detail" open data-search="station spacecraft charge">
            <summary>Station — Spacecraft</summary>
            <p class="reminder">Tap other creatures you control to put charge counters on a Spacecraft; at a threshold it becomes a creature (usually a flier).</p>
            <p><strong>Limited:</strong> Early artifact impact, later payoff. Over-stationing means not attacking. Core of WU; splashable elsewhere.</p>
          </details>
          <details class="detail" open data-search="face a dilemma modal">
            <summary>Face a dilemma</summary>
            <p class="reminder">You face a dilemma when you choose one or more modes on a spell or ability.</p>
            <p><strong>Limited:</strong> UB’s engine. Modal cards must be playable alone — payoffs like {C("Seven of Nine")} are bonuses, not excuses for bad modal spells.</p>
          </details>
          <details class="detail" open data-search="strange new worlds lands">
            <summary>Strange new worlds</summary>
            <p class="reminder">Counts differently named lands you control; rewards usually scale with the count.</p>
            <p><strong>Limited:</strong> GU’s plan. Planet duals and Anomaly lands each add a name. Off-color basics are a real draft tactic. Signpost: {C("The Traveler")}.</p>
          </details>
          <details class="detail" data-search="beam me up graveyard">
            <summary>Beam me up</summary>
            <p><strong>Limited:</strong> Recast from the graveyard by also returning a creature you control to hand. Best with enter triggers ({C("Interstellar Effigy")}).</p>
          </details>
          <details class="detail" data-search="power 8 command attack">
            <summary>Attack with 8+ power</summary>
            <p><strong>Limited:</strong> RW Command threshold. Cheap fat and tokens get there fast. Signposts: {C("Kirk, Commanding Officer")}, {C("Worf, Honor-Bound Warrior", "Worf")}.</p>
          </details>
          <details class="detail" data-search="federation diversity mission">
            <summary>Federation / Missions</summary>
            <p><strong>Limited:</strong> Federation (diverse creature types, non-Borg) is a light touch. Missions gain quest counters — often too slow unless already winning.</p>
          </details>
        </div>
      </section>

      <section class="section" id="archetypes">
        <div class="section-head"><h2>Archetypes</h2><span class="badge">Ten pairs · Wizards</span></div>
        <div class="prose">
          <p>Each pair has a mechanical theme and a creative through-line (Verhey / Ethan Fleischer). Win rates below are 17Lands Premier Draft pair rates vs the {BASELINE:.1f}% baseline.</p>
          <div class="controls" style="margin:8px 0 12px">
            <div class="tabs">
              <button type="button" class="pill tab active" onclick="filtArch('all')">All</button>
              <button type="button" class="pill tab" onclick="filtArch('aggro')">Aggro</button>
              <button type="button" class="pill tab" onclick="filtArch('mid')">Mid</button>
              <button type="button" class="pill tab" onclick="filtArch('control')">Control</button>
            </div>
          </div>
        </div>
        <div class="arch-grid">
          <article class="arch" data-tags="aggro mid" data-search="BR klingon sacrifice duras" data-name="br">
            <div class="arch-top"><span class="mana B">B</span><span class="mana R">R</span><h3>Klingons &amp; Dies</h3>{wr_pill("BR")}</div>
            <p class="plan">Hasty tokens that attack, then die for value. Clearest “just take the good cards” pair in the set.</p>
            <p class="meta-line"><strong>Signposts:</strong> {C("L'Rell, Fierce Visionary", "L'Rell")} · {C("The Duras Sisters")}</p>
          </article>
          <article class="arch" data-tags="mid" data-search="BG graveyard archaeology" data-name="bg">
            <div class="arch-top"><span class="mana B">B</span><span class="mana G">G</span><h3>Archaeology Graveyard</h3>{wr_pill("BG")}</div>
            <p class="plan">Value when cards leave the graveyard. Card quality stays high when synergies miss.</p>
            <p class="meta-line"><strong>Signposts:</strong> {C("Vash, Freelance Archaeologist", "Vash")} · {C("Daniels, Temporal Agent", "Daniels")}</p>
          </article>
          <article class="arch" data-tags="mid aggro" data-search="RG landfall away team" data-name="rg">
            <div class="arch-top"><span class="mana R">R</span><span class="mana G">G</span><h3>Away Team Landfall</h3>{wr_pill("RG")}</div>
            <p class="plan">Extra land drops into tokens and mana. Prefers more lands / fetch effects over a single dual.</p>
            <p class="meta-line"><strong>Signposts:</strong> {C("Cleveland Booker, Empath", "Cleveland Booker")} · {C("Dal R'El, Augment Orphan", "Dal R'El")}</p>
          </article>
          <article class="arch" data-tags="aggro" data-search="RW command 8 power kirk worf" data-name="rw">
            <div class="arch-top"><span class="mana R">R</span><span class="mana W">W</span><h3>Command (8+ power)</h3>{wr_pill("WR")}</div>
            <p class="plan">Go wide or grow, then cash attacks once total power hits 8.</p>
            <p class="meta-line"><strong>Signposts:</strong> {C("Kirk, Commanding Officer", "Kirk")} · {C("Worf, Honor-Bound Warrior", "Worf")}</p>
          </article>
          <article class="arch" data-tags="mid" data-search="UR scientists spells spock" data-name="ur">
            <div class="arch-top"><span class="mana U">U</span><span class="mana R">R</span><h3>Scientists &amp; Spells</h3>{wr_pill("UR")}</div>
            <p class="plan">Noncreature spells — and Spacecraft — trigger Scientist payoffs. Not pure spellslinger.</p>
            <p class="meta-line"><strong>Signposts:</strong> {C("Spock, Always Your Friend", "Spock")} · {C("Gray and Adira, Forever Joined", "Gray and Adira")}</p>
          </article>
          <article class="arch" data-tags="mid control" data-search="GU strange new worlds traveler" data-name="gu">
            <div class="arch-top"><span class="mana G">G</span><span class="mana U">U</span><h3>Strange New Worlds</h3>{wr_pill("UG")}</div>
            <p class="plan">Differently named lands scale your payoffs. Highest “homework” deck; rewarding when open.</p>
            <p class="meta-line"><strong>Signposts:</strong> {C("The Traveler")} · {C("D'Vana Tendi, Optimistic Ensign", "D'Vana Tendi")}</p>
          </article>
          <article class="arch" data-tags="mid" data-search="WB borg artifacts locutus" data-name="wb">
            <div class="arch-top"><span class="mana W">W</span><span class="mana B">B</span><h3>Borg Artifacts</h3>{wr_pill("WB")}</div>
            <p class="plan">Artifact creatures go wide; sacrifice the worst for the Collective. Strong early read; mid pair now.</p>
            <p class="meta-line"><strong>Signposts:</strong> {C("Locutus, the One Who Speaks", "Locutus")} · {C("Zero, Incorporeal Sensate", "Zero")}</p>
          </article>
          <article class="arch" data-tags="mid" data-search="WU spacecraft artificers" data-name="wu">
            <div class="arch-top"><span class="mana W">W</span><span class="mana U">U</span><h3>Spacecraft &amp; Artificers</h3>{wr_pill("WU")}</div>
            <p class="plan">Station big fliers and protect them. Needs enter-value creatures and patience.</p>
            <p class="meta-line"><strong>Signposts:</strong> {C("Hemmer, Fixing What Is Broken", "Hemmer")} · {C("Constable Odo")}</p>
          </article>
          <article class="arch" data-tags="mid aggro" data-search="GW doctors counters phlox" data-name="gw">
            <div class="arch-top"><span class="mana G">G</span><span class="mana W">W</span><h3>Doctors &amp; Counters</h3>{wr_pill("WG")}</div>
            <p class="plan">Stack +1/+1 counters, draw on hits, turn sideways. Can borrow Spacecraft charge synergies.</p>
            <p class="meta-line"><strong>Signposts:</strong> {C("Phlox, Unorthodox Doctor", "Phlox")} · {C("The Doctor, EMH", "The Doctor")}</p>
          </article>
          <article class="arch" data-tags="control" data-search="UB dilemma seven lore" data-name="ub">
            <div class="arch-top"><span class="mana U">U</span><span class="mana B">B</span><h3>Dilemma Control</h3>{wr_pill("UB")}</div>
            <p class="plan">Modal spells plus dilemma payoffs. Only force when the payoffs are real — worst pair WR so far.</p>
            <p class="meta-line"><strong>Signposts:</strong> {C("Seven of Nine")} · {C("Lore, Positronic Provocateur", "Lore")}</p>
          </article>
        </div>
        <div id="live-pair-wrs" style="margin-top:14px"></div>
      </section>

      <section class="section" id="cards">
        <div class="section-head"><h2>Top commons &amp; uncommons</h2><span class="badge">Live from data</span></div>
        <div class="prose">
          <p>By color, ranked on the graded win-rate metric (GIH preferred). Click a color. Full tier tables refresh when <code>scripts/refresh_data.py</code> is re-run.</p>
        </div>
        <div id="live-color-tops" style="margin-top:12px"></div>
        <div class="callout" style="margin-top:14px">
          <strong>Removal hierarchy (play these highly):</strong>
          {C("Khaaaaaaaaaaaannn!")}, {C("Transporter Malfunction")}, {C("Plasma Cascade")},
          {C("Malfunctioning Holodeck")}, {C("He's Dead, Jim")}, {C("Common Goal")},
          {C("Oberth-Class Starship")} (threat that races), {C("Class-F Shuttlecraft")} (fix + station).
        </div>
      </section>

      <section class="section" id="draft" data-path="draft">
        <div class="section-head"><h2>Draft</h2><span class="badge">Stay open → commit</span></div>
        <div data-pane-group="draft">
          <div class="tabs">
            <button type="button" class="tab active" data-pane="p1">P1 Stay open</button>
            <button type="button" class="tab" data-pane="p2">P2 Commit</button>
            <button type="button" class="tab" data-pane="p3">P3 Fix &amp; cut</button>
          </div>
          <div class="pane active" id="draft-p1" style="margin-top:10px">
            <div class="prose">
              <h3>Pack 1 — BREAD, Trek-tuned</h3>
              <div class="table-wrap"><table>
                <thead><tr><th>Priority</th><th>What</th><th>Why</th></tr></thead>
                <tbody>
                  <tr><td>Bombs</td><td>Rare/mythic that win alone</td><td>Build-up format still has outliers</td></tr>
                  <tr><td>Removal</td><td>Instant speed preferred</td><td>Red/black deepest</td></tr>
                  <tr><td>Efficient threats</td><td>{C("Oberth-Class Starship")}, {C("Interstellar Effigy")}, {C("Xenobotanist")}</td><td>Win rates above baseline</td></tr>
                  <tr><td>Flexibility</td><td>Hybrid / colorless fixers</td><td>{C("Class-F Shuttlecraft")}</td></tr>
                  <tr><td>Speculation</td><td>Signpost uncommons</td><td>Only after the above</td></tr>
                </tbody>
              </table></div>
            </div>
          </div>
          <div class="pane" id="draft-p2" style="margin-top:10px">
            <div class="prose">
              <p>Commit when you have a clear pair or two gold signposts. Prefer BR / BG / RG if the table is fighting over blue. Cut the opposite color of your lane hard in pack 2.</p>
            </div>
          </div>
          <div class="pane" id="draft-p3" style="margin-top:10px">
            <div class="prose">
              <p>Fix mana, add Planet duals, trim the 24th spell. Splash only single-pip cards. For GU, count unique land names — off-color basics are legal tech.</p>
            </div>
          </div>
        </div>
      </section>

      <section class="section" id="sealed" data-path="sealed">
        <div class="section-head"><h2>Sealed</h2><span class="badge">Rule of 7</span></div>
        <div class="prose">
          <ol>
            <li>Sort by removal and bombs first — colors with answers usually win.</li>
            <li>Play Planets; they fix and feed Strange New Worlds.</li>
            <li>Cap Spacecraft at 2–3 unless the pool is absurd.</li>
            <li>Landcyclers (big late, land early) can support 16 lands.</li>
          </ol>
          <div class="checklist" style="margin-top:12px">
            <label class="check"><input type="checkbox" data-key="s1"/> Count unconditional removal in each color</label>
            <label class="check"><input type="checkbox" data-key="s2"/> Build 23/17 (or 24/16 with cyclers)</label>
            <label class="check"><input type="checkbox" data-key="s3"/> Splash only single-pip cards</label>
            <label class="check"><input type="checkbox" data-key="s4"/> Sideboard: enchantment hate / extra removal</label>
          </div>
        </div>
      </section>

      <section class="section" id="traps">
        <div class="section-head"><h2>Traps</h2><span class="badge">Leave these</span></div>
        <div class="trap-list">
          <div class="trap" data-search="spacecraft station trap">
            <h3>Spacecraft tax</h3>
            <p>Every creature tapped to station is not attacking. Two ships are a plan; five ships are a museum.</p>
          </div>
          <div class="trap" data-search="dilemma modal trap">
            <h3>Modal for modal’s sake</h3>
            <p>UB loses when it fills the deck with mediocre modal cards to “enable” dilemmas. The card has to be good alone.</p>
          </div>
          <div class="trap" data-search="holodeck hes dead jim overrate">
            <h3>Hyped commons ≠ best commons</h3>
            <p>{C("Malfunctioning Holodeck")} and {C("He's Dead, Jim")} still get taken highly; {C("Oberth-Class Starship")} and several green commons often win more games in hand.</p>
          </div>
          <div class="trap" data-search="strange new worlds mana">
            <h3>Strange New Worlds without lands</h3>
            <p>Without Planet duals / Anomalies / intentional basics, GU is just a medium green-blue deck.</p>
          </div>
          <div class="trap" data-search="missions slow">
            <h3>Mission enchantments in aggressive seats</h3>
            <p>Quest counters are fine when ahead; they are slow when you needed a two-drop.</p>
          </div>
        </div>
        <div class="cheat-grid" style="margin-top:14px">
          <div class="cheat"><h3>Mulligan</h3><p>Keep hands with a two or three and interaction. Ship-heavy one-landers are not keeps.</p></div>
          <div class="cheat"><h3>Stalled board</h3><p>Prioritize fliers (stationed ships) and bounce ({C("Interstellar Effigy")}). Don’t tap your only blockers to charge.</p></div>
          <div class="cheat"><h3>Vs BR</h3><p>Respect haste tokens and sacrifice payoffs. Block aggressively; exile &gt; destroy when you can.</p></div>
          <div class="cheat"><h3>Vs GU</h3><p>Pressure early before land count scales. Land destruction / bounce on Planets hurts.</p></div>
        </div>
      </section>

      <section class="section" id="sources">
        <div class="section-head"><h2>Sources</h2><span class="badge">Cite · don’t republish</span></div>
        <div class="sources">
          <ul>
            <li>Gavin Verhey — <a href="https://magic.wizards.com/en/news/feature/trekking-through-design" target="_blank" rel="noopener">Trekking Through Design</a> (Oct 23, 2026) — archetypes &amp; mechanics.</li>
            <li>Wizards — <a href="https://magic.wizards.com/en/news/mtg-arena/star-trek-event-schedule" target="_blank" rel="noopener">Star Trek Arena event schedule</a>.</li>
            <li><a href="https://www.17lands.com/" target="_blank" rel="noopener">17Lands</a> public card_ratings / color_ratings — win rates (attribution required; not affiliated).</li>
            <li><a href="https://scryfall.com/sets/trk" target="_blank" rel="noopener">Scryfall TRK</a> — card data &amp; images (hover previews per Scryfall guidelines).</li>
            <li>NerdSnack — <a href="https://nerdsnack.com/mtg-star-trek-draft-guide/" target="_blank" rel="noopener">Star Trek draft guide</a> (updated Nov 29, 2026) — early consensus cross-check.</li>
            <li>MTG Arena Zone — <a href="https://mtgazone.com/star-trek-trk-limited-archetypes-guide-and-example-decks/" target="_blank" rel="noopener">Archetypes &amp; example decks</a>.</li>
          </ul>
          <p>Podcast / article takeaways (Limited Resources, Lords of Limited, etc.): summarize in your own words and link the episode — never republish transcripts.</p>
          <p>Guide researched for this rebuild on Dec 17, 2026. Data file generated {META["generated_at"]}.</p>
        </div>
      </section>
    </main>
  </div>
</div>

<footer class="foot">
  <p>Unofficial Fan Content permitted under the <a href="https://company.wizards.com/en/legal/fancontentpolicy" target="_blank" rel="noopener">Fan Content Policy</a>. Not approved/endorsed by Wizards. Portions of the materials used are property of Wizards of the Coast. ©Wizards of the Coast LLC.</p>
  <p><a href="../#how">How these guides are made</a> · Card images © Wizards via Scryfall · Win rates © 17Lands</p>
</footer>
<script src="../assets/guide.js" defer></script>
</body>
</html>
"""

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(HTML, encoding="utf-8")
print(f"wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    pass
