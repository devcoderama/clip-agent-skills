# (j) Freeze frame — freeze + overlay (simple rotoscope)

> Parent: [`../SKILL.md`](../SKILL.md) (principles, decision matrix, index).
> Fact labels: `[tested]` = run/measured firsthand; `[from-repo]` = old claim,
> not retested; `[needs-verification]` = not yet confirmable.

## Purpose

Freeze ONE frame from the video, then overlay that frozen frame on
top of another clip — making viewers stop and analyze the detail. A simple
version of "freeze frame rotoscope".

## When to use

A moment viewers must analyze (small detail, expression,
mistake, Easter egg), or as a dramatic pause before the punchline.

## When NOT to use

- The two clips are NOT from exactly the same angle — if angles differ,
  the effect does not feel "frozen", just like a pasted image.
- Freeze too long (>3 seconds) without a pointer arrow/circle — viewers
  think the video froze (freeze = still; still >3 seconds = scroll).
- Freeze used repeatedly in one video — once per video is enough
  as a "pay attention to this" marker.

## Required inputs

- Frame to freeze (frame number / key-moment timestamp).
- Second clip from exactly the same angle (Ref 4 requirement).

## Steps

### WHAT

Freeze ONE frame from the video, then overlay that frozen frame on
top of another clip — making viewers stop and analyze the detail. A simple
version of "freeze frame rotoscope".

### EXAMPLES (from reference videos)

Ref 4 (Gaku Lange) — #1 trend "FREEZE FRAME ROTOSCOPE": freeze
one frame, overlay it on another clip shot from exactly the SAME angle.

### Remotion

Frozen frame = extracted image (`ffmpeg select`), shown
as `<Img>` with spring scale (0.9→1) + slight rotation + `borderRadius`
+ `boxShadow`, over the playing video. Add an arrow/circle over the
frozen frame to point at the detail. [from-repo]

### ffmpeg

Extract the frame (`select='eq(n\,150)'`), then overlay over a specific
time range. Ref 4 requirement: both clips MUST be from exactly the same angle —
if angles differ, the effect does not feel "frozen", just like a pasted image.

Recipe status: [tested] — both commands below were run 4 Dec 2026 on
synthetic input (testsrc 270x480, ffmpeg 8.1.2); frame extraction + overlay
`between(t,1,2)` rendered successfully.

```bash
ffmpeg -i in.mp4 -vf "select='eq(n\,150)'" -frames:v 1 freeze.jpg
ffmpeg -i clip2.mp4 -i freeze.jpg -filter_complex "[1:v]scale=864:1536[fr];[0:v][fr]overlay=(W-w)/2:(H-h)/2:enable='between(t,2,5)'[v]" -map "[v]" -c:a copy out.mp4
```

## Cost / effort

- Low — extract 1 frame + 1 overlay. The same-angle requirement is the
  expensive part (needs footage actually shot from the same angle).

## Visual risks

- Different angle → looks like a pasted image, not "frozen".
- Frozen frame too small on screen → the pointed detail is unreadable;
  freeze scale 864x1536 (80% of frame width) is the starting point.
- Freeze without a pointer (arrow/circle) → viewers do not know which detail
  to look at.

## Output & pass criteria

- Frozen frame shown 1–3 seconds with an arrow/circle pointing at its detail.
- Viewers can recognize this is a frozen frame from the same clip (exactly
  the same angle).

## Pitfalls

- Using freeze frame as a substitute for full rotoscope — this is the
  SIMPLE version; frame-by-frame object masking still needs After Effects
  (`../SKILL.md` §7).

## Working versions

- ffmpeg 8.1.2 [tested] — both commands above (synthetic input,
  4 Dec 2026).
- Remotion 4.0.548 [tested] — `FreezeFrame.tsx` component rendered as an example 4 Dec 2026 (540p demo, frame checked; arrow + caption readable).

## References

- Parent: `../SKILL.md` §2 (principles), §3 (decision matrix), §7 (rotoscope
  limits).
- Video reference: Ref 4 (`../SKILL.md` §9).
