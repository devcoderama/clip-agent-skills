---
name: hyperframes-graphics
description: "Vertical motion graphics from HTML with HeyGen HyperFrames: use when making animated title segments, lower thirds, or motion overlays for static clips — render HTML + GSAP to 1080x1920 MP4 merged into footage via ffmpeg."
version: 3.0.2
last_verified: 2026-12-04
expires: 2027-03-04
---
> Language: see [CONVENTIONS.md](../../CONVENTIONS.md).

# HyperFrames Graphics — Motion Graphics from HTML

> Motion graphics workflow **without React and without a build step**: write
> the composition as `index.html` + GSAP animation, render to MP4 with the
> HyperFrames CLI (HeyGen, Apache 2.0, repo `github.com/heygen-com/hyperframes`).
> Output target: vertical **1080x1920, 30fps, H.264 + AAC**, final loudness
> **-14 LUFS**. No technique in this skill guarantees FYP/viral — what it
> can do is add motion to static visuals and keep technical
> quality. This skill is an ADAPTATION of the official HyperFrames skill
> (`npx skills add heygen-com/hyperframes`) to the clip pipeline — not a raw
> copy: resolution, fps, audio, and assembly are adapted to Shorts/Reels.

## 1. Goal

Produce short motion-graphics segments (animated titles, lower thirds,
motion overlays, equalizers/info cards) that: are written as plain HTML
(so they can be diffed and reviewed like code), are deterministic (same file
→ same frames), and merge into clip footage via ffmpeg without
re-rendering the footage. Trigger use case: a non-vocal music clip whose
visuals are static for 42 seconds — title + lower-third segments add motion
without changing the footage.

## 2. When to use — HyperFrames vs Remotion

| Need | Use |
|---|---|
| Animated title / lower third / motion overlay / info card over static footage | **HyperFrames (this skill)** |
| Indonesian fact/listicle narration Shorts, word-level karaoke, 5 composition formats | `remotion-shorts` |
| Clips sourced from streams/gameplay, cut + captions + hook | `clip-production` |
| Whop campaigns with live-audio rules | `whop-clip-ship` — campaign policy beats tactics in this skill |

**Authoring model difference:** Remotion = React components + build step;
HyperFrames = plain HTML + CSS + JS, no build. The HyperFrames renderer
does NOT play the animation — it **seeks** the timeline to each frame then
screenshots (frame clock `t = floor(frame) / fps`, no wall clock).
So animation MUST be seekable (paused GSAP, CSS animation, Lottie,
WAAPI) — `setTimeout`, `Date.now()`, unseeded `Math.random()`, and
`repeat: -1` break determinism and are banned by the contract (§4.2).

## 3. Required input

| Input | Notes |
|---|---|
| Title/text + segment duration | Final text, duration 3–10 s (a segment, not a full film) |
| Footage to attach to (optional) | This segment can stand alone (title) or be an overlay; footage is merged in §4.6 |
| Palette + fonts | Built-in HyperFrames fonts (Inter, Montserrat, Outfit, Poppins, etc.) can be used by name; other fonts need `@font-face` to a local file |
| Music/narration (optional) | Audio is NOT rendered in HyperFrames if the segment is silent — audio is fitted in the ffmpeg assembly (§4.6) |

## 4. Prerequisites

| Tool | Tested version 4 Dec 2026 | Notes |
|---|---|---|
| Node | **24.22.1** | CLI requirement: Node ≥ 22 |
| HyperFrames CLI | **0.10.11** | `npm install hyperframes` (pin in scripts: `hyperframes@0.10.11`) |
| ffmpeg / ffprobe | **8.1.2** | Final encode + output verification |
| Chrome Headless Shell | 158.0.8127.88 | Downloaded by the CLI via `hyperframes browser ensure` [tested] |
| RAM | 7,7 GB total | Render with `--workers 1 --low-memory-mode` (§4.4) |

**Two VM setup traps (both [tested]):**

- **Cache must be private.** The CLI refuses to install Chrome if `~/.cache` or
  `~` is still group-writable: `chmod go-w ~/.cache ~` (suggested by the tool
  itself; can be reverted with `chmod g+w`). Alternative: set
  `HYPERFRAMES_CACHE_DIR` to a private directory `[needs-verification]`.
- **`/tmp` tmpfs is only 512 MB (0,3 GB free during testing).** Render fails
  `Low disk space` if temp is in `/tmp` — set `TMPDIR` to a directory on the home
  disk + `--frames-cache-dir` to the home disk (§4.4). Don't render to `/tmp`.

## 5. Steps

### 5.1 Scaffold the project

