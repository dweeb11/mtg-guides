#!/usr/bin/env python3
"""Rebuild archive set/standard pages in the site notebook chrome."""

from __future__ import annotations

import re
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

ARCHIVES = [
    {
        "path": ROOT / "docs" / "fracture" / "index.html",
        "title": "Reality Fracture — Limited archive | mtg-guides",
        "description": "Archived Reality Fracture (FRA) Limited guide in the notebook.",
        "brand": 'FRA · <span>archive</span>',
        "heading": "Reality Fracture notes",
        "stand": "Archived Limited tutor from before Star Trek took over Premier Draft. Same notebook chrome as the live guides.",
        "meta": "Archive · researched Sep 29 · updated Oct 7, 2026",
        "storage": "fra-archive",
        "depth": 1,
        "nav_extra": '<a class="tool" href="../star-trek/">Star Trek</a>',
    },
    {
        "path": ROOT / "docs" / "hobbit" / "index.html",
        "title": "The Hobbit — Limited archive | mtg-guides",
        "description": "Archived The Hobbit (HOB) Limited guide in the notebook.",
        "brand": 'HOB · <span>archive</span>',
        "heading": "The Hobbit notes",
        "stand": "Archived Limited tutor for The Hobbit — Pick-Two draft, five companies, curve-first sealed.",
        "meta": "Archive · Aug 12, 2026",
        "storage": "hob-archive",
        "depth": 1,
        "nav_extra": '<a class="tool" href="../star-trek/">Star Trek</a>',
    },
    {
        "path": ROOT / "docs" / "standard-bo1-2026-10-07" / "index.html",
        "title": "Standard BO1 — Oct 7, 2026 archive | mtg-guides",
        "description": "Archived Standard BO1 snapshot (Oct 7, 2026) in the notebook.",
        "brand": 'BO1 · <span>archive</span>',
        "heading": "Standard BO1 · Oct 7",
        "stand": "Archived Best-of-One Standard snapshot from October 2026.",
        "meta": "Archive · Oct 7, 2026",
        "storage": "std-bo1-20261007",
        "depth": 1,
        "nav_extra": '<a class="tool" href="../standard-bo1-offbeat/">Offbeat</a>',
    },
    {
        "path": ROOT / "docs" / "standard-bo1-2026-08-13" / "index.html",
        "title": "Standard BO1 — Aug 13, 2026 archive | mtg-guides",
        "description": "Archived Standard BO1 snapshot (Aug 13, 2026) in the notebook.",
        "brand": 'BO1 · <span>archive</span>',
        "heading": "Standard BO1 · Aug 13",
        "stand": "Archived Best-of-One Standard snapshot from August 2026.",
        "meta": "Archive · Aug 13, 2026",
        "storage": "std-bo1-20260813",
        "depth": 1,
        "nav_extra": '<a class="tool" href="../standard-bo1-offbeat/">Offbeat</a>',
    },
]


def extract_main(html: str) -> tuple[str, str]:
    """Pull the primary content block from a legacy guide page."""
    # If this file was already notebook-wrapped, unwrap to the legacy section only.
    legacy = re.search(
        r'<section class="sheet legacy-wrap">([\s\S]*?)</section>\s*<footer class="foot">',
        html,
        flags=re.I,
    )
    if legacy:
        return legacy.group(1).strip(), ""

    m = re.search(r"<body[^>]*>(.*)</body>", html, flags=re.I | re.S)
    body = m.group(1) if m else html
    # Drop sticky topbars / nav chrome that conflict with notebook tools
    body = re.sub(r"<header class=\"topbar\"[\s\S]*?</header>", "", body, count=1)
    body = re.sub(r"<div class=\"topbar\"[\s\S]*?</div>\s*", "", body, count=1)
    # Drop scripts — notebook close re-adds shared ones; keep inline only if copy helpers needed
    scripts = re.findall(r"<script[\s\S]*?</script>", body, flags=re.I)
    body = re.sub(r"<script[\s\S]*?</script>", "", body, flags=re.I)
    # Prefer <main> if present
    main = re.search(r"<main[^>]*>([\s\S]*?)</main>", body, flags=re.I)
    if main:
        content = main.group(1)
    else:
        # Fracture/hobbit use .shell > main-ish; fall back to body minus footer
        body = re.sub(r"<footer[\s\S]*?</footer>", "", body, flags=re.I)
        content = body
    kept_scripts = "".join(
        s for s in scripts if "copyDeck" in s or "filterAll" in s or "localStorage" in s or "function " in s
    )
    return content.strip(), kept_scripts


