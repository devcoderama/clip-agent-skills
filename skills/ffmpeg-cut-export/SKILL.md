---
name: ffmpeg-cut-export
description: "FFmpeg cookbook for cutting and exporting vertical 1080x1920 clips: cut/trim, scale/crop five layouts, encode H.264 + AAC, ffprobe verification, and loudnorm EBU R128; use when cutting or exporting clips from the clip-production pipeline."
version: 3.0.4
last_verified: 2026-12-04
expires: 2027-03-04
---

# FFmpeg Cut & Export — Clip Cutting and Export Cookbook

> Language: see [CONVENTIONS.md](../../CONVENTIONS.md).

> FFmpeg command cookbook for **cut & export** of vertical **1080x1920, H.264 + AAC** clips from the `clip-production` pipeline. Commands here come from the repo pipeline scripts (`render_clip.sh`, `loudnorm.sh`) or were run first-hand on this VM (ffmpeg 8.1.2, CPU-only). No technique in this skill guarantees any platform performance — only measured technical numbers are guaranteed (resolution, duration, loudness).

## 1. Purpose

Cut source into a clean clip, convert it to a vertical layout, export it with the repo encoding presets, and verify the result with `ffprobe` — without guessing flags, without breaking subtitle sync, and without repeating documented failures (shifted subtitles, divergent loudnorm, muxer mis-guessing).

## 2. When to use

**Use when:** cutting a clip window from source; extracting audio for transcription/Whisper; converting a 16:9 clip to vertical 1080x1920 (one of the five §6 layouts); exporting the final clip (CRF or bitrate); normalizing loudness to -14 LUFS; joining segments (hook reorder, dead-air removal).
**Do not use when:** downloading source (skill `yt-dlp-download`); word transcription (skill `whisper-subtitles`); Remotion motion-graphics rendering (skill `remotion-shorts`); upload/publishing (skill `whop-clip-ship`).

## 3. Prerequisites

| Tool | Version / condition | Notes |
|---|---|---|
| ffmpeg + ffprobe | **8.1.2** | `last_verified: 2026-12-04` [tested] |
| CPU | No GPU | This VM is CPU-only — all encodes `libx264` [tested] |
| RAM | 7,7 GB | Render one at a time; check `free -m` first (§11) |
| Output disk | Home disk | `/tmp` tmpfs is only 512 MB — NEVER output to `/tmp` (§11) |

## 4. Seeking rule — read before any command

**Output seeking (`-ss` AFTER `-i`) does not reset timestamps**, so the `subtitles`/`ass` filter reads source time, not clip time — subtitles shift [from-repo]. Correct procedure, two steps: **1. Pre-trim** the source to a clean file (input seeking allowed, §5.1) — no subtitle filter. **2. Render from that clean file WITHOUT seeking**, with 0-based ASS (first word at clip t=0) [from-repo]. Repo evidence: explicit-PlayRes ASS render on a pre-trimmed file — text appears in the t=2 second frame (dialog window 1–4 seconds) [from-repo]. **Never** add `-ss` to a render/layout command (§6) or a loudnorm command (§9).

## 5. Cut / trim

### 5.1 Video pre-trim — input seeking + re-encode

`-ss` BEFORE `-i` = input seeking (fast; with re-encode, output timestamps are clean from 0). Always re-encode — never `-c copy` for pre-trim (the cut can start off-keyframe and timestamps stay dirty). Pre-trim command [tested]:
```bash
# [tested] — B1 final.mp4 (10,4 seconds, 60fps) -> 5,0 seconds from t=2
ffmpeg -y -v error -ss 2 -t 5 -i final.mp4 \
  -c:v libx264 -crf 18 -preset fast \
  -c:a aac -b:a 384k -ar 48000 trim.mp4
```

Smoke test T1 evidence: measured duration **5,000000 seconds** (target 5,0). `-t` = clip duration, not end point; for an end point use `-to` instead of `-t` [needs-verification].

