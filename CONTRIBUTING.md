# Publishing updates

Notes for whoever publishes to this repo (mostly the owner).

The guides retain public source links, verification dates, and provisional-tier notes. Keep internal research job IDs, local paths, and account or gateway troubleshooting in an ignored `.private/` directory.

Before committing from a local clone of this repository, configure its private commit email:

```bash
git config --local user.email "80615739+dweeb11@users.noreply.github.com"
```

Repeat this once for each clone used to publish updates. Existing commit metadata is unchanged.

The **Secret scan** workflow checks current files and available Git history on pushes and pull requests using a pinned, checksum-verified Gitleaks release. Findings are redacted. This check detects problems after a push; GitHub push protection can prevent supported credentials from being pushed in the first place. Check repository **Settings → Security → Advanced Security** for secret scanning and push protection, and account **Settings → Emails** for **Keep my email addresses private** and **Block command line pushes that expose my email**.

The **Lint workflows** check runs on changes under `.github/workflows/` (and `scripts/lint_workflows.py`): it `yaml.safe_load`s every workflow file and runs a pinned `actionlint` binary so broken `run: |` indentation cannot ship with 0 jobs again. Locally: `python3 scripts/lint_workflows.py` (needs PyYAML).

The **Tests** workflow runs on every push and pull request: set-lifecycle dry-runs (`python3 scripts/test_set_lifecycle.py`) and the no-em-dash writing-style check (`python3 scripts/test_em_dashes.py` / `check_em_dashes.py`). Em dashes in guide copy under `docs/` or `skills/mtg-guide/SKILL.md` fail CI with file and line; Scryfall `docs/data/**/cards.json` is excluded.

Do not publish credentials, private keys, local backups, raw research output, or gateway/login diagnostics. `.gitignore` helps prevent accidental additions; it does not protect already tracked files or explicitly forced additions.

The guide-building recipe, including where private build notes go, is in [`skills/mtg-guide/SKILL.md`](skills/mtg-guide/SKILL.md).
