# UPGRADE-PLAN — clip-agent-skills v2.0.0 → v3.0.0 (Phase 0)

> **Status: PHASE 0 DONE (4 Dec 2026). This plan is a GATE.**
> Phase 1 (research) and Phase 2 (per-skill upgrade) start ONLY after the repo
> owner approves this plan + answers the decisions in §7.
> Branch: `upgrade/skills-v3` (from main `d562b003`). Work on the branch, small
> commits per skill, PR at the end. **DO NOT push directly to `main`.**
>
> **D10 revision (4 Dec 2026 01:31, owner instruction):** Phase 3 validation clips
> are UPLOADED as PRIVATE videos to the ClipRush Clips channel (@ClipRushClips-f7y)
> so the owner can watch them; the coordinator only reports file paths +
> `[TEST v3] ` title/description, upload is done by the owner via YouTube Studio.
> See §7 D10.
>
> Fact labels: `[tested]` = run/measured; `[from-repo]` = read from
> v2.0.0 file contents; `[needs-verification]` = not yet confirmable.
> Highest rule: campaign & platform policy beats growth tactics
> (`references/policies.md`).

## 0. Baseline — 4 Dec 2026 [tested]

### 0.1 Repo & lint
- Main HEAD: `d562b003` (v2.0.0 + MIT License + YAML-fix). Local↔main
  sync verified by the coordinator via **GitHub API blob hashes** (79 blobs,
  0 missing, 0 mismatch). Note: the local copy **has no `.git`** —
  verification uses the API, not `git status`; the Phase 0 subagent that
  reported "tidak bisa diverifikasi" was right from their angle, but the
  coordinator closed it with this method. Phase 2 workers use
  the same method if in doubt.
- Lint: `python3 scripts/lint_skills.py` → **0 failures, 2 warnings**
  (clip-production 300 lines — exactly at the limit; clip-performance-loop 294
  lines). As expected from prompt §2.
- Frontmatter of 8 skills (all `last_verified: 2026-12-04`, valid YAML —
  fixed 4 Dec 2026, commit `29a3966`): clip-production 2.0.0,
  editing-advanced 2.0.0, youtube-clipping 2.0.0, remotion-shorts 2.0.0
  (+`expires: 2027-03-04`), whop-clip-ship 2.0.0, fyp-strategy 1.0.0,
  clip-qa-gate 0.1.0, clip-performance-loop 0.1.0.
- SKILL.md sizes: clip-production 300, clip-performance-loop 294,
  youtube-clipping 277, whop-clip-ship 251, remotion-shorts 248,
  fyp-strategy 245, clip-qa-gate 228, editing-advanced 192. Total 2.035 lines.

### 0.2 Tools & environment [tested]
| Tool | Result | Notes |
|---|---|---|
| ffmpeg | **8.1.2** | Prompt target 8.x — met |
| yt-dlp | **2026.11.23** | Standalone `~/workspace/tools/yt-dlp` — **NOT on PATH**; scripts must use an absolute path / config |
| Python | **3.12.3** | faster-whisper 1.2.1 only via `PYTHONPATH=$HOME/.local/lib/python3.12/site-packages` |
| Node | **v24.22.1** | Remotion 4.0.548 |
| PyYAML | 6.0.1 | Lint now parses YAML strictly (lesson from the 4 Dec 2026 bug) |
| numpy / PIL | 1.26.4 / 10.2.0 | Present |
| **opencv (cv2)** | **ABSENT** | Needed in Phase 2 (reframe tracking, caption pixel measurement) → decision D3 |
| **pytest** | **ABSENT** | Needed in Phase 2 (tests/) → decision D3 |
| **GPU / hwaccel** | **ABSENT** | No `nvidia-smi`, no `/dev/dri/`. `ffmpeg -hwaccels` shows vdpau/cuda/vaapi/qsv/drm/opencl — compile-in only, **unusable** on this VM. All rendering CPU-only |
| CPU / RAM | 4 cores / 7,7 GB | **624 MB free at baseline — tight.** Parallel rendering must be limited (v2: concurrency 1–2); do not run rendering + Whisper + QA together |