### 5.2 Extract audio for transcription — decode, NEVER `-c copy`

Whisper needs **16 kHz mono**. Extract with full decode — `-c copy` copies the original codec (e.g. Opus) without resampling and breaks word timing. For audio only, add `-vn`. Extraction command [from-repo]:
```bash
# [from-repo] — pipeline-detail.md §3 recipe; same pattern tested in T4
ffmpeg -ss 5 -t 5 -i final.mp4 -ac 1 -ar 16000 audio-16k.wav
```

Smoke test T4 evidence (C2, 5 seconds): **16000 Hz, 1 channel, 5,000000 seconds**.

## 6. Scale / crop — five repo layouts

General pattern [from-repo]: `scale=W:H:force_original_aspect_ratio=increase,crop=W:H` — scale until the smallest side meets the target, then crop the rest; no aspect distortion, no black bars. Always close the video chain with `format=yuv420p`.

**Orientation = DISPLAY aspect, never coded size.** Before picking
a layout, ffprobe must read rotation:
`ffprobe -v error -select_streams v:0 -show_entries stream=width,height -show_entries stream_side_data=rotation -of default=nw=1 in.mp4`.
Rotation ±90 swaps width/height first (coded 1920x1080 + rotation
-90 = display portrait 1080x1920). Display portrait never uses
blur-bg. **Never force foreground `scale=W:H`** (both dimensions) —
use `scale=1080:-2` (aspect preserved; portrait → 1080x1920,
16:9 → 1080x608). Forced W:H squashed a portrait clip ~3.16x
vertically (aired 2026-12-12).

| Layout | When | Filtergraph (summary) | Status |
|---|---|---|---|
| `v3-split` | Gameplay + facecam (default) | Blur sigma 30 + face `crop=858:540:0:540`, `scale=1080:680`, `vstack` | [tested] T3 |
| `vertical-crop` | 1 speaker | `crop=608:1080:656:0,scale=1080:1920` | [tested] T2 |
| `split-bagi-dua` | 2 people side by side | Top `crop=960:1080:0:0`, bottom `crop=960:1080:960:0`, each `scale=1080:960`, `vstack` + `drawbox` line | [from-repo] |
| `blur-bg` | Display-landscape source only, blurred background | Blur sigma 40 + foreground `scale=1080:-2` centered | [from-repo] |
| `pip` | Small corner facecam | Full gameplay + face `scale=480:270`, `overlay=W-w-40:H-h-40` | [from-repo] |

Full filtergraphs (single source): [`../clip-production/layouts.md`](../clip-production/layouts.md). Repo `render_clip.sh` usage (input ALREADY pre-trimmed, no seeking) [from-repo]:
```bash
# [from-repo] — render_clip.sh, v3-split layout + ASS
./render_clip.sh --input clip_trim.mp4 --layout v3-split \
  --face-crop 858:540:0:540 --ass clip.ass --output clip_final.mp4
```

### 6.1 Direct vertical-crop

`CROP_X` default 656 — shift to follow the speaker. Command [tested]:
```bash
# [tested] — T2: pre-trimmed B1 -> 1080x1920, h264, yuv420p, 5,013 seconds
ffmpeg -y -v error -i trim.mp4 \
  -vf "crop=608:1080:656:0,scale=1080:1920,format=yuv420p" \
  -c:v libx264 -crf 18 -preset fast -c:a aac -b:a 384k -ar 48000 \
  -movflags +faststart vertical.mp4
```

Layout lesson (assessed 4 Dec 2026): split-bagi-dua ONLY for 2 people side by side; 1 speaker -> vertical-crop; non-vocal music clips with static visuals need movement (zoom/pan/cut), not just a crop.

### 6.2 Direct v3-split

