# clipkit — One-Command Orchestrator

> `scripts/clipkit.py` (v3.0.0, G1) chains the whole clip-production
> pipeline into one command: from URL/`moments.json` to final clip +
> upload package, no manual intervention. `last_verified:
> 2026-12-04` (1 end-to-end clip B1 + 2-moment batch A3 — see
> `tests/test_clipkit.py`).
>
> Top rule: campaign and platform policies beat growth tactics
> (see `../../references/policies.md`). No technique here guarantees FYP/viral.

## 1. Commands

```bash
# One clip from URL + moments.json (normal mode)
./skills/clip-production/scripts/clipkit.py \
  --moments moments.json --url https://www.youtube.com/watch?v=XXXX \
  --out-dir work/klip-01 --style gaming-hype --platform auto

# One clip from a local file (test / fixture — no download)
./skills/clip-production/scripts/clipkit.py \
  --moments moments.json --source tests/fixtures/downloads/a3-robyn-grant-whiskers.webm \
  --out-dir work/a3-00 --style podcast-clean

# Batch: all moments in moments.json, sequentially (concurrency 1)
./skills/clip-production/scripts/clipkit.py \
  --moments moments.json --url https://www.youtube.com/watch?v=XXXX \
  --out-dir work/batch-01 --all --style gaming-hype

# moments.json auto-created first from URL (find_moments.py)
./skills/clip-production/scripts/clipkit.py \
  --find-moments --url https://www.youtube.com/watch?v=XXXX \
  --out-dir work/auto-01 --all

# Run detached (long render) — no interactive input
nohup ./skills/clip-production/scripts/clipkit.py \
  --moments moments.json --url https://www.youtube.com/watch?v=XXXX \
  --out-dir work/klip-01 --all > work/klip-01/run.log 2>&1 &
```

One command = one process; never run two clipkits at once
(tight RAM — render + Whisper together can OOM; `pipeline.concurrency`
MUST be 1).

## 2. Steps run (per clip)

```text
fetch -> window -> transcribe -> deadair -> hook -> punch
-> reframe -> caption -> render -> loop (optional) -> loudnorm
-> qa -> package
```

| Step | What it does (script used — not duplicated) | Output |
|---|---|---|
| fetch | `fetch_source.sh` (URL) or copy file (`--source`) | `source.mp4` |
| window | Pre-trim to a clean file (input seeking, no subtitle filter — trap (e)) | `window.mp4` |
| transcribe | `transcribe_words.py` (`small` model = timing reference; PyAV broken — numpy path via `wave`) | `words.json` |
| deadair | `remove_deadair.py` (cut silent pauses + filler, crossfade ≥10 ms; A/V sync ≤1 frame) | `deadair.mp4` + `deadair_report.json` |
| hook | `hook_reorder.py` (move hook to 0–3 sec if it starts >3 sec) | `hook.mp4` + `hook_plan.json` |
| punch | `auto_punch.py` (zoom punch-in on emphasis words) | `punch.mp4` + `punch_report.json` |
| reframe | Compute layout parameters from YuNet tracking (`reframe.py`: `sample_track`, `face_crop`, `cluster_speakers`) — does **NOT render** | `reframe.json` (+ `reframe_track.json`) |
| caption | `make_ass.py` (karaoke ASS, preset from `--platform`/D6) | `clip.ass` |
| render | `render_clip.sh` (layout + ASS + encoding, 1080x1920, NO seeking) | `rendered.mp4` |
| loop | `loop_ending.py` (only if `--loop-mode` is set) | `looped.mp4` |
| loudnorm | `loudnorm.sh` (two-pass to -14 LUFS, TP ≤ -1 dBTP; clipkit passes `--tp` = limit − 0,5 dB because AAC encoding raises TP ~0,3 dB — see `loudnorm.sh`) | `final.mp4` |
| qa | `qa_check.py` (verdict PASS/PASS_WITH_WARNINGS = pass) | `qa/final_qa_report.{json,md,txt}` + contact sheet |
| package | `build_package()` from `upload_package.py` (imported, not subprocess) | `upload_package/<clip-id>/` |

**Two design decisions (read before changing the order):**

1. **Transcription repeats if the timeline changes.** Dead-air and hook
   reorder shift timing; words from the first transcription no longer
   align. If neither changes the timeline, transcription runs only
   once (`words.json`). If it changes, clipkit re-transcribes
   (`words_final.json`) and punch + caption use words aligned to the
   final timeline. With no words (e.g. instrumental music), caption and
   punch are skipped — the clip still runs, QA without `--ass`.
2. **Reframe does not render.** `reframe.py` and `render_clip.sh`
   both render a full vertical video; running both means a
   double layout. clipkit only computes parameters (face-crop / crop-x /
   top-bot crop) and `render_clip.sh` applies the layout ONCE.
   If the YuNet model is missing or no face is detected, a center
   crop + WARN is used (clip still runs, not a failure).

## 3. Batch, resume, dry-run, logs