```bash
# [tested] — --skip-skills: don't install the official skill to ~/.claude/skills; --non-interactive: no prompts
npx hyperframes init judul-klip --resolution portrait --non-interactive --skip-skills
```

Result: `index.html` (root composition), `hyperframes.json`, `meta.json`.
Check setup any time:

```bash
# [tested]
npx hyperframes doctor
```

### 5.2 Write the composition — render contract (summary; details: `references/composition-contract.md`)

1. **Root** declares the canvas: `data-composition-id`, `data-start="0"`,
   `data-duration` (seconds — this is the video length), `data-width="1080"`,
   `data-height="1920"`, `data-fps="30"`.
2. **Each timed element** = `.clip` + `data-start` + `data-duration`
   (seconds, shown on `[start, start + duration)`). `data-track-index`
   is only a Studio lane — draw order is set by CSS `z-index`.
3. **One paused GSAP timeline per composition**, registered at the end:
   `window.__timelines["<data-composition-id>"] = tl`. Use `fromTo`
   (not `from` — `from` records initial state once then drifts on
   seek-back). Never `tl.play()`.
4. **Don't animate `.clip` itself** (except its `opacity`) —
   animate its children. No CSS `transform` on GSAP-animated
   elements (use `fromTo` for initial state).
5. **Deterministic only:** no `Date.now()`, unseeded `Math.random()`,
   network fetch, timers, or `repeat: -1`. Repeat motion with
   finite `repeat` + `yoyo` totaling the duration.
6. **Local fonts + assets:** GSAP vendored to `assets/gsap.min.js` (no
   CDN — offline render); asset paths relative `assets/...`, no leading `/`.
7. **Vertical safe zone:** key text inside the 80% title-safe box;
   lower thirds must NOT sit at the bottom edge (TikTok/Reels/Shorts UI covers
   ~25% of the bottom — the initial example at `y≈1440` still warned, passed after
   rising to `y≈1010–1220`). Details + opt-outs: `references/composition-contract.md`.
8. **Frame 0 must not be empty** — the first frame = thumbnail: at least
   one element (kicker/bar) already visible at `t=0`, don't fade everything in
   from 0.

Full example (title + lower third, 6 s): `examples/burn-title/index.html`
— "BURN / 24 BASSOONS", 24-bar equalizer (one bar per bassoon), lower third
"Satu panggung, 24 fagot — dengarkan sampai akhir."

### 5.3 Check + snapshot (MANDATORY before render)

```bash
# [tested] — lint + runtime + layout + motion + contrast; 0 errors = proceed
npx hyperframes check
```

```bash
# [tested] — PNG frames at seconds 0, 1, 3, 5 + contact sheet; read the frames before rendering
npx hyperframes snapshot --at 0,1,3,5
```

The `burn-title` example passed check with 0 errors; 3 `nested_structure_needs_subcomposition`
warnings consciously accepted (single-file example; multi-scene films split into `compositions/`
via `data-composition-src`). Text contrast 18/18 passed WCAG AA.

### 5.4 Render

```bash
# [tested] — 6 seconds 1080x1920, ~23–28 seconds on this VM (1 worker, software GL)
npx --yes hyperframes@0.10.11 render --quality looks --workers 1 --low-memory-mode \
  --frames-cache-dir "$PWD/.frames-cache" -o out/burn-title.mp4
```

With `TMPDIR` on the home disk (see §4). Or run the script with the same
contents (check + render + verify): `scripts/render-example.sh`
(run from the project directory containing `index.html`).

Quality: `--quality draft` (fast iteration), `looks` = CRF 16 (default,
used here), `delivery` (final). Other formats: `--format webm|mov|gif`
— MOV/WebM carry transparency if an alpha overlay is needed.

### 5.5 ffprobe verification (MANDATORY)

```bash
# [tested] — burn-title example result, 4 Dec 2026
ffprobe -v error -select_streams v:0 \
  -show_entries stream=codec_name,width,height,avg_frame_rate,nb_frames \
  -show_entries format=duration -of default=noprint_wrappers=1 out/burn-title.mp4
```

Example result: `codec_name=h264, width=1080, height=1920,
avg_frame_rate=30/1, nb_frames=180, duration=6.000000` (704,7 KB).
Key frames checked from a frame strip: frame 0 = kicker + flat bars,
frame at 1 s = title mid-fade, frames at 3–6 s = full title + lower third,
bar heights differ every frame (animation running). **Note:** this segment
has no audio track (deliberate — audio is fitted in §5.6); `clip-qa-gate`
`audio_stream` FAIL on this file is expected, not a defect.

### 5.6 Merge into the clip pipeline — title before footage + loudness

