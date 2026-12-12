# (h) UI mockup — clip inside a phone / YouTube / Pinterest

> Parent: [`../SKILL.md`](../SKILL.md) (principles, decision matrix, index).
> Fact labels: `[tested]` = run/measured ourselves; `[from-repo]` = old claim,
> not retested; `[needs-verification]` = not yet confirmable.

## Purpose

Show the clip inside a FAKE UI: a phone screen (iOS photo viewer), a YouTube
page (with title + like button), or a Pinterest pin — complete with
back/pause/share/heart/delete buttons and a thumbnail filmstrip below.

## When to use

When viewers should feel "this is content being viewed in an app", or when
comparing how it looks on different platforms.

## When NOT to use

- The UI mockup covers clip content that must stay visible (face, key text,
  action) — the UI is the frame, not the content.
- Fake UI that misleadingly imitates buttons/platforms (e.g. a fake like
  count claimed as real) — see the ethics prohibitions in `../SKILL.md` and
  `../../../references/policies.md` §5.
- In Whop campaigns if the fake UI covers required on-screen text.

## Required input

- The clip to place inside the mockup.
- UI design: in Remotion built from divs; in ffmpeg needs a ready-made UI
  frame PNG (drawn first).

## Steps

### WHAT

Show the clip inside a FAKE UI: a phone screen (iOS photo viewer), a YouTube
page (with title + like button), or a Pinterest pin — complete with
back/pause/share/heart/delete buttons and a thumbnail filmstrip below.

### EXAMPLE (from reference videos)

Ref 4 (Gaku Lange): clip inside an iOS photo viewer UI, a YouTube page, and
a Pinterest pin — complete with buttons + thumbnail filmstrip.

### Remotion

Build the UI chrome from divs — top bar (back button, title), video area,
bottom bar (heart, share, delete), filmstrip (row of small thumbnails,
`display: flex, gap: 8`, each thumb 90x120 `borderRadius: 8`).
All UI elements are divs/emoji — easy and precise. [from-repo]

### ffmpeg

Overlay a ready-made UI frame PNG over the video (the UI must be drawn
first as a PNG — far easier to build as divs in Remotion).

Recipe status: [tested] — the full-screen `scale` + `overlay` pattern below
is the same overlay pattern tested 4 Dec 2026 on synthetic input (ffmpeg 8.1.2,
render succeeded). The `ui-frame.png` file is user input (must be drawn
first) — result with a real UI [needs-verification].

```bash
ffmpeg -i clip.mp4 -i ui-frame.png -filter_complex "[1:v]scale=1080:1920[ui];[0:v][ui]overlay=0:0[v]" -map "[v]" -c:a copy out.mp4
```

## Cost / effort

- Remotion: medium — build the UI chrome from divs (once, reuse).
- ffmpeg: high — UI must be drawn as a PNG first; the overlay itself is low.

## Visual risks

- Fake UI too busy → the clip inside becomes small and unreadable.
- Viewers mistake fake UI buttons for real ones (e.g. a fake like button
  taken as a real like count) — give clear context, do not mislead.
- Thumbnail filmstrip uses images with unclear licensing — check licenses.

## Output & pass criteria

- Clip inside the mockup stays readable (face + caption not covered by UI chrome).
- UI consistent with the imitated platform (buttons in plausible places).

## Pitfalls

- Building a UI mockup in ffmpeg from scratch — a waste of time; Remotion is
  the recommended path for this technique.

## Working versions

- ffmpeg 8.1.2 [tested] — overlay pattern (synthetic input, 4 Dec 2026);
  result with a real `ui-frame.png` [needs-verification].
- Remotion 4.0.548 [from-repo] — the div UI chrome example above was not
  re-rendered in this refactor [needs-verification].

## References

- Parent: `../SKILL.md` §2 (principles), §3 (decision matrix).
- Usage recipe: `../recipes/fakta-listicle.md` (UI mockup CTA).
- Reference video: Ref 4 (`../SKILL.md` §9).
