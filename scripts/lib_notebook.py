"""Shared notebook chrome for the live GitHub Pages site (charcoal default, cool toggle)."""

from __future__ import annotations

import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from lib_set_state import (  # noqa: E402
    active_set_rows as _active_set_rows,
    archived_codes as _archived_codes,
    archived_data_dirs as _archived_data_dirs,
    archived_guide_slugs as _archived_guide_slugs,
    load_current_set as _load_current_set,
    load_limited_archives as _load_limited_archives_doc,
    normalize_current_set,
)

DATA = ROOT / "docs" / "data"
CURRENT_SET = DATA / "current-set.json"
LIMITED_ARCHIVES = DATA / "limited-archives.json"


def asset_prefix(depth: int) -> str:
    """Relative path from a page under docs/ to docs/assets/."""
    return "../" * depth + "assets/"


def home_href(depth: int) -> str:
    return "../" * depth or "./"


def depth_prefix(depth: int) -> str:
    return "../" * depth or "./"


def load_current_set() -> dict:
    """Active Limited set pointer (written by refresh_data / set lifecycle CLI)."""
    if CURRENT_SET.exists():
        return _load_current_set(CURRENT_SET)
    meta_path = DATA / "trk" / "meta.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    set_info = meta.get("set") or {}
    pointer = normalize_current_set(
        {
            "set_code": set_info.get("code") or "TRK",
            "data_dir": "trk",
            "set_name": set_info.get("name") or "Star Trek",
            "guide_href": f"./{set_info.get('slug') or 'star-trek'}/",
            "guide_slug": set_info.get("slug") or "star-trek",
            "start_date": "2026-11-10",
        }
    )
    CURRENT_SET.write_text(json.dumps(pointer, indent=2) + "\n", encoding="utf-8")
    return pointer


def active_limited_sets() -> list[dict]:
    """Primary (default Limited landing) first; outgoing second when dual-active."""
    return _active_set_rows(load_current_set())


def limited_guide_href(depth: int) -> str:
    """Relative link to the default Limited guide (primary in current-set.json)."""
    current = load_current_set()
    slug = current.get("guide_slug") or "star-trek"
    return f"{depth_prefix(depth)}{slug}/"


def guide_href_for_slug(slug: str, depth: int) -> str:
    return f"{depth_prefix(depth)}{slug}/"


def dual_active_cross_link(*, depth: int, current_slug: str) -> str:
    """HTML paragraph linking the other active Limited set, or empty when single-active."""
    current = load_current_set()
    if not current.get("dual_active"):
        return ""
    rows = active_limited_sets()
    other = next(
        (row for row in rows if row.get("guide_slug") and row.get("guide_slug") != current_slug),
        None,
    )
    if not other:
        return ""
    href = guide_href_for_slug(str(other["guide_slug"]), depth)
    name = html.escape(str(other.get("set_name") or other.get("set_code") or "other set"))
    role = other.get("role")
    if role == "outgoing":
        label = f"Still on Arena: {name} Limited guide"
    else:
        label = f"Incoming Limited set: {name}"
    return (
        f'<p class="dual-active-link"><a href="{html.escape(href)}">'
        f"{html.escape(label)}</a></p>\n"
    )


def latest_offbeat_edition() -> str | None:
    """Newest Standard BO1 off-meta edition folder name (YYYY-MM-DD), if any."""
    root = ROOT / "docs" / "standard-bo1-offbeat"
    if not root.exists():
        return None
    editions = sorted(
        (p.name for p in root.iterdir() if p.is_dir() and (p / "index.html").exists()),
        reverse=True,
    )
    return editions[0] if editions else None


def latest_offbeat_href(depth: int) -> str:
    """Relative link to the newest Standard BO1 off-meta edition."""
    edition = latest_offbeat_edition()
    if edition:
        return f"{depth_prefix(depth)}standard-bo1-offbeat/{edition}/"
    return f"{depth_prefix(depth)}standard-bo1-offbeat/"


def _parse_ymd(value: str | None) -> str | None:
    if not value:
        return None
    text = value.strip()
    if len(text) >= 10 and text[4] == "-" and text[7] == "-":
        return text[:10]
    return None


def format_long_date(ymd: str) -> str:
    """Format YYYY-MM-DD as 'Mon D, YYYY'."""
    from datetime import date

    y, m, d = (int(part) for part in ymd.split("-"))
    return date(y, m, d).strftime("%b %-d, %Y")


def load_limited_archives() -> list[dict]:
    """Frozen Limited set guides for the homepage Archives list."""
    rows = _load_limited_archives_doc(LIMITED_ARCHIVES).get("archives") or []
    return sorted(rows, key=lambda row: row.get("freeze_date") or "", reverse=True)


def archived_set_codes() -> set[str]:
    return _archived_codes(LIMITED_ARCHIVES)


def archived_guide_slugs() -> set[str]:
    return _archived_guide_slugs(LIMITED_ARCHIVES)


