# clip-agent-skills (English summary)

> This is a short summary. The full documentation — [`README.md`](README.md)
> and all skill content — is in English (skill files are written in English
> to save tokens; always reply to the user in the user's language, and clip
> content stays in the audience's language). Start with `README.md` for the
> complete guide, including the `clipcore` Rust binary install.

Skill pack for an AI agent (Muse or any other agent) that does **Whop Clip
Ship clipping** and **short-form video editing**. Clone the repo, read the
relevant `SKILL.md`, and follow it.

```bash
git clone https://github.com/devcoderama/clip-agent-skills.git
```

> **Status honesty:** every technical recipe in this repo carries a label —
> `[teruji]` (run + measured by us), `[dari-repo]` (old claim, not re-tested),
> or `[perlu-verifikasi]` (unverified). Nothing here promises FYP/viral —
> what you get is measurable signals + a measurement loop. Full test
> evidence: [`docs/TESTING.md`](docs/TESTING.md); phase-1 audit:
> [`docs/AUDIT.md`](docs/AUDIT.md) (phase-2 addendum at the end).

## End-to-end flow (v3.0.0)

```
youtube-clipping (find moments → moments.json)
  → clip-production / clipkit (orchestrator: fetch → window → transcribe
    → dead-air removal → hook → punch → reframe → caption → render → loudnorm
    → qa → upload package)
  → clip-qa-gate (qa_check.py + contact sheet + rubric — PASS before upload)
  → fyp-strategy (hook, metadata, posting-experiment design)
  → clip-performance-loop (log metrics → weekly analysis → repeat/stop/test —
    winners feed back into moments + hooks)
editing-advanced + remotion-shorts = techniques + templates for production.
whop-clip-ship = paid-campaign flow (campaign rules beat growth tactics).
```

`clipkit.py` is the v3 orchestrator: one command runs the whole production
pipeline from `moments.json`, reads `config.yaml`, logs every step, and can
resume if interrupted. Deterministic work (karaoke ASS, loudness, QA,
preflight, enhance) runs in `clipcore`, a small Rust binary — install it
first (`cd core && cargo build --release`, see `README.md` / `core/README.md`).

## Quickstart (5 minutes — your first clip)

1. **Clone + config.** Copy [`config.example.yaml`](config.example.yaml) to
   `config.yaml` (never commit a filled-in `config.yaml`) and fill in your
   accounts, channels, tool paths, caption presets, and posting schedule.
   Never write real emails, account names, or personal paths inside skill
   text — they live in config only.
2. **Find moments.** Read `skills/youtube-clipping/SKILL.md`, then run the
   moment research on one video/stream until you get a `moments.json`
   (5–10 ranked candidates + scores). `clipkit.py --find-moments --url ...`
   can generate that `moments.json` automatically.
3. **Produce one clip with clipkit:**

   ```bash
   python3 skills/clip-production/scripts/clipkit.py \
     --moments moments.json --url "https://www.youtube.com/watch?v=XXXX" \
     --out-dir work/klip-01 --style gaming-hype --platform auto
   ```

   `--style <name>` picks an editing-advanced preset (`podcast-clean`,
   `gaming-hype`, `fakta-listicle`, `musik-perform`, `storytelling`).
   `--all` processes every moment in `moments.json` in order (batch);
   `--source file.mp4` uses a local file with no download. Long renders:
   run detached (`nohup ... > run.log 2>&1 &`) — never run two clipkit
   instances at once (tight RAM). Output per clip: a `1080x1920` clip +
   ASS captions + an `upload-package/` (title, description, hashtags,
   cover) + the QA report.
4. **QA gate — PASS before upload:**

   ```bash
   python3 skills/clip-qa-gate/scripts/qa_check.py klip_final.mp4 \
     --ass caption.ass --moments moments.json --platform auto
   ```

   Fix ALL FAILs (duration, resolution, captions in the safe zone,
   loudness, campaign compliance). `hook_auto`/`pacing` only WARN — the
   final verdict is the manual 0–5 rubric (total <18/30 → back to edit).
5. **Post + log.** Post on the target platform (upload via browser —
   YouTube Studio / Instagram web / TikTok), log the first metrics in
   `skills/clip-performance-loop/templates/metrics-log.csv`, and submit to
   Content Rewards for campaign clips (see `skills/whop-clip-ship/`).

## Skills (v3.1.0)

| Skill | Version | Contents |
|---|---|---|
| `clip-production` | 2.3.0 | Render pipeline: download → word-level transcription → reframe → ASS captions (explicit PlayRes) → render → loudnorm; tested `scripts/` + `clipkit.py` orchestrator |
| `editing-advanced` | 2.2.0 | 16 techniques (a)–(p) + 3D storytelling + per-format recipes; `styles/*.yaml` + SFX kit |
| `youtube-clipping` | 2.2.0 | Find viral moments: tested heatmap procedure, 7-criteria scoring rubric, multi-signal `find_moments.py`, `moments.json` output |
| `remotion-shorts` | 3.0.0 | Narrative Shorts: 5 cloneable + **rendered** Remotion compositions, TTS table (Piper vs ElevenLabs), script formula, `sources.md` |
| `fyp-strategy` | 2.2.0 | Honest, measurable distribution: 34-pattern hook library, retention, per-platform metadata, experiment design, series playbook |
| `clip-qa-gate` | 0.2.2 | Automated QA gate before upload: `qa_check.py` (20 named checks: 14 old + 6 new, pixel-measured captions + platform UI overlay) + contact sheet + 0–5 rubric |
| `clip-performance-loop` | 0.3.0 | Learn from data: metrics template, Analytics/TikTok/IG CSV import, retention curve, weekly analysis, automatic `winners.md` |
| `whop-clip-ship` | 2.3.0 | Workflow: find a campaign, join, read the brief, produce the clip, post, submit to Content Rewards (15-hour rule) |
| `konten-com` | 1.3.0 | Workflow: pick a konten.com campaign, read the brief, produce the clip from official material, post on KlipIndo, submit after the view minimum within 15 hours (within 24 hours), track the admin review |

Supporting files: `skills/whop-clip-ship/campaign-rules.md` (per-campaign
rules — Mumford, Ella, Slash — `last_verified` 4 Dec 2026 + ROI calculator
+ preflight + tracker), `skills/clip-production/layouts.md` (v3 split,
vertical crop, split-in-two `[draft]`, blur background, PIP),
`skills/clip-production/transitions.md` (transition catalogue + tested
ffmpeg recipes + SFX kit + ducking).

Single source of truth for platform specs + policy:
[`references/platform-specs.md`](references/platform-specs.md),
[`references/policies.md`](references/policies.md).

## Golden rules (apply to every skill)

1. **Never re-post** what already exists — reconcile first; a duplicate is worse than a delay.
2. **Captions/text are always verbatim** from the prepared caption files.
3. **Never fake claims** (views, followers, anything) — risk of rejection + account flags.
4. **Verify the post** on the public page before calling it done.
5. **If one step fails, report the step and its state** — don't retry in the same run.
6. **Nothing guarantees FYP/viral.** Write "increases the odds" + how to measure it.
7. **Campaign & platform policy beats** any growth tactic. On conflict, follow the campaign/platform.
8. **Every new recipe must carry a status label** (`[teruji]` / `[dari-repo]` / `[perlu-verifikasi]`) — unlabeled recipes fail lint.
9. **Expired facts must be re-checked live** before use: campaign budget/slots TTL 24h, campaign rules TTL 7d, platform specs TTL 120d.
10. **1 YouTube channel = 1 browser profile (fixed rule).** Each channel has ONE dedicated browser profile (IDs in `config.yaml` → `browser_profiles`); never share one profile across 2 channels and never use "Switch account" inside one profile — YouTube treats it as spam and suppresses view traffic. Applies to all YouTube work: uploads, deletions, comment replies, branding, and all YouTube Studio management.

## Testing + lint

```bash
python3 scripts/lint_skills.py   # must be 0 failures (see docs/TESTING.md)
./run_tests.sh                   # full pytest suite (see tests/README.md)
```

Lint checks: frontmatter `name`/`description` + `SKILL.md` ≤300 lines;
valid relative links; no personal paths/emails; campaigns have `status` +
`last_verified` and no expired `expires:` in active sections; every
ffmpeg/yt-dlp/Remotion recipe carries a status label; **(v3.0.0)** new
recipes (ffprobe, `npx remotion`, scenedetect) must also be labeled
(WARN if not); expired fact TTLs — campaign budget/slots 24h, campaign rules 7d, platform specs 120d (WARN unless explicitly `fact_status: stale`); **claims
that guarantee FYP/viral are banned (FAIL)**. Skill-trigger evaluation:
[`docs/EVAL.md`](docs/EVAL.md).

## Docs

| Document | Contents |
|---|---|
| [`docs/AUDIT.md`](docs/AUDIT.md) | Phase-1 audit (3 Dec 2026) + live-check corrections + phase-2 addendum (v3.0.0, 4 Dec 2026) |
| [`docs/UPGRADE-PLAN.md`](docs/UPGRADE-PLAN.md) | Upgrade plan v2 → v3: gaps G1–G13, work order, owner decisions |
| [`docs/RESEARCH-2026-12.md`](docs/RESEARCH-2026-12.md) | Phase-1 research: latest platform specs + policies, official ranking signals, local tooling, licensed TTS/SFX |
| [`docs/RESEARCH-SHORTS-VIEWS-2026-12.md`](docs/RESEARCH-SHORTS-VIEWS-2026-12.md) | 11 Dec 2026 research: why Shorts get stuck at low views + how to improve the odds of views exploding (1 Oct 2026 originality rule, hooks, 11–25s duration, 48-hour verdict) |
| [`docs/TESTING.md`](docs/TESTING.md) | Log of tested commands + measured results |
| [`docs/EVAL.md`](docs/EVAL.md) | Skill-trigger evaluation: 5–10 test prompts per skill + frontmatter-description verification |
| [`CHANGELOG.md`](CHANGELOG.md) | Change history per version |
| [`tests/README.md`](tests/README.md) | How to run + add pytest tests |

For affiliate-marketing and social-media skills (Shopee affiliate,
IG/Threads/Facebook engagement), see the separate repo:
https://github.com/devcoderama/affiliate-social-skills

## License

MIT License — see [`LICENSE`](LICENSE). Example content (titles, lyrics,
campaign names) belongs to its respective owners; respect platform rules
and copyright when using it.
