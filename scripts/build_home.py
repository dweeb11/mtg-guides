#!/usr/bin/env python3
"""Build docs/index.html as the site notebook homepage."""

from __future__ import annotations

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
)

OUT = ROOT / "docs" / "index.html"


def build() -> str:
    nav = """
          <a class="tool" href="./star-trek/">Star Trek</a>
          <a class="tool" href="./standard-bo1-offbeat/2026-12-17/">Offbeat</a>
"""
    return (
        notebook_head(
            title="mtg-guides",
            description="Magic: The Gathering set guides as a player's notebook — Limited tutors and weekly Standard BO1 offbeat spotlights.",
            depth=0,
            storage_key="mtg-home",
        )
        + notebook_open()
        + page_tools(brand_href="./", brand_html='mtg · <span>guides</span>', nav_html=nav)
        + lede(
            title="Know the set before you shuffle",
            stand="A personal Limited set tutor and weekly Standard BO1 offbeat spotlight — researched from public sources, graded on 17Lands data, with real Scryfall card images.",
            meta="Notebook · charcoal default · cool page toggle",
        )
        + """
      <section class="sheet" id="now">
        <h2>Open now</h2>
        <p class="deck">Current set guide and this week’s offbeat spotlight.</p>
        <div class="home-links">
          <a class="home-link" href="./star-trek/">
            <span class="kicker">Limited · current</span>
            <strong>Star Trek · Draft &amp; Sealed</strong>
            <span class="desc">Ten archetypes, sleeved keepers, cheat sheet graded from 17Lands.</span>
          </a>
          <a class="home-link" href="./standard-bo1-offbeat/2026-12-17/">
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
        <h2>How an agent builds a guide</h2>
        <p class="deck prose-block">Refresh public data → research Wizards + community sources → grade with 17Lands → write the notebook → validate Standard lists. The recipe lives in <a href="https://github.com/dweeb11/mtg-guides/blob/main/skills/mtg-guide/SKILL.md">skills/mtg-guide/SKILL.md</a>.</p>
        <p class="note note-pin">AI-assisted, not AI-certified — every page lists its sources</p>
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