### 0.3 What already exists in v2 (foundation — do not rebuild)
- clip-production 8-step pipeline + 5 tested scripts (fetch_source,
  transcribe_words, make_ass, render_clip, loudnorm) + explicit ASS caption preset
  PlayRes 1080×1920 [tested].
- yt-dlp heatmap [tested] + 7-criterion rubric + moments.json schema.
- qa_check.py (14 checks per prompt / 16 counted check names — see §1.4) +
  contact sheet + manual 0–5 rubric, threshold <18/30.
- analyze_metrics.py (synthetic CSV), campaign_calc.py + preflight.py +
  tracker skeleton + live campaign data 4 Dec 2026.
- Remotion FactsShort template [tested] full render 573/573 frames.
- references/platform-specs.md + policies.md (expires 2027-03-03),
  config.example.yaml, lint_skills.py (0 failures).
- **Live data context (recorded, not re-verified):** live check
  4 Dec 2026 00:10 — Mumford ACTIVE $9.649 remaining (58 creators), Ella ACTIVE
  $2.478 remaining (30 creators), Slash ACTIVE $765 remaining (5 creators, still
  a candidate); the "31 Mei 2026" date in the brief **CANNOT be used** as a
  deadline (campaign page has no deadline, budget keeps being spent).

## 1. Verified gaps (G1–G13)

Verdicts: **OPEN** = does not exist at all; **PARTIALLY CLOSED** =
manual/detection/recipe foundation exists, automation/execution/real testing does not;
**CLOSED** = not on this list (no v3 gap is fully
closed in v2 — expected, v3 is designed as a continuation).