```bash
# Batch of just 2 moments (indexes 0 and 2) — run twice, or --all
./clipkit.py --moments moments.json --source src.mp4 --moment-index 0 --out-dir work/x
./clipkit.py --moments moments.json --source src.mp4 --moment-index 2 --out-dir work/x

# Resume: skip finished steps with valid output
./clipkit.py --moments moments.json --source src.mp4 --out-dir work/x --resume
# (without --resume, all steps re-run)

# Dry-run: show the plan without executing
./clipkit.py --moments moments.json --source src.mp4 --out-dir work/x --dry-run
```

- **Resume** uses `<clip-dir>/state.json` + output validation (video:
  ffprobe duration > 0; JSON: parseable; ASS: contains
  `[Script Info]`). A failed step is NOT marked done — fix the
  cause, then `--resume`.
- **Per-clip output structure** (`<out-dir>/<clip-id>/`):
  `source.mp4`, `window.mp4`, `words.json`, `deadair.mp4`,
  `hook.mp4`, `punch.mp4`, `clip.ass`, `rendered.mp4`, `final.mp4`,
  `qa/`, `upload_package/<clip-id>/`, `clipkit.log`, `logs/<langkah>.log`,
  `state.json`, `summary.json`, `moments_clip.json`.
- **Logs:** each step writes stdout/stderr to `logs/<langkah>.log`;
  per-step summaries to `clipkit.log` + stdout. Whole-run summary:
  `<out-dir>/run_summary.json` (status, QA verdict, render time,
  A/V difference per clip).
- **Render time recorded** in `summary.json` (`render_seconds`) and
  `run_summary.json` — pass criterion §5.2.
- **A/V sync is measured from decoded content, not stream duration.**
  MP4 audio stream duration counts AAC priming/padding (~0,02–0,12
  sec) — stream-duration difference can be 0,12 sec while waveforms align
  exactly (cross-correlation lag 0, tested e2e B1). clipkit computes
  audio duration from the decoded WAV sample count; `av_sync_ok` =
  difference ≤ 1 frame + 0,02 sec.

## 4. Style, platform, preset

```bash
--style podcast-clean    # editing-advanced style preset (5 names, see styles/README.md)
--platform shorts        # shorts -> shorts-only preset; tiktok/reels/auto -> cross-post (D6)
--preset cross-post      # explicit, beats --platform and --style
--layout vertical-crop   # force layout (beats moment/style/config)
--encoding bitrate       # official YouTube target (8 Mbps <=30fps / 12 Mbps >30fps)
--whisper-model tiny     # quick tests only (less accurate timing)
--campaign mumford       # campaign compliance check in QA
--loop-mode crossfade    # loop ending (none = unused)
--skip-steps punch,loop  # skip optional steps (only: deadair,hook,punch,reframe,loop)
```

`--style` selects: default layout from the preset's `content_type`
(podcast → `split-bagi-dua`, gaming → `v3-split`, fakta/musik/storytelling
→ `vertical-crop`) and caption preset from the preset's `caption.preset`
(unless `--preset`/`caption.preset` in config is set — both beat
style). Preset techniques + pacing + SFX are recorded in `summary.json`
(not applied as filters — see §6 limits).

## 5. Configuration

```bash
cp config.example.yaml config.yaml   # do not commit if it holds real data
./clipkit.py --moments m.json --url URL --config config.yaml --out-dir work/x
```

Schema + meaning of each field: `config.schema.yaml`. If the config is invalid,
clipkit stops (exit 2) with a message naming the field + wrong value
+ expected value, e.g.:

```text
ERROR: config tidak valid:
  - pipeline.concurrency = 2 (diharapkan: 1 (render concurrency 1 — RAM ketat, ...))
  - pipeline.whisper_model = 'huge' (diharapkan: salah satu dari ['tiny', 'base', 'small', 'medium', 'large'])
  - find_moments.weights.heatmap = 2.0 (diharapkan: angka 0 s.d. 1)
  - encoding.crf = 99 (diharapkan: integer 0 s.d. 51)
```

`find_moments` weights W1 (uncalibrated): heatmap 0.30, audio_energy
0.20, transcript 0.20, laugh_shout_burst 0.10, scene_change 0.10,
comments 0.10. If weights do not sum to 1.0, `find_moments.py`
normalizes automatically (clipkit warns, not an error).

## 6. Known limits (honest)

- **Caption chunk width is unbounded (make_ass defect, not clipkit).**
  `make_ass.py` chunks by word count (max 4 words / 42 characters),
  not pixel width — a wide chunk (e.g. "study the evolution of",
  measured x128–951) hits the TikTok button column (x940) so
  `qa_check` `ui_overlay` FAILs, even though the caption bottom edge passes. The fix
  (width-based chunking) belongs to `make_ass.py` — reported to the
  coordinator, not done here. Batch windows were chosen from measured
  passes (see `tests/test_clipkit.py`).
