---
name: mtg-guide
description: Build and maintain verified, clickable HTML strategy guides for Magic: The Gathering — Limited set tutors and weekly Standard BO1 off-meta spotlights. Uses Scryfall card images, versioned Scryfall/17Lands JSON, and agent-authored prose. Use when the user asks for an MTG draft/sealed guide, set tutor refresh, Standard offbeat spotlight, or names a set.
version: 1.1.0
author: dweeb11
license: MIT
metadata:
  hermes:
    tags: [mtg, magic, limited, draft, sealed, standard, bo1]
    related_skills: []
---

# MTG Guide Builder

> Public recipe for https://dweeb11.github.io/mtg-guides/. Automation owns the numbers; agents own the teaching and the picks.

## Product angle

- **Limited:** the ten-minute version of what a strong player would tell you before a draft/sealed — not a 17Lands clone or KPI dashboard.
- **Standard BO1 spotlight:** weekly “off the beaten path” — 3–4 oddball decks that still hold up (control / superfriends especially welcome).
- **Visual:** the live site is the **notebook** (`docs/assets/notebook.css`) — charcoal page by default, cool off-white toggle. Real Scryfall card images throughout. Archived A–G previews (including cinematic D) live under `docs/archive/styles/` and are not linked from nav. Avoid AI-dashboard tells: no KPI stat tiles, gradient headlines, glowing cards, all-caps eyebrows on every section, or pill clusters.
- Later phase (not yet): draft coaching from uploaded 17Lands/Arena pick logs. Keep `draft_support` in `meta.json` reserved; do not build coaching UI yet.

## Repo map

```
docs/assets/notebook.css     # live notebook skin (charcoal + cool toggle)
docs/archive/styles/         # A–G visual previews (unlisted; D cinematic kept)
docs/star-trek/              # current Limited tutor (notebook)
docs/standard-bo1-offbeat/   # weekly editions (notebook)
docs/data/limited-archives.json  # frozen Limited guides (homepage Archives)
docs/data/<set>/             # refresh_data.py output (committed); never rewrite archived sets
docs/data/standard/<YYYY-MM-DD>/  # Arena lists + cardmap.json
scripts/refresh_data.py
scripts/validate_decklist.py
scripts/lib_notebook.py
scripts/build_home.py
scripts/build_star_trek_guide.py
scripts/build_standard_spotlight.py
scripts/build_archive_notebooks.py
scripts/build_style_variants.py   # rebuilds archive A–C
scripts/build_bold_styles.py      # rebuilds archive D–G
```

Landing page and guides share the notebook chrome. Weekly refreshes rebuild via `build_star_trek_guide.py` / `build_standard_spotlight.py`.

---


**Archives:** past Limited guides are listed in `docs/data/limited-archives.json` and frozen. `refresh_data.py` refuses archived set codes; rotating to a new `--set` appends the outgoing guide to that registry with a freeze date.

## Limited pipeline

### A) Automated (no agent required)

```bash
python3 scripts/refresh_data.py --set TRK --start-date YYYY-MM-DD --end-date YYYY-MM-DD
```

Writes under `docs/data/<set>/`:

| File | Contents |
|---|---|
| `meta.json` | `generated_at`, baseline WR, grading rules, sources, `draft_support` stub |
| `cards.json` | Scryfall fields + 17Lands ratings + `tier` / images (`small`, `normal`, `art_crop`) |
| `summary.json` | color pairs, top C/U by color, tier lists |
| `color_ratings.json` | raw 17Lands pair rows |
| `cardmap.json` | name → Scryfall URI / `small` / `normal` / `art_crop` / tier |

**Grading:** prefer `ever_drawn_win_rate` (GIH) when `n ≥ 500`; else fall back to deck `win_rate` with `grade_metric` labeled. Baseline is 17Lands “All Decks” WR (usually ~55%), not 50%.

**CI:** `.github/workflows/refresh-data.yml` runs weekly (Monday) and on `workflow_dispatch`. Commits JSON if changed. No API keys. No LLM. No X API from CI.

**Scryfall image rules (required):**

- Use `art_crop` for heroes / banners / feature plates.
- Use `normal` for card faces in grids, fans, and hover/tap previews.
- Never crop, stretch, or cover the artist credit / copyright line on card faces.
- Do not modify the image pixels; CSS may only frame full faces.
- Credit Scryfall + Wizards on every page that shows images.

### B) Agent-authored (every Limited guide)

1. **Resolve the set** — current Premier Draft set as of today (research; don’t assume).
2. **Deep research** — see **Research sources** below. Keep raw notes in ignored `.private/<slug>/`.
3. **Visual identity** — live pages use the notebook (`lib_notebook.py` + `docs/assets/notebook.css`). Do not reintroduce the style switcher on user-facing pages.
4. **Write the guide** with card faces in archetypes, best commons, and traps:
   - Primer / pre-draft cheat sheet (first)
   - Overview, mechanics, archetype sections with signpost **card images** + live pair WRs
   - Top commons/uncommons by color (from `summary.json`, rendered as faces)
   - Draft / Sealed path toggle
   - Traps with a representative card face
   - Sources with dates and links
5. **Build:** `python3 scripts/build_star_trek_guide.py` (and `build_home.py` / `build_standard_spotlight.py` as needed)
6. **Public copy** — “researched \<date\>"; absolute dates; Fan Content Policy footer; no job IDs or local paths in `docs/`.