| # | Gap | Verdict | Brief evidence [from-repo] | Built in Phase 2 |
|---|---|---|---|---|
| G1 | Orchestrator + batch pipeline | **OPEN** | No `clipkit.py`/Makefile/CLI (grep 0 hits outside node_modules); pipeline is only a text sequence in SKILL.md §4; e2e test moments.json written manually; config has no pipeline section | `scripts/clipkit.py` (or equivalent CLI): fetch→window→transcribe→dead-air→reframe→hook reorder→caption→render→loudnorm→qa→upload package; batch from moments.json; resume; per-step log; nohup-safe; reads config.yaml |
| G2 | Hook: reorder + scoring + text position | **PARTIALLY CLOSED** | Automatic hook text insertion partly exists [tested] (`make_ass.py --hook-text`, 0–3 sec event); cold open reorder is text instructions only (SKILL.md:95-103); no `score_hook.py`; hook text position still `[needs-verification]` | `hook_reorder.py` + `score_hook.py`; test hook text position on real clips until the label closes |
| G3 | Pacing: auto-zoom + dead air/filler removal | **PARTIALLY CLOSED** | Dead air detection [tested] (`silencedetect`, 2–4 sec pauses exact) but detection only; pacing rules are text only; no `remove_deadair.py`/`auto_punch.py`/`pacing_report.py`; no filler list ("eee"/"anu"/"um") | `remove_deadair.py` (cut + audio crossfade ≥10 ms, preserve dramatic pauses via flag), `auto_punch.py`, `pacing_report.py`; test A/V sync ≤1 frame |
| G4 | Reframe: speaker tracking + smoothing; split-bagi-dua | **PARTIALLY CLOSED** | YuNet facecam detection [tested] but only a code snippet in `layouts.md` (Lena photo, score 0,909), not a script file; no active speaker tracking; smoothing is only a `[needs-verification]` procedure; `split-bagi-dua` still `[draft]` | `reframe.py` (face detection as a file + active speaker tracking + EMA smoothing/pan limit); test `split-bagi-dua` on 1 real podcast clip until a reviewer agrees, then remove `[draft]` |
| G5 | Captions: keyword emphasis + niche variants + automatic preset selection | **OPEN** | One style only (both presets identical except MarginV — Montserrat ExtraBold 88, white + black outline, ALL CAPS); no keyword detection / color-size variation / emoji; no per-niche variants; preset chosen manually via flag | Keyword emphasis engine; per-niche caption style variants; automatic preset selection from target platform |
| G6 | editing-advanced: catalog → ready-to-use library | **OPEN** | 16 techniques (a)–(p) = `.md` documentation only, 0 code files in this skill; no Remotion components (0 tsx blocks in technique files); only 3 recipes; SFX kit = inline ffmpeg synthesis, not a kit; no `styles/*.yaml`; no `pacing_report.py` | Props-based Remotion component library for (a)(b)(d)(e)(f)(j)(k)(l) + render examples + visual tests; `styles/*.yaml` (podcast-clean, gaming-hype, fakta-listicle, musik-perform, storytelling); tidy SFX kit + license metadata; `pacing_report.py`; ≥3 new recipes |
| G7 | youtube-clipping: multi-signal + automatic moments.json + calibration | **PARTIALLY CLOSED** | Heatmap [tested] + manual 7-criterion rubric; extra signals are fallback text only (all `[needs-verification]`); `youtube-clipping/` **has no `scripts/` folder at all**; rubric weights uncalibrated (only a proposed mechanism in performance-loop) | Multi-signal `find_moments.py` (heatmap + audio energy + laughter/shouts + word density/intonation + scene change + timestamped comments if any; weights in config.yaml); calibration procedure from performance-loop (write the procedure, DO NOT invent weights) |
| G8 | fyp-strategy: ID hook library + scoring + series | **OPEN** | Hook library only **11 patterns** (target ≥30); podcast/education/review/motivation niches missing; no `score_hook.py`; no automatic trend/audio research; no title/caption scoring; no series/repeat-format strategy; loop ending only 1 line | Expand ID hook library to ≥30 patterns + 4 missing niches (native-speaker review); `score_hook.py` (checklist + 3 A/B variants); trend/audio research procedure; title/caption scoring; series playbook + tested loop-ending |
| G9 | clip-qa-gate: pixel-measured QA + hook/pacing + UI overlay | **OPEN** | Caption check is only an **estimate from ASS**, not pixel measurement (the `check_ass` docstring admits it); no automatic hook/pacing scoring (docstring: "TIDAK menilai hook, retention, orisinalitas"); no platform UI overlay simulation; contact sheet only 5 `hstack` frames | Measure actual caption pixels (render frame → detect text area); TikTok/Reels/Shorts UI mock overlay on the contact sheet; heuristic hook check (WARN only); pacing check via `pacing_report.py`; readability check |
| G10 | clip-performance-loop: data import + retention curve + feedback | **OPEN** | Metrics input still **manual via CSV** (fill 1 row at posting + copy numbers at 24 hours/48 hours/7 days); no automatic import (YouTube Analytics/TikTok/IG); no retention curve → edit suggestions; no `winners.md` (grep 0 hits) — "pemenang" do not flow back | Import scripts (Analytics API/CSV export, TikTok & IG export) → normalize to `metrics-log.csv`; retention curve import → mark drop-offs → per-second edit suggestions; expand `analyze_metrics.py` (median/IQR, cross-variant tests, outliers, weekly Markdown report); auto-write "pemenang" to `winners.md` + rubric weight proposals |
| G11 | remotion-shorts: format variety + ID TTS | **OPEN** | Only **1 composition** (`FactsShort`); no Quote/Ranking/Story/Reaction; ID TTS: only Piper tested on real audio (partial); `sync_words.py` still `[needs-verification]` on real TTS audio (tiny model only; `words.json` in the template is an EXAMPLE, not real timing); music bed uses `sidechaincompress`, proven slow | ≥4 new compositions (`QuoteShort`, `RankingShort`, `StoryShort`, `ReactionOverlay`); ID TTS comparison + audio samples + licenses; test `sync_words.py` on real TTS audio (`small` model, Piper + ElevenLabs); fix ducking |
| G12 | whop-clip-ship: ROI + full preflight + multi-account tracker | **PARTIALLY CLOSED** | Threshold calculator + partial preflight + tracker skeleton + 4 Dec live data exist; but: **no** ROI-vs-time score (one assumed views number, not a range), preflight does not check connected account/duplicates/real files (self-declared JSON input), tracker not multi-account (no account column, only 1 example row) | ROI = estimated payout ÷ work hours + pessimistic/realistic/optimistic range from own channel data; preflight: connected-account check + duplicates (read tracker) + real file probe (ffprobe duration/audio); tracker: `account`, `submitted_at`, `review_status`, `payout_actual_usd`, `rejection_reason` columns + real rows (Mumford "Here" + 3 Ella, 3 Dec) |
| G13 | Repo-level: tests + CI + clipkit + eval | **OPEN** | **No** `tests/`/pytest, **no** CI (no `.github/`), **no** `clipkit` CLI (grep 0 hits), **no** skill trigger eval. v2 testing **mostly synthetic** (testsrc/sine); **0 real end-to-end clips**; 15 open `[needs-verification]` items (AUDIT §11) | `tests/` pytest for all scripts + small fixtures; `.github/workflows/ci.yml` (lint + pytest + link check, runs on PR); `clipkit` CLI + `config.yaml` schema validation; skill eval (5–10 test prompts per skill) |

