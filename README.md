# mtg-guides

Clickable, printable strategy guides for Magic: The Gathering - a personal set tutor that stays current as public data arrives.

**→ [dweeb11.github.io/mtg-guides](https://dweeb11.github.io/mtg-guides/)**

| Guide | Format | As of |
|---|---|---|
| [Star Trek](https://dweeb11.github.io/mtg-guides/star-trek/) | Draft & Sealed | Dec 17, 2026 · notebook · 17Lands grades · Scryfall card images |
| [Standard BO1 · Bo1 Off-Meta](https://dweeb11.github.io/mtg-guides/standard-bo1-offbeat/2026-12-17/) | Constructed (weekly) | Dec 17, 2026 · Superfriends / Kona / Theorist |
| [Reality Fracture](https://dweeb11.github.io/mtg-guides/fracture/) | Draft & Sealed | archive · Oct 7, 2026 |
| [The Hobbit](https://dweeb11.github.io/mtg-guides/hobbit/) | Draft & Sealed | archive · Aug 12, 2026 |
| [Standard BO1 snapshots](https://dweeb11.github.io/mtg-guides/standard-bo1-2026-10-07/) | Constructed | archive · Oct / Aug 2026 |

The live site is the **notebook** (charcoal page by default, cool off-white toggle). Older visual directions A–G (including cinematic D) are kept under `docs/archive/styles/` for reference and are not linked from the site nav.

These are **not** a stats dashboard. Each Limited guide is the ten-minute set tutor with real Scryfall card faces. The Standard spotlight chases oddball decks that are still competitive in Best-of-One - especially control and superfriends.
## What’s automated vs agent-run

| Step | Who | What |
|---|---|---|
| Data refresh | Script + weekly GitHub Action | Scryfall cards + 17Lands ratings → `docs/data/<set>/` JSON with tiers, pair WRs, `generated_at` |
| Decklist legality | Script | `scripts/validate_decklist.py` checks Arena lists are 60 and Standard-legal |
| Strategy prose | Agent | Mechanics, archetypes, traps, cheat sheet, podcast/article summaries (cite only) |
| Weekly re-grade | Agent + refreshed JSON | Re-read tiers vs new data; update prose where the numbers overturn advice |
| Off-Meta spotlight picks | Agent | Choose 3–4 off-meta decks, write evidence, write fun/plan notes, commit a dated edition |
| Design | Notebook skin | `docs/assets/notebook.css` - charcoal default, cool page toggle; archives under `docs/archive/styles/` |

No secrets in the repo. No LLM or paid API keys required in CI. Optional LLM tooling for agents is documented in the skill only.

```bash
# Check Scryfall set status vs current-set + archives
python3 scripts/check_set_status.py

# Refresh Limited data for the current set (start_date from docs/data/current-set.json in CI)
python3 scripts/refresh_data.py --set TRK --start-date 2026-11-10 --end-date 2026-12-17

# Dual-active spoiler → launch (archives outgoing only on finalize)
# python3 scripts/refresh_data.py --enter-dual-active --incoming CODE --guide-slug slug --start-date YYYY-MM-DD
# python3 scripts/refresh_data.py --finalize-launch --freeze-date YYYY-MM-DD

# Dry-run set lifecycle transitions (does not touch live Star Trek state)
python3 scripts/test_set_lifecycle.py

# Fail if guide copy under docs/ or the skill uses an em dash (CI)
python3 scripts/check_em_dashes.py
python3 scripts/test_em_dashes.py

# Parse .github/workflows/*.yml (needs PyYAML; CI also runs actionlint)
python3 scripts/lint_workflows.py

# Rebuild the live notebook site
python3 scripts/build_home.py
python3 scripts/build_star_trek_guide.py
python3 scripts/build_standard_spotlight.py
python3 scripts/build_archive_notebooks.py

# Optional: rebuild archived style previews (A–G)
python3 scripts/build_style_variants.py
python3 scripts/build_bold_styles.py

# Validate a Standard Arena list
python3 scripts/validate_decklist.py docs/data/standard/2026-12-17/abzan-superfriends.txt
```

## Layout

```
docs/
  index.html                 # notebook homepage
  assets/notebook.css        # charcoal default + cool toggle
  archive/styles/            # A–G visual previews (unlisted)
  data/trk/                  # versioned Limited JSON (committed)
  data/standard/<date>/      # Arena decklists + cardmap for spotlights
  star-trek/                 # Limited hub (rankings, scatter, traps)
  star-trek/draft/           # Draft strategy + archetypes
  star-trek/sealed/          # Sealed pool-building
  standard-bo1-offbeat/      # weekly edition index + dated editions
  fracture/ hobbit/ …        # archives (notebook chrome)
scripts/
  refresh_data.py
  check_set_status.py
  lib_set_state.py
  lint_workflows.py
  test_set_lifecycle.py
  validate_decklist.py
  build_home.py
  build_star_trek_guide.py
  build_standard_spotlight.py
  build_archive_notebooks.py
  lib_notebook.py
skills/mtg-guide/SKILL.md
```

## License

The skill and page code are [MIT](LICENSE). The guide writing is [CC BY 4.0](LICENSE-CONTENT): share and adapt it with credit. Neither covers Wizards of the Coast material. Win-rate data © [17Lands](https://www.17lands.com/); card data via [Scryfall](https://scryfall.com/docs/api).

---

Unofficial Fan Content permitted under the [Fan Content Policy](https://company.wizards.com/en/legal/fancontentpolicy). Not approved/endorsed by Wizards. Portions of the materials used are property of Wizards of the Coast. ©Wizards of the Coast LLC.