### C) Weekly re-grade (agent + fresh JSON)

1. Run `refresh_data.py` (or wait for the Action) and commit JSON.
2. Diff `summary.json` / tier lists vs last week.
3. Update prose only where numbers overturn advice.
4. Rebuild style variants; bump on-page data stamp (live from JSON when wired).

### Limited sections checklist

Primer · Overview · Mechanics · Archetypes (with faces) · Top cards (faces) · Draft · Sealed · Traps (faces) · Sources. Phone-first (~390px) and print CSS required. localStorage keys namespaced per set **and** style (avoid date strings that trip secret scanners — prefer `std-offbeat-edition-YYYYMMDD`).

---

## Standard BO1 offbeat spotlight

### Cadence

One dated edition per week under `docs/styles/<dir>/standard-bo1-offbeat/<YYYY-MM-DD>/` (and mirrored data under `docs/data/standard/<date>/`). Index at `docs/standard-bo1-offbeat/`. Prior editions remain as archives.

### Automated / deterministic

```bash
python3 scripts/validate_decklist.py docs/data/standard/<date>/<deck>.txt
```

Requires: Arena import format, **60** maindeck cards (or format minimum), every card `legal` in Standard on Scryfall. Commit the `.txt` lists beside a `cardmap.json` for key cards (fetch via Scryfall named endpoint with a polite User-Agent and ≥50–100 ms between calls).

### Agent picks (3–4 decks)

| Field | Requirement |
|---|---|
| Name + archetype | e.g. “Abzan Lifegain Superfriends” |
| Why it’s fun | one short paragraph |
| How it wins | concrete plan |
| Evidence | public WR / ladder / Challenge / credited creator **with links** |
| Key cards | 3–5 **shown as Scryfall faces** (fan / stack) |
| Arena list | full maindeck + one-tap **Copy** button |

Prefer off-meta: control, superfriends, combo — not the #1 meta share. Rebuild manabases if a source list uses rotated lands; re-validate.

Build with `scripts/build_style_variants.py`.

---

## Research sources

Summarize and credit with links. **Never republish whole posts, transcripts, or videos.**

### Deterministic / public data

- Scryfall API + images (`docs/api`, image policy above)
- 17Lands public `card_ratings` / `color_ratings`
- Deck legality via Scryfall `legalities.standard`

### Reddit (public JSON, polite UA + rate limits)

Use the public `.json` endpoints (append `.json` to thread/listing URLs). Send a descriptive User-Agent (`mtg-guides/…; github.com/dweeb11/mtg-guides`) and sleep between requests. Do not scrape logged-in or gated content.

| Subreddit | Use for |
|---|---|
| [r/lrcast](https://www.reddit.com/r/lrcast/) | Limited consensus, set reviews |
| [r/spikes](https://www.reddit.com/r/spikes/) | Competitive Constructed / BO1 |
| [r/MagicArena](https://www.reddit.com/r/MagicArena/) | Arena BO1 and brews |
| [r/magicTCG](https://www.reddit.com/r/magicTCG/) | Broad set / meta discussion |

### X (Twitter)

Limited and brew creators matter, but **CI must not call X**. The owner’s Grok bot can read X. Agents should accept a **pasted** or **committed notes file** of X takeaways (e.g. `.private/<slug>/x-notes.md` or a short `docs/data/.../x-notes.md` that only stores paraphrases + links). Cite the handle/date when a take influences a pick; never dump raw timelines into `docs/`.

### Public deck / meta sites

- MTGGoldfish and Untapped **public** meta pages
- MTG Arena Zone guides and sample decks
- AetherHub user decks / BO1 metagame samples (brews)
- Challenge / league finish pages when linked by the creator

### YouTube brewers

Use video descriptions and linked decklists. Summarize the plan in your own words; link the video as evidence. Do not transcribe full videos.

### Wizards + podcasts

Wizards mechanics / release / design articles. Limited Resources, Lords of Limited, etc.: summarize + link the episode — never republish transcripts.

---

## Design system rules

- Three directions live under `docs/styles/{a,b,c}/` — different layout/typography/metaphor, not color swaps.
- Shared behavior: `docs/styles/shared/guide-cards.js` (path toggle, search, checklist, Scryfall hover/tap, live tops, Arena copy).
- Phone-first; verify ~390px width; print-friendly.
- No heavy framework unless clearly justified.
- Avoid generic AI aesthetics (purple glow, cream+terracotta broadsheet default, Inter-only, emoji spam, KPI tiles).

---

## Publishing

- Commit email for this repo: `80615739+dweeb11@users.noreply.github.com`
- Secret scan workflow on push/PR (`.gitleaks.toml` allowlists known false positives)
- Never commit `.env`, keys, `.private/`, raw research dumps
- Archive old Limited guides with a banner linking to the current set

## Verification

- [ ] Current Limited set researched (not assumed)
- [ ] `refresh_data.py` run; JSON committed; `generated_at` visible
- [ ] Guides show Scryfall `art_crop` heroes and `normal` faces; Scryfall credited
- [ ] Style variants built; phone + desktop screenshots attached to the PR when UI changes
- [ ] Fan Content Policy footer present
- [ ] Spotlight lists validate 60 + Standard-legal
- [ ] README + this skill match the pipeline
- [ ] Draft-coaching fields reserved only — not implemented
