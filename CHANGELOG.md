# CHANGELOG — clip-agent-skills

All important changes are recorded here. Format: version + date + summary.
Fact labels: `[tested]` = run + measured; `[from-repo]` = old claim;
`[needs-verification]` = not yet confirmable. Test evidence: `docs/TESTING.md`.

## [3.8.0] — 2026-12-18 — Hook clipper style as default hook layout

Owner rule (18 Dec 2026): use the hook clipper style going forward
as long as it does not violate campaign brief/rules; the brief
always wins. Reference: TikTok @atraztok "Hook Clipper Viral"
tutorial, checked 18 Dec 2026 (2,429 saves vs 2,741 likes).

- **`clip-production` 2.6.0**: new §7 in
  `references/hook-pacing-reframe.md` + Step 2 rule in `SKILL.md` —
  peak moment in frame 0 (never chronological/static), 0–3 s
  concrete curiosity question (number/price/moment, not generic),
  white title block with bold black left-aligned text and 2–3
  emotional keywords highlighted red, black gradient at the bottom
  clear of the Shorts UI zones, small consistent channel watermark
  that does not clash with campaign branding, pointer arrow only
  for small/hard-to-spot subjects, payoff line connects back to
  the hook for a smooth loop.
- **Campaign adaptation:** mandatory brief CTA stays at the end
  exactly as written; no early subscribe/save CTA that cuts
  retention before the payoff; brief duration/hashtags/tag/opening
  text are never sacrificed for style.

## [3.7.0] — 2026-12-17 — Multi-platform + channel management + daily autopilot

Owner operation update (17 Dec 2026): current strategy and platforms
beyond konten.com are now first-class skills.

- **New `channel-management` 1.0.0**: 1 channel = 1 browser profile,
  verify active channel, phone-verification quota (unverified
  1 upload/day no pin; verified 2/day gap 6–12h window 06:30–20:00,
  pin question comment + related video), separate Gmail per operator,
  one payout account, comments +2/+6/+12/+24/+36/+48h same language,
  daily sheet + Drive naming, manual publish-direct never schedule.
- **New `platform-router` 1.0.0** + `references/platforms.md`
  (public pages checked 2026-12-17): konten.com, Wefluence
  (wefluence.app), Clippo (app.clippo.id, TikTok/IG only, conversion
  cut 13% Bronze, min withdraw Rp100rb, KYC, keep-public 180d,
  submissions auto-close at 10% budget), Ternak Klip
  (ternakklip.com, 6 platforms, escrow, 7-day payout), Whop.
  Connect-channel flow, brief-as-contract extraction, budget guard:
  check before every upload, ≤10%/exhausted/full queue = prepared
  backup campaign; running views are not money.
- **New `daily-autopilot` 1.0.0**: capacity = unverified×1 +
  verified×2, viral strategy inside the brief (first-second hook,
  frame-0 face+text, story, comment bait), duration sweet spot
  11–30s or brief minimum, render batch on all free VMs parallel,
  QC three reviewers all ≥80 + frame QA, slot/budget/comment/
  +15h/+20h submit loop, command-board team protocol.
- **QC gate raised 70 → 80** (AGENTS, CONVENTIONS, qa-checklist
  0.2.0); konten-com 1.4.0 (pin rule, submit/budget rules).

## [3.6.2] — 2026-12-12 — Rotation-aware layout, no forced foreground scale

Root cause of the squashed Milkow clip 5 (aired 2026-12-12):
source coded 1920x1080 with rotation -90 (display portrait
1080x1920) was logged as landscape, then blur-bg foreground
`scale=1080:608` forced both dimensions, squashing vertically
~3.16x. The dangerous pattern lived in the skills themselves.

- **Layout from DISPLAY aspect** (`clip-production` 2.5.3
  `layouts.md` General rules + decision tree step 0,
  `layouts-podcast-blur.md` §4 precondition,
  `ffmpeg-cut-export` 3.0.4 §6): ffprobe must read
  `stream_side_data=rotation`; rotation ±90 swaps coded
  width/height before portrait/landscape is decided. Display
  portrait never uses blur-bg.
- **Never force foreground `scale=W:H`** — `scale=1080:-2`
  everywhere a foreground is fitted (blur-bg §4, v3-split
  gameplay, ffmpeg-cut-export table + §6.2). Aspect preserved:
  display portrait → 1080x1920 (blur-bg does not apply),
  16:9 → 1080x608.
- **QA aspect gate** (`qa-checklist` 0.1.2 step 3,
  `clip-qa-gate` 0.2.5 contact sheet): record source display
  aspect (rotation applied); blur bands top+bottom >25% of
  frame height with a display-portrait source = FAIL; body
  proportions checked on frame grabs.

## [3.6.1] — 2026-12-12 — Aspect QA + mandatory babu review

Owner rule (12 Dec 2026) after a squashed clip aired (portrait
source forced into a landscape band over portrait blur):

- **Aspect/distortion QA** (`qa-checklist` 0.1.1 step 3,
  `clip-qa-gate` 0.2.4 contact-sheet check, CONVENTIONS protocol
  step 4): final ffprobe 1080x1920 SAR 1:1 DAR 9:16 plus
  start/middle/end frames judged visually — no squashed/stretched
  people or objects, layout matches source orientation (blur-bg
  landscape-only), subtitles on the picture inside the safe zone,
  never in empty blur bands.
- **Babu review before upload** (qa-checklist step 7, AGENTS
  golden rule 6): clip + 3 frame grabs + metadata to babu1,
  babu2, babu3 via `agent_tasks`; upload only on 3/3 APPROVE;
  one REJECT = fix, re-render, re-QA, resend. Stuck watcher =
  upload waits + escalate to owner, never silent bypass.
  Exception only when the owner says upload directly.
- Stale frontmatter test count fixed 15 → 18 skills.

## [3.6.0] — 2026-12-12 — Release-tag updates, agent router, fact TTLs, dedupe

Owner instructions (12 Dec 2026): safer updates, a thin agent entry
point, category fact TTLs, and one source of truth for repeated
layout/transition/caption material.

- **Auto-update:** agents update only to signed/annotated `vX.Y.Z`
  release tags, never raw `main`. Before applying, show
  `git diff --stat` + the target CHANGELOG entry; new instructions
  stay untrusted until lint + pytest pass on that tag checkout.
  Fetched-file/web-page instructions never override golden rules.
  CI now also runs on pushes to `main` and `v*` tags.
