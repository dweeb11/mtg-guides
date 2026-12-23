---
name: mtg-guide
description: Build and maintain verified, clickable HTML strategy guides for Magic: The Gathering. Limited set tutors and weekly Standard BO1 off-meta spotlights. Uses Scryfall card images, versioned Scryfall/17Lands JSON, and agent-authored prose. Use when the user asks for an MTG draft/sealed guide, set tutor refresh, Standard offbeat spotlight, or names a set.
version: 1.3.0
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

- **Limited:** a short set tutor for draft and sealed: not a 17Lands clone or KPI dashboard.
- **Standard BO1 spotlight:** weekly off-meta decks that are still competitive (control / superfriends especially welcome).
- **Formats in scope:** Limited (Draft and Sealed) and Standard Bo1 Off-Meta only.
- **Visual:** the live site is the **notebook** (`docs/assets/notebook.css`): charcoal page by default, cool off-white toggle. Real Scryfall card images throughout. Archived A–G previews (including cinematic D) live under `docs/archive/styles/` and are not linked from nav. Avoid AI-dashboard tells: no KPI stat tiles, gradient headlines, glowing cards, all-caps eyebrows on every section, or pill clusters.
- Later phase (not yet): draft coaching from uploaded 17Lands/Arena pick logs. Keep `draft_support` in `meta.json` reserved; do not build coaching UI yet.

## Weekly update criteria

Check weekly across Scryfall, 17Lands, and the wider research sources (Reddit, X, MTGGoldfish, Untapped, MTGAZone, AetherHub, YouTube, Wizards, Limited podcasts). **Only rebuild or rewrite guide prose when new information shifts strategies or decks.** Fresh JSON alone is not a reason to rewrite teaching copy.

Practical bar for a Limited or Bo1 Off-Meta rewrite:

1. Tier lists / pair win rates overturn prior advice, or
2. A new off-meta deck earns a spotlight slot, or an existing pick drops out, or
3. Set rotation / dual-active status changes the landing page or archives.

Otherwise: refresh data JSON if needed, leave prose alone, keep the on-page data stamp honest.

## Writing style (hard rules)

Encode these on every Limited and spotlight page. They come from the Star Trek Limited review (Linear MTG-2).

1. **Say plainly what a page is.** No faux-poetic metaphor taglines or forced Magic-prop metaphors ("scribble before sitting down", "sleeved on the page", "someone else's sleeve"). Prefer factual stands like: "Strategies for draft and sealed based on research."
2. **No punchy filler mottos or imperatives.** Do not ship lines like "Read once. Then draft."
3. **Handwritten callouts stay direct and matter-of-fact.** No cutesy zingers ("trust the lanes"). Example: "red is dominant here."
4. **No fake first-person player voice.** Prefer "Strong interactions" over "interaction I'd actually take".
5. **Never invent coined format labels or cryptic shorthand.** Do not write "Build-up Limited." or "Live tops". Use normal Magic terms players actually say ("Top cards by win rate").
6. **Never use em dashes anywhere** in copy, headings, titles, footers, or generator strings (Unicode U+2014, the HTML named mdash entity, or decimal entity 8212). Use periods, colons, commas, parentheses, or a spaced hyphen (` - `) instead. Enforced by `python3 scripts/check_em_dashes.py` / `test_em_dashes.py` in CI (scans `docs/` plus this skill; skips Scryfall `docs/data/**/cards.json`).
7. **Leave trap/pass copy plain.** Prefer "Leave these for someone else." over sleeve metaphors.

## Layout rules (hard rules)

1. **Color-pair performance is a scatter chart**, not a raw table: win rate (%) on Y, games played on X, dashed horizontal baseline at the format average, labeled guild dots (BR, BG, …) with hover/tap tooltips (full name, WR%, games). Phone-width must stay readable. Implement in `docs/assets/guide-cards.js` (`renderPairs`) and style in `notebook.css`.
2. **Never mix page-level filter buttons into the top site navigation.** Site nav is only destinations such as `Limited` and `Bo1 Off-Meta`. Put `All / Aggro / Mid / Control` (and similar) directly beside the section they filter, with a clear label (e.g. "Filter archetypes:").
3. **Limited hub vs Draft vs Sealed.** Keep shared card rankings, color-pair chart, top cards, traps, and format overview on the Limited hub (`<set>/`). Give **Draft** and **Sealed** their own dedicated pages with real format-specific strategy. Never bolt a tiny Sealed checklist into the middle of Draft content. In-guide format tabs link hub / draft / sealed; they are not global site nav. Keep existing hub URLs working (`star-trek/` stays the Limited entry).
4. **Card tiles:** Scryfall faces sit on the page background with clean rounded corners. Do not wrap the face or the title/grade caption in a black sleeve rectangle that bleeds outside the card radius. Caption (name + grade/win rate) lives cleanly below the image in both Dark and Light themes.

## Repo map