def archived_data_dirs() -> set[str]:
    return _archived_data_dirs(LIMITED_ARCHIVES)


def last_updated_label() -> str:
    """Human 'Last updated …' from newest Limited data / off-meta edition date."""
    candidates: list[str] = []
    current = load_current_set()
    for key in ("as_of_label", "generated_at"):
        parsed = _parse_ymd(current.get(key) if isinstance(current.get(key), str) else None)
        if parsed:
            candidates.append(parsed)
    outgoing = current.get("outgoing_set") if current.get("dual_active") else None
    if isinstance(outgoing, dict):
        for key in ("as_of_label", "generated_at"):
            parsed = _parse_ymd(outgoing.get(key) if isinstance(outgoing.get(key), str) else None)
            if parsed:
                candidates.append(parsed)
    for row in active_limited_sets():
        data_dir = row.get("data_dir")
        if not data_dir:
            continue
        meta_path = DATA / str(data_dir) / "meta.json"
        if not meta_path.exists():
            continue
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        for key in ("as_of_label", "generated_at"):
            parsed = _parse_ymd(meta.get(key) if isinstance(meta.get(key), str) else None)
            if parsed:
                candidates.append(parsed)
    edition = latest_offbeat_edition()
    if edition:
        candidates.append(edition)
    if not candidates:
        return "Last updated"
    newest = max(candidates)
    return f"Last updated {format_long_date(newest)}"


def site_nav_links(*, depth: int, extra_html: str = "") -> str:
    """Sitewide nav: Limited + Bo1 Off-Meta only.

    Limited points at the default (primary) landing set. Dual-active siblings are
    listed on the homepage and cross-linked from each Limited hub.

    Do not put page-level filters (Both/Draft/Sealed, archetype speed, etc.) in
    this bar. Pass extra_html only for other site destinations (e.g. Editions).
    """
    limited = limited_guide_href(depth)
    offbeat = latest_offbeat_href(depth)
    extra = (extra_html.strip() + "\n") if extra_html.strip() else ""
    return f"""{extra}          <a class="tool" href="{html.escape(limited)}">Limited</a>
          <a class="tool tool-offmeta" href="{html.escape(offbeat)}">Bo1 Off-Meta</a>
"""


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


RECIPE_URL = (
    "https://github.com/dweeb11/mtg-guides/blob/main/skills/mtg-guide/SKILL.md"
)


def site_footer(*, depth: int) -> str:
    """Shared page footer: agentic blurb, handwritten tag, named sources, legal."""
    home = home_href(depth)
    return f"""
      <footer class="foot" id="agentic">
        <h2 class="foot-title">Agentic built guides</h2>
        <p>This site is 100% AI generated and maintained. Want to borrow the process? <a href="{RECIPE_URL}">Read the recipe</a>.</p>
        <p class="note note-pin">AI-assisted, not AI-certified: every page lists its sources</p>
        <p class="foot-sources">Sources: Wizards announcements · 17Lands · Scryfall · MTGGoldfish · Untapped.gg · MTGAZone · Aetherhub · Limited podcasts (e.g. Lords of Limited) · YouTube creators · X posts · Reddit</p>
        <p>Unofficial Fan Content under the <a href="https://company.wizards.com/en/legal/fancontentpolicy" target="_blank" rel="noopener">Wizards Fan Content Policy</a>. Not approved/endorsed by Wizards. © Wizards of the Coast LLC.</p>
        <p>Card images © Wizards · served via <a href="https://scryfall.com/docs/api" target="_blank" rel="noopener">Scryfall</a> (<code>art_crop</code> heroes, <code>normal</code> faces; never crop the credit line). Win rates © <a href="https://www.17lands.com/" target="_blank" rel="noopener">17Lands</a>.</p>
        <p><a href="{home}">mtg-guides home</a></p>
      </footer>
"""


def notebook_close(*, depth: int, extra_scripts: str = "") -> str:
    assets = asset_prefix(depth)
    return f"""
{site_footer(depth=depth)}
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


def site_brand(*, depth: int, section: str | None = None) -> str:
    """Homepage-linked 'MTG Guides' lockup; optional non-linked section suffix."""
    home = home_href(depth)
    lockup = f'<a class="brand" href="{html.escape(home)}">MTG Guides</a>'
    if section:
        # Dash + spaces live outside the home link; padded sep so letter-spacing
        # cannot collapse the air around the hyphen.
        lockup += (
            '<span class="brand-sep" aria-hidden="true">-</span>'
            f'<span class="brand-section">{html.escape(section)}</span>'
        )
    return f'<span class="brand-lockup">{lockup}</span>'


def page_tools(
    *,
    depth: int,
    nav_html: str,
    section: str | None = None,
) -> str:
    """Top toolbar: fixed MTG Guides home brand (+ optional section) and nav."""
    return f"""
      <div class="page-tools">
        {site_brand(depth=depth, section=section)}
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