The HyperFrames segment (silent) is attached before the footage, then loudness
is normalized **two-pass** to -14 LUFS, true peak ≤ -1 dBTP:

```bash
# [tested] — scripts/assemble-with-title.sh <judul.mp4> <footage.mp4> <output.mp4>
bash scripts/assemble-with-title.sh judul.mp4 footage.mp4 final.mp4
```

Script: give the title a silent track → `concat` title + footage →
loudnorm pass 1 (measure) → pass 2 (apply from measurement) → re-measure.
**Evidence [tested, 4 Dec 2026]:** 12,0 s test assembly (6 s title + 6 s test
footage) measured **-14,00 LUFS, true peak -12,8 dBTP**; H.264 + AAC,
1080x1920, 30 fps. **One-pass loudnorm is NOT enough:** on the same
file it gave -20,22 LUFS (half the file silent dragging the average
down) — don't use one-pass for assemblies containing silent segments.

## 6. Output & pass criteria

| Output | Pass criteria |
|---|---|
| `index.html` + `assets/` | `hyperframes check` 0 errors; key snapshot frames read |
| 1080x1920 30fps MP4 segment | `ffprobe` passes (§5.5); duration = root `data-duration`; no black frames/clipped text |
| Final assembly (title + footage) | 1080x1920 30fps H.264 + AAC; re-measured -14 LUFS (±0,5), true peak ≤ -1 dBTP |
| Upload | PRIVATE first → reviewer review → then Public (same as `remotion-shorts` §5.9) |

## 7. Traps

| Symptom | Cause | Fix |
|---|---|---|
| `Low disk space` during render | Render temp in `/tmp` tmpfs 512 MB | `TMPDIR` + `--frames-cache-dir` on the home disk (§4, §5.4) |
| `browser ensure` refuses to install Chrome | `~/.cache` / `~` group-writable | `chmod go-w ~/.cache ~` (§4) |
| Slow render / Chrome eats RAM | Default workers >1 on 7,7 GB RAM | `--workers 1 --low-memory-mode` |
| `gsap_css_transform_conflict` | CSS `transform` on a GSAP-animated element | Initial state in `fromTo`, not in CSS |
| Animation drifts on seek-back | Using `from`, not `fromTo` | Always `fromTo` inside scenes |
| Timeline doesn't run / static frame | Timeline not registered / not paused | `window.__timelines["<id>"] = tl`, `paused: true`, don't `play()` |
| Frame 0 empty (black thumbnail) | All elements fade in from 0 | One element already visible at `t=0` (§5.2 item 8) |
| Bottom-edge safe-zone warning | Lower third too low (platform UI) | Raise to the safe zone, or `data-layout-allow-caption-zone` if deliberate |
| Final loudness off (-20 LUFS) | One-pass loudnorm + silent segment | Two-pass loudnorm (§5.6) |
| `check` warning `nested_structure_*` | `.clip` element containing nested `<div>` | Accepted for the single-file example; multi-scene film → `compositions/` + `data-composition-src` |

## 8. What not to do

- Don't use `Date.now()`, unseeded `Math.random()`, network fetch,
  timers, or `repeat: -1` in compositions (breaks render determinism).
- Don't animate `.clip` itself (other than `opacity`); don't
  put CSS `transform` on GSAP-animated elements.
- Don't render from `/tmp` or from inside the skill repo — copy the example to
  a working directory first (`node_modules`, `.tmp`, `.frames-cache`, output
  MP4 must not enter staging/repo).
- Don't skip `check` + snapshot — a segment whose frames haven't been checked
  must not enter the final assembly.
- Don't use copyrighted music without permission; don't publish
  before reviewer approval (first upload always PRIVATE).
- Don't run `npx hyperframes events` / HeyGen login / cloud render
  from this pipeline — the official skill asks for it once at the start (usage note +
  account telemetry); the local clip pipeline doesn't need it.

## 9. References

- Full composition contract (attributes, lanes, variables, fonts, layout opt-outs):
  `references/composition-contract.md`
- Render + assembly + loudness details (flags, low-memory, TMPDIR, two-pass):
  `references/render-pipeline.md`
- Render example (title + lower third "BURN — 24 Bassoons"):
  `examples/burn-title/README.md`
- Render + verify script: `scripts/render-example.sh`; assembly +
  loudnorm script: `scripts/assemble-with-title.sh`
- Official HyperFrames skill (adaptation source — read, don't copy raw):
  https://github.com/heygen-com/hyperframes (Apache 2.0); CLI:
  https://hyperframes.heygen.com/packages/cli
- `remotion-shorts` skill (narration Shorts — when to use Remotion, §2) is in
  the same repo; compare with the §2 table before choosing a tool.
