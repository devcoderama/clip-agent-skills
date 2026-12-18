# clip-agent-skills

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

Skill pack for AI agents (Muse or other agents) running **multi-channel clipping campaigns** (konten.com, Wefluence, Clippo, Ternak Klip, Whop) and **short-form video editing**, up to a full daily autopilot per channel capacity. **Before any work, read [`AGENTS.md`](AGENTS.md) first** (task → skill router, load order, run-state spec, golden rules), then [`CONVENTIONS.md`](CONVENTIONS.md) (language rule, file-size rule, agent protocol). Read only the relevant `SKILL.md` file for the task.

```bash
git clone https://github.com/devcoderama/clip-agent-skills.git
```

> **Status honesty:** every technical recipe in this repo is labeled `[tested]` (run + measured ourselves), `[from-repo]` (old claim, not re-tested), or `[needs-verification]`. Nothing guarantees FYP/viral — what exists is measured signals + a measurement loop. Full test evidence is in [`docs/TESTING.md`](docs/TESTING.md); phase 1 audit in [`docs/AUDIT.md`](docs/AUDIT.md); phase 2 audit (v3.0.0) as an addendum at the end of `docs/AUDIT.md`. Short summary: [`README.en.md`](README.en.md).

## clipcore — install first (Rust core)

Deterministic work (karaoke ASS, loudness, QA, preflight, enhance) runs in
one small Rust binary so the agent model spends tokens on decisions, not
arithmetic. Skill files are written in English to save tokens; **always reply
to the user in the user's language**. Clip content (titles, hooks, comments,
descriptions) stays in the audience's language.

```bash
# needs: Rust toolchain (cargo), ffmpeg + ffprobe on PATH
cd core && cargo build --release
cp target/release/clipcore ~/.local/bin/   # any dir on PATH
clipcore --help
```

Commands: `ass`, `loudness`, `qa`, `preflight`, `enhance` [tested]. Short PASS/FAIL
output by default, `--json` for machines, exit 0 pass / 1 fail / 2 usage
error. Full guide: [`core/README.md`](core/README.md) and
`skills/clip-production/SKILL.md` §4b (includes the manual fallback when the
binary is unavailable).

## End-to-end workflow (v3.0.0)

```
youtube-clipping (moment research → moments.json)
  → clip-production / clipkit (orchestrator: fetch → window → transcription
    → dead-air → hook → punch → reframe → caption → render → loudnorm
    → qa → upload package)
  → clip-qa-gate (qa_check.py + contact sheet + rubric — PASS before upload)
  → fyp-strategy (hook, metadata, posting experiment design)
  → clip-performance-loop (log metrics → weekly analysis → decide
    again/stop/test — winners flow back into moments + hooks)
editing-advanced + remotion-shorts = techniques + templates for the production step.
whop-clip-ship = paid campaign flow (campaign rules beat growth tactics).
```

`clipkit.py` is the v3 orchestrator: one command runs the whole
production pipeline from `moments.json`, reads `config.yaml`, keeps
per-step logs, and can resume (`resume`) if it stops midway
— full docs: `skills/clip-production/references/clipkit.md`.
Without clipkit, the same pipeline can be run manually step by
step — see `skills/clip-production/SKILL.md` §4.

## 5-minute quickstart — clip 1

1. **Clone + config.** Copy [`config.example.yaml`](config.example.yaml)
   to `config.yaml` (do not commit `config.yaml` if it holds real data)
   and fill in accounts, channels, tool paths, caption presets, and posting schedule.
   **Do not write real emails, account names, or personal paths in skill
   text** — all of that lives in config.
2. **Find moments.** Read `skills/youtube-clipping/SKILL.md`, then run
   moment research on one video/stream until `moments.json` comes out
   (5–10 ranked candidates + scores). `clipkit.py --find-moments --url ...`
   can create that `moments.json` automatically.