LEGACY_CSS = """
<style>
.legacy-wrap { font-size: 14px; }
.legacy-wrap .card, .legacy-wrap .hero-card, .legacy-wrap .deckbox, .legacy-wrap .deck {
  border: 1px solid var(--rule);
  background: color-mix(in srgb, var(--page) 92%, black);
  margin: 0 0 14px;
  padding: 12px 14px;
}
.legacy-wrap .card-head, .legacy-wrap .deck-head {
  display: flex; flex-wrap: wrap; gap: 8px; align-items: baseline;
  margin: 0 0 8px; padding: 0 0 8px; border-bottom: 1px solid var(--rule);
}
.legacy-wrap h2, .legacy-wrap h3 { color: var(--ink); font-family: var(--display); }
.legacy-wrap .prose, .legacy-wrap p, .legacy-wrap li { color: var(--mute); }
.legacy-wrap .badge, .legacy-wrap .pill, .legacy-wrap .wr-pill {
  font-size: 11px; border: 1px solid var(--rule); padding: 2px 6px; color: var(--set-1);
}
.legacy-wrap .toc { display: none; }
.legacy-wrap .shell { display: block; }
.legacy-wrap .grid2, .legacy-wrap .primer-grid, .legacy-wrap .kpis {
  display: grid; gap: 10px;
}
@media (min-width: 720px) {
  .legacy-wrap .grid2, .legacy-wrap .primer-grid { grid-template-columns: 1fr 1fr; }
  .legacy-wrap .kpis { grid-template-columns: repeat(3, 1fr); }
}
.legacy-wrap table { width: 100%; border-collapse: collapse; font-size: 12px; }
.legacy-wrap th, .legacy-wrap td { border-bottom: 1px solid var(--rule); padding: 6px 4px; text-align: left; color: var(--mute); }
.legacy-wrap .hero, .legacy-wrap .hero-media { margin: 0 0 14px; }
.legacy-wrap .topbar, .legacy-wrap .towerbar { display: none !important; }
.legacy-wrap pre, .legacy-wrap .decklist-box pre {
  white-space: pre-wrap; font-family: var(--mono); font-size: 12px;
  background: color-mix(in srgb, var(--page) 80%, black); padding: 10px; border: 1px solid var(--rule);
}
.legacy-wrap .btn, .legacy-wrap button.copy-btn, .legacy-wrap .ghost-btn {
  appearance: none; border: 1px solid var(--rule); background: color-mix(in srgb, var(--page) 88%, black);
  color: var(--mute); font: inherit; font-size: 12px; font-weight: 600; padding: 5px 8px; cursor: pointer;
}
</style>
"""


def build_one(spec: dict) -> None:
    path: Path = spec["path"]
    raw = path.read_text(encoding="utf-8")
    content, inline_scripts = extract_main(raw)
    depth = spec["depth"]
    home = "../" * depth
    nav = f'{spec["nav_extra"]}\n          <a class="tool" href="{home}">Home</a>'
    html = (
        notebook_head(
            title=spec["title"],
            description=spec["description"],
            depth=depth,
            storage_key=spec["storage"],
        )
        + LEGACY_CSS
        + notebook_open()
        + page_tools(brand_href=home, brand_html=spec["brand"], nav_html=nav)
        + lede(title=spec["heading"], stand=spec["stand"], meta=spec["meta"])
        + f'\n      <section class="sheet legacy-wrap">\n{content}\n      </section>\n'
        + notebook_close(depth=depth, extra_scripts=inline_scripts)
    )
    path.write_text(html, encoding="utf-8")
    print(f"wrote {path.relative_to(ROOT)} ({path.stat().st_size} bytes)")


def main() -> None:
    for spec in ARCHIVES:
        build_one(spec)


if __name__ == "__main__":
    main()