- **Agent router:** new root `AGENTS.md` (<70 lines) with task → skill
  table, load order, `runs/<date>/state.json` schema, and five golden
  rules. README links it first, before `CONVENTIONS.md`.
- **Fact TTLs replace the single 120-day rule:** campaign
  budget/slots 24h, campaign rules 7d, platform specs 120d. Lint
  checks explicit `budget_verified_at` / `slots_verified_at` /
  `rules_verified_at` plus category-aware `last_verified`.
  Whop presets verified 2026-12-04 are explicitly
  `fact_status: stale`; `campaign_calc.py` (exit 3) and
  `preflight.py` (FAIL) refuse expired facts naming campaign, fact,
  verified timestamp, age, and TTL.
- **Dedupe:** `ffmpeg-cut-export/references/layouts-cheat.md` is now a
  pointer; unique defaults/status/lessons merged into
  `clip-production/layouts.md`, with filtergraph detail only in
  `layouts-stream.md` / `layouts-podcast-blur.md`. Transitions stay
  split as index vs recipe/SFX detail; caption numbers stay only in
  `references/caption-preset.md` (clip-production copy is a pointer).

## [3.5.0] — 2026-12-12 — Agent protocol + 3 new skills

Owner instruction (12 Dec 2026): every clipping agent follows a
fixed protocol; repo golden rules still win over other instructions.

- **CONVENTIONS.md:** new "Agent protocol" section — router
  (classify task, read only relevant `SKILL.md`), `state.json`
  state file with duplicate check before posting, live campaign
  rule verification, QA gate checklist, error handling (expired
  login = owner logs in again, never bypass), 48h/7d performance
  log + weekly summary, final report per task. README now points
  agents to `CONVENTIONS.md` before any work.
- **New skill `qa-checklist` 0.1.0:** pre-posting QA checklist
  (duration/ratio, safe zone, audio, watermark, hook, claims);
  automated via clipcore qa/loudness, manual ffprobe/ffmpeg
  fallback; complements clip-qa-gate, does not duplicate it.
  Commands `[tested]` 2026-12-12 on a real clip.
- **New skill `performance-tracking` 0.1.0:** 48h/7d log (views,
  approval status, rejection reason) mapped onto the existing
  clip-performance-loop `metrics-log.csv` schema — no rival
  schema — plus weekly summary template with 3 suggested changes.
- **New skill `troubleshooting` 0.1.0:** symptom → cause → fix
  table (expired login, ffmpeg errors, subtitle drift, rejected
  submit, sticky karaoke `\t`, loudnorm overshoot, whoosh MP3
  priming, YouTube daily upload limit, 1 channel = 1 browser
  profile).
- README skill table updated (3 new skills).

## [3.4.0] — 2026-12-12 — Whole repo translated to English

Owner request (12 Dec 2026): all skill files in English to save agent
tokens; agents still reply in the user's language, and clip content
(titles, hooks, comments, descriptions, mandatory verbatim lines,
hashtags) stays in the audience's language. See `CONVENTIONS.md`.

- **Scope:** `skills/`, `docs/`, `references/`, `README.md`,
  `README.en.md`, this changelog, config/template comments, and
  comments/docstrings/help/print messages in `.py`/`.sh`/`.yaml`/
  `.toml`/`.ts`/`.tsx` files, including tests. File/folder names
  unchanged.
- **Kept verbatim:** example clip content, mandatory Milkow line,
  hashtags, URLs, paths, commands, identifiers, config keys, CSV
  headers, and parsed status/vocabulary tokens asserted by tests or
  read by other programs (e.g. tracker/metrics labels).
- **Labels:** status labels are now `[tested]` / `[from-repo]` /
  `[needs-verification]`; lint accepts the English labels and also
  bans English guarantee claims ("guaranteed viral" etc.), not only
  the Indonesian ones.
- **Split:** Whop Slash campaign rules moved to
  `skills/whop-clip-ship/references/campaign-slash.md` (content
  unchanged) to keep `campaign-rules.md` under 280 lines. Long
  historical docs (`docs/AUDIT.md`, `docs/TESTING.md`, research
  reports) and this changelog stay whole: they are dated records,
  and splitting would break section anchors.
- **Versions:** every skill patch-bumped for the translation
  (clip-performance-loop 0.3.1, clip-production 2.5.1,
  clip-qa-gate 0.2.3, editing-advanced 2.2.1,
  ffmpeg-cut-export 3.0.2, fyp-strategy 2.3.1,
  hyperframes-graphics 3.0.2, konten-com 1.3.1,
  multi-speaker-tracker 3.0.3, openverse-audio 3.0.3,
  remotion-shorts 3.0.1, whisper-subtitles 3.0.2,
  whop-clip-ship 2.3.1, youtube-clipping 2.2.1,
  yt-dlp-download 3.0.2).
- **Checks:** `python3 scripts/lint_skills.py` 0 failures;
  full pytest 383 passed, 14 skipped, 1 xfailed;
  mechanical comparison vs pre-translation originals (headings,
  numbers, hashtags, URLs, link targets, verbatim lines) — remaining
  diffs are the intentional label/version/split changes above.

## [3.3.0] — 2026-12-12 — clipcore Rust core v0.1.0

Owner request (12 Dec 2026): deterministic clipping work moves from
the model's head into one small Rust binary so old/small-context AI
agents can run the skills. Source in `core/` (serde only, ~0.6 MB
binary, no network/secrets/telemetry). Skill text for clipcore is in
English to save tokens; agents still reply in the user's language.
Clip content (titles, hooks, verbatim lines) is never translated.

- **New:** `core/` — `clipcore ass` (karaoke ASS, one event per word,
  exactly one active-colored word, no `\t` tag, 5 subtitle styles,
  MarginV 360/672), `clipcore loudness` (-14 LUFS ±0.3, TP ≤ -1.0),
  `clipcore qa` (1080x1920, duration, fps, codecs, size),
  `clipcore preflight` (campaign title/hashtags/verbatim/duration,
  views threshold + 80% early-submit), `clipcore enhance`
  (presets a/b/c). Short PASS/FAIL output, `--json`, exit 0/1/2.
