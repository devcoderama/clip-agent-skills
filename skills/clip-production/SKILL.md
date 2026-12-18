---
name: clip-production
description: "Produce post-ready 1080x1920 vertical clips (Shorts/Reels/TikTok) from one YouTube video moment: download source, pick window, word-level transcription, auto-reframe layout, ASS karaoke captions, ffmpeg render, QA gate, and upload package. Use when turning a viral moment into a clip, re-rendering a clip, or fixing broken download/transcription/subtitles."
version: 2.6.0
last_verified: 2026-12-18
---

# Clip Production — Vertical Clip Render Pipeline

> Language: see [CONVENTIONS.md](../../CONVENTIONS.md).

> **Honesty first:** no technique in this skill guarantees FYP or viral. The algorithm is not public. This skill maximizes measurable signals (1–3 second hook, retention, completion, rewatch/loop, shares, comments) + keeps technical quality and compliance. Every growth suggestion here has its measurement method in [`../fyp-strategy/SKILL.md`](../fyp-strategy/SKILL.md).
>
> **Top rule:** campaign and platform policies ALWAYS beat growth tactics. Copyright/originality detail: see [`../../references/policies.md`](../../references/policies.md).
>
> **Ethics bans (apply to every step):** no fake engagement/views; no misleading titles/thumbnails; no reposting someone else's video without transformation; no copyrighted music without permission; no mass AI "slop" content; no false claims on forms; no storing, guessing, or resending login codes/OTPs — login is always done by the account owner.

## 1. Purpose

Turn one viral moment from a YouTube video/stream into a post-ready vertical clip, **1080x1920, 9:16, H.264 High, `yuv420p`, AAC, `-movflags +faststart`** — via a sequential pipeline an agent can repeat without guessing:

```text
download → pick window → word-level transcription → auto-reframe
→ ASS captions → render → QA gate → upload package
```

**One command runs all steps above:** `scripts/clipkit.py`
(orchestrator, G1) — batch from `moments.json`, per-step resume,
per-step logs, nohup-safe. Full usage:
[`references/clipkit.md`](references/clipkit.md). Summary in §4
below ("clipkit orchestrator"). The manual steps below still apply
when one step must run alone (debug / fixes).

Per-step detail formerly in this file moved to [`references/pipeline-detail.md`](references/pipeline-detail.md), [`references/hook-pacing-reframe.md`](references/hook-pacing-reframe.md), [`references/encoding.md`](references/encoding.md), and [`references/upload-package.md`](references/upload-package.md) — this file stays ≤300 lines, detail is not lost.

## 2. When to use

- There is a `moments.json` from [`../youtube-clipping/SKILL.md`](../youtube-clipping/SKILL.md) (schema: `video_id`, `video_title`, `generated_at`, `moments[]` with `start`, `end`, `score`, `alasan`, `hook`, `layout`, `risiko_hak_cipta`) and clips must be rendered.
- Re-render a clip with wrong crop/subtitles/timing; source download failed, transcription missed, or subtitles shifted.
- Not for moment research (use `youtube-clipping`), advanced editing techniques (use [`../editing-advanced/SKILL.md`](../editing-advanced/SKILL.md)), or distribution strategy (use `fyp-strategy`).

## 3. Required input

| `moments.json` | One chosen moment (`start`, `end`, `hook`, `layout`). |
| Source URL | YouTube video/stream URL (from `moments.json` / research). |
| Configuration | Copy `config.example.yaml` to `config.yaml` (do not commit if it holds real data): account, channel, work path, caption preset, schedule. **Never write emails, account names, or personal paths in skill text or chat.** |
| Tools | `yt-dlp`, `ffmpeg` 8.x, Python 3.12 + `faster-whisper` + `opencv` 5.x. Verified versions: see `config.example.yaml`. |