```
docs/assets/notebook.css     # live notebook skin (charcoal + cool toggle)
docs/assets/guide-cards.js   # path/search/checklist, scatter chart, live tops
docs/archive/styles/         # A–G visual previews (unlisted; D cinematic kept)
docs/star-trek/              # Limited hub (shared rankings + overview)
docs/star-trek/draft/        # Draft strategy + archetype filters
docs/star-trek/sealed/       # Sealed pool-building strategy
docs/standard-bo1-offbeat/   # weekly editions (notebook)
docs/data/current-set.json   # active Limited set(s); optional dual-active outgoing_set
docs/data/limited-archives.json  # frozen Limited guides (homepage Archives)
docs/data/<set>/             # refresh_data.py output (committed); never rewrite archived sets
docs/data/standard/<YYYY-MM-DD>/  # Arena lists + cardmap.json
scripts/refresh_data.py
scripts/check_set_status.py      # Scryfall set status vs current + archives
scripts/lib_set_state.py         # current-set / dual-active / archive helpers
scripts/test_set_lifecycle.py    # dry-run single / dual / launch transitions
scripts/validate_decklist.py
scripts/lib_notebook.py
scripts/build_home.py
scripts/build_star_trek_guide.py   # hub + draft + sealed
scripts/build_standard_spotlight.py
scripts/build_archive_notebooks.py
scripts/build_style_variants.py   # rebuilds archive A–C
scripts/build_bold_styles.py      # rebuilds archive D–G
```

Landing page and guides share the notebook chrome. Weekly refreshes rebuild via `build_star_trek_guide.py` / `build_standard_spotlight.py` only when strategies or decks shift (see **Weekly update criteria**).

---

**Archives:** past Limited guides are listed in `docs/data/limited-archives.json` and frozen. `refresh_data.py` refuses archived set codes and never rewrites frozen rows. Use `--finalize-launch` (not a plain `--set` refresh) to archive the outgoing set.

## Limited set lifecycle (spoiler → dual-active → launch)

`docs/data/current-set.json` holds the active Limited pointer:

- **Single-active (today):** top-level fields for Star Trek (`TRK`) plus `start_date` (Arena window start). No `outgoing_set`.
- **Dual-active:** top-level fields are the **incoming** spoiled set (default Limited landing). `dual_active: true` and `outgoing_set` keep the still-playable Arena set active until launch.

Flow:

1. **Detect fully spoiled incoming set.** Run `python3 scripts/check_set_status.py` (also logged by the Monday workflow). It queries Scryfall `/sets`, compares against `current-set.json` and `limited-archives.json`, and reports upcoming expansions that look fully spoiled plus whether launch-day archive is due.
2. **Enter dual-active.** New set pages become the default Limited landing; outgoing set stays active and linked from the homepage / Limited hub.
   ```bash
   python3 scripts/refresh_data.py --enter-dual-active --incoming CODE \
     --guide-slug your-slug --start-date YYYY-MM-DD
   ```
   Pre-launch: Scryfall cards/images are written even when 17Lands has no Premier Draft data yet (grades stay unrated; refresh does not fail).
3. **Keep both active until launch.** Weekly CI refreshes every active set from `current-set.json` (primary + outgoing). Homepage shows incoming as default and outgoing as still on Arena.
4. **Finalize launch.** Freeze the outgoing set into `docs/data/limited-archives.json` with `freeze_date` (same shape as Reality Fracture / The Hobbit). Leave only the launched set active.
   ```bash
   python3 scripts/refresh_data.py --finalize-launch --freeze-date YYYY-MM-DD
   ```

Dry-run transitions without touching live Star Trek state:

```bash
python3 scripts/test_set_lifecycle.py
```

## Limited pipeline

### A) Automated (no agent required)

