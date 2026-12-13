# TESTING — clip-agent-skills

Log of tested commands + measured results. Do not invent results: every row
here comes from a command actually run on the stated date.
Labels: `[tested]` = run + measured; `[from-repo]` = old claim
from repo v1; `[needs-verification]` = not yet confirmable.

Tool versions (4 Dec 2026): **ffmpeg 8.1.2**, **yt-dlp 2026.11.23**,
**faster-whisper 1.2.1**, **Remotion 4.0.548**, **Node 24.x**, **Python 3.12**.
Synthetic inputs made with ffmpeg `testsrc` / `sine` / `anoisesrc` unless
stated otherwise. Synthetic inputs prove a recipe RUNS, not that its result is
good on real footage — that is `[needs-verification]`.

## 1. End-to-end pipeline test (4 Dec 2026, coordinator)

One synthetic clip through the whole pipeline: moments.json → transcription →
ASS caption → render → loudnorm → qa_check. Scenario: fact listicle
"Ubur-ubur abadi bisa kembali menjadi bayi" (text from Piper TTS).

### 1.1 Steps + measured results

| # | Step | Command / tool | Measured result |
|---|---|---|---|
| 1 | TTS narration | Piper (`~/tts/venv/bin/piper`, model id.onnx) | `speech.wav` 9,694 sec |
| 2 | Resample | `ffmpeg -ar 16000 -ac 1` | `speech16k.wav` 9,694 sec (mono 16 kHz) |
| 3 | Source video | ffmpeg `testsrc` 1920x1080 30fps + audio | `source.mp4` 1080p H.264 + AAC, 9,695 sec |
| 4 | moments.json | written manually (youtube-clipping schema) | 1 moment 0,0–9,69, score 85, layout `vertical-crop`, low risk — valid JSON |
| 5 | Word transcription | `transcribe_words.py` (faster-whisper tiny, id) | **22 words, 3 segments**. Whisper tiny misheard "Ubur-ubur"→"Ubud Ubud", "bayi"→"baik" (normal for the tiny model; timing was tested, not content). `small` model on real TTS audio = `[needs-verification]` |
| 6 | ASS caption | `make_ass.py` (cross-post preset, hook-text) | **7 events** (1 hook + 6 chunks), explicit PlayResX 1080 / PlayResY 1920 |
| 7 | Render | `render_clip.sh` (vertical-crop, crop-x 656, ASS) | **1080x1920 H.264 + AAC, 9,728 sec** |
| 8 | Loudnorm | `loudnorm.sh --tp -1.5` | Input -15,99 LUFS / TP 0,13 → output **-14,21 LUFS / TP -1,17 dBTP**; verification OK, exit 0 |
| 9 | QA gate | `qa_check.py --caption-preset cross-post` | **PASS 14/14, 0 WARN, 0 FAIL**, exit 0; contact sheet 5400x1920 (5 frames) |

### 1.2 Bugs found by the e2e test + fixes

| # | Bug | Measured evidence | Fix | Result after |
|---|---|---|---|---|
| E1 | **loudnorm.sh: "OK" verification without checking TP** — a file with measured TP -0,73 dBTP passed as OK | loudnorm TP=-1 → measured -0,73 dBTP via ebur128 (measurement-method difference ~0,27 dB) | Verification now enforces delivery limits (I ±2 LU, TP ≤ -1,0 dBTP) with a message suggesting a lower `--tp` | `--tp -1.5` → measured -1,17 dBTP, verification OK |
| E2 | **AAC codec raises TP ~0,3 dB after loudnorm** | TP=-1 → -0,73; TP=-1,5 → -1,17 (consistent +0,27/+0,33 dB) | Documented in the `loudnorm.sh` header + practical rule: set `--tp` 0,5 dB below the limit | Rule used in step 8 (OK result) |
| E3 | **qa_check.py: caption estimate ignores Alignment** — top-aligned hook text (MarginV=200) computed as bottom edge y1720 | First qa_check run: FAIL caption_ass "y1720 (batas y1248)" for a correct file | `check_ass` now Alignment-aware: bottom → 1920−MarginV; top → MarginV+block height (reported separately, WARN if >y600); middle → frame center | Hook reported separately: estimated bottom edge y320; bottom-aligned caption y1248 = exactly at the limit → PASS |
| E4 | **qa_check.py: final frame failed to extract (rc=0, empty file)** — format duration (audio) 9,80 sec vs video stream 9,667 sec (290 frames); seek to 9,70 beyond the last frame | Manual reproduction: input seeking AND output seeking both "Output file is empty" | `probe_video_duration()` (ffprobe video stream); final-frame time = `max(min(dur_format, dur_video) − 0,15, 0)` | Final frame extracted at t=9,5 sec; contact sheet complete |
| E5 | **qa_check.py: contact sheet 4/5 black tiles** — unlabeled `tile=5x1` filter reads only the first input | Sheet 5400x1920 but tiles 1–4 luma 0 (checked visually + pixels) | Replaced with explicitly labeled `hstack` per input | 5 tiles contain frames (middle luma 185–189); checked visually: hook + active yellow karaoke + caption readable in all tiles |

Final e2e result: **loudnorm OK (exit 0) + qa_check PASS 14/14 (exit 0) + complete,
readable contact sheet** (`clip_norm3.mp4`, 1080x1920, 9,80 sec, I −14,1
LUFS, TP −1,2 dBTP, caption bottom edge y1248, hook y320). E2e test artifacts
not committed (files in `/tmp/e2e`, not in the repo).

## 2. ffmpeg audit tests — AUDIT.md §3 (3 Dec 2026)

All on synthetic input. Full command details + numbers in `docs/AUDIT.md`.

| ID | Recipe | Result | Fix in v2 |
|---|---|---|---|
| T1 | White flash `fade in+out` | **COMPLETELY WRONG** — white video 9,87 sec of 10 sec, content only 4 frames | `drawbox` + `enable='between(...)'` [tested] |
| T1b | Dip-to-black `fade in+out` | Same — black video 9,87 sec | Black `drawbox` [tested] |
| F1 | `drawbox` flash | Works: 0,075 sec flash mid-content | Used in `transitions.md` |
| F1b | `drawbox` dip | Works | Used in `transitions.md` |
| T2 | Speed ramp 0.5x (video only) | **AUDIO BUG** — video 1,97 sec + audio 19,99 sec | `atrim`+`asetpts` → video 1,967 + audio 1,972 sec [tested] |
| F2 | Speed ramp + atrim | Works | Used in `transitions.md` |
| F2b | Speed ramp 2x | Works | — |
| F2c | Speed ramp 0.5x + atrim | Works | — |
| T3 | Shake `crop=iw-20:ih-20` | **Resolution shrinks** 270x480 → 250x460 + whole clip | Segmentation + `crop`+`scale` in segment [tested]; `enable` on `crop` FAILS in ffmpeg 8.1.2 ("not supported") — do not use; offset×`between()` variant runs but badly (MAD ~31) → REJECTED |
| T4 | Zoompan `d=1` | **Not reproduced** — exactly 60 frames/2,0 sec, smooth monotonic zoom | Stays `[needs-verification]` on real footage |
| T5 | xfade + acrossfade | **PASS** — 19,700/19,715 sec (expected 19,7) | Unchanged |
| H1 | Heatmap `yt-dlp --dump-json` | **PASS** — `heatmap` field EXISTS (100 segments); peak 11759–11935 value=1,000 exactly matching the skill claim | Procedure in `youtube-clipping` |

## 3. Per-skill tests (by per-skill subagents, 4 Dec 2026)

### 3.1 clip-production
- **Transitions** (all §2 bugs fixed + retested): drawbox flash F1/F1b,
  segmented shake F2, speed ramp + atrim F5, xfade unchanged [tested],
  zoompan labeled `[needs-verification]`.
- **Layouts**: YuNet facecam detection tested on the Lena photo — 1 face, score 0,909;
  split-bagi-dua `[draft]` tested synthetic 1080x1920; blur-bg + PIP tested.
- **Scripts**: `fetch_source.sh` — attempt 1 hit a YouTube bot-check, attempt 2
  SUCCEEDED 19,014 sec (fallback proven); mkv remux bug fixed.
  `transcribe_words.py` — 34 words; numpy/wave path works; path-file path
  fails `av.open() metadata_errors` (proves the repo pitfall).
  `make_ass.py` — 10 events; Shorts-only bottom edge y1545 ✓; cross-post y1233 ✓.
  `render_clip.sh` — 1080x1920, 5,000 sec; subtitles proven via frame diff.
  `loudnorm.sh` — -35,76 → -14,01 LUFS, TP -4,26; v1 bug discarding video fixed.