**Clip duration — campaign/brief rule always wins. If the campaign sets NO
duration rule, target Shorts 11–25 seconds + a smooth loop**
`[needs-verification]` (correlational vendor data: Returbe 48.804 Shorts —
median views 21–30 sec 25,0 rb vs 31–45 sec 10,4 rb; TrendReport 3,47 jt
videos — <15 sec +13%, 15–30 sec +8%, 30–60 sec −1% vs own channel
median; **31–90 sec is the dead zone**). Obey the brief duration range if
present (e.g. Nada Doaku 30–60 sec; Whop min 8 seconds) and platform maximums
(Shorts 3 minutes; TikTok/Reels — see
[`../../references/platform-specs.md`](../../references/platform-specs.md)
§1). The old 40–47 sec default `[from-repo]` for streams/challenges is NO LONGER
used for Shorts — only if the brief/campaign demands a longer arc.
Cut as short as possible without breaking the story arc (hook → content →
payoff); end the clip so it connects back to the start (loop, Step 6).

## 4. Steps

### Step 1 — Download source `[from-repo]`

Run `scripts/fetch_source.sh` (yt-dlp + documented fallback). Basic rule: **ffmpeg CANNOT open a Google Video URL directly** — always download first with yt-dlp; force H.264 DASH (`-f "bestvideo[height<=1080][vcodec^=avc1]+bestaudio"`); **NEVER** `--concurrent-fragments` (resets `.part` to 0). Full detail + download traps: [`references/pipeline-detail.md`](references/pipeline-detail.md) §1.

### Step 2 — Pick window (cold open + hook reorder + dead air)

1. Take `start`/`end` from `moments.json`, add **10-second pre-roll** to `start` when downloading the section, then verify the true start via transcription before rendering.
2. **Cold open:** start the clip at the strongest moment, NOT the intro. If the strongest hook is mid-clip, run `scripts/hook_reorder.py` — move the hook to seconds 0–3, insert hook text at the top inside the safe zone. Detail + test evidence: [`references/hook-pacing-reframe.md`](references/hook-pacing-reframe.md) §1.
3. **Hook clipper style (default, owner rule 18 Dec 2026):** peak moment in frame 0; 0–3 s concrete curiosity question (number/price/moment); white title block, bold black left-aligned text, 2–3 emotional keywords highlighted red; black gradient at the bottom; small channel watermark; pointer arrow only for small/hard-to-spot subjects; payoff connects back to the hook for a smooth loop. Applies only where it does not violate the campaign brief — brief duration/CTA/hashtags/tag/opening text always win, and no early subscribe CTA before the payoff. Full spec: [`references/hook-pacing-reframe.md`](references/hook-pacing-reframe.md) §7.
4. **Remove dead air automatically:** run `scripts/remove_deadair.py` — cut silent pauses + filler ("eee", "anu", "um") with audio crossfade ≥10 ms; dramatic pauses are kept (flag from the moment score). Pass requirement: A/V sync ≤1 frame after cutting. Detail: [`references/hook-pacing-reframe.md`](references/hook-pacing-reframe.md) §2.
5. The window must hold a complete arc (hook → content → closing) and end at the payoff/punchline — avoid long outros and "terima kasih sudah menonton".

**Commentary/story structure (Shorts — OFFICIAL FACT, 1 Oct 2026 distribution rule):**
the clip must have your own voice — not just descriptive narration over a borrowed
clip (narration that only explains on-screen action does NOT count as
added value). Open with **your claim/question** (5–10 sec of your own voice:
arguing, explaining, or rebutting — not describing), use the borrowed moment as
**evidence**, close with **your conclusion**. **Pacing House test:**
if the borrowed clip is removed and nothing of yours remains, it is a layered
re-upload — do not post. Combine ≥2 originality layers (reactive/explanatory
voiceover + captions that add a viewpoint + restructured format).
**The moment must be self-contained** or add **1-second framing** (on-screen text
+ voice) supplying the missing context before the clip runs — if
`moments.json` flags a candidate `butuh-framing-1dtk`, this framing is MANDATORY.
Detail + sources: [`../../docs/RESEARCH-SHORTS-VIEWS-2026-12.md`](../../docs/RESEARCH-SHORTS-VIEWS-2026-12.md)
§1.1 and §4; full rules: [`../../references/policies.md`](../../references/policies.md) §1.

### Step 3 — Word-level transcription (timing reference)

