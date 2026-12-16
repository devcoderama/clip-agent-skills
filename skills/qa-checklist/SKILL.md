---
name: qa-checklist
description: "Pre-posting QA checklist for short-form clips — the protocol QA gate as a written pass/fail checklist: duration and ratio per campaign rules, captions inside the safe zone (sample frames), clear audio with no clipping, no other-platform watermark, aspect/distortion check, strong hook in the first 3 seconds, verifiable caption claims, then mandatory babu1+babu2+babu3 review before upload. Automated checks via clipcore qa/loudness, manual ffprobe/ffmpeg fallback. Use after render, before every post or submit."
version: 0.2.0
last_verified: 2026-12-17
---
> Language: see [CONVENTIONS.md](../../CONVENTIONS.md).

# QA Checklist — Pre-Posting Gate (Protocol)

> Campaign/platform rules beat growth tactics. Platform numbers:
> [`../../references/platform-specs.md`](../../references/platform-specs.md).
> Fact labels: `[tested]` = run/measured ourselves; `[from-repo]` =
> old claim, not re-tested; `[needs-verification]` = not yet
> confirmable. Nothing here guarantees FYP/viral.

## When to use

- After render + loudnorm, **before every post or submit** — this is
  step 4 (QA gate) of the agent protocol in `CONVENTIONS.md`
  (verified 2026-12-12).
- Relation to [`../clip-qa-gate/SKILL.md`](../clip-qa-gate/SKILL.md):
  clip-qa-gate is the deep automated gate (`qa_check.py`, 20 checks,
  contact sheet, 0–5 rubric). This skill is the short written
  checklist every agent fills in per clip. Run clip-qa-gate when
  available; this checklist is the minimum that must exist in the
  task report either way.
- Re-run from the top after every re-render. Never reuse a checklist
  from an older render of the same filename.

## Steps

### 1. Automated checks first (clipcore)

`clipcore` is the Rust core in `core/` (release `clipcore-v0.1.0`,
verified 2026-12-12). Install per README "clipcore — install
first". Exit codes: 0 PASS, 1 FAIL, 2 usage error.

```bash
# [tested] 2026-12-12 — duration vs campaign minimum, ratio, codec
clipcore qa clip.mp4 --min-duration 8
# [tested] 2026-12-12 — loudness verdict -14 LUFS ±0.3, TP <= -1.0
clipcore loudness clip.mp4
```

Example output `[tested]` 2026-12-12 (real clip, 20.1 s):

```text
PASS qa clip.mp4
[OK] resolution 1080x1920 (target 1080x1920)
[OK] duration 20.1 s (campaign minimum 8 s)
[OK] fps 30 (min 24)
[OK] video codec h264 (target h264)
[OK] audio aac (target aac)
[OK] size 19.93 MB
PASS loudness clip.mp4
integrated: -13.90 LUFS (target -14 ±0.3)
true peak : -1.35 dBTP (max -1.0)
```

Set `--min-duration` from the live campaign rules (protocol step 3:
verify rules on the real campaign page first). Reference points
verified 2026-12-12: Whop campaigns minimum 8 s; default Shorts
11–25 s when the campaign states no duration rule
(`platform-specs.md` §1 `[needs-verification]`).

### 2. Manual fallback (no clipcore)

Duration + ratio + codec with ffprobe `[tested]` 2026-12-12:

```bash
ffprobe -v error -show_entries stream=codec_type,codec_name,width,height,sample_aspect_ratio,display_aspect_ratio,r_frame_rate \
  -show_entries format=duration -of default=noprint_wrappers=1 clip.mp4
```

Example output `[tested]` 2026-12-12:

```text
codec_name=h264
codec_type=video
width=1080
height=1920
sample_aspect_ratio=1:1
display_aspect_ratio=9:16
r_frame_rate=30/1
codec_name=aac
codec_type=audio
duration=20.100000
```

Audio loudness measure with loudnorm `[tested]` 2026-12-12 —
read `input_i` (integrated LUFS) and `input_tp` (true peak):

```bash
ffmpeg -hide_banner -i clip.mp4 -vn \
  -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null -
```

Example output `[tested]` 2026-12-12: `"input_i" : "-13.90"`,
`"input_tp" : "-1.35"`. Working target (verified 2026-12-12,
`platform-specs.md` §3): **-14 LUFS integrated, true peak
≤ -1 dBTP** — common practice, not an official platform spec
`[needs-verification]`.

### 3. Aspect / distortion check (mandatory, no skip)

A squashed clip passed the old gate (2026-12-12: portrait source
forced into a landscape band over portrait blur). Numbers alone do
not catch this — check both:

1. **ffprobe final:** `width=1080 height=1920`,
   `sample_aspect_ratio=1:1` (SAR), `display_aspect_ratio=9:16`
   (DAR). Any other SAR/DAR = FAIL. Also record the SOURCE
   display aspect: ffprobe `stream_side_data=rotation` on the
   source; rotation ±90 swaps coded width/height (coded
   1920x1080 + rotation -90 = display portrait 1080x1920).
2. **Frame grabs start/middle/end, judged visually:** people and
   objects not squashed or stretched (check body proportions);
   the picture fills the frame as the chosen layout intends.
   Blur-background layout is ONLY for display-landscape sources.
   A display-portrait source must never be forced into a
   landscape band — use full-frame portrait crop/fit.
   **Blur bands top+bottom >25% of frame height while the source
   display aspect is portrait = FAIL**, no exceptions.
