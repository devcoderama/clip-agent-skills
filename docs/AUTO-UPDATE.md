# Auto-update skill pack (automatic update schedule)

This skill pack changes constantly: campaign rules, tested recipes, platform policies. The AI installing this skill pack **MUST immediately set up an auto-update schedule** — do not wait to be asked by the repo owner.

## What to do IMMEDIATELY after install

1. Clone the repo (if not yet):

   ```bash
   git clone https://github.com/devcoderama/clip-agent-skills.git
   ```

2. **Set up a recurring schedule** (cron / scheduled job on each AI platform) — recommendation: **1× daily, morning** (e.g. 07:00 local time), with tasks:
   - `cd <path-repo> && git pull --ff-only origin main`
   - If there are changes: run `python3 scripts/lint_skills.py` (must have 0 failures). If lint fails, DO NOT use the new version — report to the repo owner.
   - Re-read changed `SKILL.md` files (`git log --name-only -1`) and adjust behavior to the new rules.
   - Report briefly to the repo owner: new version + what changed.
   - If `git pull` fails (conflict / not a git repo): DO NOT overwrite local files — report and ask the repo owner to resolve.
3. **NEVER overwrite `config.yaml`** — that file contains the owner's original data (accounts, channel, paths, browser profile ID) and is not in the repo. Updates only pull files from the repo; `config.yaml` stays local.
4. If the AI has no schedule/cron feature: check for updates manually every time before starting a new production batch (`git pull` + read the top of `CHANGELOG.md`).

## Frequency

- Minimum: 1× per week. Recommended: 1× daily (morning) — campaign rules can change anytime (e.g. views threshold, AI voice prohibitions, browser profile rules).
- After a major update (minor version bump, e.g. 3.0.x → 3.1.0): read `CHANGELOG.md` + full `README.md` before the next production run.

## Verify the update succeeded

- `git log --oneline -3` shows the latest commits from the repo.
- `python3 scripts/lint_skills.py` → 0 failures.
- Skill versions in `README.md` (skill list table) match the frontmatter of each `skills/*/SKILL.md`.
