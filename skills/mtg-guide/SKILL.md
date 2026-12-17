---
name: mtg-guide
description: Build and maintain verified, clickable HTML strategy guides for Magic: The Gathering — Limited set tutors and weekly Standard BO1 offbeat spotlights. Uses shared design tokens, versioned Scryfall/17Lands JSON, and agent-authored prose. Use when the user asks for an MTG draft/sealed guide, set tutor refresh, Standard offbeat spotlight, or names a set.
version: 1.0.0
author: dweeb11
license: MIT
metadata:
  hermes:
    tags: [mtg, magic, limited, draft, sealed, standard, bo1]
    related_skills: []
---

# MTG Guide Builder

> Public recipe for https://dweeb11.github.io/mtg-guides/. Automation owns the numbers; agents own the teaching.

## Product angle

- **Limited:** the ten-minute version of what a strong player would tell you before a draft/sealed — not a 17Lands clone.
- **Standard BO1 spotlight:** weekly “off the beaten path” — 3–4 oddball decks that still hold up (control / superfriends especially welcome).
- Later phase (not yet): draft coaching from uploaded 17Lands/Arena pick logs. Keep `draft_support` in `meta.json` reserved; do not build coaching UI yet.

## Repo map

```
docs/assets/           # design system (tokens, components, themes)
docs/data/<set>/       # refresh_data.py output (committed)
docs/data/standard/<YYYY-MM-DD>/  # Arena decklists for spotlights
docs/<slug>/index.html # published guides (GitHub Pages from docs/)
scripts/refresh_data.py
scripts/validate_decklist.py
scripts/build_star_trek_guide.py
scripts/build_standard_spotlight.py
```

Landing page (`docs/index.html`) stays **critterhaus-design**. Set skins apply to guide pages only via `docs/assets/themes/<code>.css`.

---

## Limited pipeline

### A) Automated (no agent required)

```bash
python3 scripts/refresh_data.py --set TRK --start-date YYYY-MM-DD --end-date YYYY-MM-DD
```

Writes under `docs/data/<set>/`:

| File | Contents |
|---|---|
| `meta.json` | `generated_at`, baseline WR, grading rules, sources, `draft_support` stub |
| `cards.json` | Scryfall fields + 17Lands ratings + `tier` / `provisional` / `grade_metric` |
| `summary.json` | color pairs, top C/U by color, tier lists (consumed by the guide live) |
| `color_ratings.json` | raw 17Lands pair rows |
| `cardmap.json` | name → Scryfall URI / images / tier (hover previews) |

**Grading:** prefer `ever_drawn_win_rate` (GIH) when `n ≥ 500`; else fall back to deck `win_rate` with `grade_metric` labeled. Baseline is 17Lands “All Decks” WR (usually ~55%), not 50%.

**CI:** `.github/workflows/refresh-data.yml` runs weekly (Monday) and on `workflow_dispatch`. Commits JSON if changed. No API keys.

**Attribution (required on pages):** Scryfall API docs + “Win-rate data © 17Lands. Not affiliated.”

### B) Agent-authored (every Limited guide)

1. **Resolve the set** — current Premier Draft set as of today (research; don’t assume). Slug e.g. `star-trek`.
2. **Deep research** — Wizards mechanics / release notes / prerelease / design articles; Draftsim; LR / Lords of Limited (summarize + link, **never republish transcripts**); early community guides. Keep raw notes in ignored `.private/<slug>/`.
3. **Visual identity** — 3–5 palette hexes + motifs from official art direction (CSS evocation only; no Wizards art hotlinked). Add `docs/assets/themes/<code>.css`.
4. **Write the guide** on the shared system (`guide.css` + theme + `guide.js`):
   - Primer / pre-draft cheat sheet (first)
   - Overview, mechanics, archetype cards with live pair WRs
   - Top commons/uncommons by color (from `summary.json`)
   - Draft / Sealed path toggle
   - Traps + mini cheat grid
   - Sources with dates
5. **Card links** — `<a class="c" …>` with Scryfall hover via `data-cardmap`. No card images beyond Scryfall’s allowed previews.
6. **Public copy** — “researched \<date\>"; absolute dates; Wizards Fan Content Policy footer; no job IDs or local paths in `docs/`.

### C) Weekly re-grade (agent + fresh JSON)

About once a week after data refresh:

1. Run `refresh_data.py` (or wait for the Action) and commit JSON.
2. Diff `summary.json` / tier lists vs last week.
3. Update prose only where numbers overturn advice (best pair, overrated commons, traps).
4. Bump the on-page “data generated” stamp (live from JSON if wired).
5. Leave mechanics / product facts unless Wizards corrected them.

### Limited sections checklist

Primer · Overview · Mechanics · Archetypes · Top cards · Draft · Sealed · Traps · Sources. Phone-first (~390px) and print CSS required. localStorage keys namespaced per set.

---

## Standard BO1 offbeat spotlight

### Cadence

One dated edition per week under `docs/standard-bo1-offbeat/<YYYY-MM-DD>/`. Index at `docs/standard-bo1-offbeat/`. Prior editions remain as archives.

### Automated / deterministic

```bash
python3 scripts/validate_decklist.py docs/data/standard/<date>/<deck>.txt
```

Requires: Arena import format, **60** maindeck cards (or format minimum), every card `legal` in Standard on Scryfall. Commit the `.txt` lists beside the edition.

Optional later: a scraper for free public ladder endpoints — only if ToS-safe and keyless. Until then, agents attach evidence links manually.

### Agent picks (3–4 decks)

For each deck include:

| Field | Requirement |
|---|---|
| Name + archetype | e.g. “Abzan Lifegain Superfriends” |
| Why it’s fun | one short paragraph |
| How it wins | concrete plan |
| Evidence | public WR / ladder / Challenge / credited creator **with links** |
| Key cards | 3–5 |
| Arena list | full maindeck + one-tap **Copy** button |

Prefer off-meta: control, superfriends, combo — not the #1 meta share. Rebuild manabases if a source list uses rotated lands; re-validate.

Build page with `scripts/build_standard_spotlight.py` (or equivalent) using `themes/standard.css`.

---

## Design system rules

- Shared: `docs/assets/tokens.css`, `guide.css`, `guide.js`
- Per-set / per-product themes override tokens only
- Components: primer, archetype cards, color top-lists, traps, cheat sheet, sources, decklist copy box
- Phone-first; verify ~390px width; print-friendly
- No heavy framework unless clearly justified
- Avoid generic AI aesthetics (purple glow, cream+terracotta broadsheet, Inter-only, emoji)

---

## Publishing

- Commit email for this repo: `80615739+dweeb11@users.noreply.github.com`
- Secret scan workflow on push/PR
- Never commit `.env`, keys, `.private/`, raw research dumps
- Archive old Limited guides with a banner linking to the current set

## Verification

- [ ] Current Limited set researched (not assumed)
- [ ] `refresh_data.py` run; JSON committed; `generated_at` visible
- [ ] Guide uses design system + set theme; screenshots at phone + desktop
- [ ] Fan Content Policy footer present
- [ ] Card previews via Scryfall only
- [ ] Spotlight lists validate 60 + Standard-legal
- [ ] README + this skill match the pipeline
- [ ] Draft-coaching fields reserved only — not implemented