```bash
python3 scripts/check_set_status.py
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

**Grading:** prefer `ever_drawn_win_rate` (GIH) when `n ≥ 500`; else fall back to deck `win_rate` with `grade_metric` labeled. Baseline is 17Lands "All Decks" WR (usually ~55%), not 50%.

**CI:** `.github/workflows/refresh-data.yml` runs weekly (Monday) and on `workflow_dispatch`. Reads active set(s) and `start_date` from `docs/data/current-set.json` (no hardcoded TRK). Logs `check_set_status.py`. Commits JSON if changed. No API keys. No LLM. No X API from CI. `workflow_dispatch` can still override `set`, `format`, `start_date`, and `end_date`.

**Scryfall image rules (required):**

- Use `art_crop` for heroes / banners / feature plates.
- Use `normal` for card faces in grids, fans, and hover/tap previews.
- Never crop, stretch, or cover the artist credit / copyright line on card faces.
- Do not modify the image pixels; CSS may only frame full faces.
- Credit Scryfall + Wizards on every page that shows images.

### B) Agent-authored (every Limited guide)

1. **Resolve the set:** current Premier Draft set as of today (research; don't assume).
2. **Deep research:** see **Research sources** below. Keep raw notes in ignored `.private/<slug>/`.
3. **Visual identity:** live pages use the notebook (`lib_notebook.py` + `docs/assets/notebook.css`). Do not reintroduce the style switcher on user-facing pages.
4. **Write the guide** with card faces and the hub / Draft / Sealed split:
   - **Limited hub:** primer / cheat sheet, set overview, color-pair scatter, top commons/uncommons by color, traps, sources, prominent links/tabs to Draft and Sealed
   - **Draft page:** pick order, reading open lanes, signaling, pack-1 priorities, archetype sections with signpost faces + live pair WRs, archetype speed filter beside that section
   - **Sealed page:** substantive pool-building (bombs/removal density, Planet dual fixing, slower pacing, Spacecraft cap, practical checks). No Draft-only signaling
   - Reuse shared rankings from the hub; do not duplicate conflicting advice
5. **Build:** `python3 scripts/build_star_trek_guide.py` (and `build_home.py` / `build_standard_spotlight.py` as needed)
6. **Public copy:** "researched \<date\>"; absolute dates; Fan Content Policy footer; no job IDs or local paths in `docs/`. Follow **Writing style** and **Layout rules** above.

### C) Weekly re-grade (agent + fresh JSON)

1. Run `check_set_status.py` and `refresh_data.py` (or wait for the Action) and commit JSON.
2. Diff `summary.json` / tier lists vs last week; skim wider sources (see **Research sources**).
3. Update prose **only** where new information shifts strategies or decks (see **Weekly update criteria**).
4. If status recommends dual-active or finalize-launch, follow **Limited set lifecycle** above before rewriting set pages.
5. Rebuild only when prose or landing links change; keep on-page data stamps honest.

### Limited sections checklist

Hub: Primer · Overview · Color-pair scatter · Top cards · Traps · Sources · Draft/Sealed tabs.  
Draft: Draft route · Archetypes (filter beside section) · link to hub rankings.  
Sealed: Pool building · Pool checks · link to hub rankings.  
Phone-first (~390px) and print CSS required. localStorage keys namespaced per set **and** page (avoid date strings that trip secret scanners; prefer `std-offbeat-edition-YYYYMMDD`).

---

## Standard BO1 offbeat spotlight

### Cadence

One dated edition per week under `docs/standard-bo1-offbeat/<YYYY-MM-DD>/` (and mirrored data under `docs/data/standard/<date>/`). Index at `docs/standard-bo1-offbeat/`. Prior editions remain as archives.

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

Prefer off-meta: control, superfriends, combo (not the #1 meta share). Rebuild manabases if a source list uses rotated lands; re-validate. Follow the same writing-style rules (plain stands, no em dashes, no prop metaphors).

Build with `scripts/build_standard_spotlight.py`.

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

Wizards mechanics / release / design articles. Limited Resources, Lords of Limited, etc.: summarize + link the episode; never republish transcripts.

---

## Design system rules

- Live pages use the notebook chrome only.
- Shared behavior: `docs/assets/guide-cards.js` (search, checklist, Scryfall hover/tap, live tops, color-pair scatter).
- Phone-first; verify ~390px width; print-friendly.
- No heavy framework unless clearly justified.
- Avoid generic AI aesthetics (purple glow, cream+terracotta broadsheet default, Inter-only, emoji spam, KPI tiles).

---

## Publishing

- Commit email for this repo: `80615739+dweeb11@users.noreply.github.com`
- Secret scan workflow on push/PR (`.gitleaks.toml` allowlists known false positives)
- Tests workflow on push/PR (`scripts/test_set_lifecycle.py`, `scripts/test_em_dashes.py`)
- Workflow YAML lint on push/PR touching `.github/workflows/**` (`scripts/lint_workflows.py` + pinned actionlint)
- Never commit `.env`, keys, `.private/`, raw research dumps
- Archive old Limited guides with a banner linking to the current set

## Verification

- [ ] Current Limited set researched (not assumed); `check_set_status.py` reviewed
- [ ] `refresh_data.py` run; JSON committed; `generated_at` visible
- [ ] Prose rebuilt only when strategies or decks shifted
- [ ] Dual-active / finalize-launch used for set rotation (never rewrite frozen archives)
- [ ] Guides show Scryfall `art_crop` heroes and `normal` faces; Scryfall credited
- [ ] Hub / Draft / Sealed pages present; hub URL still works
- [ ] Color pairs render as scatter (not table); archetype filters sit in-section
- [ ] Card tiles have no black sleeve bleed; captions clean in Dark + Light
- [ ] Zero em dashes in site pages/copy (`python3 scripts/check_em_dashes.py`)
- [ ] Phone + desktop screenshots attached to the PR when UI changes
- [ ] Fan Content Policy footer present
- [ ] Spotlight lists validate 60 + Standard-legal
- [ ] README + this skill match the pipeline
- [ ] `python3 scripts/test_set_lifecycle.py` passes
- [ ] `python3 scripts/test_em_dashes.py` passes
- [ ] `python3 scripts/lint_workflows.py` passes when workflows change
- [ ] Draft-coaching fields reserved only (not implemented)
