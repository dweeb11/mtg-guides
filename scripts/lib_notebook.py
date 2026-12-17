"""Shared notebook chrome for the live GitHub Pages site (charcoal default, cool toggle)."""

from __future__ import annotations

import html
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def asset_prefix(depth: int) -> str:
    """Relative path from a page under docs/ to docs/assets/."""
    return "../" * depth + "assets/"


def home_href(depth: int) -> str:
    return "../" * depth or "./"


def notebook_head(
    *,
    title: str,
    description: str,
    depth: int,
    storage_key: str,
    cardmap: str | None = None,
    summary: str | None = None,
) -> str:
    assets = asset_prefix(depth)
    attrs = [f'lang="en"', f'data-storage-key="{html.escape(storage_key)}"']
    if cardmap:
        attrs.append(f'data-cardmap="{html.escape(cardmap)}"')
    if summary:
        attrs.append(f'data-summary="{html.escape(summary)}"')
    attr_s = " ".join(attrs)
    return f"""<!DOCTYPE html>
<html {attr_s}>
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}"/>
<link rel="stylesheet" href="{assets}notebook.css"/>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
"""


def notebook_open() -> str:
    return """<div class="notebook">
  <div class="notebook-spread">
    <div class="facing-edge" aria-hidden="true"></div>
    <div class="spine" aria-hidden="true"></div>
    <div class="notebook-inner">
    <div class="bookmark" aria-hidden="true"></div>
    <div class="bookmark alt" aria-hidden="true"></div>
    <div class="page-pad" id="main">
"""


def notebook_close(*, depth: int, extra_scripts: str = "") -> str:
    assets = asset_prefix(depth)
    home = home_href(depth)
    return f"""
      <footer class="foot">
        <p>Unofficial Fan Content under the <a href="https://company.wizards.com/en/legal/fancontentpolicy" target="_blank" rel="noopener">Wizards Fan Content Policy</a>. Not approved/endorsed by Wizards. © Wizards of the Coast LLC.</p>
        <p>Card images © Wizards · served via <a href="https://scryfall.com/docs/api" target="_blank" rel="noopener">Scryfall</a> (<code>art_crop</code> heroes, <code>normal</code> faces — never crop the credit line). Win rates © <a href="https://www.17lands.com/" target="_blank" rel="noopener">17Lands</a>.</p>
        <p><a href="{home}">mtg-guides home</a></p>
      </footer>
    </div>
    </div>
  </div>
</div>
<script src="{assets}notebook-theme.js" defer></script>
<script src="{assets}guide-cards.js" defer></script>
<script src="{assets}fx.js" defer></script>
{extra_scripts}
</body></html>
"""


def page_tools(*, brand_href: str, brand_html: str, nav_html: str) -> str:
    return f"""
      <div class="page-tools">
        <a class="brand" href="{brand_href}">{brand_html}</a>
        <nav>
          {nav_html}
        </nav>
      </div>
      <div class="page-tone" role="group" aria-label="Page tone">
        <button type="button" data-page-set="charcoal">Dark</button>
        <span class="tone-sep" aria-hidden="true">|</span>
        <button type="button" data-page-set="cool">Light</button>
      </div>
"""


def photo_clip(*, src: str, alt: str, caption: str) -> str:
    return f"""
      <div class="photo-clip reveal" id="top">
        <span class="tape" aria-hidden="true"></span>
        <figure class="photo">
          <img src="{html.escape(src)}" alt="{html.escape(alt)}" width="1200" height="520"/>
          <figcaption>{html.escape(caption)}</figcaption>
        </figure>
      </div>
"""


def lede(*, title: str, stand: str, meta: str = "") -> str:
    meta_html = f'<p class="meta">{meta}</p>' if meta else ""
    return f"""
      <header class="lede reveal">
        <h1>{title}</h1>
        <p class="stand">{stand}</p>
        {meta_html}
      </header>
"""