Run `scripts/transcribe_words.py` (faster-whisper, `word_timestamps=True`, resample 16 kHz, numpy input via `wave`). The `"small"` model = accurate subtitles — **its timing is the reference**; `"base"` = moment-finding only (`base` timing can miss by ~4,5 seconds `[from-repo]`). **PyAV is broken — do not use the PyAV path** `[from-repo]`: give faster-whisper a numpy array decoded via the `wave` module, not a file path. Detail + audio-extract commands: [`references/pipeline-detail.md`](references/pipeline-detail.md) §3.

### Step 4 — Auto-reframe (layout)

Pick the layout from `moments.json` (`layout`), then run `scripts/reframe.py` (YuNet face detection + active-speaker tracking + EMA smoothing + pan-speed limit) or follow the manual templates in [`layouts.md`](layouts.md):

| Layout | Use when |
|---|---|
| `v3-split` | Stream with facecam (gameplay top + facecam bottom). |
| `vertical-crop` | Produced video without facecam; crop follows the subject. |
| `split-bagi-dua` | **[draft — needs a real podcast-clip test]** Podcast/talking-head: two 1080x960 panels, top+bottom. |
| `blur-bg` | 16:9 content (full fit + blurred background). |
| `pip` | Full gameplay + small facecam in a corner. |

- **Facecam position DIFFERS per video — always check frames first** `[from-repo]`. Never use one `crop`/`x` value for all clips.
- **YuNet in cv2 5.1.0:** confidence is in the **LAST element** of the result row (index 14), not `f[4]` `[tested]` — see [`references/hook-pacing-reframe.md`](references/hook-pacing-reframe.md) §4.
- `split-bagi-dua` test status on real podcast clips: see [`references/hook-pacing-reframe.md`](references/hook-pacing-reframe.md) §4 — the `[draft]` label is removed only with reviewer approval.

### Step 5 — ASS captions (karaoke word-highlight)

Run `scripts/make_ass.py` (reads `moments.json` + transcription → karaoke ASS, chunks of max 4 words AND max rendered width 760 px — pixel-width chunking, not word count: long words can push 4 words past the TikTok rail x940; a single word that alone exceeds the limit cannot be split). Single source of truth: [`../../references/caption-preset.md`](../../references/caption-preset.md) (explicit PlayResX=1080 + PlayResY=1920 so FontSize = real pixels; two presets: Shorts-only bottom edge y1500–1560, cross-post bottom edge ≤1248).

- **Default preset = `cross-post`** (safest across platforms; matched to the `qa_check.py` default — Phase 0 finding §1.1.2). The `--platform {shorts,tiktok,reels,auto}` flag (default `auto`) picks the preset automatically: `shorts` → `shorts-only`, `tiktok`/`reels` → `cross-post`. An explicit `--preset` still beats `--platform`.
- Font: Montserrat ExtraBold, ALL CAPS, white + thick black outline, SIL OFL license (safe for monetization) `[from-repo]`. Montserrat is the most common caption font in Submagic exports (34,8% of videos Oct–Nov 2026; 61% in a ~2 jt video sample Apr 2025) `[tested]`.
- Karaoke: recolor only the active word; a subtle pop `\fscx112` on the active word is tested without `\t` (the `\t` tag is FORBIDDEN — sticky). CapCut-style subtitle catalog mapped to libass: [`references/subtitle-styles.md`](references/subtitle-styles.md).
- **Seeking & subtitles — ONE tested procedure** `[from-repo]`: do not use output seeking (`-ss` after `-i`) when rendering with the `subtitles`/`ass` filter. Pre-trim the source to a clean file first, then render from that file **WITHOUT seeking**, with time-0-based ASS. Detail: [`references/pipeline-detail.md`](references/pipeline-detail.md) §5.

### Step 6 — Render + pacing + loop ending

Run `scripts/render_clip.sh` (parameterized: input, layout, caption preset, output). Reliability rules `[from-repo]`: run ffmpeg renders **DETACHED (`nohup`)**; v3 optimization: `fast` preset + blur at quarter resolution then scale up; **NEVER `pkill -f <pattern>`** if the pattern is in your own command line.

