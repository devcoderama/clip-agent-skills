---
name: multi-speaker-tracker
description: "Multi-speaker face tracking for vertical 1080x1920 clips from 2+ person podcast / conversation video: YuNet sampling 5 fps, speaker clustering, continuous crop-x with snap-on-cut, centered single mode vs split when talking simultaneously, hard-cut transitions, ASS captions + whoosh SFX; use when making a two-or-more-person podcast clip from a horizontal source."
version: 3.0.3
last_verified: 2026-12-04
expires: 2027-03-04
---

# Multi-Speaker Tracker — 2+ Person Podcast Face Tracking

> Language: see [CONVENTIONS.md](../../CONVENTIONS.md).

> Tracker that turns 2+ person podcast / conversation video (horizontal) into vertical **1080x1920** clips: the active speaker's face stays centered, the screen splits when two people talk simultaneously, and returns to a single tracked screen when one finishes. Recipes in this skill are **[tested]** across 7 iterations on one 30-second podcast window (2 speakers, repo-owner rated 65 → 70): every number below was measured, not estimated. Nothing guarantees FYP/viral — only the measured technical numbers are guaranteed.

## 1. Goal

One command turns a podcast window into a comfortable vertical video: still camera (no wobble when heads shake/nod/laugh), centered faces, correct split during simultaneous speech, clean transitions, captions that never cover faces, and SFX that never mask dialog. Output: `1080x1920` clip + ASS + smoothness/centering report + `plan.npz` (for SFX + QA).

## 2. When to use

**Use when:** 2+ person podcast / talkshow / conversation video to cut into vertical clips; speakers sit side by side or take turns; moments of simultaneous speech (laughing, interjecting, brief debate).
**Do not use when:** only 1 speaker (use `vertical-crop` in skill `ffmpeg-cut-export` — a 2-person tracker adds nothing); source already vertical; non-vocal music / static clips (need zoom/pan/cut motion, not face tracking); gameplay facecam (use the `v3-split` layout in skill `ffmpeg-cut-export`).

## 3. Prerequisites

| Tool | Version / condition | Notes |
|---|---|---|
| Python | 3.12 | `PYTHONPATH` to user-site (see §14) [tested] |
| OpenCV + YuNet | `face_detection_yunet_2023mar.onnx` (MIT) | Found by `reframe.find_model()` from skill `clip-production` (cache / repo) [tested] |
| numpy | anything compatible with OpenCV | Used in every crop chain [tested] |
| ffmpeg + ffprobe | 8.1.2 | Burn captions, mix SFX, loudnorm [tested] |
| faster-whisper | 1.2.1 | `words.json` for caption timing (skill `whisper-subtitles`) [tested] |
| SFX | Openverse, CC0 license | Search via skill `openverse-audio` (§9) [tested] |
| RAM / disk | 7,7 GB / home disk | Render one at a time; `/tmp` tmpfs 512 MB — NEVER output to `/tmp` [tested] |

## 4. How it works

1. **Face sampling** — YuNet every 0,2 s (5 fps) across the whole window; each detection = `(cx, cy, w, h)` [tested].
2. **Speaker clustering** — detections grouped by center-x (`x_gap` 200 px); **greedy assignment** (one face belongs to only one cluster — without this, the same face counts in two clusters and split becomes fake) [tested].
3. **Active speaker** — per-speaker mouth activity via Farneback optical flow in the mouth region; switch speaker only if the other is **>1,3× more active for 0,8 s** (hysteresis — without this, the tracker flip-flops on every nod) [tested].
4. **Crop chain** — target cx → median filter → dead zone → EMA → pan-cap → snap-on-cut (§5) → per-frame render with OpenCV [tested].
5. **Modes** — single (crop 608x1080, face centered) vs split (top+bottom 1080x960, each face centered in its panel) (§6) [tested].
6. **Captions + SFX + loudnorm** — ASS burned, SFX mixed at mode-switch timestamps, 2-pass loudnorm (§8–§10) [tested].

## 5. Crop chain — tested parameters (core of this skill)

Chain order must NOT be reversed: median first (remove oscillation), then dead zone, then EMA, then pan-cap, then snap. Numbers below come from 7 iterations (v1–v7), not guesses.

