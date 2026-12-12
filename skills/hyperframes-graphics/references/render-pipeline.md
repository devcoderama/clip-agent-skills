# Render + Assembly Pipeline

HyperFrames render command details and how rendered segments are joined
to clip footage. Numbers here tested 4 Dec 2026 (hyperframes 0.10.11,
Node 24.22.1, ffmpeg/ffprobe 8.1.2, RAM 7,7 GB, no GPU).

## CLI commands used in this pipeline

| Command | Function |
|---|---|
| `hyperframes doctor` | Check prerequisites: version, Node, CPU, RAM, disk, FFmpeg, Chrome [tested] |
| `hyperframes init <dir> --resolution portrait --non-interactive --skip-skills` | Scaffold a vertical project with no prompts and without installing official skills [tested] |
| `hyperframes browser ensure` | Find / download Chrome Headless Shell for local rendering [tested] |
| `hyperframes browser path` | Print Chrome executable path [needs-verification] |
| `hyperframes check` | Gate: lint + runtime + layout + motion + contrast [tested] |
| `hyperframes snapshot --at 0,1,3,5` | Frame PNGs + contact sheet for visual review [tested] |
| `hyperframes render` | Render composition to MP4 (see flags below) [tested] |
| `hyperframes lint` | Lint only (no runtime/layout check) [needs-verification] |
| `hyperframes timeline --json` | List clips + absolute times per file [needs-verification] |

Other commands (Studio preview, `publish`, `cloud`, `lambda`, `figma`,
`capture`, `transcribe`, `tts`) are NOT used in this pipeline — preview
via `snapshot` is enough; no HeyGen login, no cloud render.

## Relevant render flags

| Flag | Default | Pipeline notes |
|---|---|---|
| `--output, -o` | `renders/<project>_<tanggal>.<ext>` | Always fill explicitly |
| `--composition, -c` | `index.html` | Render another composition file; `<template>` sub-compositions must be referenced from `index.html` via `data-composition-src` |
| `--format` | `mp4` | `mp4`, `webm`, `mov`, `gif`, `png-sequence`, `hls`. WebM/MOV carry transparency (alpha overlay) |
| `--fps, -f` | root `data-fps`, else 30 | 1–240; this pipeline 30 |
| `--quality, -q` | `looks` | `draft` (iteration), `looks` (CRF 16), `delivery` (= `high`), `standard`, `high` |
| `--crf` | from `--quality` | Override MP4/WebM CRF 0–51; do not mix with `--video-bitrate` |
| `--resolution` | composition size | Preset via `deviceScaleFactor`; aspect ratio must match |
| `--workers, -w` | auto | 1–24; this pipeline **1** (tight RAM; each worker ≈ 256 MB) |
| `--low-memory-mode` | auto at RAM ≤ 8 GB | Safe profile: 1 worker, screenshot capture, no worker calibration |
| `--frames-cache-dir` | `<tmpdir>/hyperframes-extract-cache-<uid>` | **Must point to home disk** on this VM (`/tmp` tmpfs 512 MB) |
| `--start`, `--end` | whole film | Render a partial range of seconds as a clip starting at 0 |
| `--variables` / `--variables-file` | — | Override composition variables (batch-render same title, different text) |
| `--batch` | — | One output per variable row, from a JSON array |
| `--strict` / `--strict-all` | off | Fail on lint errors / errors + warnings |
| `--docker` | off | Render in Docker for deterministic output [needs-verification — no Docker on this VM] |
| `--debug` | off | Keep intermediates + diagnostics in `.debug` |

Render timeouts (if it fails midway): `--browser-timeout` (sec,
default 60, page never loads), `--player-ready-timeout` (ms,
default 45000, `window.__hf` never ready), `--protocol-timeout`
(ms, default 300000, a CDP call hangs — raise on hosts with
RAM ≤ 8 GB). All three limits have env fallbacks in milliseconds
(`PRODUCER_PAGE_NAVIGATION_TIMEOUT_MS`, `PRODUCER_PLAYER_READY_TIMEOUT_MS`,
`PRODUCER_PUPPETEER_PROTOCOL_TIMEOUT_MS`).