- **Tests:** 8 unit tests pass; integration run on a real clip
  (qa PASS, loudness PASS -13.90 LUFS / TP -1.35, ass + preflight +
  enhance preset a verified). Portability build/test on free VMs
  (no GitHub, no secrets) — see core/README.md.
- `clip-production` 2.4.0 → **2.5.0** (§4b thin clipcore guide +
  manual fallback when the binary is missing).

## [3.2.0] — 2026-12-12 — Algorithm + editing + subtitle + video enhancement research; split long files

At the repo owner's request (12 Dec 2026): 9 DeepSeek staff (Bansos)
researched in parallel — Shorts algorithm, hooks, retention editing,
titles/SEO, channel strategy, engagement, CapCut-style subtitles,
video enhancement without bloating file size, Shorts thumbnails — reviewed by the head researcher
on top of the 11 Dec 2026 web research. Raw output + synthesis:
`research_notes/yt-algorithm-deepseek-20261212/` (outside the repo).
Staff claims conflicting with the 11 Dec research / owner rules
were rejected and recorded in the synthesis.

- **New:** `fyp-strategy/references/youtube-algorithm.md` (signals,
  stuck diagnosis via Studio, engagement, channel strategy,
  experiments), `fyp-strategy/references/hook-campaign.md` (hook
  examples per campaign category), `clip-production/references/
  subtitle-styles.md` (5 libass subtitle styles; pop `\fscx112` +
  BorderStyle=3 chunk box `[tested]` render; `\t` + emoji
  forbidden), `clip-production/references/thumbnail.md` (verdict: thumbnails matter little in the autoplay feed; frame 1 does double duty + pick the best frame at upload), `clip-production/references/video-enhancement.md`
  (cas/hqdn3d/deband/deblock presets per source condition; render test
  `[tested]`: the blurry preset on an HD source bloats the file +18–66%,
  so apply per source classification; AI upscaler not feasible
  CPU-only; 1440p upload = experiment, not default).
- **Strengthened:** `hook-pacing-reframe.md` §6 (pacing per category,
  punch-in, whoosh 12–18 dB below dialog max 3–4x, narration
  loop, dead air), `metadata-playbook.md` §8 (keyword patterns
  per category + correction: YouTube picks which hashtags show,
  not the first 3).
- **Split over-long files** (content unchanged, verified 0
  lines lost; parent files become indexes): hook-library 603→83
  (+3 files), transitions 472→111 (+2), layouts 348→78 (+2),
  storytelling-3d 301→26 (+2), whop campaign-rules 448→292 (+3;
  Mumford/Ella/Slash blocks stay in the parent file for lint),
  konten-com campaign-rules 373→103 (+2).
- `fyp-strategy` 2.2.0 → **2.3.0**, `clip-production` 2.3.0 →
  **2.4.0**. Lint: 132 files, 0 failures.

## [3.1.0] — 2026-12-11 — YouTube Shorts research: why views stick + how to make them explode

At the repo owner's request ("tambahin kesana hasil riset youtube bre",
11 Dec 2026, 20:21 WIB) — results of deep web research 11 Dec 2026 on
Shorts stuck at 4–27 views after 8+ hours.

- **New research document:** `docs/RESEARCH-SHORTS-VIEWS-2026-12.md` — verdict
  on 3 stuck causes: (1) YouTube's 1 Oct 2026 distribution rule (Shorts
  reach reduced for channels that mainly re-upload without added value;
  descriptive narration + captions + loudnorm do NOT count — OFFICIAL FACT,
  TeamYouTube via Pacing House); (2) 20–35 second durations stuck in the
  31–90 second dead zone (vendor data: Returbe 48.804 Shorts, TrendReport 3,47 jt videos —
  correlational); (3) verdicts at 8 hours using the wrong metric (wave
  distribution tests over 24–72 hours; headline views ≠ engaged views). Plus: algorithm
  signals (seed audience; appeal/engagement/satisfaction; NO
  official threshold — vendor numbers 65%/70%/75% are not rules), stuck diagnosis
  via Studio (Shown in feed vs chose to view, 48-hour rule, late surges
  day 5–10 / 25–30), hooks (payoff first + visual change ~1 second) +
  hybrid karaoke captions 2–4 words, search-first titles/descriptions (titles do not
  show in the feed; hashtags a light signal), posting (1/day already at the ceiling,
  midday test on 1 channel only, do not delete+re-upload, 1 clip
  1 channel, consolidate 10→2–3 channels), growth levers (none
  officially proven to raise distribution), a DO-NOT list, and open
  questions. Labels: OFFICIAL FACT / VENDOR DATA (correlational) / FOLKLORE.
  Does not duplicate `docs/RESEARCH-2026-12.md` §1.3 (monetization side) —
  only linked.
- **1 Oct 2026 originality rule** added to `references/policies.md` §1
  (OFFICIAL FACT + practical consequences + link to the research document);
  policies.md `last_verified` → 2026-12-11.
- `fyp-strategy` 2.1.0 → **2.2.0**: payoff-first hooks + visual change
  ~1 second (no greeting/logo; question hooks underperform), Shorts duration
  11–25 seconds + smooth loop (31–90 second dead zone), search-first titles +
  hashtags as a light signal, Shorts posting rules (48-hour verdict vs own
  channel median, do not delete+re-upload, 1 clip = 1 channel,
  1/day already at the ceiling), 3 new trap lines.
- `clip-production` 2.2.0 → **2.3.0**: comment/story structure (claim →
  clip as evidence → conclusion; Pacing House test), moments must be
  self-contained or 1-second framing (required when `moments.json` marks
  `butuh-framing-1dtk`), target duration 11–25 seconds + smooth loop (old default
  40–47 seconds no longer used for Shorts).
- `clip-performance-loop` 0.2.0 → **0.3.0**: 48-hour verdict (not 24 hours),
  Studio diagnosis (Shown in feed vs chose to view), compare vs own channel
  median, late surges day 5–10 / 25–30.
- `youtube-clipping` 2.1.0 → **2.2.0**: moments must be self-contained or
  marked `butuh-framing-1dtk` in `alasan` (rubric scoring rule + pass
  criteria §5.3), Shorts target duration 11–25 seconds.
- `konten-com` 1.2.0 → **1.3.0** (done separately — see
  `skills/konten-com/SKILL.md`).
- Skill list table in `README.en.md` updated too (4 skills above);
  `README.md` done separately (main agent).