3. **Produce 1 clip via clipkit.** From `moments.json`, run the
   orchestrator for the first candidate:

   ```bash
   python3 skills/clip-production/scripts/clipkit.py \
     --moments moments.json --url "https://www.youtube.com/watch?v=XXXX" \
     --out-dir work/klip-01 --style gaming-hype --platform auto
   ```

   The `--style <nama>` option picks an editing-advanced preset
   (`podcast-clean`, `gaming-hype`, `fakta-listicle`, `musik-perform`,
   `storytelling` — see `skills/editing-advanced/styles/README.md`).
   `--all` processes all moments in `moments.json` sequentially (batch);
   `--source file.mp4` uses a local file with no download. Long renders:
   run detached (`nohup ... > run.log 2>&1 &`) — do not run
   two clipkits at once (tight RAM). Output per clip: `1080x1920` clip
   + ASS captions + `upload-package/` (title, description, hashtags, cover)
   + QA report.
4. **QA gate — PASS before upload.** Run the QA gate before posting:

   ```bash
   python3 skills/clip-qa-gate/scripts/qa_check.py klip_final.mp4 \
     --ass caption.ass --moments moments.json --platform auto
   ```

   Fix ALL FAILs (duration, resolution, caption safe zone, loudness,
   campaign compliance). The `hook_auto`/`pacing` checks are only WARN — the final score
   is still the manual 0–5 rubric (total <18/30 → back to editing).
5. **Post + log.** Post to the designated platform (upload via
   browser — YouTube Studio / Instagram web / TikTok), then log initial
   metrics in `skills/clip-performance-loop/templates/metrics-log.csv` and
   submit to Content Rewards if it is a campaign clip (see
   `skills/whop-clip-ship/SKILL.md`).
6. **Install the release-tag update schedule (REQUIRED, right after install).**
   This skill pack keeps changing — install a recurring schedule (cron /
   scheduled job, 1× daily, morning) that checks for signed/annotated
   `vX.Y.Z` release tags only, never raw `main`, shows `git diff --stat`
   + the CHANGELOG entry, and applies an update only after lint + pytest
   pass on that tag. Full instructions:
   [`docs/AUTO-UPDATE.md`](docs/AUTO-UPDATE.md).

## Skill list (v3.8.0)

