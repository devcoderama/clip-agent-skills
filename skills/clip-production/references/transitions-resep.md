# Transitions — ffmpeg Recipe Catalog

> Split from `transitions.md` (12 Dec 2026, parent file too long).
> Content unchanged; § numbers same as in the parent file.

## ffmpeg recipe catalog

Each recipe below has: full command, parameter explanation,
**expected result**, verification method, and `status`.

### 1. Scene-to-scene: `xfade` + `acrossfade` — UNCHANGED

`status: tested` `[tested]` — the only old transition recipe that was
correct without fixes. Tested 4 Dec 2026: two 10 s segments →
**video 19,700 s / audio 19,715 s** (expected 10+10−0,3 = 19,7;
15 ms difference = 1 audio frame — normal).

```bash
ffmpeg -i seg1.mp4 -i seg2.mp4 -filter_complex \
"[0:v][1:v]xfade=transition=fade:duration=0.3:offset=9.7,format=yuv420p[v]; \
 [0:a][1:a]acrossfade=d=0.3[a]" \
-map "[v]" -map "[a]" -c:v libx264 -c:a aac out.mp4
```

- `offset` = second when the transition STARTS (in the first segment,
  must be **< first segment duration**). `duration` = transition length.
- **WARNING — 1-frame margin [tested 4 Dec 2026]:** `offset`
  + `duration` must NOT exceed the first segment's *frame-rounded*
  duration. Nominal duration (e.g. 0,918 s) is rounded by trim to the
  frame grid (55 frames @60fps = 0,9167 s); if the transition end passes
  the actual duration even by <1 frame, `xfade` DROPS the first segment —
  tested on real clip B1 60fps (2-xfade chain without margin: video
  7,03 s vs audio 10,09 s). Rule: `offset` ≤ actual_duration −
  `duration` − 1/fps; `remove_deadair.py` applies this automatically
  (offset = total − duration − 1/fps, acrossfade d = duration + 1/fps).
- **Requirement:** both inputs must share fps and resolution;
  `acrossfade d` must equal `xfade` duration.
- **Audio:** always pair `xfade` with `acrossfade` (same d) so audio
  does not cut harshly.
- Change `transition=` per catalog: `fade` (crossfade),
  `wipeleft`/`wiperight` (whip pan), `slideleft`/`slideright` (slide),
  `smoothleft`/`smoothright` (smooth slide), `circleopen` (iris),
  `dissolve`, `pixelize` (glitch-ish), `fadeblack` (dip to black),
  `fadewhite` (white flash), `hblur` (blur).
  Full list: `fade`, `wipeleft`, `wiperight`, `wipeup`,
  `wipedown`, `slideleft`, `slideright`, `slideup`, `slidedown`,
  `smoothleft`, `smoothright`, `smoothup`, `smoothdown`,
  `circlecrop`, `rectcrop`, `circleopen`, `circleclose`, `horzopen`,
  `horzclose`, `vertopen`, `vertclose`, `diagbl`, `diagbr`, `diagtl`,
  `diagtr`, `hlslice`, `hrslice`, `vuslice`, `vdslice`, `dissolve`,
  `pixelize`, `radial`, `hblur`, `fadeblack`, `fadewhite`.
  Variants other than `fade` are not tested one by one `[from-repo]`.
- **Expected result:** total duration = dur1 + dur2 − xfade duration
  (video and audio equal, difference ≤1 frame).
- **Verification:** `ffprobe -show_entries stream=duration` on video
  and audio; compare with the calculation above.

### 2. Zoom punch-in (within one segment, at a key moment)

`status: tested` (synthetic) + `[needs-verification]` on real footage.

**Recipe kept** — but honestly labeled: the "zoompan `d=1`
jitter/stutter" claim was **NOT reproduced on synthetic input**
`[tested]`. Tested 4 Dec 2026 (also AUDIT §3.3): 2 s trim →
**60 frames / 2,000 s / 30 fps — exact**; zoom rises smoothly and
monotonically; frame-diff MAD mean 2,07, max 6,53 (no spikes).
Jitter may appear only on real footage (fast motion / 60fps / long
source) — that remains `[needs-verification]`.

```bash
ffmpeg -i seg.mp4 -vf \
"trim=start=10:end=12,setpts=PTS-STARTPTS, \
 zoompan=z='min(1+0.1*on/60,1.1)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30" \
-c:v libx264 -c:a copy punch.mp4
```