### 1.1 New Phase 0 findings (outside G1–G13 — must enter Phase 2)
1. **`preflight.py` bug: over-strict watermark check [from-repo].** `check_common` FAILs
   any watermark except `"none"` — including `"clip-ship"`, even though
   Ella **allows** The Clip Ship watermark (`campaign-rules.md` §4.2, §6).
   The checklist records that exception, the code does not implement it
   per-campaign. Fix + make it a regression test.
2. **Caption preset defaults INCONSISTENT [from-repo] — false FAIL/PASS
   risk.** `make_ass.py --preset` defaults to `shorts-only` (bottom edge ~y1546)
   vs `qa_check.py --caption-preset` defaults to `cross-post` (limit y1248).
   Default-rendered clip then default-QA = false caption FAIL; conversely
   a false pass on TikTok/Reels. Phase 2: unify defaults + select preset
   automatically from target platform (G5).
3. **QA check count: "14 cek" vs 16 names [from-repo].** The prompt says 14 checks;
   `qa_check.py` emits 16 names (`check_container` = 5 sub-checks,
   `check_true_peak_and_clipping` = 2). Not a bug — different counting. Phase 2:
   set a consistent counting definition in SKILL.md + TESTING.md.

### 1.2 Corrections to v3 prompt claims (honesty — verified in Phase 0)
- **"Hook library banyak contoh bergaya Inggris/placeholder" — NOT PROVEN.**
  Of 11 patterns: **9 AFTER examples fully natural Indonesian, 0 fully
  English**, 1 partly placeholder (`[TERIAKAN]` + Indonesian text),
  1 cue/placeholder (`"[nada tinggi / chorus] — langsung dari panggung."`).
  The real weakness = **count (11 vs ≥30) + missing niches**, not language.
- **Skill count: 8, not 9.** The prompt mentions 9 skills in places;
  `ls skills/` = 8 directories (clip-production, editing-advanced,
  youtube-clipping, remotion-shorts, fyp-strategy, clip-qa-gate,
  clip-performance-loop, whop-clip-ship).
- **Prompt §2 baseline confirmed:** lint 0 failures + 2 warnings (300/294
  lines) ✓; ffmpeg 8.x ✓ (8.1.2).
- **15 `[needs-verification]` items in AUDIT §11 remain open** — Phase 1 closes
  some via research (see §4); the rest close only via Phase 3 real clip
  tests (zoompan on real footage, ASS PlayRes on real clips, organic safe zone,
  real podcast split-bagi-dua, `sync_words.py` `small` model on
  real TTS).

### 1.3 What must be KEPT (do not overwrite in Phase 2)
Correct field traps: yt-dlp (SABR itag 616, AV1,
`--concurrent-fragments` resets `.part`, keyframe pre-roll), broken PyAV →
numpy via `wave`, Whisper `small` for timing (`base` off by ~4,5 sec),
subtitles shift with output-seeking + ass filter, libass PlayRes 384x288
→ explicit PlayRes 1080x1920 preset, `nohup` rendering, do not `pkill -f`.
Tested ffmpeg recipes: flash/dip `drawbox`+`enable`, speed ramp requires
`atrim`+`asetpts`, shake via segmentation (`enable` on `crop` FAILS on
ffmpeg 8.1.2), xfade+acrossfade pass. Repo rules: 2 caption presets
(Shorts-only y1500–1560 / cross-post ≤1248), karaoke = color change ONLY,
scene change = image change, transition SFX + matched SFX, default schedule
07:00+19:00 WIB as an experiment variable, campaign/platform policy
beats growth tactics.