| Step | Tested value | Why that number |
|---|---|---|
| Face sampling | **5 fps** (every 0,2 s) | 2 fps does NOT see 2–4 Hz head oscillation (shake/nod/laugh) — the median filter has nothing to remove [tested] |
| Clustering | `x_gap` **200 px**, cx anchor | 300 px merges 2 people sitting close (260 px apart); the anchor (both speakers' cx, measured on the first pass) keeps clusters from drifting at 5 fps sampling [tested] |
| Median filter | **0,75 s window (19 frames)** on target cx | Removes fast oscillation (nod/shake/laugh) but PRESERVES steps (speaker change / cut) — crop follows the person's base position, not head wobble [tested] |
| Dead zone | **25 px** | Ignore face movement <25 px — camera STILL during nods/small shifts; pan only when the face truly moves [tested] |
| EMA | alpha **0,05** | Slow + stable follow. Alpha 0,50 (v2) responded fast but jittered — mean jump rose 3,77 → 5,20 px/frame [tested] |
| Pan-cap | **15 px/frame** | Pan speed limit — max jump <20 px/frame, 0 frames >20 px since v2 [tested] |
| Snap-on-cut | target jump **>120 px** → crop jumps IMMEDIATELY + 9-frame hold | A source camera cut = sudden target jump; snap coincides with the cut so viewers feel no jump. 120 px threshold: 100 and 120 catch the same 14 cuts; 150 loses 2 real cuts (142–143 px) [tested] |
| Zoom pulse | cap **1,02**, EMA **0,02** | Subtle expression animation following mouth activity; cap 1,06 (v2) felt wobbly; 1,02 is barely noticeable but still alive [tested] |

Snap rule (important): snap ONLY when the active speaker does NOT change — speaker changes still pan smoothly (that is the move viewers follow). Split panels: snap if panel cx OR cy jumps >120 px (ranking-based panels, no speaker condition). Without the 9-frame hold after snap, EMA pulls the crop back to the old median value [tested].

Measured snap-on-cut effect (v6 → v7, same data): centering track mean **136,9 → 48,8 px (−64%)**, within ±40 px **19,4% → 60,4%**; mean step **3,09 → 1,31 px/frame (−58%)**; truly still single frames **28% → 55%** [tested].

## 6. Single vs split modes

| Rule | Tested value |
|---|---|
| Enter split | BOTH speakers' mouth activity high for **≥0,5 s** → split [tested] |
| Exit split | One goes quiet for **≥0,8 s** → return to single via **smooth pan** (not a cut) to the remaining face's center [tested] |
| Minimum single duration | **1,0 s** — without this, modes flip-flop fast (0,48 s single gaps < transition duration) [tested] |
| Face-count gate | **Per-frame** (not a 0,5 s grid) — if the current frame has only 1 real face, force single instantly; without this, the split tail shows 1 person in two panels (~0,3 s) [tested] |
| Split layout | Top + bottom, each **1080x960**; per-panel crop 540x480; each face centered in its panel; panel centers use the same crop chain (median + EMA + snap) [tested] |

Correct cycle: single (tracking) → split (simultaneous speech) → single (tracking, smooth pan back). All mode transitions use hard cuts (§7); the pan itself is smooth, not the transition.

## 7. Transitions — hard cut only

Mode transitions (single ↔ split) MUST be **hard cuts** (`trans_s=0`, binary alpha). Three other candidates were ALL tested in v4 and ALL produced artifacts [tested]:

| Candidate | Mid-transition frame test result |
|---|---|
| 0,25 s slide + easing | Still 3 stacks (three compositions visible at once) in both directions |
| 0,2 s crossfade | Ghosting / double faces in both directions |
| Zoom-blur (scale 1,05 + blur) | **WORST** — heavy ghosting, faces stacked 3× transparent. **Never try again** for this transition: any dissolve doubles faces because both views contain the same people |
| **Hard cut** | **CLEAN in every checked frame** — one clear composition per frame. TV-style camera switching |

A whoosh on each cut makes the switch feel deliberate, not broken (§9).

## 8. Captions + hook — proven positions

Caption preset: **Montserrat ExtraBold, ALL CAPS, FontSize 88** (hook FontSize 100). Word timing from `words.json` (skill `whisper-subtitles`); caption text from the script, not from Whisper [tested].

| Text | Tested position | NEVER |
|---|---|---|
| Dialog captions | **MarginV 135** — bottom edge **y~1770–1780** | MarginV 360 (bottom edge y~1560): covers the BOTTOM panel speaker's chin/mouth during split (bottom panel center y~1440, face down to ~y1680) [tested] |
| Hook (first 3 s) | **MarginV 60** — text **y~60–180**, above heads | MarginV 300 (y~280–420): covers the top panel's eyes/mouth during split — 55 frames in v6 [tested] |

Position verification (required): detect faces (YuNet) in ALL final frames; count frames where a face bbox collides with the caption band (y1700–1800) and hook band (y40–200, t<3,5 s). Target **0 real frames** (square bboxes exaggerate — visually check flagged frames: if glyphs do not touch face pixels, it is a false positive) [tested]. v7: captions 0 real frames, hook 0 real frames.

## 9. SFX — 14×, CC0 whoosh

SFX on every mode switch / speaker change — total **14×** per 30 s clip (composition varies with switch count: v7 = 4 split entries + 4 exits + 6 speaker changes) [tested]:

| SFX | When | File (tested example) |
|---|---|---|
| Split-entry whoosh | Every split entry | "Swipe Whoosh" qubodup, CC0, ~−22 LUFS |
| Split-exit whoosh | Every split exit | Same whoosh, reversed, ~−22 LUFS |
| Soft swoosh | Every speaker change (single mode) | "swoosh wind 09" qubodup, CC0, 0,186 s, softened −12 dB (peak −11 dB) |

Search + download via skill `openverse-audio` (Openverse API, no key; `source=freesound` + `length=shortest`; **skip** ND licenses; BY/BY-SA need description attribution). Normalize each SFX to ~**−22 LUFS** — must NEVER mask dialog [tested]. Verification: count SFX events in the mix AND in final audio (residual vs dialog) — target 14/14 in both layers [tested].

SFX trap: **single-pass loudnorm FAILS for SFX <0,4 s** (`input_i −inf`, file unchanged) — normalize short swooshes MANUALLY via `volume=-12dB` based on `volumedetect`, not via loudnorm [tested].

## 10. Loudnorm — 2-pass + alimiter

Target: **−14 LUFS integrated, true peak ≤ −1,0 dBTP** (repo working target, see skill `ffmpeg-cut-export` §9 for the fallback ladder) [tested]. Two v6/v7 lessons: (1) loudnorm alone does NOT cut existing SFX peaks — if SFX peaks overlap (e.g. entry + switch close together), add **`alimiter=−1,5 dB`** after loudnorm so TP passes (v7: TP −0,88 → −1,13) [tested]; (2) mix SFX with `amix normalize=0` — default `normalize=1` suppresses the whole mix (v6: −19,14 LUFS) [tested].

## 11. v1→v7 results — evidence (same 30 s podcast window)

| Metric | v1 | v2 | v3 | v4 | v5 | v6 | **v7** |
|---|---|---|---|---|---|---|---|
| Repo-owner score | 65 | 67 | 69 | 70 | 70 | — (straight to v7) | **?** |
| Smoothness — MAX jump (px/frame) | 31,1 | 15,1 | 15,0 | 15,03 | 15,01 | 14,98 | **15,05** (outside snap; max incl. snap 331 = deliberate cut jump) |
| Smoothness — mean step (px/frame) | 3,77 | 5,20 | 3,84 | 3,84 | 3,15 | 3,09 | **1,31** |
| Smoothness — frames >10 px | 77 | 183 | 117 | 117 | 49 | 44 | **37** |
| Smoothness — frames >20 px | 13 | 0 | 0 | 0 | 0 | 0 | **0** |
| Still camera — % still single frames | — | — | 36% | 36,4% | 33,6% | 28,0% | **55%** (70% overall) |
| Centering (track) — mean / within ±40 px | ? | 37,0 px / 86,9% | 109,2 px / 29% | 109,2 px / 28,8% | 137,3 px / 17,1% | 136,9 px / 19,4% | **48,8 px / 60,4%** |
| Split — duration | 0 s | 7,68 s | 6,24 s | 6,24 s | 5,88 s | 7,36 s | **7,36 s (4 blocks)** |
| Zoom — max / mean | ? | 1,056 / 1,034 | 1,016 / 1,011 | 1,016 / 1,011 | 1,016 / 1,011 | 1,020 / 1,018 | **1,020 / 1,018** |
| Loudness | −14,3 LUFS | −14,25 | −14,25 | −14,24 | −14,24, TP −1,44 | −14,25, TP −1,42 | **−14,22 LUFS, TP −1,13** |
| Captions covering face (real) | — | — | — | — | yes (bottom panel) | 0 frames | **0 frames** |
| Hook covering face (real) | — | — | — | — | — | 55 frames | **0 frames** |
| SFX — count | — | 6× | 5× | 14× | 14× | 14× | **14×** |

Per-version lessons (summary): v1 = one crop-x per 2,5 s segment → hard cut every segment (144 px/frame jumps); v2 = EMA 0,50 + pan-cap + zoom + SFX (good centering, but jitter up); v3 = dead zone + EMA 0,08 + smooth zoom (still camera, centering regression); v4 = hard cut + 14× SFX (clean transitions); v5 = median filter + per-frame gate (head oscillation filtered, split tail fixed); v6 = 5 fps sampling + bottom captions (captions fixed, hook still covering faces); v7 = snap-on-cut + top hook (centering + hook fixed).

## 12. QA before upload

Run ALL these checks on `final.mp4` — one FAIL = fix first, never upload [tested]:

| Check | Target | How to measure |
|---|---|---|
| Resolution / duration / codec | 1080x1920, duration matches window ±0,15 s, h264 + AAC | `ffprobe` (skill `ffmpeg-cut-export` §8) |
| Smoothness | Max <20 px/frame (outside snap), 0 frames >20 px, mean step ≤3,5 | `smoothness.json` from the script (§14) |
| Centering | Track mean ≤60 px, within ±40 px ≥50% | `track_smooth.json` (face cx offset vs center 540) |
| Face-caption overlap | 0 real frames | YuNet all frames, caption band y1700–1800 (§8) |
| Face-hook overlap | 0 real frames | YuNet all frames, hook band y40–200, t<3,5 s (§8) |
| Loudness | I −14 LUFS ±2, TP ≤ −1,0 dBTP | Re-measure with `loudnorm` (§10) |
| Caption y | Bottom edge 1770–1800 | Measure bright pixels in final frames |
| SFX | 14/14 in mix AND final audio | Residual vs dialog (§9) |
| Visual | Frames t=5, 15, 25 + every transition frame: full faces, captions below chin, hook above heads, no ghosting/3-stack | Eyeball |

## 13. Traps

| Symptom | Cause | Fix |
|---|---|---|
| Fake split (1 person in 2 panels) | Double-tracking: two clusters compute activity from the SAME face | Greedy assignment — one face, one cluster (§4.2) [tested] |
| Panel shows a faceless object (v7: van 5 frames) | YuNet false positive on a round object (logo) + snap locks the wrong raw value | Snap validation (v8, untested): snap only if the new value is confirmed (median also jumps, or value persists ≥3 frames), or reject detections w<70 px [needs-verification] |
| Frame wobbles when heads shake/nod/laugh | Tracker follows 2–4 Hz cx oscillation | 0,75 s median + 5 fps sampling (§5); NEVER widen the median window — raise sampling [tested] |
| Camera lags after a camera cut | Slow EMA + dead zone (crop needs ~0,8 s) | Snap-on-cut (§5) — NEVER raise EMA (jitter returns) [tested] |
| Fast motion WITHIN a shot still lags (not a cut) | EMA 0,05 limit | Adaptive EMA (v8, untested) — not the snap threshold [needs-verification] |
| Ghosting / 3× faces during transitions | Slide/crossfade/zoom-blur double faces | Hard cut only (§7) [tested] |
| Captions cover bottom-panel faces | MarginV 360 (y~1560) | MarginV 135 (y~1770–1780) (§8) [tested] |
| Hook covers top-panel faces | MarginV 300 (y~280–420) | MarginV 60 (y~60–180) (§8) [tested] |
| SFX missing / too quiet in final | `amix normalize=1` suppresses the mix; single-pass loudnorm fails for SFX <0,4 s | `amix normalize=0`; manual `volume=-12dB` normalization (§9–§10) [tested] |
| Rapid mode flip-flopping | No minimum single duration | `min_single_s=1,0` (§6) [tested] |
| Render dies / disk full | `/tmp` tmpfs 512 MB; foreground process killed by restart | Output to home disk; render detached (`nohup ... &`) [tested] |
| Own shell dies when killing a process | `pkill -f <pattern>` — pattern is in your own command line | Kill by PID, never `pkill -f` your own pattern [tested] |

## 14. Scripts + how to run

Reference implementation (tested v1–v7): `scripts/smooth_track.py` (v1 — base functions + `load_reframe()`) and `scripts/smooth_track_v7.py` (final v7 — full chain + snap-on-cut). `smooth_track_v7.py` loads `smooth_track.py` from the same folder, and `smooth_track.py` loads `reframe.py` from skill `clip-production` (repo-relative first, workspace-path fallback). Changes from the tested version: `load_reframe()` now searches for `reframe.py` repo-relative (portability); `smooth_track_v7.py` was only sanitized (repo-owner name → "pemilik repo") — logic unchanged.

v7 run command [tested] — adjust input/output paths and `--anchor-cx` (both speakers' cx, measured on the first pass):
```bash
# [tested] — v7: 30 s window, 2-person podcast -> tracked 1080x1920
PYTHONPATH=$HOME/.local/lib/python3.12/site-packages python3 scripts/smooth_track_v7.py \
  --input work/window.mp4 --out work/klip-v7/tracked_smooth.mp4 \
  --track-out work/klip-v7/track_smooth.json --report-out work/klip-v7/smoothness.json \
  --sample-fps 5.0 --ema-alpha 0.05 --dead-zone-px 25 --pan-cap-px 15 --speak-thresh 2.5 \
  --anchor-cx 591 818 --snap-thresh-px 120 \
  --x-gap 200 --min-single-s 1.0 --zoom-max 1.02 --zoom-ema-alpha 0.02 \
  --trans-s 0 --trans-mode cut --median-window-s 0.75 --plan-dump work/klip-v7/plan.npz
```

After tracking: transcription (`words.json`, skill `whisper-subtitles`) → ASS (§8 preset, via `make_ass.py` skill `clip-production` + MarginV override) → burn captions + mix SFX (`--trans-s 0` is already a hard cut) → 2-pass loudnorm + `alimiter` if needed (§10) → QA §12. Window audio: download audio-only format (Opus) then cut locally — NEVER use corrupt video-segment audio (once 6,88 s of 30 s) [tested].

## 15. References

- `scripts/smooth_track_v7.py` — final tracker (v7); `scripts/smooth_track.py` — v1 base functions.
- Skill `clip-production` — `reframe.py` (YuNet `detect_faces` / `cluster_speakers` / `find_model`), `make_ass.py` (ASS), clipkit pipeline.
- Skill `whisper-subtitles` — word-level transcription + `words.json` for caption timing.
- Skill `openverse-audio` — search + download CC0 SFX (whoosh) + license rules.
- Skill `ffmpeg-cut-export` — burn captions, 2-pass loudnorm + fallback, `ffprobe` verification.
- Skill `clip-qa-gate` — pre-upload QA gate (`qa_check.py` + rubric).
- Test documents: v1–v7 summaries in the working directory (`SUMMARY-v2.md` through `SUMMARY-v7.md`) — full comparison + per-version QA frames.

## 16. Never do

- Never use static `vertical-crop` for 2 speakers — one crop-x per segment = hard cut every 2,5 s (v1 defect).
- Never raise EMA alpha above 0,08 to "catch up faster" — jitter returns (v2).
- Never use slide / crossfade / zoom-blur for mode transitions — all produce artifacts (§7).
- Never place captions at MarginV 360 or the hook at MarginV 300 — both cover faces during split (§8).
- Never sample faces at 2 fps — 2–4 Hz head oscillation is missed (§5).
- Never trust unvalidated snap on 3+ person wide shots — false positives (round logos) can be locked by snap (§13).
- Never output to `/tmp`; never `pkill -f` your own pattern; never claim numbers without measuring (smoothness/centering/loudness must come from report files, not estimates).
- Never claim a clip is "pasti FYP" / "pasti viral" — nothing guarantees that.