| Skill | Version | Path | Contents |
|---|---|---|---|
| `clip-production` | 2.6.0 | `skills/clip-production/SKILL.md` | Render pipeline: download → word-level transcription → reframe → ASS captions (explicit PlayRes) → render → loudnorm; + tested `scripts/` + `clipkit.py` (orchestrator) |
| `editing-advanced` | 2.2.1 | `skills/editing-advanced/SKILL.md` | 16 techniques (a)–(p) + 3D storytelling + per-video-type recipes; each technique detailed in `references/`; `styles/*.yaml` + SFX kit |
| `youtube-clipping` | 2.2.1 | `skills/youtube-clipping/SKILL.md` | Find viral moments: heatmap procedure `[tested]`, 7-criterion score rubric, multi-signal `find_moments.py`, `moments.json` output |
| `remotion-shorts` | 3.0.1 | `skills/remotion-shorts/SKILL.md` | Narrated Shorts: 5 cloneable + **rendered** Remotion compositions, TTS table (Piper vs ElevenLabs), script formula, `sources.md` |
| `fyp-strategy` | 2.3.1 | `skills/fyp-strategy/SKILL.md` | Honest + measured distribution: 34-pattern hook library, retention, per-platform metadata, experiment design, series playbook |
| `clip-qa-gate` | 0.2.5 | `skills/clip-qa-gate/SKILL.md` | Automated QA gate before upload: `qa_check.py` (20 check names: 14 old + 6 new, measures caption pixels + UI overlays) + contact sheet + 0–5 rubric |
| `clip-performance-loop` | 0.3.1 | `skills/clip-performance-loop/SKILL.md` | Learn from data: metrics template, Analytics/TikTok/IG CSV import, retention curve, weekly analysis, automatic `winners.md` |
| `whop-clip-ship` | 2.3.2 | `skills/whop-clip-ship/SKILL.md` | Workflow: find campaign, join, read rules, produce clip, post, submit to Content Rewards (15-hour rule) |
| `ffmpeg-cut-export` | 3.0.4 | `skills/ffmpeg-cut-export/SKILL.md` | FFmpeg cookbook: cut/trim, scale/crop 5 layouts, H.264 + AAC encode, ffprobe verification, EBU R128 loudnorm; commands from the real `render_clip.sh`/`loudnorm.sh` |
| `hyperframes-graphics` | 3.0.2 | `skills/hyperframes-graphics/SKILL.md` | Motion graphics from HTML (HeyGen HyperFrames): animated titles, lower thirds, motion overlays for static clips; real `burn-title.mp4` 1080x1920 render |
| `openverse-audio` | 3.0.3 | `skills/openverse-audio/SKILL.md` | Find + download openly licensed audio (SFX & background music) via the Openverse API (no key); cc0/commercial license rules, skip ND |
| `whisper-subtitles` | 3.0.2 | `skills/whisper-subtitles/SKILL.md` | Word-level transcription + karaoke/ASS subtitles with faster-whisper; `words.json` for captions, hooks, punch; 16 kHz rule + 1,378x trap |
| `yt-dlp-download` | 3.0.2 | `skills/yt-dlp-download/SKILL.md` | Download video/audio sources + references with yt-dlp; DASH formats, sections, 16 kHz audio extraction; local fallback |
| `multi-speaker-tracker` | 3.0.3 | `skills/multi-speaker-tracker/SKILL.md` | Face tracking for 2+ person podcasts → vertical clips: YuNet 5 fps, continuous crop-x + snap-on-cut, centered single vs split when talking over each other, hard cut, ASS captions + whoosh SFX; tested v1–v7 recipes |
| `channel-management` | 1.0.0 | `skills/channel-management/SKILL.md` | Many-channel operation: 1 channel = 1 browser profile, phone-verification quota (unverified 1/day, verified 2/day + pin + related video), slots 06:30–20:00, comments 48h |
| `platform-router` | 1.0.0 | `skills/platform-router/SKILL.md` | konten.com / Wefluence / Clippo / Ternak Klip / Whop: connect channels, read briefs live, budget guard (≤10% switch to backup), submit discipline |
| `daily-autopilot` | 1.0.0 | `skills/daily-autopilot/SKILL.md` | Full daily loop per channel capacity: produce, QC 3 reviewers ≥80, manual publish-direct, +15/+20h submit checks, reporting |
| `konten-com` | 1.4.0 | `skills/konten-com/SKILL.md` | Workflow: pick a konten.com campaign, read the brief, produce clips from official source material, post on KlipIndo, submit after min views within 15 hours (within 24 hours), monitor admin review |
| `qa-checklist` | 0.2.0 | `skills/qa-checklist/SKILL.md` | Pre-posting QA checklist (protocol gate): duration/ratio, safe zone, audio, watermark, hook, claims — automated via clipcore qa/loudness, manual ffprobe/ffmpeg fallback |
| `performance-tracking` | 0.1.0 | `skills/performance-tracking/SKILL.md` | 48-hour + 7-day performance log (views, approval, rejection reason) on the clip-performance-loop metrics schema + weekly summary with 3 suggested changes |
| `troubleshooting` | 0.1.0 | `skills/troubleshooting/SKILL.md` | Symptom → cause → fix table: expired login, ffmpeg errors, subtitle drift, rejected submit, karaoke `\t`, loudnorm overshoot, whoosh priming, upload limits, browser profiles |

Per-skill supporting files: `skills/whop-clip-ship/campaign-rules.md` (detailed
per-campaign rules — Mumford, Ella, Slash — `last_verified` 4 Dec 2026 +
ROI calculator + preflight + tracker), `skills/clip-production/layouts.md`
(v3 split, vertical crop, split-half `[draft]`, blur-bg, PIP + decision
tree + automatic facecam detection), `skills/clip-production/transitions.md`
(transition catalog + ffmpeg recipes `[tested]` + SFX kit + ducking).

Platform specs + policies (single source of truth): [`references/platform-specs.md`](references/platform-specs.md), [`references/policies.md`](references/policies.md).

## Other workflows

### Whop Clip Ship (paid clipping)
1. Read `skills/whop-clip-ship/SKILL.md` — set up Whop + Content Rewards accounts, connect TikTok/Instagram/YouTube.
2. Find a campaign, read its rules in `skills/whop-clip-ship/campaign-rules.md` (fact TTLs: budget/slots 24h, campaign rules 7d, platform specs 120d; expired or `fact_status: stale` means check live first). Compute eligibility + ROI with `scripts/campaign_calc.py`.
3. Produce the clip with `skills/clip-production/SKILL.md` (moment research in `skills/youtube-clipping/SKILL.md`; advanced techniques in `skills/editing-advanced/SKILL.md`).
4. Run `skills/clip-qa-gate/` (`qa_check.py`) — PASS before posting. Run campaign preflight (`scripts/preflight.py`) before submit.
5. Post to the designated platform, then submit via Content Rewards. Log in the tracker + `clip-performance-loop`.