## 2. Work order (prompt §9 priority — biggest impact first)

| Priority | Focus | Skill (§5) | Phase 2 order |
|---|---|---|---|
| P1 — FYP/retention | Hook engine + multi-signal moments + ID hook library & `score_hook.py` | 5.2 (hook), 5.1, 5.4 | After Phase 1 research |
| P2 — professional feel | Reframe + smooth tracking, dead air removal, keyword captions, SFX/ducking | 5.2 (reframe/deadair), 5.3 | After P1 |
| P3 — production speed | `clipkit` orchestrator + batch + upload package | 5.2 (clipkit) | After P1–P2 (clipkit chains everything) |
| P4 — long-term quality | Pixel-measured QA + performance loop data import & feedback | 5.5, 5.7 | After P3 |
| P5 — last | Remotion variety, campaign ROI, CI/eval | 5.6, 5.8, 5.9 | Run in parallel if possible; CI/eval should be EARLY (holds regressions) — see §5 risks |

Order note: **CI + tests (G13) should come first** despite being in P5 —
without a guard, P1–P4 changes can break `[tested]` recipes without
anyone noticing (precedent: bugs E1–E5 only found in manual e2e testing). Coordinator
recommendation: build the CI + pytest skeleton first (1–2 work days), then P1.
Decision rests with the repo owner (§7, D9).

Phase flow: **Phase 1 research** (`docs/RESEARCH-2026-12.md`) → **Phase 2** per
skill (small commits per skill on this branch) → **Phase 3 real validation**
(3 real clips, v2 vs v3 comparison, robustness tests) → **PR** + final
report (v3 prompt §7) → merge on repo owner approval.

## 3. Test set plan — `tests/fixtures/` (Phase 0: plan only)

**No videos downloaded in Phase 0.** Approach: download script +
checksums, videos NOT committed. Structure (outline, scripts written in Phase 2/3):

```
tests/
  fixtures/
    README.md            # usage, license & attribution per fixture, how to re-download
    manifest.yaml        # SINGLE source of truth: id, category, title, source_url,
                         # download_url, license, license_proof_url, attribution,
                         # sha256, size_bytes, duration_sec, resolution, fps, expected,
                         # local_only (true/false)
    ATTRIBUTION.md       # CC BY attribution text per fixture
    fetch-fixtures.sh    # download (idempotent, resume) + verify sha256 + ffprobe
    verify-fixtures.sh   # check sha256 + ffprobe without re-downloading
    .gitignore           # fixture videos NOT committed
    downloads/           # gitignored; download results + .sha256
```

### 3.1 Candidates (a) podcast / talking head — CC BY via Wikimedia Commons
| ID | Candidate | Duration | Resolution | License + proof | Fit |
|---|---|---|---|---|---|
| **A1 ⭐ primary** | Interview: Ton Roosendaal introducing Project Gooseberry (Blender Foundation, 2014) | 11:41 (165 MB) | 1280×720 | CC BY — Commons page: "released under the Creative Commons license option on YouTube" + "share / remix – attribution" | 2-person interview, talking-head, long Q&A, pauses/filler present; **English subtitles available (TimedText .srt) = transcript ground truth** |
| A2 | Interview with Steve Wozniak (ConversationEDU, 2016) | 14:48 (160 MB) | 1920×1080 | CC BY — Commons: "reviewed … by YouTubeReviewBot, which confirmed … under the stated Creative Commons license" | Highest resolution in (a); good for 1080p reframing + diarization tests |
| A3 (smoke test) | Interview with biologist Dr Robyn Grant — "Five things you never knew about whiskers" (The Royal Society) | 5:43 (48 MB) | 1920×1080 | CC BY — CC BY template, attribution The Royal Society | Shortest & lightest; "5 hal" format = structured moments, easy to judge |
| A-alt ⚠️ | Open Minds … from Creative Commons, Ep. 21 (Smarthistory) | 25:00 | audio only | CC BY 4.0 | AUDIO-ONLY — 3 speakers, closest to a real podcast for diarization/transcription, but CANNOT test reframing/visual layout |