- **Explicit ASS PlayRes — closes audit item #2 [tested]**: FontSize=88 →
  cap 43 px, width 613 px, bottom edge y1535 (≈ old quirk); explicit FontSize=13
  → cap 7 px (proof the old numbers do not apply); MarginV=672 → glyph
  bottom edge y1223 (≤1248 ✓); preset Outline = 12 (not 20 — measured).
- **SFX kit**: riser/whoosh/hit/pop synthesized + measured with volumedetect; ducking
  envelope tested (dialogue -21,1 → -30,2 dB). **Honest finding:**
  `sidechaincompress` reacts SLOWLY (only for long background music, not
  short SFX); volumedetect + `-ss`/`-to` gives misleading numbers (ducking
  verification must be via PCM/astats).

### 3.2 editing-advanced
- Many recipes tested on synthetic input: drawtext, pill, takeover, perspective,
  chromakey, SFX (o)/(p) — old silencedetect/volumedetect numbers kept
  `[from-repo]`.
- **Technique (k) bug PROVEN BROKEN [tested]**: `-loop 1` only on background +
  `shortest=1` → output 1 frame (0,04 sec). Fixed (`-loop 1` on both
  inputs, removed `shortest=1`, added `eval=frame`) + retested: 3,0 sec /
  75 frames.

### 3.3 remotion-shorts
- **Render [tested]**: npm install OK (247 packages); test render 540x960 90/90
  frames; full render 1080x1920 **573/573 frames** (~95 sec), out 2,6 MB,
  ffprobe 1080x1920 H.264 19,100 sec; frame checks t=1,5/6,0/18,5 sec.
- `sync_words.py` — tiny model; sine → 0 words → interpolation fallback; real
  speech 12 sec → 3 words real timing; 22,05 kHz resample identical to direct
  (16 kHz resample path works); faster-whisper + PyAV incompatible →
  decode via ffmpeg to numpy. `small` model on real TTS audio =
  `[needs-verification]`.
- **Integration fix (coordinator)**: Karaoke.tsx used scale(1.08) +
  fontSize 72 on the active word — contradicting the repo rule (karaoke =
  color change ONLY). Fixed (color-only, uniform fontSize 64); re-rendered
  frames 150–210 at 0,5 scale: 61/61 frames; frame t=1,5 sec checked visually — words
  clearly separate, not sticking together.

### 3.4 whop-clip-ship
- `campaign_calc.py` [tested]: demo exit 0 — Mumford threshold 1.500/300.000 views,
  5.000 views → $10/clip, KERJAKAN; Ella $15/clip KERJAKAN; Slash medium risk
  KERJAKAN DENGAN HATI-HATI; negative test exit 1; `--json` tested; risk heuristic
  fixed during testing.
- `preflight.py` [tested]: Mumford passes 9/9 exit 0; Ella rejected 2/8 exit 1
  with 6 correct FAILs; Slash 5/6 fails on locked brief; `--json` tested.
- Campaign data = **live check of public Content Rewards pages 4 Dec 2026** (no
  login): Mumford ACTIVE $2/1K, spent $2.782/$12.431, remaining $9.649, 58 creators;
  Ella ACTIVE $3/1K, spent $1.666/$4.144, remaining $2.478, 30 creators; Slash
  ACTIVE $3/1K, spent $1.060/$1.825, remaining $765, 5 creators. Own account
  join/submission status + Slash application form CANNOT be checked without
  login (not part of this test).

### 3.5 clip-qa-gate
- **PASS 14/14 on a correct synthetic clip** (loudnorm measured −14,0 LUFS exactly via
  ebur128); **5 FAIL cases correctly detected** (wrong resolution, silent
  audio, black frame, caption out of zone, frozen frame); preset switch works
  (shorts-only PASS, cross-post FAIL for y1560).
- **2 parser bugs found + fixed during testing** (multi-line silencedetect;
  freezedetect without freeze_end). Clipping thresholds fixed (PASS ≤ −1 dB,
  WARN −1 to −0,5 dB, FAIL ≥ −0,5 dB).
- E2e bugs E3/E4/E5 (§1.2) found afterwards by the coordinator — fixed
  + retested (PASS 14/14, §1.1).

### 3.6 clip-performance-loop
- `analyze_metrics.py` [tested] on a 10-row synthetic CSV, exit 0; FAIL-column
  parsing bug found + fixed during testing.

### 3.7 youtube-clipping
- **Heatmap re-verified live 4 Dec 2026**: peak 11759–11935 value 1,0
  exactly matching the audit; views changed 6,62 jt → 6.634.959 — proof views
  must not become a rule.
- moments.json schema verified with `json.loads`; specific examples moved to a
  dated appendix (`references/examples-2026-12-03.md`).

### 3.8 fyp-strategy
- No automatically testable code — content is a hook library (11 patterns +
  BEFORE/AFTER examples + rationale + when NOT to use + how to measure) and
  experiment design (single variable, sample ≥5/condition, median decision
  threshold ≥5 percentage points). 0 "guaranteed FYP/viral" claims (lint-checked).

## 4. Repo lint

```bash
python3 scripts/lint_skills.py   # 4 Des 2026 (dijalankan ulang koordinator lanjutan)
# Hasil akhir v3: 0 GAGAL, 0 peringatan — 85 file .md diperiksa
#   (v2 berakhir 0 gagal, 2 peringatan; kedua file sudah di bawah batas:
#   skills/clip-production/SKILL.md 300 -> 180 baris,
#   skills/clip-performance-loop/SKILL.md 294 -> 280 baris)
```

Repo v1 baseline (before refactor): 41 failures. Lint checks: frontmatter
`name`/`description`; `SKILL.md` ≤300 lines; valid relative links; no personal
paths (`/home/`, `/Users/`, real emails — system addresses no-reply@whop.com +
noreply@contentrewards.com allowlisted); campaigns have `status:` +
`last_verified:` and are not expired in the active section; every ffmpeg/yt-dlp/Remotion
recipe has a status label nearby.

## 5. NOT yet tested / still `[needs-verification]`

Full list: `docs/AUDIT.md` §11 (15 items). Most important:
- Zoompan `d=1` on real footage (not reproduced on synthetic).
- Explicit ASS PlayRes on real clips (readability over busy gameplay).
- Organic safe zones per platform (repo numbers come from ad templates).
- Organic bitrate/file-size limits per platform.
- All three campaign deadlines (Mumford: brief says 31 May 2026 but the campaign
  is live — treat as "until the budget runs out" until other proof exists).
- Latest reused/unoriginal rules; TikTok Studio 30 vs 60 min; official −14 LUFS;
  Montserrat "61%/34,8%" statistics; Whop "review 24–48 jam";
  `fadewhite`/`fadeblack` xfade; split-bagi-dua on a real podcast clip
  (still `[draft]`); `sync_words.py` `small` model on real TTS audio.

## 6. Phase 1 — research (4 Dec 2026, `docs/RESEARCH-2026-12.md`, 58 KB)

Web research + tooling tests on the VM. Environment (§0): Python 3.12.3, ffmpeg 8.1.2,
Node v24.22.1, faster-whisper 1.2.1 (via user-site PYTHONPATH); RAM VERY
TIGHT during research (`free` 122–371 MB, `available` 560–1.042 MB, total 7,7 GB)
— all tooling tests run ONE AT A TIME, not parallel; CPU-only,
no GPU/hwaccel; spacious disk (128 GB available).

- **Tooling installed:** opencv 5.1.0 + pytest 9.2.0 (by the coordinator,
  before research); scenedetect 0.7.3, mediapipe 1.2.3, matplotlib 3.11.2
  (user site, during research); system libs `libegl1` + `libgles2` via apt
  (**NOT persistent if the VM is replaced** — see RESEARCH §4.5).
- **Environment pitfalls (§0, tested):** numpy 2.5.5 (brought by opencv 5.1.0)
  vs scipy 1.11.4 — pip complains `scipy requires numpy<1.28.0`
  (conflict warning, not fatal for §4 tests; Phase 2 scripts using
  scipy must be tested explicitly). System matplotlib 3.6.3 BROKEN with
  numpy 2.x (`numpy.core.multiarray failed to import`) — fixed
  with matplotlib 3.11.2 in user site; scripts importing matplotlib
  must use user-site PYTHONPATH. pip `TMPDIR` must be on the home disk
  for large wheels (torch 888 MB failed installing via /tmp tmpfs).