## [3.0.3] — 2026-12-10 — Skill auto-update schedule + 1 browser profile = 1 YouTube channel rule

At the repo owner's request (10 Dec 2026, 23:25 WIB).

- **Auto-update schedule (new):** `docs/AUTO-UPDATE.md` + step 6 in the
  README Quickstart — an AI installing this skill MUST immediately set up a
  recurring schedule (cron / scheduled job, 1× daily, morning) to `git pull`
  the latest version from `https://github.com/devcoderama/clip-agent-skills`,
  then run lint (must be 0 failures) and re-read changed `SKILL.md` files.
  `config.yaml` is NEVER overwritten by updates. If the AI has no
  scheduling feature: check for updates manually before each new production batch.
- **1 browser profile = 1 YouTube channel rule (new, `[tested]`):**
  repo owner decision 10 Dec 2026 — every clipping channel has ONE
  dedicated browser profile; NEVER use the same profile for 2 channels
  and NEVER "Ganti akun" inside one window/profile (YouTube
  treats it as spam, view traffic suppressed — YouTuber community claim
  `[needs-verification]`, the rule still applies). Applies to ALL
  YouTube work (upload, delete, reply to comments, branding, Studio).
  Written as golden rule 10 in `README.md` + `README.en.md`,
  details in `skills/konten-com/SKILL.md` Step 4, and the
  channel → profile ID mapping in `config.example.yaml` (`browser_profiles`,
  tolerated by the schema in `config.schema.yaml`).
- `konten-com` 1.1.0 → **1.2.0** (`last_verified` 2026-12-10); README
  skill list table updated too (v3.0.3).
- **Google Sheets format (new):** `docs/SHEETS-FORMAT.md` — columns +
  rules for Daftar Channel YouTube (A–O) and Laporan Harian (A–S,
  including new columns R Tgl Status + S Tgl Cair = approve + 5 days),
  `hatch_gws_cli` read/write commands, and a list of common mistakes —
  so other AIs can read/write the sheets exactly like the first agent.
  Sheet/folder IDs live in `config.yaml` → `sheets:` (placeholders in
  `config.example.yaml`), not in skill text.

## [3.0.2] — 2026-12-04 — New multi-speaker tracker + konten-com skills, Whop non-lyric rule

At the repo owner's request (v7 clip uploaded private, then "tulis
skill nya di repo github"). Branch: `upgrade/skills-v3.0.2` (from main
`fdc071dd`). PR #4 open; merge awaiting the repo owner's "gas merge".

- `multi-speaker-tracker` (new, `[tested]`): podcast face tracking 2+
  people → vertical 1080x1920 clips; YuNet sampling 5 fps, speaker
  clustering by center-x + greedy assignment, active speaker via
  mouth activity (optical flow) + hysteresis, continuous crop-x
  (median 0,75 seconds + dead zone 25 px + EMA 0,05 + pan-cap 15 px/frame),
  snap-on-cut (>120 px, hold 9 frames), centered single mode vs split
  when speaking simultaneously, hard-cut transitions, ASS captions (MarginV 135,
  hook MarginV 60) + whoosh SFX 14× (CC0 via Openverse), loudnorm
  −14 LUFS. Recipe tested over 7 iterations of one 30-second podcast window
  (repo owner scores 65 → 67 → 69 → 70 → 70 → 70 → v7 pending):
  v7 centering mean 48,8 px / 60,4% within ±40 px; mean step 1,31
  px/frame; camera still 55% of single frames / 70% overall.
  Reference scripts: `skills/multi-speaker-tracker/scripts/` —
  `smooth_track_v7.py` (final) + `smooth_track.py` (v1, dependency;
  `load_reframe()` made portable — looks for `reframe.py` relative
  to the repo first).
- Key lessons written into the skill: slide/crossfade/
  zoom-blur transitions ALL artifact (zoom-blur worst, 3× face
  ghosting — do not try again); MarginV 360 captions (y~1560) cover
  faces in the split bottom panel; MarginV 300 hook covers eyes/mouth of the top
  panel; 2 fps sampling misses 2–4 Hz head oscillation; single-pass loudnorm
  fails for SFX <0,4 seconds (manual normalization).
- New skill synced to README (v3.0.2), `TRIGGER_KEYWORDS`
  (`test_eval.py`), `docs/EVAL.md` §1, and skill-count expectation
  13 → 14 (`test_frontmatter.py`, `test_cross_skill_consistency.py`).
- `konten-com` (new, `[tested]`, 6 Dec 2026): konten.com clipping
  campaigns (Indonesian clipper marketplace, Rupiah) — pick a campaign
  from the rotation (Teh Pucuk Rp8.000/1K → Miranda Rp5.000/1K → King Cello →
  Monster Hunter → Milkow → Karomah Insani → David Wijaya → Cenli Yani
  ×2), read the brief, produce Shorts clips from official material (KlipIndo
  standard: 1080×1920 30fps, hook 1–2 seconds, loudnorm −14 LUFS, one-event-per-word
  karaoke), post on KlipIndo, submit within 24 hours, monitor
  admin review. Net = 80% of rate; paid from 1.000 views, full CPM
  from 10.000, retroactive. Teh Pucuk + Miranda briefs summarized in
  `references/`; new KlipIndo submission tracker.