**Honest limitation (a):** no candidate is truly the modern podcast
2-people-in-1-frame format; all are talking-head
interviews (interviewer often off-camera). Accept, or solve with
own recording → decision D1.

### 3.2 Candidates (c) music / performance — CC BY via Wikimedia Commons
| ID | Candidate | Duration | Resolution | License + proof | Fit |
|---|---|---|---|---|---|
| C1 (smoke test) | Daryl Braithwaite – "Love Songs" live at MEMO Music Hall | 3:17 (30 MB) | 1280×720 | CC BY — Commons: reviewed by TadejM, confirmed under stated license | Shortest & lightest; real live audio, vocalist + band |
| **C2 ⭐ primary** | Burn – The Grand Concerto for 24 Bassoons (Schola Cantorum Basiliensis, 2016) | 5:33 (62 MB) | 1920×1080 | CC BY — Commons: "You are free: to share / to remix"; attribution theheckelerOtt | 1080p, 24-player ensemble (real stage movement), live polyphonic audio — tests NON-vocal moment detection, exactly the speech-based pipeline's weakness |
| C3 (backup) | European Lute Orchestra (Laval, 2018) | 9:43 (182 MB) | 1280×720 | CC BY — Commons: confirmed by YouTubeReviewBot | Multi-player live concert, 4 movements; heaviest — only if long duration is needed |

**Honest limitation (c):** no freely-licensed modern pop/rock candidate
found — all with clear CC are classical/live acoustic.
That is a fair limit for public fixtures; commercial pop clips may only be
local test input, not committed → decision D2.

### 3.3 (b) stream / gameplay + facecam — local files only (NOT committed)
| ID | Local file | Duration | Resolution | Notes |
|---|---|---|---|---|
| **B1 ⭐** | `youtube/media-reactor/speed-clip-source.mp4` | 52 sec | 1920×1080, 60 fps | IShowSpeed GTA 6 stream + facecam — primary (b) source |
| **B2 ⭐** | `youtube/media-reactor/windah/windah-cod-source.mp4.mkv` | 48 sec | 1920×1080, 60 fps | Windah CoD + facecam — transcript + SRT already in the same folder |
| B3 | `youtube/media-reactor/windah/windah-amongus-source2.mp4` | 45 sec | 1920×1080, 60 fps | Windah Among Us + facecam — alternative |
| B-alt | `youtube/media-reactor/mrbeast/mrbeast-neymar-source.mp4.mkv` | 48 sec | 1920×1080, 29,97 fps | MrBeast challenge — NOT stream/facecam; non-gameplay variety backup |

Note: Clip Ship material (`youtube/cliprush/ella/`, `youtube/cliprush/mumford/`)
is commercial — **not used** as fixtures. All (b) files above
are **local-only** test input (in the manifest: `local_only: true` + `local_path`,
no `download_url`).

### 3.4 Fixture risks
- CC claims on Commons rest on the YouTube CC license option + bot/human
  review; the Commons template warns human review is still needed
  (derivative videos). In the manifest, pin the license version per file (pre-1 Aug 2025 =
  CC BY 3.0) + `license_proof_url`.
- A1: 165 MB .ogv file, largest in (a); interviewer often off-camera
  (weaker visual speaker-switch test).
- A2: 14:48 is fairly long; possible B-roll/cutaways — watch the first
  2 minutes in Phase 3 before finalizing.
- C2: classical music without vocals/lyrics — does not test lyric/vocal-hook-based
  clipping (deliberate, as a robustness test); do not make it the
  only (c) fixture.
- A1's YouTube ID not yet captured from the Commons page — take it from the
  "Imported media from…" field on the file page before writing the manifest; do not
  guess.

## 4. Phase 1 — mandatory research (`docs/RESEARCH-2026-12.md`)