### Narrated Shorts (fact listicle)
1. Read `skills/remotion-shorts/SKILL.md` — clone `template/`, fill in script + `sources.md`.
2. Narration: ElevenLabs (primary, commercial) or Piper (internal draft only — `news_tts` voice is non-commercial). Word-timing sync: `scripts/sync_words.py`.
3. Render the template, verify frames, run `clip-qa-gate` before upload (PRIVATE first + review).

## Configuration

Copy [`config.example.yaml`](config.example.yaml) to `config.yaml` (do not commit `config.yaml` if it holds real data) and fill in your values: accounts, channels, tool paths, caption presets, posting schedule, TTS, `find_moments` weights, and the clipkit pipeline section. **Do not write real emails, account names, or personal paths in skill text** — all of that lives in config.

## General prerequisites

- **Accounts:** Whop + Content Rewards (clipping), YouTube (upload Shorts).
- **Tooling (clip production):** `yt-dlp`, `ffmpeg` 8.x, `faster-whisper`, Python 3.12, Node.js 24 + Remotion 4.0 (for narrated Shorts). Versions + `last_verified` are in `config.example.yaml`.
- **Browser:** upload/posting tasks are done via browser (YouTube Studio, Instagram web, TikTok, Content Rewards). Login sessions can expire — the account owner logs back in. Agents never store/guess/resend login/OTP codes.

## Testing + lint

```bash
python3 scripts/lint_skills.py   # must be 0 failures (see docs/TESTING.md)
./run_tests.sh                   # full pytest suite (see tests/README.md)
```

Lint checks: frontmatter `name`/`description` + `SKILL.md` ≤300 lines; valid relative links; no personal paths/emails; campaigns have `status` + `last_verified` and are not expired in the active section; every ffmpeg/yt-dlp/Remotion recipe has a status label; **(v3.0.0)** new recipes (ffprobe, `npx remotion`, scenedetect) must also be labeled (WARN if not); fact TTLs expired — campaign budget/slots 24h, campaign rules 7d, platform specs 120d (WARN unless explicitly `fact_status: stale`); **ban on guaranteed FYP/viral claims — "pasti FYP", "pasti viral", "dijamin viral", "pasti masuk FYP" and variants (FAIL)**. Skill-trigger evaluation: [`docs/EVAL.md`](docs/EVAL.md).

## Golden rules (apply to all skills)

1. **Do not re-post** what already exists — reconcile first; duplicates are worse than late.
2. **Captions/text always verbatim** from the prepared captions file.
3. **No false claims** (views, followers, or anything) — rejection risk + account flagged.
4. **Verify posting results** on the public page before considering it done.
5. **If a step fails, report the step and its state; do not retry in the same run.**
6. **Nothing guarantees FYP/viral.** Write "meningkatkan peluang" + how to measure it.
7. **Campaign & platform policies beat** any growth tactic. On conflict, follow campaign/platform.
8. **Every new recipe must carry a status label** `[tested]` / `[from-repo]` / `[needs-verification]` — unlabeled recipes are rejected by lint.
9. **Expired facts must be re-checked live** before use: campaign budget/slots TTL 24h, campaign rules TTL 7d, platform specs TTL 120d.
10. **1 YouTube channel = 1 browser profile (fixed rule).** Each channel has ONE dedicated browser profile (IDs in `config.yaml` → `browser_profiles`); do not use the same profile for 2 channels and do not "Ganti akun" inside one profile — YouTube treats it as spam and suppresses view traffic. Applies to all YouTube work: upload, delete video, reply to comments, branding, and all YouTube Studio management.

## Documents