- `on` = output frame number; `1+0.1*on/60` = zoom rises 10% over
  60 frames (2 seconds @30fps). `min(...,1.1)` = stops at 1.10.
- For a FAST punch-in (0,3 s = 9 frames): change `on/60` to `on/9`
  and `1.1` to `1.08`.
- Recipe uses `trim=start=10:end=12` — assumes a clip >12 s; adjust to
  your segment.
- **Main recommendation (safer):** punch-in in **Remotion**
  (spring — see [`examples/Transitions.tsx`](../examples/Transitions.tsx),
  `PunchIn` component) or cut the segment then static `scale` + `crop`
  (fixed zoom, no animation). Use `zoompan` only if neither alternative
  works — and **test on a short segment first** before the full render.
- **Expected result:** frame count = duration × fps; zoom rises
  monotonically without jumps.
- **Verification:** `ffprobe -count_frames` + measure frame-diff MAD
  between consecutive frames (spike >3x mean = jitter).

### 3. Speed ramp (slow-mo at a key moment) — FIXED (audio bug)

`status: tested` `[tested]`

**OLD BUG (never use the old recipe):** `trim` in `-vf` cuts only
VIDEO; audio via `-af` without `atrim` stays full length. Test
4 Dec 2026 (also AUDIT §3.5): 0.5x slow-mo without `atrim` →
**video 1,97 s vs audio 19,99 s** — file becomes ~20 s, total desync.
When this segment is joined into a clip, everything after it shifts.

**Correct recipe — add `atrim` + `asetpts` to the audio chain:**

status: tested `[tested]`
```bash
# 2-3 second segment becomes 0.5x slow-mo (duration becomes ~2 seconds)
ffmpeg -i seg.mp4 -vf \
"trim=start=2:end=3,setpts=PTS-STARTPTS,setpts=2*PTS" \
-af "atrim=start=2:end=3,asetpts=PTS-STARTPTS,atempo=0.5" \
-c:v libx264 -c:a aac slow.mp4
```

status: tested `[tested]`
```bash
# 2-4 second segment becomes 2x fast (duration becomes ~1 second)
ffmpeg -i seg.mp4 -vf \
"trim=start=2:end=4,setpts=PTS-STARTPTS,setpts=0.5*PTS" \
-af "atrim=start=2:end=4,asetpts=PTS-STARTPTS,atempo=2.0" \
-c:v libx264 -c:a aac fast.mp4
```

- `setpts=2*PTS` = 0.5x video (slow); `setpts=0.5*PTS` = 2x video
  (fast). `atempo` must match the video factor.
- If audio must not change (live music), do **not** use `atempo` — cut
  audio separately or let audio run normally with only video in slow-mo
  (sync will drift — very short moments only).
- "AI-feeling" speed ramp: fast (1.5x) → normal → slow-mo (0.5x) at the
  key moment, then back to normal. Join 3 segments with `xfade` between.
- **Expected result:** 0.5x slow-mo: video 1,967 s + audio 1,972 s
  (measured 4 Dec 2026); 2x fast: video 1,066 s + audio 1,000 s.
  ±1–2 frame difference from calculation = trim-boundary rounding,
  not a bug.
- **Verification:** `ffprobe -show_entries stream=duration` — video and
  audio durations must match (±0,05 s). If audio is far longer, `atrim`
  was forgotten.

### 4. White flash / dip to black (at a beat point) — FULLY FIXED

`status: tested` `[tested]`

**OLD RECIPE DISCARDED — BUG [tested]:**

```bash
# DO NOT USE — this recipe is WRONG (documented as a bug example)
# fade=t=in:st=5:d=0.075:color=white,fade=t=out:st=5.075:d=0.075:color=white
```

Test result: luma **255 (pure white) in ALL frames t<5 and t>5,15** —
video white for 9,87 s of 10 s; content visible only ~0,13 s.
Dip-to-black same pattern (luma 0 everywhere except ~8 frames).

**CAUSE:** `fade=t=in` means "start from the fade color, then emerge
into video" — BEFORE `st`, frames ARE the fade color. `fade=t=out`
means "from video toward the fade color" — AFTER `st+d`, frames ARE
the fade color. Two sequential fades = video lives only in the
0,07–0,15 s gap between them.

**Correct recipe — `drawbox` + `enable='between(...)'`:**

status: tested `[tested]`
```bash
# 0,15 second white flash at second 5
ffmpeg -i in.mp4 -vf \
"drawbox=x=0:y=0:w=iw:h=ih:color=white:t=fill:enable='between(t,5,5.15)'" \
-c:a copy out.mp4
```