Command [tested]:
```bash
# [tested] — T3: pre-trimmed B1 -> 1080x1920, 5,013 seconds
ffmpeg -y -v error -i trim.mp4 -filter_complex \
  "[0:v]split[g][f];[g]split[gb][gf];[gb]scale=1080:1240:force_original_aspect_ratio=increase,crop=1080:1240,gblur=sigma=30[bg];[gf]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2[game];[f]crop=858:540:0:540,scale=1080:680[face];[game][face]vstack,format=yuv420p[v]" \
  -map "[v]" -map 0:a -c:v libx264 -crf 18 -preset fast -profile:v high \
  -pix_fmt yuv420p -c:a aac -b:a 384k -ar 48000 -movflags +faststart v3split.mp4
```

## 7. Encode — CRF vs bitrate

| Preset | Video | Audio | Use when |
|---|---|---|---|
| `crf` (default) | CRF 18, preset `fast`, `-profile:v high` | AAC 384k, 48 kHz | Default — stable per-frame quality; size follows complexity |
| `bitrate` | `-b:v 8M` (fps ≤30) / `12M` (fps >30), `-maxrate` = bitrate, `-bufsize` = 2× bitrate | AAC 384k, 48 kHz | Controlled size/bitrate needed (official YouTube numbers) |

Both always use: `-pix_fmt yuv420p`, `-movflags +faststart` (moov first — streaming starts immediately), and bt709 colorspace flags [tested]. Bitrate numbers from the official YouTube page (https://support.google.com/youtube/answer/1722171) [from-repo].

### 7.1 Colorspace trap — CLI flags ignored

ffmpeg 8.1.2 IGNORES `-color_primaries` / `-color_trc` (stream stays `unknown`). What works for libx264 [tested]:
```bash
# [tested] — all three recorded as bt709 in ffprobe (repo: encoding.md §1)
-x264-params "colorprim=bt709:transfer=bt709:colormatrix=bt709"
```

`-colorspace bt709` is still used (it works); CLI flags are kept for HW encoders. Always verify with ffprobe (§8), do not trust that flags were passed through.

### 7.2 Bitrate encode

Command [tested]:
```bash
# [tested] — T7: 60fps -> 12M; measured video bitrate 12.899.502 bps
ffmpeg -y -v error -i trim.mp4 \
  -vf "crop=608:1080:656:0,scale=1080:1920,format=yuv420p" \
  -c:v libx264 -preset fast -b:v 12M -maxrate 12M -bufsize 24M -profile:v high \
  -pix_fmt yuv420p -c:a aac -b:a 384k -ar 48000 -movflags +faststart bitrate.mp4
```

Measured bitrate 12,9 Mbps is slightly above the 12M target (VBR + muxing) — this is a measured number, not a failure; if the platform limit is strict, lower `-b:v` / `-maxrate` and re-measure.

### 7.3 No GPU — hwaccel is fallback only [from-repo]

`render_clip.sh --hwaccel auto` checks which encoders actually exist (`ffmpeg -encoders`): `h264_nvenc` / `h264_vaapi` / `h264_qsv` if PRESENT, falls back to `libx264` if not. This VM is CPU-only — the `ffmpeg -hwaccels` list is compile-in only, not available devices. Do not force `-c:v h264_nvenc` without a GPU [needs-verification].

## 8. Verify output with ffprobe

Do not claim an export passed before reading these numbers. Commands [tested]:
```bash
# [tested] — used in all smoke tests (T1–T3, T7)
ffprobe -v error -select_streams v:0 \
  -show_entries stream=width,height,codec_name,r_frame_rate,pix_fmt \
  -show_entries format=duration -of default=nw=1 clip_final.mp4
ffprobe -v error -select_streams a:0 \
  -show_entries stream=codec_name,sample_rate,channels -of default=nw=1 clip_final.mp4
```

| Check | Vertical clip target |
|---|---|
| Resolution | 1080x1920 |
| Video codec | h264, `pix_fmt` yuv420p |
| Frame rate | Matches source (B1: 60fps; C2: 29,97fps) |
| Duration | Matches `-t` ±0,15 seconds (T1: 5,000000; T2/T3: 5,013000) |
| Audio | aac, 48000 Hz, 2 channels (or 16000 Hz mono for Whisper, §5.2) |
| Faststart | moov before mdat — check with `ffprobe -v trace` if unsure [needs-verification] |

## 9. Loudnorm — two-pass + fallback

Repo working target: **-14 LUFS integrated, true peak ≤ -1 dBTP, LRA 11** — a common-practice working target, NOT an official TikTok/IG spec. Enforced verification: measured I within **±2 LU** of target, measured TP **≤ -1,0 dBTP**. Details + B1 finding numbers: `references/loudnorm-notes.md`. Repo script command [from-repo]:
```bash
# [from-repo] — loudnorm.sh: two-pass, verification, automatic fallback
./loudnorm.sh --input clip.mp4 --output clip_norm.mp4 --target -14 --tp -1.5
```

Script flow: pass 1 measure (`print_format=json`) -> pass 2 apply with `measured_I/TP/LRA/thresh`, `offset`, `linear=true`, video copied (`-c:v copy`) -> verify -> if failed, fallback (§9.2). Smoke test T5 evidence (5-second C2 trim, `--tp -1,5`, two-pass path): input I=-15,63 LUFS, TP=-2,45 dBTP -> re-measured output **I=-13,71 LUFS, TP=-1,47 dBTP** — passed (I ±2 LU, TP ≤ -1,0).

### 9.1 AAC raises true peak ~0,3 dB [tested]

loudnorm `--tp -1` -> measured TP -0,73 dBTP; `--tp -1,5` -> measured TP -1,17 dBTP. Rule: **set `--tp` 0,5 dB below the required limit** (e.g. `--tp -1,5` for a -1,0 dBTP limit). `--tp` is a limiter setting, NOT the verification limit.

### 9.2 Fallback ladder — two-pass diverges on already-loud input [tested]

B1 finding 4 Dec 2026 (input I=-16,14 LUFS, TP=-0,17 dBTP): measured TP ROSE as `--tp` was lowered — -1,5 -> -0,88; -2,5 -> -0,82; -3,5 -> +0,63; -4,5 -> +0,79 (off by 5,3 dB); 4 retries all failed. Single-pass (without `measured_*`/`offset`) on the same file PASSED: `--tp -1,5` -> I=-14,63, TP=-1,20 — but `--tp -1` FAILED (TP=-0,82). **Single-pass is NOT monotonic in `--tp`.** Reliable ladder: (1) two-pass at the requested `--tp`; (2) if verification fails -> single-pass at the same `--tp`; (3) if still failing -> single-pass once more at `--tp - 0,5 dB`; (4) if all three fail -> exit 1, re-call with a lower `--tp`. Do not retry unboundedly. Fallback ONLY if two-pass verification fails — two-pass stays default (tested on normal input: -35,76 LUFS -> -14,01 LUFS).

### 9.3 Temp filename trap [tested]

The fallback temp name MUST carry a container extension ffmpeg recognizes: `${OUT%.*}.singlepass.tmp.${OUT##*.}`. The name `${OUT}.singlepass.tmp` (no extension) makes ffmpeg fail to pick a muxer — fix from a real failure.

## 10. Concat — filter, not demuxer

Join segments (e.g. hook reorder: `[hook][awal][sisa]`) with the **one-pass `concat` filter** (encode once) [from-repo]. NEVER per-segment concat-demuxer (re-encode then `-c copy`): AAC priming accumulates — 3 segments give 0,046 seconds A/V offset (>1 frame). Concat filter: offset ≤0,02 seconds [from-repo]. Command [tested]:
```bash
# [tested] — T6: 2 lavfi segments of 2 seconds -> 4,000000 seconds, one encode
ffmpeg -y -v error -f lavfi -i "testsrc2=size=640x360:rate=30:duration=2" \
  -f lavfi -i "sine=frequency=440:duration=2" \
  -f lavfi -i "testsrc2=size=640x360:rate=30:duration=2" \
  -f lavfi -i "sine=frequency=880:duration=2" \
  -filter_complex "[0:v][1:a][2:v][3:a]concat=n=2:v=1:a=1[v][a]" \
  -map "[v]" -map "[a]" -c:v libx264 -crf 18 -preset fast -pix_fmt yuv420p \
  -c:a aac -b:a 128k gabung.mp4
```

## 11. Environment traps

| Symptom | Cause | Fix | Status |
|---|---|---|---|
| Output fails / disk full mid-render | `/tmp` tmpfs 512 MB | Output ALWAYS to home disk (e.g. `~/workspace/v3.0.1-work/ffmpeg/`), not `/tmp` | [tested] |
| Render dies / corrupts mid-run | Service restart kills foreground processes | Long renders detached: `nohup ... > render.log 2>&1 &` | [from-repo] |
| Own shell dies when killing a process | `pkill -f <pattern>` — pattern is in own command line | Kill by PID (`kill <pid>`), never `pkill -f` own pattern | [from-repo] |
| Encode fails "encoder not found" | Forcing `h264_nvenc` without a GPU | Let it fall back to `libx264` (§7.3) | [from-repo] |
| Slow render / OOM | 7,7 GB RAM, render + Whisper + QA at once | One heavy job at a time; check `free -m` before rendering | [from-repo] |
| Subtitles shifted after render | Output seeking before the `ass` filter | Pre-trim first, render without seeking (§4) | [from-repo] |
| Muxer fails to guess format (loudnorm fallback) | Temp without extension | `${OUT%.*}.singlepass.tmp.${OUT##*.}` (§9.3) | [tested] |

## 12. Smoke test

`scripts/smoke-test.sh` runs T1–T7 above on real fixtures and verifies each output with ffprobe. Run command [tested]:
```bash
# [tested] — 4 Dec 2026: 7 passed, 0 failed, 1 skipped; exit 0
bash scripts/smoke-test.sh ~/workspace/v3.0.1-work/ffmpeg
```

4 Dec 2026 results (log: `~/workspace/v3.0.1-work/ffmpeg/smoke-test.log`): T1 pre-trim 5,000000 seconds; T2 vertical-crop 1080x1920 h264 yuv420p; T3 v3-split 1080x1920, 5,013 seconds; T4 audio 16000 Hz mono; T5 loudnorm two-pass I=-13,71, TP=-1,47; T6 concat 4,000000 seconds; T7 measured bitrate 12.899.502 bps. T0 skipped: A1 fixture `a1-1080p.mp4` corrupt (`moov atom not found`) — B1/C2 used instead. Note: a repaired A1 file (`test-fixed-a1.mp4`, 25fps, 29,802 seconds) exists in the same folder but is NOT this task's fixture [needs-verification].

## 13. References

- [`../clip-production/layouts.md`](../clip-production/layouts.md) — single source for the five layout filtergraphs (`references/layouts-cheat.md` is only a pointer).
- `references/loudnorm-notes.md` — two-pass, B1 finding, `--tp` ladder.
- `scripts/smoke-test.sh` — smoke tests T0–T7 (B1/C2 fixtures + lavfi).
- Render + loudnorm commands live in the repo: `clip-production/scripts/` (`render_clip.sh`, `loudnorm.sh`) — this skill is only their cookbook.

## 14. What not to do

- Do not pick a layout from coded width/height — apply
  `stream_side_data` rotation first; display portrait never blur-bg (§6).
- Do not force foreground `scale=W:H` — `scale=1080:-2` only (§6).
- Do not use output seeking (`-ss` after `-i`) before a subtitle filter — pre-trim first (§4).
- Do not `-c copy` for pre-trim or 16 kHz audio extraction.
- Do not output to `/tmp` (512 MB tmpfs).
- Do not force a HW encoder without a GPU; do not `pkill -f` your own pattern.
- Do not claim numbers without `ffprobe` — duration, resolution, and loudness must be measured, not estimated.
- Do not skip loudnorm verification (I ±2 LU, TP ≤ -1,0 dBTP) before an export counts as done.