3. **Subtitles sit on the picture inside the safe zone**, never
   floating in empty blur bands above/below a shrunken picture.

Any item fails: fix layout, re-render, re-check from step 1.

### 4. Safe-zone sample frames

Extract frames at 1 s and 3 s (add middle/end for longer clips)
`[tested]` 2026-12-12:

```bash
ffmpeg -y -v error -ss 1 -i clip.mp4 -frames:v 1 frame-1s.png
ffmpeg -y -v error -ss 3 -i clip.mp4 -frames:v 1 frame-3s.png
```

Open the frames and check caption/hook text against the presets
(verified 2026-12-12, `platform-specs.md` §2.4, frame 1080x1920):

| Preset | Caption bottom edge | Use when |
|---|---|---|
| Shorts-only | y1500–1560 (PASS up to 1600) | Clip airs ONLY on YouTube Shorts |
| Cross-post | y≤1248 | Clip airs on >1 platform |

Shared cross-post safe zone: x120–888, y288–1248 (narrowing to
x120–780 below y840). Organic safe zones are third-party
measurements, not official pixel specs `[needs-verification]`
(verified 2026-12-12). Default to cross-post if unsure. For pixel
measurement instead of eyeballing, use clip-qa-gate
`caption_pixels`/`ui_overlay`.

### 5. Fill the written checklist

Copy into the task report, one line per item, PASS/FAIL + evidence:

```text
QA checklist — clip.mp4 — 2026-12-12
[ ] Duration + ratio per campaign rules (clipcore qa / ffprobe)
[ ] Aspect: 1080x1920 SAR 1:1 DAR 9:16; source display aspect recorded (rotation applied); start/mid/end frames not squashed/stretched, body proportions normal; layout matches display orientation (blur-bg = display-landscape only; blur bands >25% + portrait source = FAIL); subtitles on picture, not in empty blur
[ ] Captions inside safe zone (frames 1s/3s checked, preset: ___)
[ ] Audio clear, no clipping (loudness ___ LUFS, TP ___ dBTP)
[ ] No other-platform watermark visible in sample frames
[ ] Hook strong in first 3 s (readable muted, topic clear by 3 s)
[ ] Caption claims verifiable (every claim traceable to source)
Verdict: PASS / FAIL (item: ___)
```

### 6. On FAIL

Protocol rule (verified 2026-12-12): one item fails → fix once,
re-render, re-check the whole checklist. Still fails → **stop and
report** (step, error, last state, follow-up options). Never post
"fix later". Record the failure reason for
[`../performance-tracking/SKILL.md`](../performance-tracking/SKILL.md).

### 7. Babu review before upload (mandatory)

Owner rule 2026-12-12: no clip uploads until **babu1, babu2, and
babu3 all score it 70 or higher**.

1. After QA PASS, send each babu via `agent_tasks` (Supabase
   realtime): final clip reference + 3 frame grabs
   (start/middle/end) + metadata (campaign, channel, title,
   duration) + QA checklist result.
2. Each babu replies in this exact format:
   `SCORE: <1-100>` / `REASON: <one line>` /
   `FIXES: <specific defects to fix, required if score <70>`
   Judged on aspect/distortion, captions, hook, campaign rules.
3. Upload only when **all three scores are 70 or higher**. Any
   score below 70: fix exactly the defects that babu named,
   re-render, re-run QA, resend to all three for a new score.
4. Record verdicts in `runs/<date>/state.json` and the final
   report. Only exception: the owner explicitly says upload this
   clip directly.
5. Honest risk: if a babu task-watcher is stuck, upload waits.
   Escalate to the owner — never bypass silently, never upload
   on 2/3 scores.

## Common mistakes

- **Checklist from an old render.** Same filename, new content —
  always re-run after re-rendering.
- **Wrong `--min-duration`.** Copied from `campaign-rules.md`
  without checking the live campaign page (protocol step 3).
- **Shorts-only preset on a cross-post clip.** Passes here, caption
  covered by TikTok/Reels UI there. Default cross-post.
- **Loudness checked before loudnorm.** Order: render → loudnorm →
  QA. Pre-loudnorm numbers measure the wrong file.
- **Hook judged from the script.** Judge frames 0–3 s muted, like a
  first-time viewer.
- **Watermark checked only at second 1.** Watermarks can appear
  mid-clip; check middle/end frames too.
- **Portrait source in blur-bg layout.** Squashed landscape band
  over portrait blur; see step 3. Blur-bg is display-landscape
  only — coded 1920x1080 with rotation -90 IS portrait. Record
  source rotation; never force foreground `scale=W:H`, use
  `scale=1080:-2`.
- **Uploading before all babu scores ≥80.** QA PASS alone is not
  permission to upload (step 7).
- **Claims "probably true".** If a caption claim cannot be traced
  to the source material or a verifiable fact, it FAILs.

## References

- Agent protocol: [`../../CONVENTIONS.md`](../../CONVENTIONS.md)
- Deep automated gate + rubric:
  [`../clip-qa-gate/SKILL.md`](../clip-qa-gate/SKILL.md)
- Safe zone + loudness numbers:
  [`../../references/platform-specs.md`](../../references/platform-specs.md)
- clipcore commands + exit codes:
  [`../../core/README.md`](../../core/README.md)
- Failure recording:
  [`../performance-tracking/SKILL.md`](../performance-tracking/SKILL.md)