- **Research contents (§1–§5):** §1 latest specs + policies (durations,
  Nov 2026 organic safe zones, YouTube recommended bitrate, 2025–2026
  inauthentic/reused policy, May 2026 AI labels, YPP 2027, TikTok
  Studio 30-vs-60, −14 LUFS as practice); §2 officially stated ranking
  signals; §3 2026 short-form editing practice (including
  Montserrat "61%/34,8%" — both numbers sourced from Submagic, §3.4;
  text-size benchmark 7–9% of frame height, §3.2); §4 local tooling
  (faster-whisper numpy path, YuNet confidence last index,
  scenedetect, MediaPipe, WhisperX 3.8.6); §5 TTS + safely licensed SFX/music
  (Piper `news_tts` **PROHIBITED for monetized content** —
  non-commercial; commercial narration = ElevenLabs or Google Cloud TTS).
- **Phase 1 final status (§6, against AUDIT.md §11 — 15 items):**
  fully closed 6 (#2 libass quirk, #5 Mumford live, #6 Ella live,
  #8 reused/unoriginal, #11 Montserrat, #13-partial minimum duration);
  partially closed 6 (#3 organic safe zones, #4 bitrate/file limits,
  #7 Slash 200rb+, #9 TikTok Studio 30-vs-60, #10 official −14 LUFS,
  #12 tool versions); **still open 3** (#1 zoompan `d=1` on real
  footage, #14 Whop "review 24–48 jam", #15 `fadewhite`/`fadeblack` xfade).
  The rest close only via Phase 3 real-clip tests / the next brief.
- **NOT done in Phase 1:** `references/platform-specs.md` +
  `references/policies.md` NOT yet updated from RESEARCH §1 (headers
  still `last_verified: 2026-12-03`, `expires: 2027-03-03`; no
  Fernya quotes) — see §11. Per-skill implications in RESEARCH §7.

## 7. Phase 2 — v3 per-skill tests (4 Dec 2026)

New tests = `tests/test_*.py` files (20 files, 284 `def test` functions;
with parametrization: 358 items collected, 3 deselected network —
see §9). Test function names below were read from the test files; passing
is proven by the §9 suite, not per-function claims.

### 7.1 youtube-clipping — `find_moments.py` (new) + `test_find_moments.py` (29 functions)
- Multi-signal signals: heatmap (highest peak), audio energy
  (peak/spike, pause-then-burst, energy series from synthetic WAV),
  transcript (SRT/words, sentences, hook score — questions beat
  plain statements), comments (signal boost), scene change.
- Moment rubric: emotional beats vs flat, pronoun-at-start penalty,
  no transcript = neutral + flagged; risk detection; criteria +
  copyright mapping; smart cut (starts at sentence start, cold-open
  suggestion, no transcript = symmetric); sorted candidates + moments.json
  validation; config weights (default + custom normalized).
- CLI: help, synthetic SRT+WAV, config weights reflected, missing input
  fails. **Real clips:** `test_real_local_clip`,
  `test_real_speed_clip_audio_whisper_tiny` (real Speed audio, Whisper
  tiny), `test_real_heatmap_speed_full_video` (full Speed video heatmap).

### 7.2 clip-production — `clipkit.py` (new, orchestrator) + 6 new scripts + `test_clipkit.py` (22 functions)
- `clipkit.py` v3.0.0: one command URL/moments.json → final clip +
  upload package; `--all` batch (concurrency 1); `--resume`; local
  `--source`; `--find-moments`; `--layout` (v3-split/vertical-crop/
  split-bagi-dua/blur-bg/pip); `--platform` → automatic caption preset
  (D6: shorts → shorts-only; tiktok/reels/auto → cross-post);
  explicit `--preset` wins; `--campaign`; `--loop-mode`;
  `--encoding` (crf/bitrate); `--whisper-model` (default small).
- New scripts: `remove_deadair.py` (10 test functions: silence detection,
  fillers, dramatic pause kept, micro segments discarded, filter
  chain, 60fps short first segment), `auto_punch.py` (6: loud vs soft
  word energy, emphasis words, minimum distance between punches,
  no emphasis = copy), `hook_reorder.py` (11: densest hook
  window, reorder rules, segment plan, no reorder if the hook is
  already at the front, ASS output, **make_ass default = cross-post**,
  hook style in safe zone, **real B1 clip test**),
  `reframe.py` (12: EMA smoothing, carrying missing frames, pan speed
  limit, face crop, 2-vs-1 speaker clusters, **synthetic split-bagi-dua
  + white divider**, synthetic blur-bg, **YuNet detects B1 frame
  facecam**, **real A3 clip split-bagi-dua**), `loop_ending.py`
  (tested via `test_upload_package.py`: crossfade preserves duration,
  closing-line adds a card, too short fails),
  `upload_package.py` (11: metadata schema, checklist, candidate times
  from emphasis, flat frames, CLI, synthetic package).
- **Caption preset defaults unified (Phase 0 finding #2):**
  `make_ass.py` AND `qa_check.py` both default to `cross-post`
  (tested by `test_make_ass_default_is_cross_post` +
  `test_hook_reorder_real_b1` + `test_make_ass_cli_default_and_platform`).
- Export target (RESEARCH §1.7 #4): H.264 High Profile, 1080p SDR
  8 Mbps @30fps / 12 Mbps @60fps, AAC-LC 48 kHz 384 kbps, MP4 faststart.
- New pitfalls documented: faster-whisper numpy path (§4.1);
  YuNet confidence last index (§4.4).

### 7.3 editing-advanced — component library + SFX kit + `test_pacing_report.py` (12 functions)
- New Remotion components (9): BlurFocus, DynamicCaption, FreezeFrame,
  GrowEffect, KineticType, OverlayGraphic, PillCaption, ProgressBar,
  TiltCard. New recipes (4): gaming-stream-reaction, quote-motivasi,
  review-produk-singkat, tutorial-before-after (7 recipes total).
- Style presets (5 YAML + README): fakta-listicle, gaming-hype,
  musik-perform, podcast-clean, storytelling.
- SFX kit (`sfx/`): `assets.yaml` (assets per role + Pixabay /
  Mixkit / Freesound-CC0 licenses + `status:`), `synth_sfx.sh` (synthesis
  fallback), README. `hit` role added (see §8 Defect 3).
- `pacing_report.py` (new): clean pacing passes; long static shot
  WARN; effect transitions WARN but hard cuts do not; shots from cuts; max
  transitions per window; CLI (shots/cuts JSON + fail flag).
- Karaoke = color change ONLY (v2 rule kept; Remotion
  template fixed in v2, §3.3).

### 7.4 fyp-strategy — ID hook library + `score_hook.py` + `test_score_hook.py` (10 functions)
- Hook library (`references/hook-library.md`): **33 Indonesian patterns**.
  Status: **`[menunggu-review-penutur-asli]`** — written in Indonesian,
  BUT the "natural" claim is **not** written `[tested]` until the
  repo owner (native speaker, D12) reviews it. Without that review, the patterns
  are only "written", not "verified natural".
- `score_hook.py`: score cases, good hook without suggestions/clickbait, bad
  hook with suggestions, clickbait flagged + penalized, trigger detection per
  type, generic/weak openers, variants change exactly one variable,
  CLI (JSON + text + demo).
- Universal percentage thresholds REMOVED/prohibited (no official numbers,
  RESEARCH §2.4). Official ranking signals entered as FACTS (§2.1–2.2).
  Series playbook: 30–45 sec episodes, 2–3 sec recap, specific
  cliffhanger, Ep1→2 conversion as vital sign. 07:00+19:00 schedule
  stays an experiment (D7).

### 7.5 clip-qa-gate — pixel measurement + mock UI + hook/pacing + `test_qa_check.py` (31 functions)
- **Pixel-measured** caption check (`caption_pixels`, luma threshold +
  `_glyph_x_range` — see §8 Defect 2): measured glyph bottom edge,
  measured 1 line, contrast; NOT OCR (stated in the check detail).
- Platform UI mocks (`ui_overlay`, `UI_ZONES`): TikTok right buttons
  x940 y840 w140 h720; Shorts x945; Reels x960 (Fernya organic numbers,
  Nov 2026 Shorts + strict ad-template mode, RESEARCH §1.2).
- Heuristic hook check + pacing (scene-detection threshold 0,4
  `[needs-verification]` — stated in the check detail) + "reused" WARN check
  (someone else's watermark / no creative edit).
- **Check-count definition unified (Phase 0 finding #3):** 20 checks total
  in the report (`total_checks: 20`; v2 "14 checks" = old counting method
  where `check_container` = 5 sub-checks — not a bug, definition now
  consistent in `qa-checks-detail.md`).

### 7.6 clip-performance-loop — import + retention curve + `test_analyze_metrics.py` (36 functions)
- `import_metrics.py` (new) + `retention_curve.py` (new):
  import starts from manual CSV (D5, no credentials); import formats
  documented (`references/import-formats.md`); retention curve →
  per-second edit suggestions (`references/retention-curve.md`); winners →
  `winners.md` + rubric-weight proposals (procedure only, NOT invented
  weights — R8).
- Comparator: own channel median; Buffer/FeedHive/Socialinsider data
  is external context only, not a target (RESEARCH §2.3).

### 7.7 remotion-shorts — 4 new compositions + ID TTS + `test_remotion.py` (11 functions)
- New compositions: QuoteShort, RankingShort, StoryShort,
  ReactionOverlay (5 total with FactsShort). `formats.ts` (new).
- `sync_words.py`: alignment uses script text, interpolation of missing
  words, reads script fact markers, max 5-word chunks. `duck_music.py`
  (new): ducking expressions + intervals, synthetic tests.
- ID TTS: ElevenLabs stays primary; **Piper `news_tts` PROHIBITED for
  monetized content** (non-commercial, RESEARCH §5.1).
- `sync_words.py` `small`-model test on real TTS audio = Phase 3 (§10).

### 7.8 whop-clip-ship — ROI + preflight + tracker + `test_preflight.py` (28 functions)
- **Ella watermark bug FIXED (Phase 0 finding #1 + D11):**
  old preflight FAILed any watermark except `"none"`,
  including `"clip-ship"`, even though Ella ALLOWS The Clip
  Ship watermark. Now per-campaign: `test_ella_clipship_watermark_allowed`
  (passes), `test_mumford_clipship_watermark_rejected` (rejected),
  `test_ella_other_watermark_rejected`, `test_mumford_none_watermark_passes`,
  `test_allowed_watermarks_table`. Regression tests exist.
- Preflight additions: someone else's watermark + AI label checks (realistic-AI
  content, RESEARCH §1.5); account checks (both connected pass,
  missing = WARN not FAIL, one missing fails, account list passes);
  duplication (submission ID, URL, against the real tracker); daily limit;
  real-file probe (duration match/fail, video-only without audio fails,
  landscape fails, missing file fails, no file = WARN); tracker CLI
  flag.
- ROI: 3 scenarios (pessimistic/realistic/optimistic), capped at max payout,
  per-hour scale; `assess` covers ROI + net rate; tracker CSV new
  columns + real rows.
- Campaign data: `last_verified: 2026-12-04` (live check of public Content
  Rewards pages 4 Dec 2026 00:10 — Mumford ACTIVE remaining $9.649 / 58
  creators; Ella ACTIVE remaining $2.478 / 30 creators; Slash ACTIVE remaining $765 /
  5 creators, candidate). "31 May 2026" CANNOT be used as a
  deadline (AUDIT §15).

### 7.9 Repo-level — tests/ + CI + eval + fixtures (D9)
- `tests/`: 20 test files + `conftest.py` + `README.md` + `fixtures/`
  (manifest.yaml + fetch-fixtures.sh + verify-fixtures.sh +
  ATTRIBUTION.md + `.gitignore`; videos NOT committed).
  Fixtures downloaded + sha256-verified (307 MB):
  A1 Ton Roosendaal `.ogv` 166 MB + `.en.srt` (CC BY, transcript
  ground truth), A3 Robyn Grant 49 MB, C1 Daryl Braithwaite 31 MB,
  C2 Burn – 24 Bassoons 63 MB (all CC BY via Wikimedia Commons).
  (b) stream+facecam = local files only (B1 Speed 52 sec 1080p60,
  B2 Windah COD 48 sec 1080p60 + transcript/SRT already exist).
- `.github/workflows/ci.yml` (new): lint + pytest in CI.
  `config.schema.yaml` (new) + `config.example.yaml` (updated).
- `docs/EVAL.md` (new): trigger keywords per skill (8 skills,
  tested by `test_eval.py` 4 functions: every skill has a trigger,
  description contains the trigger, not empty trigger bait,
  youtube-clipping mentions moments.json).
- `test_cross_skill_consistency.py` (10 functions), `test_frontmatter.py`
  (5), `test_lint.py` (2), `test_links.py` (8; 2 of them network).

## 8. Fixes for 3 QA defects (4 Dec 2026 — after Phase 2)

Found during post-Phase 2 QA testing (defect-QA coordinator). Files
changed (10 files, `/tmp/defectqa-paths.txt`): `make_ass.py`,
`qa_check.py`, `sfx/assets.yaml`, `sfx/README.md`,
`clip-production/SKILL.md`, `clip-qa-gate/SKILL.md`, `README.md`,
`README.en.md`, `tests/test_scripts_smoke.py`, `tests/test_qa_check.py`.
End-to-end evidence in `~/workspace/defect-qa-evidence/` (baseline + fix;
original paths `/tmp/defect-baseline/`, `/tmp/defect-fix/` — no longer exist,
only saved copies of ASS evidence + QA reports + summary + logs remain).
Versions after the fix: clip-production 2.2.1, clip-qa-gate 0.2.1.

### Defect 1 — caption chunks did not limit pixel width [tested — unit + regression]
- **Problem:** old chunking (max 4 words / 42 characters) did NOT
  limit pixel width: 4 long words ("whiskers because Harry",
  PIL 1123 px) rendered ~722 px wide (xmax ~x901 — 39 px from
  the TikTok right rail x940); a slightly longer chunk FAILs
  `ui_overlay` in qa_check.
- **Fix (`make_ass.py`):** chunking based on RENDERED pixel
  width: render width = PIL advance length (Montserrat
  ExtraBold, FontSize 88) × `RENDER_WIDTH_FACTOR = 0.66` (factor
  measured 0,641–0,645 on this VM — ffmpeg 8.1.2 + libass: 6 texts ×
  2 sizes + 14 real A3 events + 3 A3 clip events 60–70, prediction vs
  qa_check x_range ≤ 5 px; 0,66 = rounding up + libass HarfBuzz kerning
  margin vs PIL + edge anti-aliasing). `MAX_CHUNK_RENDER_PX =
  760` → centered text (Alignment 2, x=540) → xmax = 540 + 760/2 =
  920 < TikTok rail x940 (strictest `UI_ZONES` zone; Shorts x945,
  Reels x960 looser), xmin = 160 > MarginL 40, and < 1000
  (MarginL/R area width) so libass never wraps a chunk
  into 2 lines. Fallback without font metrics: `FALLBACK_MAX_CHARS = 20`
  (measured from real A3 renders: chunks ≤ 22 characters all ≤ x901;
  20 gives margin — EMPIRICAL LIMIT, not a guarantee).
- **Unit evidence (`tests/test_scripts_smoke.py`):**
  `test_make_ass_chunk_width_pixel_limit` — "whiskers because Harry
  Potter" MUST split into 2 chunks, each chunk ≤ 760 px; 4 ordinary words
  stay 1 chunk. `test_make_ass_chunk_a3_study_evolution` (regression) —
  A3 window 60–70 words (real Whisper tiny transcript, baseline
  4 Dec 2026): "study the evolution of" stays 1 chunk, "whiskers
  because Harry" stays 1 chunk, ALL chunks ≤ 760 px.
  `test_make_ass_chunk_fallback_no_font_metrics` — without PIL/font,
  chunks ≤ 20 characters (except a single lone word).
- **Honest note (W8):** the baseline test on A3 window 60–70 words
  (real transcript) **did NOT reproduce the `ui_overlay` FAIL** — the
  "whiskers because Harry" chunk rendered xmax ~x901, still 39 px from
  rail x940. Defect 1 is proven at **unit level** (a 4-long-word chunk
  > 760 px MUST split) + 60–70 window regression, and end-to-end
  **PASS→PASS** (a3test-00: baseline PASS_WITH_WARNINGS → fix
  PASS_WITH_WARNINGS; a3test-01: baseline FAIL → fix PASS — but
  that FAIL was Defect 2, not Defect 1). A 39 px margin is too thin
  for a guarantee — hence the hard 760 px limit. Do NOT claim
  Defect 1 ever went "FAIL→PASS" end-to-end: no such evidence exists.

### Defect 2 — false `ui_overlay` FAIL: pixel bbox too wide [tested — FAIL→PASS]
- **Problem:** baseline a3test-01 `ui_overlay` check FAIL: "caption
  menabrak zona UI tiktok 'tombol kanan' (y840-1560) [piksel]".
  Cause: `analyze_caption_band` counted ALL bright pixels in the
  band as text width — bright animal fur in the background was counted
  and gave x_range (300, 1023) in the real A3 220–230 frame (t=1,69),
  even though the text was only x300–500.
- **Fix (`qa_check.py`):** `_glyph_x_range(cand, groups, y0,
  x0, np)` (def line 847, used line 987) — only columns with
  enough pixel support count (threshold max(5, 15% × group
  height)); background clumps passing the threshold but far apart are discarded
  (densest cluster wins).
- **Unit evidence (`tests/test_qa_check.py`):**
  `test_glyph_x_range_pure` — 60-row × 500-column band, glyph group
  frame rows 1010–1050 (height 41 → threshold 6 px/column): text
  x100–199 (30 px/column) → (100, 199); scattered fur x300–309
  (4 px/column) ignored; dense clump x400–449 (30 px/column,
  50 columns, separated by 200 px + smaller) still discarded, text wins;
  no column passes → None.
  `test_analyze_caption_band_x_range_ignores_fur` (synthetic frame) —
  glyph 'H' x300–500 + scattered bright fur x900–1030 on the same
  rows: x_range MUST stay ~x300–500 (measured xmin 295–305,
  xmax 490–510), NOT extend to x1026.
- **End-to-end evidence (FAIL→PASS):** clip a3test-01 (A3 Robyn Grant,
  window 220,0–230,0, 10 sec, podcast-clean style, cross-post preset):
  baseline `final_qa_report.json` verdict **FAIL** (19 checks: 18 PASS,
  0 WARN, 1 FAIL `ui_overlay`, 1 SKIP compliance) → after the fix
  verdict **PASS** (19 PASS, 0 WARN, 0 FAIL, 1 SKIP; auto_score
  19,0/19). `caption_pixels` PASS in both runs (measured glyph bottom edge
  y1231 ≤ y1248, contrast 11,12). a3test-00 PASS_WITH_WARNINGS in both runs
  (2 WARN: freezedetect 3 frozen intervals longest
  0,76 sec; pacing LONG_STATIC_SHOT — not a defect).
- **Note:** the fix run briefly showed a3test-00 `status=failed`
  in one `run.log` (total 310,49 sec) — that was a separate resume run
  hitting an hwaccel/nvenc flake (see §9 + §10); the fix run's
  `run_summary.json` (total 60,38 sec) records a3test-00 ok + a3test-01 ok.
  The flake is recorded, not hidden.

### Defect 3 — SFX `hit` role referenced by 4 presets but missing from `assets.yaml` [tested — suite]
- **Problem (inconsistency, not a crash):** 4 style presets use the
  `hit` role (`gaming-hype.yaml` clutch_kill, `musik-perform.yaml`
  punchline_lirik, `podcast-clean.yaml` punchline,
  `storytelling.yaml` eskalasi) + editing-advanced SKILL.md §6/§102
  mentions whoosh/riser/hit — but `sfx/assets.yaml` did not
  define a `hit` role (only `thump`). The only thing handling
  it was a `hit`→`thump` alias in `clipkit.py`
  (`SFX_KIT_ALIASES`, line 616; `_kit_name` line 685) — a workaround
  in the wrong layer (styles/sfx belong to editing-advanced, outside
  clipkit's scope — admitted in that code's own comment).
- **Fix (`sfx/assets.yaml` line 67):** `hit` role entry
  added — its sound is the SAME as `thump` (one kit file
  `thump.wav`, not a new file — do not synthesize a separate hit.wav);
  `synth_fallback: thump.wav`; `status: perlu-verifikasi`.
- **Evidence:** the clipkit gaming-hype style pipeline (using `hit`) passes
  in the suite (§9; `test_clipkit.py` + style validation
  `test_...validate_style...` — the `hit` role now passes
  `load_sfx_roles()` directly from assets.yaml, not only via the alias).
- **Remaining:** the `SFX_KIT_ALIASES = {"hit": "thump"}` alias in clipkit.py
  STILL EXISTS (redundant, harmless — `_kit_name("hit")` →
  "thump", identical behavior since the sound is the same). Cleanup
  candidate, not a blocker.

## 9. Full v3 test suite (pytest, 4 Dec 2026)

Command: `./run_tests.sh` (= `python3 -m pytest`, default `-m "not
network"`; PYTHONPATH user site di-set skrip). `TMPDIR` must be on the home
disk (not the 512 MB /tmp tmpfs) — see below.

- **Previous run (defect-QA coordinator,
  `~/workspace/defect-qa-evidence/fix/full-suite-2.log`): 344 passed,
  10 skipped, 3 deselected, 1 xfailed in 19:18 (1158,30 sec).**
  3 deselected = network marker (`test_find_moments.py:489`,
  `test_links.py:61,71`). 10 skipped = environment conditions (model/
  fixture unavailable on the VM — detailed in the log).
- **First run (fix/full-suite.log) FAILED because /tmp filled up:**
  `OSError: [Errno 28] No space left on device` in setup of
  `test_golden_readability_pass` (`tmp_path_factory.mktemp` in
  `/tmp/pytest-of-root/pytest-5`) — proof the 512 MB /tmp tmpfs is not
  enough for the suite; mitigation = `TMPDIR` on the home disk (used by the second
  run + this re-run).
- **Confirmation re-run (continuation coordinator, 4 Dec 2026, 23:10–23:29 UTC):
  344 passed, 10 skipped, 3 deselected, 1 xfailed in 19:39
  (1179,17 sec)** — EXACTLY THE SAME counts as the previous run (344/10/3/1;
  only 21 sec slower). Same command (`./run_tests.sh`), `TMPDIR`
  on the home disk (`~/workspace/v3-phase3/pytest-tmp`, 372 MB used),
  log `~/workspace/v3-phase3/full-suite-rerun.log`. Note: this run was
  slower in the middle (`test_clipkit.py` real B1 clip e2e: Whisper small
  transcription + v3-split render ~8 minutes) — not stuck; `test_qa_check`
  + `test_remotion` are also heavy (renders). No nvenc flake in this
  suite (renders use libx264).
- **Final re-run after the loudnorm.sh fix (continuation coordinator,
  4 Dec 2026, 00:45–01:04 UTC): 344 passed, 10 skipped, 3 deselected,
  1 xfailed in 19:22 (1162,54 sec)** — EXACTLY THE SAME counts as
  both previous runs (344/10/3/1); 0 FAILED, 0 ERROR. Command
  `./run_tests.sh -v`, `TMPDIR` on the home disk, log
  `~/workspace/v3-phase3/full-suite-final.log`. Code changes since the
  previous run: only `loudnorm.sh` (single-pass fallback) — no
  regression. `test_sync_words_real_tts_small` (Piper + ElevenLabs,
  small model) + `test_sync_words_elevenlabs_matches_production_words`:
  all three PASSED (see §11 — the sync_words item is CLOSED by the suite).
- **Targeted defect tests (parent-verified, 4 Dec 2026):
  `pytest tests/test_qa_check.py tests/test_scripts_smoke.py` —
  55 passed, 2 skipped** (31 + 26 functions = 57 items; covering all
  Defect 1 + Defect 2 tests in §8).

## 10. Phase 3 — 3 real validation clips (4 Dec 2026)

All clips via `clipkit.py` v3.0.0 (concurrency 1, CPU-only, no
GPU; output on the home disk, not /tmp). **Result: 3/3 clips pass the QA gate
— all PASS_WITH_WARNINGS, auto_score 18,5/19.** One backup clip
(B2) also passes (18,5/19). No hwaccel/nvenc flake in Phase 3
(0x; all renders use libx264 — `--resume` mitigation ready but not
needed).

| Clip | Source / window | Style + layout | Duration | QA verdict (score) | Loudness / TP | Glyph bottom |
|---|---|---|---|---|---|---|
| (a) A1 podcast | Ton Roosendaal, 560,6–590,3 (29,7 sec) | podcast-clean + split-bagi-dua | 29,80 sec | PASS_WITH_WARNINGS (18,5/19) | −14,0 LUFS / −2,4 dBTP | y1222 ≤ y1248 |
| (b) B1 stream | Speed GTA 6, 13,0–24,7 (11,7 sec) | gaming-hype + v3-split | 10,40 sec | PASS_WITH_WARNINGS (18,5/19) | −15,0 LUFS / −1,2 dBTP | y1232 ≤ y1248 |
| (c) C2 music | Burn – 24 Bassoons, 290,0–333,5 (43,5 sec) | musik-perform + vertical-crop | 42,00 sec | PASS_WITH_WARNINGS (17/19) | −15,0 LUFS / −1,8 dBTP | — (Hook only; no bottom caption) |
| backup B2 | Windah COD, 28,5–48,0 (19,5 sec) | gaming-hype + v3-split | 19,60 sec | PASS_WITH_WARNINGS (18,5/19) | −13,7 LUFS / −1,2 dBTP | y1245 ≤ y1248 |

Files: `~/workspace/v3-phase3/clips/<id>/` (final.mp4 + qa/ +
upload_package/ + SUMMARY.md per clip). Proposed `[TEST v3] ` titles/descriptions
are in each clip's SUMMARY.md (PRIVATE upload to ClipRush
Clips by the parent, revision D10).

### (a) Podcast A1 — Ton Roosendaal (CC BY, `.srt` = ground truth)
- **Attempt 1 — FAILED at [render]** (23:36–23:39 UTC, 164,74 sec):
  `render_clip.sh` failed (rc=234) — `[Parsed_crop_3] Invalid too big
  or non positive size for width '960' or height '1080'` — `BOT_CROP`
  default `960:1080:960:0` (render_clip.sh line 37) assumes
  1920x1080 input; A1 source 1280x720 → 960x1080 crop at x=960 goes out of
  frame. `reframe.json`: top_crop `562:500:140:0`, bot_crop `null` →
  clipkit does not pass `--bot-crop` → 1080p default used.
  **BUG (not a flake): the split-bagi-dua layout does not tolerate <1080p input;**
  the 720p case was never tested (suite only 1080p: synthetic
  1920x1080 + A3 1920x1080). Also: the bottom-panel design for 1
  speaker is undefined ("default bottom panel" = the right half of the
  frame). `render_clip.sh`/`clipkit.py` NOT changed (out of
  scope). Mitigation without code changes: attempt 1 window (29,72 sec,
  1280x720) upscaled to 1920x1080 (`window-1080p.mp4`) + moments.json
  shifted to 0–29,7 (`moments-a1-window.json`). (Attempt to upscale the
  ENTIRE 701 sec source cancelled — a VM reboot at 23:56 UTC killed
  ffmpeg at 268 MB; the partial file without moov was deleted.)
- **Attempt 2 — RESULT: OK** (00:00–00:09 UTC, 504,57 sec):
  status=ok, QA PASS_WITH_WARNINGS (render 102,29 sec). final.mp4
  1080x1920 H.264 + AAC, 29,80 sec, 25 fps, 25,2 MB. Complete upload
  package. QA: 18 PASS, 1 WARN, 0 FAIL, 1 SKIP; auto_score 18,5/19.
  Loudness −14,0 LUFS ✓, TP −2,4 dBTP ✓. caption_ass PASS
  (22 Dialogue, estimated bottom edge y1248 = exactly at the
  cross-post limit); caption_pixels PASS (measured glyph bottom edge y1222 ≤
  y1248, 2 measured lines, contrast 6,65). Pacing WARN: 1 shot,
  0,0 cuts/minute, longest shot 29,8 sec (LONG_STATIC_SHOT +
  SPARSE_VISUAL_CHANGE — normal for a static talking head). SKIP
  compliance (no --campaign). av-sync: difference 0,0427 sec
  (tolerance 0,060) — OK.
- Transcription: Whisper small 79 words (window) + 79 words (final,
  after reorder — reorder does NOT discard words). Hook 5,64–8,64 sec
  ("Of course, I wouldn't do this if it would be easy, right?")
  moved to 0–3 sec (hook_plan.json). vs `.srt` ground truth: content
  matches (same sentences); the SRT opening words ("I really want the
  internet...") are indeed OUTSIDE the window (cue 555,97–562,09; window
  starts 560,6 — Whisper correctly starts from "moment in history").
  Small spelling/number differences are normal ("5,000" vs "5000", "Okay" vs
  "aha", "That's the 10" vs "Let's do 10").
- reframe (1080p): **2 speakers detected (cluster-x)** — top_crop
  `204:182:268:15`, bot_crop `756:672:312:97` (vs attempt 1 at 720p:
  1 speaker, top_crop `562:500:140:0`, bot_crop null). OBSERVATION:
  top panel = tight face crop 204x182 → upscaled 5,3x to
  1080x960 (soft by construction); bottom panel 756x672 → 1,4x.
  Speaker-count detection DEPENDS on input resolution (1 at 720p,
  2 at 1080p) — recorded as a finding, not a failure (QA passes).
  **D8 (split-bagi-dua option 1 on a real podcast clip): CLOSED** —
  the layout works at 1080p; note: it does not tolerate <1080p input
  (bug above, stays open as a code fix).
- Proposed title: "[TEST v3] Ton Roosendaal: Open Source Film vs Hollywood"
- Proposed description: "Klip uji pipeline clip-agent-skills v3.0.0
  (PRIVATE, bukan konten channel). Sumber: Ton Roosendaal, Blender
  Foundation (CC BY). Momen 560,6–590,3: 'Of course, I wouldn't do
  this if it would be easy, right?' — layout split-bagi-dua, QA
  PASS_WITH_WARNINGS (18,5/19)."

### (b) Stream+facecam B1 — Speed GTA 6 (1080p60)
- **Attempt 1 — FAILED at [loudnorm]** (00:11–00:17 UTC, 355,01 sec):
  path OK up to render (window 11,70 sec, transcribe small 34 words,
  deadair has cuts, hook reorder=no, transcribe-final 28 words,
  punch 2 words, reframe facecam 11 samples -> 268:169:129:671, caption
  28 words, render 1080x1920 10,30 sec). **Deterministic BUG, not a
  flake** — see the Defect 4 subsection below.
- **Resume — RESULT: OK** (00:31–00:32 UTC, 46,94 sec):
  `clipkit.py --resume` (completed steps skipped; starts from
  loudnorm). `logs/loudnorm.log`: two-pass fails (I -14,23, TP -0,88)
  -> single-pass fallback --tp -1,5 PASSES (I -14,63, TP -1,20) ->
  "OK: final.mp4 (fallback single-pass --tp -1.5...)" — the fix is
  proven in the clipkit production path, first attempt, without --tp
  retry. clipkit finished: status=ok, QA PASS_WITH_WARNINGS (38,1 sec).
  final.mp4 1080x1920 H.264 + AAC, 10,40 sec, 60 fps, 10,3 MB. Complete upload
  package. QA: 18 PASS, 1 WARN, 0 FAIL, 1 SKIP; auto_score
  18,5/19. Loudness −15,0 LUFS (ebur128; loudnorm verification −14,63)
  ✓, TP −1,2 dBTP ✓. caption_ass PASS (8 Dialogue, estimated
  bottom edge y1248 = exactly at the cross-post limit); caption_pixels PASS
  (measured glyph bottom edge y1232 ≤ y1248, 1 measured line, contrast
  7,12). Pacing WARN: 1 shot, 0,0 cuts/minute, longest shot 10,4 sec
  (LONG_STATIC_SHOT + SPARSE_VISUAL_CHANGE — normal for static
  gameplay). SKIP compliance (no --campaign). av-sync: difference
  0,0207 sec (tolerance 0,037) — OK.
- Proposed title: "[TEST v3] Speed GTA 6 — Stream + Facecam (clipkit v3)"
- Proposed description: "Klip uji pipeline clip-agent-skills v3.0.0
  (PRIVATE, bukan konten channel). Sumber: IShowSpeed, GTA 6 stream.
  Momen 13,0-24,7 'Oh my God.' — layout v3-split."

#### Defect 4 — loudnorm two-pass DIVERGES on loud input [tested — found + fixed in Phase 3]
- **Problem:** B1 `rendered.mp4` input was already loud (I=-16,14 LUFS,
  TP=-0,17 dBTP). Two-pass (measured_* + offset + linear) DIVERGES —
  measured TP RISES as --tp is lowered (4x clipkit retries all fail):
  --tp -1,5 -> TP -0,88; -2,5 -> -0,82; -3,5 -> +0,63; -4,5 -> +0,79
  (off by 5,3 dB). Two-pass without linear (dynamic) also fails
  (I=-13,59, TP=+0,70). Evidence files: `loudnorm-diag.mp4` (two-pass
  failed, TP +0,79), `loudnorm-dynamic.mp4` (TP +0,70),
  `loudnorm-singlepass.mp4` (I -14,63, TP -1,20; manual QA
  PASS_WITH_WARNINGS 17,5/18) + `qa-manual/loudnorm-singlepass_qa_report.*`.
- **Fix (`loudnorm.sh`, parent decision):** if two-pass verification
  fails, run single-pass (without measured/offset/linear)
  at the requested --tp; if that also fails, try once more
  with --tp 0,5 dB lower; if both fail -> exit 1
  (clipkit still retries with a lower --tp). Two-pass stays
  default (still [tested] on normal input) — fallback ONLY if
  two-pass verification fails. While finding the fix: the temp name
  `${OUT}.singlepass.tmp` made ffmpeg fail to choose a muxer (no
  extension) — changed to `${OUT%.*}.singlepass.tmp.${OUT##*.}` +
  the fallback encode is guarded with `|| { ...; exit 1; }` (set -e would
  kill the script with a vague code if unguarded).
- **Fix evidence (direct tests, before resume):** --tp -1,5 ->
  two-pass fails (I -14,23, TP -0,88) -> single-pass fallback -1,5
  PASSES (I -14,63, TP -1,20), exit 0. Default --tp -1 -> two-pass
  fails (I -14,07, TP -0,84) -> fallback -1 fails (I -14,34,
  TP -0,82) -> fallback -1,5 PASSES (I -14,63, TP -1,20), exit 0.
  Normal A1 input -> two-pass passes first (I -14,01, TP -2,36),
  without fallback, exit 0 (no regression). Test files:
  `test-fixed-tp15.mp4`, `test-fixed-tp10.mp4`,
  `test-sp-tp15.mp4`, `test-sp-tp10.mp4`.
- **End-to-end evidence:** B1 resume (above) — fallback triggered in
  clipkit, passed on the first attempt. B2 (below) two-pass passes
  first (I -13,75, TP -1,17) — fallback not triggered, no
  regression in the normal path.
- **Honest note:** single-pass was NOT made the default —
  it is only proven more reliable on this loud input; two-pass stays
  [tested] on normal input (e2e §6 + A1 + B2). If one day
  single-pass proves more reliable in general, change the default then
  (separate decision).

### (b-backup) Stream+facecam B2 — Windah COD (1080p60)
- **Result: OK** (00:22–00:31 UTC, 523,47 sec): status=ok, QA
  PASS_WITH_WARNINGS. Moment 28,5–48,0 (19,5 sec), v3-split layout,
  gaming-hype style, cross-post preset, Whisper small, id. Path:
  fetch, window 19,50 sec, transcribe small 25 words, deadair without
  cuts, hook reorder=yes, transcribe-final 12 words, punch,
  reframe facecam 20 samples -> 295:186:44:815, caption 12 words,
  render 1080x1920 19,52 sec (107,3 sec). **Loudnorm: two-pass
  PASSES first** (input I=-11,24, TP=-0,15 -> output I=-13,75,
  TP=-1,17) — without fallback. Note: B2 input was also loud (TP
  -0,15) but two-pass converged here; the B1 divergence is
  input-specific, not all loud inputs.
- final.mp4 1080x1920 H.264 + AAC, 19,60 sec, 60 fps, 11,8 MB. Complete upload
  package. QA: 18 PASS, 1 WARN, 0 FAIL, 1 SKIP; auto_score
  18,5/19. Loudness −13,7 LUFS (ebur128; loudnorm verification −13,75)
  ✓, TP −1,2 dBTP ✓. caption_ass PASS (6 Dialogue, estimated
  bottom edge y1248 = exactly at the cross-post limit); caption_pixels PASS
  (measured glyph bottom edge y1245 ≤ y1248, 2 measured lines, contrast
  7,24). Pacing WARN: 1 shot, 0,0 cuts/minute, longest shot 19,6 sec
  (LONG_STATIC_SHOT + SPARSE_VISUAL_CHANGE — normal for gameplay).
  SKIP compliance (no --campaign). av-sync: difference 0,0200 sec
  (tolerance 0,037) — OK.
- **Role:** B1 backup. B1 already PASSED after the loudnorm fix,
  so the 3 Phase 3 clips = A1 + B1 + C2; B2 is passing clip 4
  (backup if B1/C2 have problems during parent review).
- Proposed title: "[TEST v3] Windah COD — Stream + Facecam (clipkit v3)"
- Proposed description: "Klip uji pipeline clip-agent-skills v3.0.0
  (PRIVATE, bukan konten channel). Sumber: Windah Basudara, Call of
  Duty. Momen 28,5-48,0 — layout v3-split."

### (c) Music C2 — Burn, 24 Bassoons (CC BY, non-vocal)
- **Attempt 1 — FAILED at [hook]** (00:34–00:37 UTC, 169,33 sec):
  fetch, window 290,0–333,5 (43,48 sec), transcribe small **2 words**
  (79,2 sec — Whisper small hallucinated 2 Khmer-character words
  "្្្្", detected language "la", at 42,06–43,46 sec, i.e. in
  the final silence), deadair cut the 41,913–43,498 sec silence
  -> duration 41,913 sec (those hallucinated words were INSIDE the
  cut). **FAILED at [hook] — BUG (Defect 5, see below):**
  `hook_reorder.py` failed (rc=2): "jendela hook 42.06-45.06 di luar
  durasi 41.91 dtk".
- **Resume (--skip-steps hook) — RESULT: OK** (00:39–00:43 UTC,
  252,41 sec): hook skipped (a step that MAY be skipped —
  SKIPPABLE in clipkit.py); transcribe-final **0 words** from
  deadair.mp4 (117,5 sec); punch 0 emphasis words (applied,
  1,6 sec, without crashing); reframe vertical-crop subject detected
  (cx 1149) -> crop-x 844; caption clip.ass cross-post preset,
  0 words (ASS only the Hook event "Burn — 24 Bassoons" 0–3 sec);
  render 1080x1920 41,92 sec (60,9 sec); loudnorm (see below);
  QA PASS_WITH_WARNINGS.
- final.mp4 1080x1920 H.264 + AAC, 42,00 sec, 29,97 fps. Complete upload
  package. QA: 15 PASS, 4 WARN, 0 FAIL, 1 SKIP; auto_score
  17/19. Loudness −15,0 LUFS (ebur128) ✓, TP −1,8 dBTP ✓.
  caption_ass PASS (1 Dialogue = Hook event; estimated bottom edge
  y0 — no bottom-aligned caption); caption_pixels WARN (only
  hook text detected in pixels; bottom-aligned caption not
  detected — manual frame check); caption_readability PASS (cap
  height 49 px; contrast not measured in pixels). freezedetect WARN
  (18 frozen intervals, longest 0,77 sec — static concert shot).
  hook_auto WARN (3/4 signals: motion NO — luma difference 1,7 < threshold
  2,0; hook text yes, audio onset yes). pacing WARN (1 shot,
  0,0 cuts/minute, longest shot 42,0 sec). SKIP compliance (no
  --campaign). av-sync: difference 0,0120 sec (tolerance 0,053) — OK.
- **clipkit behavior without words (the finding the phase3-plan sought):**
  transcribe-final 0 words -> punch effectively skipped (0 words) ->
  caption ASS only the Hook event -> QA caption_ass PASS (1 Dialogue),
  caption_pixels WARN (not FAIL). The pipeline does NOT crash on
  non-vocal content; QA passes with reasonable warnings.
- **Loudnorm — fallback proven a 2nd time in production:** QUIET input
  (I=-22,05 LUFS, TP=-6,47 dBTP — the opposite of loud B1).
  Attempt 1 (--tp -1,5): two-pass fails (I -14,31, TP -0,94) ->
  single-pass fallback -1,5 fails (I -14,96, TP +0,14!) -> fallback
  -2,0 fails (I -15,05, TP -0,41) -> exit 1. Attempt 2 (--tp -2,5):
  two-pass fails (I -14,40, TP -0,77) -> **single-pass fallback
  -2,5 PASSES (I -15,15, TP -1,82)** -> exit 0. Note: C2 two-pass
  ALSO diverges slightly (-1,5 -> TP -0,94; -2,5 -> TP -0,77 —
  TP rises as --tp falls, same pattern as B1). Without the fallback,
  clipkit would retry -3,5/-4,5 with two-pass likely
  still failing. Single-pass is NOT monotonic in --tp on this input
  (-1,5 -> +0,14; -2,0 -> -0,41; -2,5 -> -1,82) — the combination of
  two-pass + fallback + clipkit --tp ladder is what is reliable, not
  any single method. Evidence: `logs/loudnorm-attempt1.log` +
  `logs/loudnorm.log`.
- **Manual hook:** `find_moments.py` cannot create a hook without a
  transcript — it gives a placeholder ("Transkrip belum tersedia —
  tentukan hook dari kalimat pertama setelah transkripsi"). Moment 0's hook
  was filled manually with the work title ("Burn — 24 Bassoons") —
  coordinator editorial decision (non-vocal music has no hook
  sentence). Original file saved (`moments-c2.orig.json`).
- Proposed title: "[TEST v3] Burn — 24 Bassoons (momen non-vokal, clipkit v3)"
- Proposed description: "Klip uji pipeline clip-agent-skills v3.0.0
  (PRIVATE, bukan konten channel). Sumber: Burn — 24 Bassoons (CC BY).
  Momen 290,0-333,5 (finale) — layout vertical-crop, musik non-vokal."

#### Defect 5 — hook_reorder fails on non-vocal content [tested — found in Phase 3, NOT fixed (out of scope)]
- **Problem:** `hook_reorder.py` assumes speech exists. (1)
  `auto_hook_window` uses word density as a hook proxy —
  on non-vocal music, Whisper small hallucinates words in
  silence (C2: 2 Khmer words at 42,06–43,46 sec); (2) clipkit
  gives the hook step PRE-deadair `words.json` but its input is the
  POST-deadair file — word timestamps misalign if deadair
  cuts the timeline (C2: those words were cut, file left at
  41,91 sec); (3) no window validation/clamping to file duration
  — window 42,06–45,06 beyond the 41,91 sec duration -> hard-fail
  rc=2. Even without the deadair cut it fails (45,06 > window
  duration 43,48 sec). With 0 words, `auto_hook_window` returns
  None -> "GAGAL: tidak ada kata di words.json" (rc=2).
- **Mitigation (without code changes):** resume `--skip-steps hook`
  (hook is a SKIPPABLE step). The Hook caption still exists (from the moments.json
  hook text). Clip C2 passes QA (17/19) without the hook step.
- **Proposed fix (parent decision, NOT in Phase 3 scope):**
  (a) clamp the hook window to file duration in `hook_reorder.py`
  (shift back to [duration-3, duration] if it overflows); (b) if
  no usable words -> skip reorder (no
  reorder, continue with the file as-is) instead of hard-fail;
  (c) long term: audio-energy-based hooks for non-vocal
  content (not word density). This fix was NOT
  done by the Phase 3 coordinator — it needs a parent decision because it is
  outside `loudnorm.sh` + docs.

### Phase 3 findings (outside the clips)
- **split-bagi-dua does not tolerate <1080p input** (A1 attempt 1, bug —
  see (a); `render_clip.sh`/`clipkit.py` NOT changed, out of
  scope; mitigation: upscale the 720p window -> 1080p). Stays open
  as a code fix.
- **Non-vocal hook (Defect 5, see (c)):** `find_moments.py`
  cannot create a hook without a transcript (placeholder — filled
  manually with the work title for C2). `hook_reorder.py` hard-fails if
  the hook window is beyond duration / there are no words — NOT fixed
  in Phase 3 (out of scope); mitigation `--skip-steps hook`; proposed
  fix recorded in Defect 5 for a parent decision.
- **Loudnorm fallback proven 2x in production (B1 + C2):** B1 loud input
  (I -16,14) + C2 quiet input (I -22,05) — both two-pass
  diverge, both pass via single-pass fallback. The combination of
  two-pass + fallback + clipkit --tp ladder is what is reliable.
- **hwaccel/nvenc flake: 0x in Phase 3** (A1 attempt 2, B1 resume, B2,
  C2 — all renders libx264). `--resume` mitigation ready but not
  needed.
- **Closed by Phase 3:** D8 split-bagi-dua option 1 on a real podcast
  clip (A1, 1080p — see (a)); explicit ASS PlayRes on real clips
  (caption PASS in A1/B1/B2/C2 — measured glyph bottom edge below the
  preset limit in all clips). `sync_words.py` `small` model on real
  TTS audio: NOT by the Phase 3 clips (clips use
  `transcribe_words.py` via clipkit; `sync_words.py` belongs to
  remotion-shorts) — closed by the `test_remotion.py` suite
  (`test_sync_words_real_tts_small`, Piper + ElevenLabs, small model)
  — all three PASSED in the final §9 re-run (see §11).

## 11. NOT yet tested / still `[needs-verification]` (v3 final status)

This list replaces §5 as the final status (closed §5 items are referenced
to RESEARCH §6 / §§6–8 above).

- **NOT done (Phase 1 plan, RESEARCH §7):**
  `references/platform-specs.md` + `references/policies.md` not yet
  updated from RESEARCH §1 (headers still `last_verified:
  2026-12-03`, `expires: 2027-03-03`; without Fernya quotes / YouTube
  recommended bitrate / May 2026 AI labels / YPP 2027). Not a DoD
  blocker, but the v3 PR is incomplete against its own plan — decide
  before/after merge.
- **ID hook library (33 patterns): `[menunggu-review-penutur-asli]`** —
  the "natural" claim must not be written `[tested]` until Rams reviews
  it (D12). Honestly marked in the file + CHANGELOG.
- **Still open from AUDIT §11 / RESEARCH §6:** zoompan `d=1` on real
  footage (#1 — only closed via a Phase 3 real clip if used;
  not used in the 3 Phase 3 clips, so still open); Whop "review 24–48
  jam" (#14 — needs the next campaign brief);
  `fadewhite`/`fadeblack` xfade (#15 — needs an ffmpeg test); organic
  TikTok/Reels safe zones (#3-partial — needs own phone screenshots);
  organic TikTok/IG bitrate/file limits (#4-partial); Slash requirement
  200rb+ views/month (#7-partial — brief locked, cannot be
  verified from the public page).
- **SFX `hit`→`thump` alias in clipkit.py still exists** (redundant after
  Defect 3 — cleanup candidate, §8).
- **Non-persistent environment:** system libs `libegl1` + `libgles2`
  (MediaPipe) via apt are lost if the VM is replaced; user-site opencv/pytest/
  scenedetect/mediapipe/matplotlib are also lost if the VM is
  replaced (reinstall via `pip --break-system-packages` +
  PYTHONPATH — see RESEARCH §4.6 + §0).
- **hwaccel/nvenc flake** (`Cannot load libcuda.so.1`): renders sometimes
  fail then pass via `--resume` — frequency in Phase 3: **0x**
  (all renders libx264; `--resume` mitigation ready but not
  needed, §10). Not a blocker, but `render_clip.sh` is not yet
  made flake-tolerant.
- **Defect 5 — hook_reorder fails on non-vocal content (§10 (c)):**
  NOT fixed in Phase 3 (out of scope); mitigation
  `--skip-steps hook`. Proposed fix (window clamp + no-word
  fallback) awaits a parent decision.
- **split-bagi-dua does not tolerate <1080p input (§10 (a)):** BUG
  (render_crop out of frame at 720p); mitigation: upscale the window.
  `render_clip.sh`/`clipkit.py` NOT changed — stays open
  as a code fix.
- **Closed by Phase 3:** D8 split-bagi-dua option 1 on a real podcast
  clip (A1, 1080p — §10 (a)); explicit ASS PlayRes on real clips
  (caption PASS in A1/B1/B2/C2 — measured glyph bottom edge below the
  preset limit in all clips). `sync_words.py` `small` model on
  real TTS audio: NOT by the Phase 3 clips (clips use
  `transcribe_words.py` via clipkit; `sync_words.py` belongs to
  remotion-shorts) — closed by the `test_remotion.py` suite
  (`test_sync_words_real_tts_small`, Piper + ElevenLabs, small
  model, + `test_sync_words_elevenlabs_matches_production_words`):
  all three PASSED in the final §9 re-run.

## Perf Stage A + Whisper/encode decisions [tested] 2026-12-12

Evidence in `docs/PERF.md` (medians of 3 runs, this VM, contention
logged). Before/after: Whisper beam1 rejected (max start drift
420 ms > 300 ms tolerance, 0 words lost; defaults beam5/VAD off
unchanged); model reuse transcribe total 33.09 -> 25.06 s per
3-clip batch; final encode fast CRF18 -> veryfast CRF18 CPU
82.222 -> 44.164 s, SSIM 0.995808, VMAF unavailable in this ffmpeg;
intermediates fast+AAC -> utvideo+PCM encode+decode CPU
88.2 -> 19.3 s per 14 s step; full f2 pipeline CPU
473.60 -> 165.80 s median, final 12,841,818 -> 11,526,830 bytes,
SSIM after-vs-before 0.974140; AV-sync diff 0.069 -> 0.016 s
(tolerance 0.053 s unchanged), QA reached and passed 3/3.
Stage B gate: encode steps 55% of after CPU incl. QA (render alone
26%); not implemented this run, parity gate recorded in PERF.md.
Lint: 141 .md files, 0 failed, 0 warnings. Pytest subset
(`TMPDIR=$HOME/tmp ./run_tests.sh tests/test_remove_deadair.py
tests/test_hook_reorder.py tests/test_auto_punch.py
tests/test_clipkit.py -q`): 53 passed.