| Document | Contents |
|---|---|
| [`docs/AUTO-UPDATE.md`](docs/AUTO-UPDATE.md) | Auto-update schedule: an AI installing this skill must immediately install a recurring schedule (1× daily) to `git pull` the latest version |
| [`docs/SHEETS-FORMAT.md`](docs/SHEETS-FORMAT.md) | Google Sheets format: columns + rules for the YouTube Channel List and Daily Report (read/write via `hatch_gws_cli`), incl. Tgl Status + Tgl Cair columns |
| [`docs/AUDIT.md`](docs/AUDIT.md) | Phase 1 audit (3 Dec 2026) + live-check corrections + phase 2 addendum (v3.0.0, 4 Dec 2026) |
| [`docs/UPGRADE-PLAN.md`](docs/UPGRADE-PLAN.md) | v2 → v3 upgrade plan: gaps G1–G13, work order, repo-owner decisions |
| [`docs/RESEARCH-2026-12.md`](docs/RESEARCH-2026-12.md) | Phase 1 research: latest platform specs + policies, official ranking signals, local tooling, licensed TTS/SFX |
| [`docs/RESEARCH-SHORTS-VIEWS-2026-12.md`](docs/RESEARCH-SHORTS-VIEWS-2026-12.md) | 11 Dec 2026 research: why Shorts get stuck at small views + how to raise the chance of views exploding (1 Oct 2026 originality rule, hook, 11–25 sec duration, 48-hour verdict) |
| [`docs/TESTING.md`](docs/TESTING.md) | Log of tested commands + measured results |
| [`docs/EVAL.md`](docs/EVAL.md) | Skill-trigger evaluation: 5–10 test prompts per skill + frontmatter description verification results |
| [`CHANGELOG.md`](CHANGELOG.md) | Per-version change history |
| [`tests/README.md`](tests/README.md) | How to run + add pytest tests |

## Repo structure

```
clip-agent-skills/
├── README.md                  # this file
├── README.en.md               # English summary
├── CHANGELOG.md               # per-version change history
├── config.example.yaml        # example config (accounts/channels/paths/presets)
├── run_tests.sh               # pytest wrapper (sets user-site PYTHONPATH)
├── docs/
│   ├── AUTO-UPDATE.md         # auto-update schedule (install right after install)
│   ├── SHEETS-FORMAT.md       # Google Sheets format: Channel List + Daily Report
│   ├── AUDIT.md               # phase 1 audit (3 Dec 2026) + phase 2 addendum
│   ├── EVAL.md                # skill-trigger evaluation (v3.0.0)
│   ├── RESEARCH-2026-12.md    # phase 1 research
│   ├── TESTING.md             # log of tested commands + measured results
│   └── UPGRADE-PLAN.md        # v2 → v3 upgrade plan
├── references/
│   ├── platform-specs.md      # max duration, safe zone, loudness + sources + dates
│   └── policies.md            # copyright, originality, ethics prohibitions
├── scripts/
│   └── lint_skills.py         # repo lint (frontmatter, links, privacy, campaigns,
│                              #   recipe labels, last_verified, guaranteed-claim ban)
├── tests/                     # pytest: lint, frontmatter, scripts, eval, consistency
└── skills/
    ├── whop-clip-ship/        # paid clipping (Whop) + campaign-rules + archive + scripts
    ├── clip-production/       # render pipeline + layouts + transitions + scripts + clipkit
    ├── editing-advanced/      # 16 techniques (references/) + 3D storytelling + recipes/ + styles/ + sfx/
    ├── youtube-clipping/      # viral-moment research + find_moments.py + moments.json
    ├── remotion-shorts/       # narrated Shorts + 5 compositions + Remotion template + sync_words.py
    ├── fyp-strategy/          # distribution strategy + 33-pattern hook library + score_hook.py
    ├── clip-qa-gate/          # qa_check.py (20 checks) + contact sheet + rubric
    └── clip-performance-loop/ # metrics templates + import + retention curve + analyze_metrics.py
```

## Related skills

For **affiliate marketing and social media** skills (Shopee affiliate, IG/Threads/Facebook engagement), see the separate repo: https://github.com/devcoderama/affiliate-social-skills

## License

This project is licensed under the **MIT License** — see [`LICENSE`](LICENSE).

That means anyone may use, copy, modify, and distribute this skill pack — for **personal, commercial, or business-group** use — including selling products or services made with it. The only condition: **include the copyright notice + this license text** in every copy or substantial portion. No warranty of any kind (see license text).

Example content (titles, lyrics, campaign names) belongs to its respective rights holders; obey platform rules and copyright when using it.