- **Automatic pacing:** run `scripts/auto_punch.py` before the final render — zoom punch-in / pattern interrupt on emphasis words, max 1 transition style per ±5 seconds, ONLY tested recipes (`drawbox` flash/dip, `atrim` speed ramp, shake via segmentation). Detail: [`references/hook-pacing-reframe.md`](references/hook-pacing-reframe.md) §3.
- **Professional encoding:** see [`references/encoding.md`](references/encoding.md) — official YouTube targets: 1080p SDR **8 Mbps @24–30 fps / 12 Mbps @48–60 fps**, AAC-LC 48 kHz **384 kbps**, `-movflags +faststart`, `yuv420p`, consistent bt709 colorspace; optional hwaccel with libx264 fallback. `render_clip.sh --encoding bitrate` uses these targets automatically from the source fps.
- **Loop ending (recommended for Shorts — target duration 11–25 sec, §3):** `scripts/loop_ending.py` — the end connects back to the start (short visual/audio crossfade) or a closing line; measure duration + artifacts before use. Loop variant: **closing line = opening line** so the video repeats seamlessly (Reels/Shorts retention trick — reference Reel @dikawbo, Dec 2026). Detail: [`references/hook-pacing-reframe.md`](references/hook-pacing-reframe.md) §5.
- Audio: two-pass normalization to **-14 LUFS, true peak ≤ -1 dBTP** with `scripts/loudnorm.sh` (common-practice work target, NOT an official TikTok/IG spec — see `platform-specs.md` §3). Tested 4 Dec 2026: -35,76 LUFS → -14,03 LUFS, true peak -9,52 dBTP.
- Transitions (zoom punch-in, whip pan, flash, speed ramp, etc.): [`transitions.md`](transitions.md). All recipes carry status labels; `[tested]` ones were measured on synthetic input.

### Step 7 — QA gate (do not skip)

Run [`../clip-qa-gate/SKILL.md`](../clip-qa-gate/SKILL.md) (`qa_check.py` + contact sheet). Minimum manual checks before upload — clip start (hook visible, subtitles correct), clip middle (performer/subject visible, not cropped, no empty/black frames), clip end (closing visible, last subtitle correct), other key moments (punchline, reaction), and frames at every transition (before, middle, after — no black/broken frames/cropped text).

**Never upload a clip whose frames were not checked** `[from-repo]`. If a frame fails, fix the crop/window and re-render. QA score below threshold → back to editing, not upload.

### Step 8 — Upload package

Run `scripts/upload_package.py` — produces `upload_package/` containing the final video, cover (best frame: auto-picked from peak expression/action frames, not a flat frame), per-platform `metadata.json` (title, caption, hashtags), and a checklist. Schema detail + title/caption rules: [`references/upload-package.md`](references/upload-package.md).

**YouTube (YouTube Studio, via browser)** `[from-repo]`: **Studio MUST SWITCH ACCOUNT to the target channel first** — Studio often opens on the wrong channel. Verify channel name + ID before uploading. Browser upload tasks need the video via the **`files` field** — a path in text alone triggers a file-ID question. Attach the file up front. Fill title, description, hashtags, playlist, category, language per the per-clip instructions. Verify on the public Shorts page after publishing (video plays normally, title + description + hashtags show).

**Instagram Reels (IG web)** `[from-repo]`: Reels scheduling **works on IG web** ("Jadwalkan konten"). Verify on the IG scheduled-content page. **Turn off "Share to Facebook" per Reel.** Cover = extracted frame or via the cover slider.

**Default operational schedule: 2x/day (07:00 + 19:00 WIB) per channel** `[from-repo]`; other times are experiment variables (test with a minimum sample, do not change based on one clip).

**A/B hook versions (if requested):** make **3 hook-text variants** per clip (A = literal hook from the moment, B = question hook, C = contrast/number hook) — render 1 video with 3 different hook texts at seconds 0–3 (change only the 0–3 sec ASS, do not render 3 full videos), then test as a single-variable experiment in `fyp-strategy`.

### clipkit orchestrator (one command — G1)

`scripts/clipkit.py` chains Steps 1–8 + auto-punch + loop (optional)
in one command, with no logic duplication (calls existing scripts;
`build_package()` is imported from `upload_package.py`):

