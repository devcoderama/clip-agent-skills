# (d) Graphic overlay — notifications, emoji, icons, arrows, pins

> Parent: [`../SKILL.md`](../SKILL.md) (principles, decision matrix, index).
> Fact labels: `[tested]` = run/measured firsthand; `[from-repo]` = older
> claim, not retested; `[needs-verification]` = not yet confirmable.

## Purpose

Small graphic elements appearing over the video to underline one
moment: notifications (heart/like), emoji, icons (magnifying glass, cube, crop),
arrows, location pins. Appear with pop-in (spring), disappear after 1–2 seconds.

## When to use

When narration mentions a number/reaction ("banyak yang like", "ini
lokasinya", "perhatikan ini"). No more than 1–2 overlays in one
scene — the screen fills fast.

## When NOT to use

- More than 1–2 overlays per scene — screen full and viewers do not know
  where to look.
- Overlay covers face, captions, or mandatory campaign on-screen text.
- Emoji as ffmpeg `drawtext` when COLORED emoji are needed — in many
  builds, `drawtext` does not render colored emoji (see Traps).

## Required inputs

- PNG icons (heart, pin, arrow, magnifying glass, etc.) — transparent, clear license.
- Emoji as PNG (not text) when made in ffmpeg.

## Steps

### WHAT

Small graphic elements appearing over the video to underline one
moment: notifications (heart/like), emoji, icons (magnifying glass, cube, crop),
arrows, location pins. Appear with pop-in (spring), disappear after 1–2 seconds.

### EXAMPLE (from reference videos)

Ref 1 (podcast): location pin + person icon + dashed arrow over
a map. Ref 2 (marksoy): RED heart notification (Instagram-like
like notification) appears together with caption "CHASING LIKES". Ref 4 (Gaku
Lange): floating circle icons — magnifying glass, 3D cube, crop — as
visual metaphors; spinning vinyl record as a circle overlay.

### Remotion

Absolute elements + `spring` pop-in + small sine wobble
(`rotate(sin(frame*0.2)*3)`); floating icons = continuous sine `translateY`
up-down; vinyl = circle div with `rotate(frame*2)` (continuous spin).
[from-repo]

### ffmpeg

PNG icon overlay over a set time range. Emoji as text:
`drawtext` needs an emoji font (Noto Color Emoji) and in many builds does NOT
render colored emoji — PNG emoji is safer.

Recipe status: [tested] — the command below was run 4 Dec 2026 on synthetic
input (testsrc 270x480, ffmpeg 8.1.2) with a JPG standing in for the PNG
icon; the `scale` + `overlay` + `enable='between(...)'` pattern rendered successfully.

```bash
ffmpeg -i in.mp4 -i heart.png -filter_complex "[1:v]scale=160:160[icon];[0:v][icon]overlay=W-200:200:enable='between(t,3,5)'[v]" -map "[v]" -c:a copy out.mp4
```

## Cost / effort

- Low — one PNG overlay per moment; preparing a PNG icon set is
  one-time work (reused in all videos).

## Visual risks

- Icon too large (>~200px in a 1080-wide frame) → dominates the screen.
- Icon covers captions or face — position in an empty frame zone.
- Text emoji in ffmpeg shows as boxes/black-and-white (no emoji font) —
  use PNG emoji.

## Output & pass criteria

- Overlay appears exactly when narration mentions the moment, disappears after 1–2
  seconds, max 1–2 per scene.
- No overlay covers face/captions/mandatory text.

## Traps

- Colored emoji `drawtext` in ffmpeg: do not rely on it; test first on a short
  segment if you still want to try.

## Working versions

- ffmpeg 8.1.2 [tested] — overlay pattern above (synthetic input, 4 Dec 2026).
- Remotion 4.0.548 [tested] — `OverlayGraphic.tsx` component example rendered 4 Dec 2026 (540p demo, frames checked; inline SVG icons, not emoji).

## References

- Parent: `../SKILL.md` §2 (principles), §3 (decision matrix).
- Usage recipe: `../recipes/musik-perform.md` (circle graphic overlay).
- Reference videos: Ref 1, Ref 2, Ref 4 (`../SKILL.md` §9).