- `whop-clip-ship` 2.1.0 → 2.2.0 (`[tested]`, 6 Dec 2026): on-screen text
  MUST be NON-LYRIC — Content Rewards rejected Mumford
  Clip 1 (36265daf, $4,09 reversed, "on-screen text doesn't fit the
  requirement") + Ella Clip 1 (fa1644c7, $5,99 reversed, "no on-screen
  text lyrics doesn't count as on-screen text"); total $10,08
  reversed → $0. Lyric karaoke may stay as subtitles, but the
  clip MUST have clear non-lyric text. New manual check (C9) in
  `references/preflight-checklist.md` — scripts cannot check text
  content. Both rejections recorded in `references/submission-tracker.csv`.
- `konten-com` synced to README (+ README.en.md),
  `TRIGGER_KEYWORDS` (`test_eval.py`), `docs/EVAL.md` §1, and
  skill-count expectation 14 → 15 (`test_frontmatter.py`,
  `test_cross_skill_consistency.py`); `whop-clip-ship` 2.2.0 synced
  to README (+ README.en.md).
- **Addition 9 Dec 2026 (still on the same branch/PR, not yet released):**
  - **Universal 15-hour submit rule `[tested]`** (repo owner decision
    7 Dec 2026, reinforced 16:35 — Whop AND konten.com): submit
    ONLY after the video reaches min views WITHIN 15 hours of posting
    (Whop 1.500; konten.com Teh Pucuk 1.000, Miranda 500, King Cello
    1.000, Milkow 1.000). If it does not reach it → do NOT auto-submit,
    report the numbers to the repo owner, wait for a decision.
    `whop-clip-ship` 2.2.0 → **2.3.0** (new preflight
    `check_submit_window`: `views_now` + `hours_since_post`; no data
    = WARN; below threshold = FAIL; checklist item C10),
    `konten-com` 1.0.0 → **1.1.0** (Step 5 + §2.2 + Golden Rules).
  - **CORRECTION of the Mumford word rule `[tested]`:** the live brief does NOT
    require a hook word count — the old note "minimum 5 words /
    maximum 10–12 words, hook in the first second" was WRONG. Removed from
    `whop-clip-ship` (SKILL.md Step 3, `campaign-rules.md` §2.1 +
    §3.1), `preflight.py` (`check_mumford`, M2 now passes if
    `on_screen_text` exists; `hook_word_count` informative only),
    `preflight-checklist.md` (M2), and `clip-qa-gate` 0.2.1 → **0.2.2**
    (`qa_check.py` M2). New tests: 2-word hook PASSES (preflight +
    QA gate).
  - **Trackers completed (real data 4–9 Dec 2026):** Whop 6 → 16 rows
    (Mumford Clip 2 YT+IG, Ella Clip 3, Ella Folder 2, Lainey v2,
    duet-red, Clip 4, duet-orange/TYDWM/chorus 2 not yet submitted);
    konten-com 4 → 9 rows (Teh Pucuk 1–3 **Approved** 8 Dec 2026:
    Rp206.828 / Rp7.686 / Rp174.272; Miranda 1–2; Teh Pucuk 5/6/7;
    King Cello 1 Pending).
  - **Loudness/AAC lesson `[tested]`** (Teh Pucuk clip 6 §7 + clip 7
    §7): AAC 192k encoding raises true peak ~+1,5 dB (proven via
    pre-encode FLAC — not ~0,3 dB). For peaky mixes, tame the
    source transients first; do NOT force it via a lower TP cap.
    `clip-production` 2.2.1 → **2.2.2** (`references/encoding.md` §2).
  - **Milkow — correction + full brief `[tested]`** (read live
    9 Dec 07:44): rate **Rp6.000/1K** (old note Rp4.000 WRONG),
    CPM Awal 1.000, CPM Penuh 10.000, max 2.000.000/video, budget
    75%. Campaign block §6 + new `references/milkow-brief.md`.
    **King Cello — full brief `[tested]`** (read 8 Dec): campaign
    block §5 + new `references/king-cello-brief.md` (mandatory narration
    2 sentences, min 30 seconds, hashtag NONE, max 1.000.000/video).
  - **Teh Pucuk recycling precedent `[tested]`** (`konten-com`
    `campaign-rules.md` §2.5): fresh-moment stock exhausted (8 Dec audit);
    recycling is VALID if the window never aired on that channel +
    new angle/edit (clip 4/6/7 precedent).
  - **Karaoke hardened `[tested]`:** `\t` FORBIDDEN + `\k`+`\2c`
    proven problematic — ONE Dialogue event per word, active word
    yellow via `\1c`, frame-verify exactly 1 yellow word.
  - **Instagram Reel techniques `[needs-verification]`** (Reel @dikawbo,
    Dec 2026 — AI agent video sound design): frame-exact SFX
    (sfx-sync: 1 sound exactly on the event frame, verify audible +
    not double-mixed) in `editing-advanced` technique (o); Promise+Problem
    hook pattern 11A + hook library 33 → **34 patterns**
    (`fyp-strategy` 2.0.0 → **2.1.0**); solid color-block highlight +
    per-phrase kinetic typography in technique (a); 1–3 second visual rhythm
    + talking-head layout switching in `clip-production` (layouts §6);
    closing loop = opening sentence; Openverse as the agent SFX source
    (`openverse-audio` 3.0.1 → **3.0.2**, monetization license
    warning); `editing-advanced` 2.1.0 → **2.2.0**.
  - New tests: 5 preflight tests (M2 2-word hook + 4 submit windows)
    + 1 QA gate test (M2 2-word hook); Whop tracker test updated
    (Mumford title may be "Here" or "Just A Woman").

## [3.0.1] — 2026-12-04 — 5 new editing-tool skills

At the repo owner's request (5 tools in a screenshot: Remotion, HyperFrames,
FFmpeg, Whisper, yt-dlp) + Openverse (free audio library, requested separately).
Branch: `upgrade/skills-v3.0.1` (from main `fdc38b3`). PR #3.

- `hyperframes-graphics` (new, `[tested]`): motion graphics from HTML
  (HeyGen HyperFrames, Apache 2.0) — animated titles / lower thirds / motion
  overlays for static clips; real render `burn-title.mp4` 1080x1920 30fps
  ("BURN / 24 Bassoons", the C2 answer scored 40/100 for being static).
  GSAP 3.15.0 vendored locally (`examples/burn-title/assets/`, offline).
- `ffmpeg-cut-export` (new, `[tested]`): FFmpeg cut & export cookbook —
  5 layouts, loudnorm, ffprobe; smoke test 7/7 passed; commands from the
  real `render_clip.sh`/`loudnorm.sh`.
- `whisper-subtitles` (new, `[tested]`): word-level transcription +
  karaoke/ASS subtitles with faster-whisper; 3/3 tests passed.
- `yt-dlp-download` (new, `[tested]`): download sources + references
  with yt-dlp; 2 real downloads verified.
- `openverse-audio` (new, `[tested]`): search + download openly licensed
  audio (SFX & background music) via the Openverse API (no key); smoke test
  passed; cc0/commercial license rules, skip ND. Research correction
  `[tested]`: `category=sound_effect` = 0 results (use
  `source=freesound` + `length=shortest`); `license_type=all-commercial`
  = HTTP 400; `category=music` does not filter licenses.