```bash
./skills/clip-production/scripts/clipkit.py \
  --moments moments.json --url https://www.youtube.com/watch?v=XXXX \
  --out-dir work/klip-01 --style gaming-hype --platform auto
./skills/clip-production/scripts/clipkit.py \
  --moments moments.json --source file-lokal.mp4 --all --resume
```

- **Batch:** `--all` processes all moments sequentially (concurrency 1 —
  tight RAM); `--moment-index N` for one moment.
- **Resume:** `--resume` skips steps whose output already exists +
  is valid (video: ffprobe duration > 0; JSON: parseable); status in
  `<clip-dir>/state.json`. Without `--resume`, all steps repeat.
- **Logs:** `logs/<langkah>.log` per step + `clipkit.log` + summary
  `<out-dir>/run_summary.json` (status, QA verdict, **render time**,
  A/V difference). `nohup`-safe (no interactive input).
- **Style/platform:** `--style <nama>` (5 editing-advanced presets:
  podcast-clean, gaming-hype, fakta-listicle, musik-perform,
  storytelling — picks default layout + caption preset);
  `--platform {shorts,tiktok,reels,auto}` picks the caption preset
  automatically (D6; explicit `--preset` wins). Configuration from
  `config.yaml` (schema: `config.schema.yaml` — invalid config =
  a clear error naming the field + wrong value + expected value).
- **Two deliberate differences from the text order:** (1) transcription
  repeats if dead-air/hook changes the timeline — punch + caption always
  use words aligned to the final timeline; (2) reframe only computes
  parameters (YuNet tracking) — `render_clip.sh` applies the layout
  ONCE (two layout renders = double layout). Detail + troubleshooting:
  [`references/clipkit.md`](references/clipkit.md).

## 4b. clipcore (Rust core — prefer this, thin guide)

Deterministic steps live in one binary, `clipcore` (source: `core/`
in this repo; build/install: `core/README.md`). Short PASS/FAIL
output, exit 0 pass / 1 fail / 2 usage error. Use it instead of
writing throwaway scripts:

| When | Run |
|---|---|
| Word timing ready, need karaoke ASS | `clipcore ass timing.json out.ass --style 1` (styles 1-5 = subtitle-styles catalog; `--margin-v 672` cross-post, `--pop` optional) |
| After loudnorm render | `clipcore loudness clip.mp4` (PASS = -14 LUFS ±0.3, TP ≤ -1.0) |
| Before upload | `clipcore qa clip.mp4 --min-duration <campaign minimum>` |
| Before upload/submit | `clipcore preflight meta.json` (title, required hashtags, verbatim lines, duration, views threshold + 80% early-submit) |
| Source looks soft/blocky | `clipcore enhance in.mp4 out.mp4 --preset a\|b\|c` (a = clean HD default; burn ASS after this) |

Rules the binary already enforces — do not re-derive them: no `\t`
tag, exactly one active-colored word per ASS event, MarginV 360/672
presets, campaign minimum duration wins, required hashtags per
campaign. On FAIL, fix the `[X]` items and rerun; on exit 2, read the
one-line error. Add `--json` when another script consumes the result.

**Fallback if the binary is missing:** follow the manual steps in §4
and the references (caption-preset, subtitle-styles,
video-enhancement, campaign rules) exactly as before — clipcore is
an accelerator, never a requirement. Build it with
`cargo build --release` in `core/` when a Rust toolchain is present.

## 5. Output & pass criteria

| Final video | 1080x1920, 9:16, H.264 + AAC, `-movflags +faststart`; duration = moment window (follow campaign brief duration; if the campaign sets no duration, target Shorts 11–25 sec + smooth loop `[needs-verification]` — vendor data, 31–90 sec dead zone; obey platform max); fps = source fps (do not force 30 if the source is 60 + fast motion). Hook: strongest moment at seconds 0–3; hook text readable without sound, inside the safe zone. Commentary/story structure present (claim → clip as evidence → conclusion); moment self-contained or 1-sec framing installed. |
| Audio | -14 LUFS integrated, true peak ≤ -1 dBTP (measure `ebur128`); dialogue clear above SFX/music; no clipping. |
| Captions | ASS PlayRes 1080x1920; bottom edge per preset (Shorts-only y1500–1560 / cross-post ≤1248); max 2 lines, max 4 words/chunk, max rendered width 760 px (xmax ≤ x920 < TikTok rail x940); readable without sound; not covered by UI. |
| QA | `qa_check.py` PASS + contact sheet checked; key frames pass (§4 Step 7). |
| Upload package | Video + title + description + hashtags + playlist + cover + schedule recorded; verified on the public page after publishing. |
| Pacing | Dead air/filler cut, A/V sync ≤1 frame; punch-in ≤1 transition style per ±5 sec; loop ending artifact-free if used. |