- **Style-preset caption size/font not fully applied.**
  `make_ass.py` v3 renders fixed FontSize=88 Montserrat ExtraBold;
  style-preset `caption.size_px`/`font` are only validated + recorded,
  not yet changing the ASS. Applied from style: default layout +
  caption preset. (Needs `make_ass.py` to support `--font-size` —
  out of clipkit scope.)
- **`qa_check` pixel measurement can false-FAIL `ui_overlay` on bright
  textured backgrounds (qa_check defect, not clipkit).** `measure_caption_pixels`
  searches for glyphs in a ±60 px band around the caption and takes `x_range`
  from ALL bright-near-dark pixels in that band — bright fur/sand in the
  band counts too, even though real text stops at x~780 (proven on
  A3 window frames 220–230: `x_range` to x1026, text to x~780).
  The fix (limit `x_range` to detected glyph rows) belongs to
  `qa_check.py` — reported to the coordinator.
- **Style-preset SFX not mixed yet.** Preset `sfx.transition`/`moment_map`/
  `ducking_db` are only validated (present in the SFX kit or the `hit`→`thump`
  alias — see the note in `clipkit.py`); clipkit does not
  add SFX to audio. Live audio is not replaced with music (campaign
  rule).
- **Preset visual techniques (kinetic/pill/grow/etc.) not applied
  as filters yet.** Applied: layout + punch (auto_punch) +
  caption. Advanced techniques stay manual via editing-advanced.
- **`split-bagi-dua` is still `[draft]`** until a real podcast-clip test is
  approved by a reviewer (see SKILL.md Step 4).
- **QA `moments_clip.json`:** clipkit writes per-clip moments
  (start=0, end=final duration) for `qa_check.py`, because the source window
  already changed via dead-air/hook. `check_moments` with the original moments
  only WARNs if the window is outside the duration — not a FAIL.
- **No GPU/hwaccel on this VM** — all renders CPU-only (`libx264`).

## 7. Troubleshooting

| Symptom | Cause → fix |
|---|---|
| `config tidak valid: ...` | Read the error — field + value + expected are already named; fix `config.yaml` (compare `config.example.yaml`). |
| `fetch_source.sh gagal` | Flaky YouTube bot-check — fetch has a 3-attempt fallback; if all fail, download manually then use `--source FILE`. Do not use `--concurrent-fragments` (resets `.part`). |
| `transkripsi gagal` (`transcribe` log) | faster-whisper needs `PYTHONPATH=$HOME/.local/lib/python3.12/site-packages`; the `small` model is cached (`~/.cache/huggingface`). Clip still runs without words (caption skipped). |
| `remove_deadair gagal` / A/V sync >1 frame | See `logs/deadair.log` + `deadair_report.json` (`av_diff_sec`); do not hand-edit intermediate files then `--resume` without deleting that step's `state.json` entry. |
| `qa_check verdict=FAIL` | Read `qa/final_qa_report.md` — each FAIL has a "Perbaiki:"; fix the cause (crop/window/loudness), then `--resume` (auto re-render if the render step is re-marked — delete `rendered.mp4` + the `render` entry in `state.json` if a re-render is needed). |
| `loudnorm.sh gagal` / `true peak terukur ... melebihi batas` | Source audio already hot (high TP) — AAC raises TP ~0,3 dB after loudnorm. clipkit v3.0.0 already passes `--tp` = limit − 0,5 dB; if it still fails, lower `encoding.true_peak_db` in config (e.g. -1.5) then `--resume`. |
| `reframe: tracking gagal (No module named 'cv2')` | clipkit run without user-site on `sys.path` (old process from before the v3.0.0 fix) — update clipkit; center-crop fallback still applies, not a fatal error. |
| `reframe: fallback crop tengah` | YuNet model missing (`~/.cache/clip-agent-skills/face_detection_yunet_2023mar.onnx`, MIT license) or no face — download the model or give a layout needing no face (`blur-bg`). Not a fatal error. |
| `style ... sfx ... tidak dikenal` | Preset SFX name not in `sfx/assets.yaml` (except the `hit`→`thump` alias). Fix the style preset, not clipkit. |
| Slow render / OOM | `free -m` before rendering; never run two clipkits / render + Whisper together; cut a shorter window for tests (`--moment-index` + short window in `moments.json`). |
| `layout tidak dikenal: 'v3'` | Abbreviated moments.json layout value — clipkit normalizes `v3`→`v3-split`, `vertical`→`vertical-crop`, `split`→`split-bagi-dua`, `blur`→`blur-bg`. Other values must be full names. |

## 8. References

- `../SKILL.md` — pipeline + traps (a)–(j).
- `pipeline-detail.md` — download/transcription/seeking/render detail.
- `hook-pacing-reframe.md` — hook reorder, dead air, auto-punch, reframe.
- `encoding.md` — professional encoding presets.
- `upload-package.md` — upload package schema.
- `../../config.schema.yaml` — `config.yaml` schema.
- `../../../tests/test_clipkit.py` — unit + end-to-end tests.