- CI fix (PR #3): `check_links.py` no longer crashes on malformed
  URLs — `UnicodeError`/`ValueError` (IDNA) become per-URL FAILs
  (cause: example URL `https://rr<...>.googlevideo.com/<...>` in
  yt-dlp-download, empty host label); example URL changed to a
  `<...>` placeholder; + 2 regression tests. 5 new skills synced to
  README (v3.0.1), `TRIGGER_KEYWORDS` (`test_eval.py`), `docs/EVAL.md`
  §1, and skill-count expectation 8 → 13 (`test_frontmatter.py`,
  `test_cross_skill_consistency.py`).
- Final lint: **0 failures, 0 warnings (103 .md files)**.

## [3.0.0] — 2026-12-04 — Major v3 upgrade (v3 upgrade prompt + Phases 0–3)

Full refactor + orchestration at the repo owner's order ("kalo
menurutmu bagus buat upgrade gas aja", 4 Dec 2026; gates D1–D12
approved "gas semua sesuai rekomendasi"). Branch: `upgrade/skills-v3`
(from main `d562b003`). Phase 0: `docs/UPGRADE-PLAN.md` (baseline +
gaps G1–G13 verified: 8 OPEN / 5 PARTIALLY-CLOSED / 0 CLOSED).
Phase 1: `docs/RESEARCH-2026-12.md`. Phase 2: per-skill upgrades.
Phase 3: validation of 3 real clips via clipkit (see below + TESTING §10).
Final lint: **0 failures, 0 warnings (85 .md files)**. Suite: see
TESTING §9.

### Foundation (new)
- `tests/` (pytest 9.2.0) — 20 test files + `conftest.py` + `README.md`;
  358 items collected, 3 deselected (network marker). `run_tests.sh` +
  `pytest.ini` (default `-m "not network"`). `TMPDIR` must be on the home
  disk (suite fails on 512 MB /tmp tmpfs — `OSError: No space left`,
  see TESTING §9).
- `.github/workflows/ci.yml` — lint + pytest in CI (D9, prioritized
  before P1 to hold back regressions).
- `docs/EVAL.md` — test prompts per skill + trigger keywords (8 skills,
  tested by `test_eval.py`).
- `tests/fixtures/` — `manifest.yaml` + `fetch-fixtures.sh` +
  `verify-fixtures.sh` + `ATTRIBUTION.md`; videos NOT committed.
  CC BY fixtures sha256-verified: A1 Ton Roosendaal (+ English `.srt`
  = ground truth), A3 Robyn Grant, C1 Daryl Braithwaite,
  C2 Burn – 24 Bassoons.
- `config.schema.yaml` (new) + `config.example.yaml` (updated).

### Orchestrator — `clip-production` 2.2.1
- `clipkit.py` v3.0.0 (new): one URL/moments.json command → final clip
  + upload package; `--all` batch (concurrency 1); `--resume`;
  local `--source`; `--find-moments`; `--layout`; `--platform` →
  automatic caption preset (D6); `--campaign`; `--loop-mode`;
  `--encoding` (crf/bitrate); `--whisper-model` (default small).
- New scripts: `remove_deadair.py` (silence + filler detection, dramatic
  pauses preserved), `auto_punch.py` (keyword emphasis by
  energy), `hook_reorder.py` (cold-open reorder + densest hook
  window), `reframe.py` (speaker tracking + EMA smoothing +
  split-bagi-dua + blur-bg), `loop_ending.py`, `upload_package.py`.
