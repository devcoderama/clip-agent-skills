# Clip Layouts — ffmpeg Template Reference

Layout reference for vertical 1080x1920 clips. Used with
[`SKILL.md`](SKILL.md) (render pipeline) and
[`../youtube-clipping/SKILL.md`](../youtube-clipping/SKILL.md)
(moment research → `moments.json`).

General rules:

- **Layout is decided by DISPLAY aspect, never coded size.**
  ffprobe must read `stream_side_data` rotation:
  `ffprobe -v error -select_streams v:0 -show_entries stream=width,height -show_entries stream_side_data=rotation -of default=nw=1 in.mp4`.
  Rotation ±90 swaps width/height first (coded 1920x1080 +
  rotation -90 = display portrait 1080x1920 — squashed clip aired
  2026-12-12 when this was skipped). Display portrait never uses
  blur-bg; use full-frame portrait crop/fit.
- **Never force foreground `scale=W:H` (both dimensions).** Use
  `scale=1080:-2` so aspect is preserved (display portrait becomes
  1080x1920; 16:9 landscape becomes 1080x608). Forced W:H squashes.
- **Facecam position DIFFERS per video — always check frames first**
  before setting the crop `[from-repo]`.
- **Subtitles:** all caption numbers live only in
  [`../../references/caption-preset.md`](../../references/caption-preset.md).
  Do not write caption numbers in this file.
- Each layout below = a parameterized ffmpeg template +
  expected result. Uppercase parameters
  (`$FACE_X`, `$FACE_Y`, `$CROP_X`) are filled per clip.
- This file + its two `references/layouts-*.md` detail files are the
  single source of truth for layout filtergraphs. Other skills link
  here instead of copying filtergraphs.
- General scale/crop pattern:
  `scale=W:H:force_original_aspect_ratio=increase,crop=W:H` — scale
  until the smallest side meets the target, then crop the rest; no
  aspect distortion, no black bars. Always end with `format=yuv420p`.
- With ASS captions, put `ass=` AFTER the layout filter, on a
  pre-trimmed file rendered without seeking.
- Executable defaults in `scripts/render_clip.sh`: `FACE_CROP=858:540:0:540`,
  `CROP_X=656`, `TOP_CROP=960:1080:0:0`, `BOT_CROP=960:1080:960:0`.
  Check frames first; defaults are starting points, not universal crops.
- Status: layouts were tested on synthetic 1920x1080 5s input
  (1080x1920 output); `v3-split`/`vertical-crop` were retested by
  ffmpeg smoke tests T3/T2. `split-bagi-dua` remains draft until a
  real podcast clip test.
- Lessons: `split-bagi-dua` only for two people side by side; one
  speaker uses `vertical-crop`. Non-vocal music with static visuals
  needs movement (zoom/pan/cut), not crop alone.

> Fact labels: `[tested]` = run/measured firsthand (4 Dec 2026,
> ffmpeg 8.1.2, synthetic input); `[from-repo]` = older claim, not
> retested; `[needs-verification]` = not yet confirmable.

## Decision tree — which layout when

Answer top to bottom; stop at the first YES. All sizes below are
DISPLAY sizes after applying rotation (see General rules).

0. **Is the display aspect portrait?** → YES: **vertical crop**
   (§2) / full-frame portrait fit. Never blur-bg, never a
   landscape band.
1. **Is the video 16:9 with NO facecam/subject that must
   be cropped?** (e.g. plain gameplay, presentation, landscape video)
   → YES: **blur-bg** (§4) or **gameplay-penuh + small facecam**
   if there is a facecam (§5).
2. **Is there a facecam (streamer's face in a frame corner)?**
   → YES: **v3 split** (§1).
3. **Is it someone TALKING / podcast-style (not gameplay)?**
   → YES: **split-bagi-dua [draft — needs a real podcast clip test]**
   (§3).
4. **Is it produced video without a facecam (challenge, vlog)?**
   → YES: **vertical crop** (§2).
5. **Unsure?** Check frames first: face in corner = v3; face
   filling the frame = vertical crop / split-bagi-dua; no face
   = blur-bg.

| Content | Layout | Reason |
|---|---|---|
| Stream with facecam | **v3 split** | Gameplay + streamer face both visible. |
| Produced video without facecam | **vertical crop** | No facecam; vertical crop follows the subject. |
| Someone TALKING / podcast-style | **split-bagi-dua [draft]** | The speaker must appear in full. |
| 16:9 content (no dominant facecam) | **blur-bg** | Full frame visible, no crop. |
| Full gameplay + small reaction | **gameplay-penuh + small facecam** | Gameplay is the focus, face stays present. |

## Index (file split 12 Dec 2026)

- §1 v3 Split (stream + facecam), §2 Vertical Crop:
  [`references/layouts-stream.md`](references/layouts-stream.md)
- §3 Split Bagi Dua, §4 Blur-BG, §5 PIP, §6 Layout switching:
  [`references/layouts-podcast-blur.md`](references/layouts-podcast-blur.md)

## 7. Frame verification (all layouts)

Before upload, check key frames (see `SKILL.md` Step 7):

- Clip start / middle / end: subject/face visible, not
  cut off, no black/empty frames.
- Captions do not cover the speaker's face/mouth and are not covered by UI
  (reference: `caption-preset.md`).
- Facecam (v3/PIP): face intact; gameplay (v3/PIP/blur-bg): important
  elements not covered by facecam or captions.
- If any frame fails → fix crop/window, re-render.
  Never upload a clip whose frames were not checked `[from-repo]`.

## 8. References

- [`SKILL.md`](SKILL.md) — render pipeline + QA gate.
- [`transitions.md`](transitions.md) — transitions between layout segments.
- [`../../references/caption-preset.md`](../../references/caption-preset.md)
  — single source of truth for subtitle presets.
- [`../../references/platform-specs.md`](../../references/platform-specs.md)
  §2 — safe zones per platform.