status: tested `[tested]`
```bash
# 0,3 second dip to black at second 8
ffmpeg -i in.mp4 -vf \
"drawbox=x=0:y=0:w=iw:h=ih:color=black:t=fill:enable='between(t,8,8.3)'" \
-c:a copy out.mp4
```

- `drawbox ... t=fill` covers the whole frame with color; `enable`
  limits it to the time window only. Outside the window, frames are
  untouched.
- **Expected result (measured 4 Dec 2026):** flash — normal luma
  ~127–128 outside the window, **255 only frames 150–152** (t=5,00–5,07);
  dip — luma **0 only frames 240–249** (t=8,00–8,30), normal ~127
  outside the window.
- **Verification:** decode to rawvideo + compute mean luma per frame
  (measurement script: `ffmpeg -i out.mp4 -f rawvideo -pix_fmt gray -` +
  numpy). Luma must be normal outside the window, extreme only inside.
- Place EXACTLY on a beat / punchline moment (check audio waveform or
  transcript).
- Remotion alternative: `Flash` component in
  [`examples/Transitions.tsx`](../examples/Transitions.tsx).

### 5. Shake (impact, 0,2 seconds) — FIXED (segmentation)

`status: tested` `[tested]`

**OLD ONE-LINER DISCARDED — BUG [tested]:**

```bash
# DO NOT USE — this recipe is WRONG (documented as a bug example)
# crop=iw-20:ih-20:10+10*sin(2*PI*t*25):10+10*cos(2*PI*t*25)
```

Test result: output **250x460 from 270x480 input** (resolution shrinks —
crop without `scale` back) AND the effect applies to the **whole clip**
(no time limit).

**Correct recipe — segmentation + `crop`+`scale` inside the segment:**

status: tested `[tested]`
```bash
# 1. Cut 3 segments: before (0-3), shake (3-3.2), after (3.2-10)
ffmpeg -y -v error -i in.mp4 -vf "trim=start=0:end=3,setpts=PTS-STARTPTS" \
  -af "atrim=start=0:end=3,asetpts=PTS-STARTPTS" -c:v libx264 -c:a aac segA.mp4
ffmpeg -y -v error -i in.mp4 -vf "trim=start=3:end=3.2,setpts=PTS-STARTPTS,crop=iw-20:ih-20:10+10*sin(2*PI*t*25):10+10*cos(2*PI*t*25),scale=270:480" \
  -af "atrim=start=3:end=3.2,asetpts=PTS-STARTPTS" -c:v libx264 -c:a aac segB.mp4
ffmpeg -y -v error -i in.mp4 -vf "trim=start=3.2:end=10,setpts=PTS-STARTPTS" \
  -af "atrim=start=3.2:end=10,asetpts=PTS-STARTPTS" -c:v libx264 -c:a aac segC.mp4
# 2. Join back together
printf "file 'segA.mp4'\nfile 'segB.mp4'\nfile 'segC.mp4'\n" > concat.txt
ffmpeg -y -v error -f concat -safe 0 -i concat.txt -c copy shake.mp4
```

- `crop` shrinks the frame by 20 px, then `scale` restores the original
  size — output resolution stays.
- Time limiting via **segmentation** (cut → effect → join), NOT via
  `enable` — see warning below.
- **Expected result (measured 4 Dec 2026):** output stays **270x480**,
  duration 10,02 s; luma in the shake window differs slightly from
  source (124,8 vs ~127 — content shifted, normal).
- **Verification:** `ffprobe` resolution + duration; check frames inside
  and outside the window (outside, the image must match the source).

**WARNING — two shortcuts that FAIL, never write them:**

- `enable` on `crop` **FAILS** in ffmpeg 8.1.2 `[tested]`:
  `Timeline ('enable' option) not supported with filter 'crop'`,
  exit error. The `crop` filter does not support timelines.
- `offset × between()` variant **REJECTED** `[tested]`: runs (exit 0)
  but MAD vs source ~31 in ALL frames (also outside the window) —
  crop (0,0) + scale = static 8% zoom for the whole clip + a jump at
  the window boundary. Not a clean fix.
- Very short moments only (0,15–0,2 s). Shake through a whole clip =
  nauseating.
- More controlled alternative: `Shake` component in
  [`examples/Transitions.tsx`](../examples/Transitions.tsx).