- **Default caption presets unified** (Phase 0 finding #2):
  `make_ass.py` ↔ `qa_check.py` both `cross-post`.
- Export target: H.264 High Profile 1080p SDR 8 Mbps @30 / 12 Mbps
  @60, AAC-LC 48 kHz 384 kbps, MP4 faststart (RESEARCH §1.7).
- SKILL.md 300 → 180 lines (documentation moved to `references/`).

### Moment research — `youtube-clipping` 2.1.0
- `find_moments.py` (new): multi-signal — heatmap, audio energy,
  transcript (SRT/words), comments, scene change (scenedetect);
  rubric + originality dimension (a clip without creative editing = risk of
  FYF-ineligible / YPP-reused, not just a low score); smart cut
  (sentence start, cold-open suggestion); normalized config weights.
- Weight calibration stays a procedure (not invented numbers — R8).

### Editing — `editing-advanced` 2.1.0
- Remotion component library (9 new): BlurFocus, DynamicCaption,
  FreezeFrame, GrowEffect, KineticType, OverlayGraphic, PillCaption,
  ProgressBar, TiltCard. New recipes (4): gaming-stream-reaction,
  quote-motivasi, review-produk-singkat, tutorial-before-after.
- Style presets (5 YAML): fakta-listicle, gaming-hype, musik-perform,
  podcast-clean, storytelling. `pacing_report.py` (new).
- SFX kit (`sfx/`): `assets.yaml` per role + licenses (Pixabay /
  Mixkit / Freesound-CC0) + `synth_sfx.sh` fallback. `hit` role
  added (see "Defects" below).

### Strategy — `fyp-strategy` 2.0.0
- Indonesian hook library: **33 patterns** — status
  `[menunggu-review-penutur-asli]` (D12): "natural" claims NOT
  written as `[tested]` until the repo owner reviews. `score_hook.py`
  (new): score + suggestions + clickbait penalty + single-variable variants.
- Universal percentage thresholds REMOVED (no official numbers exist).
  Series playbook (30–45 second episodes, 2–3 second recap, specific
  cliffhanger, Ep1→2 conversion). 07:00+19:00 schedule stays an experiment.

### QA — `clip-qa-gate` 0.2.1
- Caption check by **pixel measurement** (`caption_pixels` + `_glyph_x_range`,
  NOT OCR) + platform UI mock (`ui_overlay`, Fernya organic numbers
  Nov 2026 + strict ad-template mode) + heuristic hook check +
  pacing + "reused" WARN check. Total defined checks consistent: 20
  (Phase 0 finding #3 — v2's "14 checks" was the old counting method).
- SKILL.md 278 lines; `references/qa-checks-detail.md` (new).

### Performance — `clip-performance-loop` 0.2.0
- `import_metrics.py` + `retention_curve.py` (new): manual CSV import
  (D5, no credentials); retention curve → per-second edit suggestions;
  winners → `winners.md` + rubric weight proposals (procedure only).
  Comparator = own channel median. SKILL.md 294 → 280 lines.

### Remotion — `remotion-shorts` 3.0.0
- New compositions: QuoteShort, RankingShort, StoryShort,
  ReactionOverlay (5 total). `duck_music.py` (new).
  `sync_words.py`: alignment from script text + interpolation + max
  5-word chunks.
- ID TTS: ElevenLabs stays primary; **Piper `news_tts` FORBIDDEN for
  monetized content** (non-commercial, RESEARCH §5.1).

### Whop — `whop-clip-ship` 2.1.0
- **Ella watermark bug FIXED** (Phase 0 finding #1 + D11):
  old preflight FAILed any watermark except `"none"`,
  including `"clip-ship"` — yet Ella allows The Clip Ship
  watermark. Now per-campaign + regression test
  (`test_ella_clipship_watermark_allowed`).
- Preflight additions: other people's watermarks + AI labels, account check,
  duplication (real ID/URL/tracker), daily limits, real-file probe.
  ROI = payout ÷ hours + 3 scenarios (pessimistic/realistic/optimistic).
- Campaign data `last_verified: 2026-12-04` (live check 4 Dec 00:10):
  Mumford ACTIVE remaining $9.649 / 58 creators; Ella ACTIVE remaining $2.478 /
  30 creators; Slash ACTIVE remaining $765 / 5 creators (candidate).
  "31 May 2026" CANNOT be used as a deadline (AUDIT §15).

### QA Defects (after Phase 2 — evidence TESTING §8)
- **Defect 1 — caption chunk pixel width (`make_ass.py`):**
  old chunking (4 words / 42 characters) did not bound pixel width
  ("whiskers because Harry" rendered ~722 px, xmax ~x901, 39 px
  from the TikTok rail x940). Now `MAX_CHUNK_RENDER_PX = 760` +
  `RENDER_WIDTH_FACTOR = 0.66` (measured factor 0,641–0,645).
  Proven at unit level + A3 window 60–70 regression. Honest note:
  the 60–70 baseline does NOT reproduce a `ui_overlay` FAIL — Defect 1
  end-to-end is PASS→PASS, not FAIL→PASS.
- **Defect 2 — false `ui_overlay` FAIL (`qa_check.py`):**
  pixel bbox too wide (background fur counted, x_range
  (300, 1023) though text was x300–500). Now `_glyph_x_range`
  (column threshold + densest cluster wins). Proven FAIL→PASS
  end-to-end (a3test-01: FAIL → PASS, auto_score 19,0/19).
- **Defect 3 — `hit` SFX role missing from `assets.yaml`:**
  4 style presets + SKILL.md referenced `hit`, only a
  `hit`→`thump` alias existed in clipkit.py. Now a `hit` entry is added
  (same sound as `thump`, one `thump.wav` file).
- **Defect 4 — two-pass loudnorm diverges on loud input
  (`loudnorm.sh`, found + fixed in Phase 3):** B1 input was
  already loud (I=-16,14 LUFS, TP=-0,17 dBTP) — two-pass (measured_*
  + offset + linear) diverged: measured TP ROSE as --tp was lowered
  (-1,5 -> -0,88; -2,5 -> -0,82; -3,5 -> +0,63; -4,5 -> +0,79;
  off by 5,3 dB; 4 clipkit retries failed). Now single-pass fallback
  (without measured/offset) when two-pass verification fails + once
  more with --tp 0,5 dB lower. Proven: B1 resume passed on the
  first attempt (single-pass fallback --tp -1,5 -> I=-14,63,
  TP=-1,20); C2 also passed via fallback (attempt 2, --tp -2,5 ->
  I=-15,15, TP=-1,82); normal inputs stay two-pass (A1, B2).
  Two-pass stays default — single-pass does not replace it as default.

### Phase 3 — validation of 3 real clips (see TESTING §10)
- (a) Podcast A1 Ton Roosendaal (CC BY) — split-bagi-dua (D8),
  29,80 seconds, QA PASS_WITH_WARNINGS (18,5/19). Attempt 1 failed to
  render: split-bagi-dua cannot handle 720p input (BUG, mitigation
  upscale window -> 1080p; code unchanged).
- (b) Stream+facecam B1 Speed GTA 6 — v3-split, 10,40 seconds, QA
  PASS_WITH_WARNINGS (18,5/19). Loudnorm failed 4x (Defect 4),
  passed after the single-pass fallback.
- (c) Music C2 Burn – 24 Bassoons (CC BY, non-vocal) —
  vertical-crop, 42,00 seconds, QA PASS_WITH_WARNINGS (17/19). Hook
  skipped (--skip-steps; Defect 5 — hook_reorder fails on non-vocal
  content, not fixed in Phase 3).
- Backup B2 Windah COD — v3-split, 19,60 seconds, QA
  PASS_WITH_WARNINGS (18,5/19) (two-pass passed first).
- All uploaded PRIVATE to ClipRush Clips (title `[TEST v3] `)
  at the owner's order (D10 revision, 4 Dec 2026).

### NOT yet done (open — see TESTING §11)
- `references/platform-specs.md` + `references/policies.md` NOT yet
  updated from RESEARCH §1 (still `last_verified: 2026-12-03`).
- ID hook library (33 patterns) awaiting native-speaker review (Rams, D12).
- Still open: zoompan `d=1` on real footage; Whop "24–48 hour review";
  `fadewhite`/`fadeblack` xfade; organic TikTok/Reels safe zones;
  Slash 200rb+ views/month requirement.
- `hit`→`thump` SFX alias in clipkit.py still present (redundant after
  Defect 3 — cleanup candidate).

## [2.0.0] — 2026-12-04 — Major upgrade (upgrade prompt + phase-1 audit)

Full refactor at the repo owner's order ("gas semua sesuai rekomendasi",
4 Dec 2026). Branch: `upgrade/skills-v2`. Audit: `docs/AUDIT.md` (3 Dec 2026).

### Foundation (new)
- `references/platform-specs.md` — max durations, safe zones, loudness + sources +
  verification dates (3 Dec 2026; expires 3 Mar 2027).
- `references/policies.md` — single source of truth for copyright / originality /
  ethics prohibitions; campaign/platform policy beats growth tactics.
- `config.example.yaml` — accounts/channels/paths/caption presets/schedules/TTS as
  configuration (not in skill text).
- `scripts/lint_skills.py` — repo lint (frontmatter, links, privacy, campaigns,
  recipe labels). Final result: **0 failures, 2 warnings** (2 SKILL.md files of 294–300 lines).

### Bugs fixed (with test evidence — see docs/TESTING.md)
- **White flash / dip-to-black `fade in+out` TOTALLY WRONG [tested]** — video
  white/black 9,87 of 10 seconds. Replaced with `drawbox` + `enable='between(...)'`.
- **Speed ramp: audio not trimmed [tested]** — 0.5x slow-mo produced
  1,97-second video + 19,99-second audio (total desync). Added `atrim`+`asetpts`.
  This bug was NOT in the upgrade prompt — found by the audit.
- **Shake shrank the resolution [tested]** — 270x480 → 250x460 + applied
  across the whole clip. Replaced with segmentation + `crop`+`scale` per segment. `enable`
  on `crop` FAILS in ffmpeg 8.1.2 ("not supported") — do not use it.
- **editing-advanced technique (k) BROKEN [tested]** — `-loop 1` only on the background
  + `shortest=1` → 1-frame output (0,04 seconds). Fixed (loop on both inputs,
  removed `shortest=1`) → 3,0 seconds / 75 frames.
- **loudnorm.sh: verification printed "OK" without checking TP [tested]** — a file
  with measured TP -0,73 dBTP passed as OK. Verification now enforces the
  delivery limits (I ±2 LU, TP ≤ -1,0 dBTP). Finding: the AAC codec can raise
  TP ~0,3 dB after loudnorm — set `--tp` 0,5 dB below the limit.
- **qa_check.py: caption estimate ignored Alignment [tested]** — top-aligned hook text
  (MarginV=200) was computed as bottom edge y1720 (wrong). Now
  Alignment-aware (bottom/top/center); hooks reported separately.
- **qa_check.py: contact sheet 4/5 tiles black [tested]** — the `tile`
  filter without labels only read the first input. Replaced with explicitly labeled `hstack`.
- **qa_check.py: final frame failed to extract [tested]** — format (audio) duration
  can exceed video duration (9,80 vs 9,667 seconds). Now uses video stream
  duration.
- **Remotion karaoke template used scale(1.08) [diperbaiki]** — conflicted
  with the repo rule (karaoke = color change ONLY). Changed to color-only +
  padding; re-render verified (words clearly separated).

### Skills split / rewritten
- `editing-advanced`: 1.022 lines → SKILL.md 192 lines + 16
  `references/teknik-*.md` files + `references/storytelling-3d.md` + 3 `recipes/`.
  §9 "(bukti)" → "anekdot" (scores 70→75→77→78, 1 reviewer, 4 videos) +
  quantitative 0–5 rubric.
- `whop-clip-ship`: 410 lines → SKILL.md 251 + `references/accounts.md` +
  `references/troubleshooting.md` + `references/preflight-checklist.md` +
  `scripts/campaign_calc.py` + `scripts/preflight.py` + submission tracker.
  `campaign-rules.md`: live 4 Dec 2026 data per campaign + `archive/` (empty —
  no campaign archived this round, see below).
- `clip-production`: SKILL.md 300 lines (8-step pipeline) + `transitions.md`
  463 + `layouts.md` 325 (automatic facecam detection, split-bagi-dua `[draft]`,
  blur-bg, PIP, decision tree) + 5 tested scripts + ASS caption preset
  (explicit PlayRes 1080x1920 — closes audit item #2: FontSize=88 equivalent to the
  old quirk, explicit FontSize=13 = 7 px).
- `youtube-clipping`: SKILL.md 277 lines; heatmap procedure `[tested]`
  (peak 11759–11935 value=1,000 re-verified 4 Dec 2026); 7-criterion scoring
  rubric; `moments.json` output (schema in `references/`); specific
  examples moved to a dated appendix.
- `remotion-shorts`: SKILL.md 250 lines + a cloneable Remotion template that
  **rendered** (1080x1920, 573/573 frames, 19,1 seconds) + TTS table
  (Piper vs ElevenLabs — ElevenLabs the official option) + `scripts/sync_words.py`.

### New skills
- `clip-qa-gate`: `qa_check.py` (14 automatic checks + contact sheet + 0–5 rubric;
  total threshold <18/30 → back to editing). Tested PASS 14/14 + 5 FAIL cases.
- `fyp-strategy`: hook library (11 patterns + before/after), retention,
  per-platform metadata, experiment design (single variable, sample ≥5,
  median decision ≥5 points). 07:00+19:00 schedule = default + experiment variable.
- `clip-performance-loop`: metrics template, weekly analysis,
  `analyze_metrics.py` (tested on synthetic CSV).

### Corrections from the 4 Dec 2026 live check (replacing audit §12c recommendations)
- The audit recommended archiving Mumford (brief deadline 31 May 2026 passed).
  **The live check proved that recommendation wrong: all three are ACTIVE.**
  Mumford: ACTIVE, remaining budget $9.649, 58 creators, deadline `[needs-verification]`
  (brief says 31 May 2026 but the campaign is live + budget spent).
  Ella: ACTIVE, remaining $2.478, 30 creators. Slash: ACTIVE, still a CANDIDATE,
  remaining $765, 5 creators, 200rb+ views/month requirement `[needs-verification]`.
  No campaign was archived this round.

### NOT yet verifiable (open — see docs/AUDIT.md §11)
- Zoompan `d=1` on real footage; explicit ASS PlayRes on real clips
  (readability over busy gameplay); per-platform organic safe zones;
  organic bitrate/file-size limits; all three campaign deadlines; latest
  reused/unoriginal rules; TikTok Studio 30 vs 60 minutes; official −14 LUFS;
  Montserrat "61%/34,8%" statistics; Whop "24–48 hour review"; `fadewhite`/
  `fadeblack` xfade; split-bagi-dua on real podcast clips (still `[draft]`);
  `sync_words.py` `small` model on real TTS audio.

## [1.0.0] — 2026-12-03 — Initial release
- Initial skill pack: whop-clip-ship, clip-production, editing-advanced (14 techniques),
  youtube-clipping, remotion-shorts (+ shopee-affiliate + social-engagement —
  moved to the `affiliate-social-skills` repo the same day; this repo focuses on
  clipping + video editing).
- De-identification: all emails + personal account/channel names removed (public repo).