## Rendering on this VM (tested)

```bash
# [tested] — from the project directory; TMPDIR + frames-cache on home disk, not /tmp
TMPDIR="$PWD/.tmp" HYPERFRAMES_NO_UPDATE_CHECK=1 HYPERFRAMES_SKIP_SKILLS=1 \
  npx --yes hyperframes@0.10.11 render --quality looks --workers 1 --low-memory-mode \
  --frames-cache-dir "$PWD/.frames-cache" -o out/burn-title.mp4
```

Example `burn-title` result (6 sec, 1080x1920, 30 fps): 704,7 KB, render
23–28 sec, software GL capture (`BeginFrame did not run` — screenshot
capture, slower but correct). `HYPERFRAMES_NO_UPDATE_CHECK=1`
disables background update checks; `HYPERFRAMES_SKIP_SKILLS=1` disables
missing-skill warnings — both so runs have no prompts/telemetry.

**First failure encountered [tested]:** render died `Low disk space`
(0,3 GB free in `/tmp`) even though `--frames-cache-dir` was already on home disk —
the CLI still uses system temp for some files. The fix is
`TMPDIR` above, not just cleaning `/tmp`.

**Chrome:** `hyperframes browser ensure` downloads Chrome Headless Shell
(158.0.8127.88, to `~/.cache/hyperframes/chrome/`) and refuses if
`~/.cache` or `~` is still group-writable — fix with
`chmod go-w ~/.cache ~` [tested]. The Playwright chromium already on the
machine is NOT used by the CLI (its cache location is rejected for the same
permission reason); do not rely on it.

## Output verification

```bash
# [tested]
ffprobe -v error -select_streams v:0 \
  -show_entries stream=codec_name,width,height,avg_frame_rate,nb_frames \
  -show_entries format=duration -of default=noprint_wrappers=1 out/burn-title.mp4
```

Target: H.264, 1080x1920, 30 fps, duration = root `data-duration` (example:
180 frames / 6,000000 sec). Also check a frame strip (ffmpeg `select` +
`tile`) — every key frame must pass: no black frames, text not
clipped, animation changes between frames.

## Assembly: title segment + footage + two-pass loudness

HyperFrames segments are generally silent; audio is attached at assembly. Order in
`scripts/assemble-with-title.sh` [tested]:

1. Title gets a silent track (`anullsrc`) so video+audio `concat` can
   run — `concat` needs both inputs to have audio tracks.
2. `concat` title + footage (both must be 1080x1920, 30 fps, H.264 +
   AAC; if footage differs, match it first with `clip-production`).
3. **Two-pass** loudnorm to -14 LUFS / TP -1 dBTP / LRA 11: pass 1 measures
   (`measured_I/TP/LRA/thresh`), pass 2 applies from the measurement, then
   re-measure the result file.

Evidence [tested, 4 Dec 2026]: 12,0 sec assembly (6 sec title + 6 sec test
footage, 440 Hz sine) → **input_i -14,00 LUFS, input_tp -12,8 dBTP**
(≤ -1 passes), H.264 + AAC 1080x1920 30 fps.

**Do not one-pass:** one-pass `loudnorm` (`linear=true`) on the same
file gives output_i **-20,22 LUFS** — half the file being silent drags the
integrated average down. One-pass is only correct if the whole file
has audio; for assemblies with silent segments, two-pass is required.

## Deliberately NOT used from the official skill

- `npx hyperframes events --skill=hyperframes` (usage note + account
  telemetry at the start of the skill) — the local pipeline doesn't need it.
- `hyperframes auth login` / HeyGen cloud render / `usage` — all rendering
  local, no account.
- `npx skills add heygen-com/hyperframes` — installs 9 official skills into
  `~/.claude/skills/`; this pipeline uses only this adapted skill.
  That command still works if someone wants to read the full official skills
  [needs-verification on this VM].