Before writing changes (prompt §4). All claims from **official sources**,
record URL + date; distinguish official statements from community guesses:
1. **Latest specs & policies** for TikTok / Reels / Shorts: max duration,
   safe zones/UI overlay, "unoriginal/reused" rules, monetization/Creator
   Rewards, AI-generated labels, music policy. Re-verify AUDIT §11
   `[needs-verification]` items (especially #3, #4, #8, #9, #10).
2. **Officially stated ranking signals** (watch time, completion, replays,
   shares, original content). Only official ones may become facts.
3. **Current short-form editing practice (2026):** caption styles, pacing,
   hooks, loops, series formats — from credible sources (official platform creator
   blogs, public data studies, creators who open their metrics).
4. **Local tooling:** latest transcription/diarization/face-tracking that runs
   locally (faster-whisper, WhisperX/pyannote if the license fits,
   YuNet/MediaPipe, scenedetect, opencv). Pick stable + license-safe;
   record versions. Note: opencv & pytest not yet installed on the VM (see §0.2).
5. **License-safe TTS & SFX/music** (including Indonesian voices).
   Record each asset's license.

## 5. Risks (Phases 1–3)

| # | Risk | Mitigation |
|---|---|---|
| R1 | **Regression without a guard** — v2 just had a big refactor (41 lint failures → 0); without CI/tests, Phase 2 changes can break `[tested]` recipes unnoticed (precedent: bugs E1–E5 only found in manual e2e testing) | Prioritize the CI + pytest skeleton (see §2 order note) |
| R2 | **`[tested]` claims mislead when read without context** — nearly all v2 `[tested]` = synthetic; the only real evidence: heatmap + 1 download + 1 photo + 12 sec audio | Phase 3 mandates 3 real clips; do not promote `[needs-verification]` to `[tested]` without a real clip test |
| R3 | **Tight RAM (624 MB free) + no GPU** — rendering + Whisper + QA together can OOM; 1080p60 rendering slow on CPU | Concurrency 1–2, rendering separate from transcription, cut fixtures to test segments if needed |
| R4 | **clip-production SKILL.md exactly 300 lines** — orchestrator (G1) + caption (G5) documentation will break lint if written in SKILL.md | Split into `references/` BEFORE adding content (Phase 2, first step for that skill) |
| R5 | **Inconsistent caption preset defaults** (G5, finding §1.1.2) — false FAIL/PASS in QA | Unify defaults + select automatically from target platform |
| R6 | **Ella watermark bug in preflight** (§1.1.1) — rejects valid submissions | Fix per-campaign + regression test |
| R7 | **Hardcoded campaign presets go stale fast** — Mumford budget rose $2.693→$2.782 in a day; without refresh, the calculator recommends from yesterday's numbers | Refresh live numbers before Phase 2 ends (5.8); write `last_verified` + refresh procedure |
| R8 | **Rubric weights without data = inventing numbers** (prohibited by prompt §1.4/§5.1) | Write the calibration procedure, DO NOT use fake weights; calibrate only from performance-loop once the sample qualifies |
| R9 | **Without eval, skills can mis-trigger** (8 skills' frontmatter descriptions overlap) | Eval 5–10 test prompts per skill (G13) |
| R10 | **Frontmatter YAML** — descriptions containing ": " MUST be quoted (the 4 Dec 2026 bug broke 4/8 frontmatter); lint now parses strictly — run lint after every edit | Standing rule in lint + Phase 2 checklist |

## 6. Definition of done (summary — full version in prompt §8)

- [ ] Lint 0 failures; all SKILL.md ≤300 lines + complete frontmatter
      (`name`, `description`, `version`, `last_verified`).
- [ ] All new scripts have tests + evidence in `docs/TESTING.md`.
- [ ] Every technical claim carries the correct status label; platform claims have
      a source + `last_verified`.
- [ ] 3 real clips pass the QA gate and frames are checked.
- [ ] No "pasti FYP/viral" claims, no personal data, no
      unlicensed assets.
- [ ] `clipkit` produces an upload package from URL + `moments.json` without
      manual intervention.
- [ ] PR open, no direct push to `main`.

## 7. Decisions needing the repo owner (GATE — answer before Phase 1)

| # | Decision | Options | Coordinator recommendation |
|---|---|---|---|
| D1 | Fixture (a) podcast — accept CC candidates or record own? | (i) Accept **A1 Ton Roosendaal** primary + A3 smoke test; (ii) record own 2-person podcast for true split-screen | **(i)** — A1 has subtitle ground truth + 2 speakers; own recording delays Phase 3 with schedule uncertainty. True split-screen can be tested separately with own recording if time allows |
| D2 | Fixture (c) music — accept classical/acoustic or local commercial tests? | (i) Accept **C2 Burn 24 Bassoons** primary + C1 smoke test; (ii) test (c) locally only with commercial material like (b) | **(i)** — C2 tests non-vocal moments (speech pipeline weakness); commercial material can still be extra local input, not a replacement for the public fixture |
| D3 | Install new libraries? | opencv + pytest (mandatory for G13/G4/G9); scenedetect / MediaPipe / pyannote / WhisperX (Phase 1 judges license + stability) | **Approve opencv + pytest** (free, standard). scenedetect/MediaPipe/pyannote/WhisperX decided after Phase 1 research (license + VM run test) |
| D4 | New paid TTS? | ElevenLabs is already an official option (used in the field, Gen Z v3); new options only if Phase 1 research finds better | **No new TTS yet** — compare in Phase 1, decide if one is clearly better/cheaper |
| D5 | Paid API / analytics import? | YouTube Analytics API (needs owner credentials — NEVER in the repo), manual TikTok/IG CSV export | **Start from manual CSV export** (no credentials); API only if the owner agrees to grant access + explains how to do it safely |
| D6 | Cross-post vs Shorts-only policy? | (i) Keep two presets + auto-select from target platform + unify make_ass ↔ qa_check defaults; (ii) one preset only | **(i)** — two presets already decided in v2 (4 Dec 2026); only auto-selection is missing |
| D7 | Default 07:00+19:00 WIB schedule? | Keep default + experiment variable (v2 decision) vs change | **Keep** — already decided in v2; performance-loop tests it |
| D8 | Split-bagi-dua — test option 1 on a real podcast clip? | (i) Test option 1 (two 1080×960 panels) on the Phase 3 (a) clip, remove `[draft]` if reviewer agrees; (ii) wait for the owner to set another layout | **(i)** — per the v2 audit recommendation the owner already approved ("gas semua sesuai rekomendasi", 4 Dec 2026) |
| D9 | Work order — CI + tests first? | (i) CI + pytest skeleton first, then P1; (ii) follow §9 as-is (P1 first) | **(i)** — holds regressions (risk R1); CI skeleton is cheap, done in parallel with Phase 1 research |
| D10 | Real validation — 3 clips from CC fixtures + local (b)? | Agree / objections (e.g. do not use certain (b) material) | **Agree** — test results (numbers + v2 vs v3 table) recorded in TESTING.md. **REVISION 4 Dec 2026 01:31 (owner instruction): test clips UPLOADED as PRIVATE videos to the ClipRush Clips channel (@ClipRushClips-f7y) so the owner can watch them** — coordinator only reports local file paths + duration + QA results + proposed title/description (title starts with `[TEST v3] `); upload done by the owner via YouTube Studio. All clips stay PRIVATE; do not change visibility without owner instruction. |
| D11 | Ella watermark bug in preflight — fix per-campaign? | (i) Yes, Ella may use `clip-ship`, Mumford stays `none`; (ii) leave it | **(i)** — this is a bug, not a design choice; make it a regression test |
| D12 | ID hook library (≥30 patterns) reviewer? | Owner themselves / someone the owner appoints | **Owner themselves** (native speaker) — or appoint 1 reviewer; without native-speaker review, "natural" claims cannot be written as `[tested]` |

## 8. Phase 0 closing notes

- All §1 verdicts come from **file reading + baseline tests** — no
  videos downloaded, no new recipes run in Phase 0.
- **13 gaps: 8 OPEN** (G1, G5, G6, G8, G9, G10, G11, G13); **5 PARTIALLY CLOSED**
  (G2, G3, G4, G7, G12); **0 CLOSED**.
- This document + the coordinator report to the parent are the Phase 1 gate.
  **DO NOT proceed before §7 is answered.**
