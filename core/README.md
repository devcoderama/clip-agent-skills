# clipcore — deterministic core for the clipping skills

One small Rust binary that does the deterministic work so a small /
old AI model does not have to reason it out: karaoke ASS generation,
loudness verdict, file QA, campaign preflight, video enhancement.
Short output (max ~15 lines), `PASS`/`FAIL` first. No network, no
secrets, no telemetry. Clip content (titles, hooks, verbatim
description lines) stays in its original language — it is data being
validated, never translated.

## Build & install

```bash
cd core
cargo build --release        # needs a Rust toolchain
cp target/release/clipcore ~/.local/bin/   # any dir on PATH
clipcore --help
```

Runtime needs `ffmpeg` + `ffprobe` on PATH (except `ass`/`preflight`).
Binary is ~0.6 MB. Dependencies: serde + serde_json only.

## Commands

```bash
# Karaoke ASS, one Dialogue event per word, exactly one active-colored
# word per event, never the \t tag (broken/sticky in libass).
# Timing: JSON [{"word":"beli","start":0.0,"end":0.4},...] or TSV word<TAB>start<TAB>end.
clipcore ass timing.json out.ass --style 1 --pop
clipcore ass timing.tsv out.ass --style 4 --margin-v 672   # cross-post preset

# Loudness verdict: PASS if -14 LUFS ±0.3 and true peak <= -1.0 dBTP.
clipcore loudness clip.mp4

# File QA: 1080x1920, duration, fps, h264/aac, size.
clipcore qa clip.mp4 --min-duration 15

# Campaign preflight from metadata JSON:
# {"campaign":"ella","title":"... Strangers","description":"#kameronmarlowe #country #ellalangley",
#  "tags":["strangers"],"duration_sec":20,"views":1250}
clipcore preflight meta.json

# Enhancement presets a (clean HD, default) / b (soft 720p) / c (blocky).
clipcore enhance in.mp4 out.mp4 --preset a
```

Styles: 1 classic yellow, 2 Anton, 3 hook, 4 music chunk, 5 beauty.
Presets (PlayRes 1080x1920, FontSize, MarginV 360/672, filter chains)
come from the skill references — `caption-preset.md`,
`subtitle-styles.md`, `video-enhancement.md`, campaign rules — not
from this README. If those files change, update `src/` to match.

Add `--json` to any command for machine output.

## Exit codes

| Code | Meaning |
|---|---|
| 0 | PASS / success |
| 1 | QA or preflight FAIL — fix the `[X]` items, then rerun |
| 2 | Usage error or missing file/tool — read the one-line error |

## Tests

```bash
cargo test
```

Unit tests cover: ASS has no `\t` and exactly one active word per
event, loudnorm JSON parsing, Ella hashtag failure, Milkow verbatim
first-line failure, 80% early-submit threshold, enhance presets.