## 6. Traps (Symptom → Cause → Fix)

The full table (a)–(j) — including the +10 sec section download, PyAV, Whisper `base` misses, shifted subtitles, libass quirks — is in [`references/perangkap.md`](references/perangkap.md). Memorize the three that most often kill a render:

| # | Symptom | Fix |
|---|---|---|
| (e) | Subtitles **shifted** after render | Pre-trim the source to a clean file, render **without seeking** (time-0-based ASS). |
| (h) | Transcription fails `PyAV` / `av.open()` | Decode via `wave` → numpy array (Step 3). |
| (j) | Giant / near-invisible subtitles | Use the explicit-PlayRes ASS preset; do NOT "fix" the old FontSize=13 to 40 in old files. |

## 7. References

- [`layouts.md`](layouts.md) — layouts (v3 split, vertical crop, split-bagi-dua, blur-bg, pip, layout switching for static talking-head) + decision tree. · [`transitions.md`](transitions.md) — transition catalog + SFX kit + tested ffmpeg recipes.
- [`references/subtitle-styles.md`](references/subtitle-styles.md) — catalog of 5 CapCut-style subtitle styles in libass (classic yellow, Anton event, ALL CAPS hook, music chunk, beauty outline) + `\t`/emoji bans. · [`references/video-enhancement.md`](references/video-enhancement.md) — ffmpeg enhancement presets per source condition (cas/hqdn3d/deband/deblock), CRF upload encoding, AI upscaler not feasible on CPU. · [`references/thumbnail.md`](references/thumbnail.md) — Shorts thumbnails have little influence (autoplay feed does not show them): frame 1 does double duty + pick the best frame at upload, do not design custom per clip.
- [`references/pipeline-detail.md`](references/pipeline-detail.md) — Step 1/3/5/6 detail (download, transcription, seeking, render). · [`references/clipkit.md`](references/clipkit.md) — one-command orchestrator (batch, resume, logs, troubleshooting). · [`references/hook-pacing-reframe.md`](references/hook-pacing-reframe.md) — hook reorder, dead air, auto-punch, reframe, loop ending. · [`references/encoding.md`](references/encoding.md) — professional encoding presets (official YouTube bitrates + AAC 384 kbps). · [`references/upload-package.md`](references/upload-package.md) — upload package schema + cover + checklist. · [`references/perangkap.md`](references/perangkap.md) — field trap table (a)–(j).
- [`../../references/caption-preset.md`](../../references/caption-preset.md) — single source of truth for ASS subtitle presets. · [`../../references/platform-specs.md`](../../references/platform-specs.md) — max durations, safe zones, loudness (sources + verification dates). · [`../../references/policies.md`](../../references/policies.md) — copyright, originality, ethics. · [`../../config.example.yaml`](../../config.example.yaml) — account, channel, paths, caption presets, schedule (generic placeholders).
- [`../youtube-clipping/SKILL.md`](../youtube-clipping/SKILL.md) — moment research → `moments.json`. · [`../editing-advanced/SKILL.md`](../editing-advanced/SKILL.md) — advanced visual editing techniques.
- [`../fyp-strategy/SKILL.md`](../fyp-strategy/SKILL.md) — hook library, retention, metadata + experiment design. · [`../clip-qa-gate/SKILL.md`](../clip-qa-gate/SKILL.md) — automated QA gate before upload. · [`../whop-clip-ship/SKILL.md`](../whop-clip-ship/SKILL.md) — Whop campaign rules (beat growth tactics).
