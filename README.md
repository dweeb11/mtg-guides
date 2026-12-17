# mtg-guides

Clickable, printable strategy guides for Magic: The Gathering — a personal set tutor that stays current as public data arrives.

**→ [dweeb11.github.io/mtg-guides](https://dweeb11.github.io/mtg-guides/)**

| Guide | Format | As of |
|---|---|---|
| [**Choose a visual direction (A/B/C)**](https://dweeb11.github.io/mtg-guides/styles/) | Limited + BO1 | Dec 17, 2026 · magazine / binder / field guide |
| [Star Trek](https://dweeb11.github.io/mtg-guides/styles/a/star-trek/) | Draft & Sealed | Dec 17, 2026 · 17Lands grades · Scryfall card images |
| [Standard BO1 · Off the beaten path](https://dweeb11.github.io/mtg-guides/styles/a/standard-bo1-offbeat/2026-12-17/) | Constructed (weekly) | Dec 17, 2026 · Superfriends / Kona / Theorist |
| [Reality Fracture](https://dweeb11.github.io/mtg-guides/fracture/) | Draft & Sealed | archive · Oct 7, 2026 |
| [The Hobbit](https://dweeb11.github.io/mtg-guides/hobbit/) | Draft & Sealed | archive · Aug 12, 2026 |
| [Standard BO1 snapshots](https://dweeb11.github.io/mtg-guides/standard-bo1-2026-10-07/) | Constructed | archive · Oct / Aug 2026 |

These are **not** a stats dashboard. Each Limited guide is the ten-minute set tutor with real Scryfall card faces. The Standard spotlight chases oddball decks that still hold up in Best-of-One — especially control and superfriends.
## What’s automated vs agent-run

| Step | Who | What |
|---|---|---|
| Data refresh | Script + weekly GitHub Action | Scryfall cards + 17Lands ratings → `docs/data/<set>/` JSON with tiers, pair WRs, `generated_at` |
| Decklist legality | Script | `scripts/validate_decklist.py` checks Arena lists are 60 and Standard-legal |
| Strategy prose | Agent | Mechanics, archetypes, traps, cheat sheet, podcast/article summaries (cite only) |
| Weekly re-grade | Agent + refreshed JSON | Re-read tiers vs new data; update prose where the numbers overturn advice |
| Offbeat spotlight picks | Agent | Choose 3–4 off-meta decks, write evidence, write fun/plan notes, commit a dated edition |
| Design / theme | Style variants | `docs/styles/{a,b,c}/` — magazine, binder, field guide; Scryfall art_crop + normal faces |

No secrets in the repo. No LLM or paid API keys required in CI. Optional LLM tooling for agents is documented in the skill only.

```bash
# Refresh Limited data for the current set
python3 scripts/refresh_data.py --set TRK --start-date 2026-11-10 --end-date 2026-12-17

# Rebuild A/B/C style variants (Star Trek + BO1 spotlight)
python3 scripts/build_style_variants.py

# Validate a Standard Arena list
python3 scripts/validate_decklist.py docs/data/standard/2026-12-17/abzan-superfriends.txt
```

## Layout

```
docs/
  index.html                 # landing (critterhaus house style)
  styles/                    # A magazine · B binder · C field guide
  styles/shared/guide-cards.js
  data/trk/                  # versioned Limited JSON (committed)
  data/standard/<date>/      # Arena decklists + cardmap for spotlights
  star-trek/                 # legacy single-skin (see styles/)
  standard-bo1-offbeat/      # weekly edition index + legacy skin
  fracture/ hobbit/ …        # archives
scripts/
  refresh_data.py
  validate_decklist.py
  build_style_variants.py
skills/mtg-guide/SKILL.md
```

## License

The skill and page code are [MIT](LICENSE). The guide writing is [CC BY 4.0](LICENSE-CONTENT): share and adapt it with credit. Neither covers Wizards of the Coast material. Win-rate data © [17Lands](https://www.17lands.com/); card data via [Scryfall](https://scryfall.com/docs/api).

---

Unofficial Fan Content permitted under the [Fan Content Policy](https://company.wizards.com/en/legal/fancontentpolicy). Not approved/endorsed by Wizards. Portions of the materials used are property of Wizards of the Coast. ©Wizards of the Coast LLC.
