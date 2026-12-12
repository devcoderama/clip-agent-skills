# (f) Tilted 3D card + rounded corners + drop shadow

> Parent: [`../SKILL.md`](../SKILL.md) (principles, decision matrix, index).
> Fact labels: `[tested]` = run/measured ourselves; `[from-repo]` = old claim,
> not re-tested; `[needs-verification]` = not yet certain.

## Purpose

Video/image shown as a tilted (perspective) "card", rounded corners,
soft shadow, on a plain background (usually light gray or white). Feels
like a floating card — tutorial / showcase editing style.

## When to use

Opening a clip, showing an example video, or comparing two versions
(BEFORE/AFTER) without full split-screen.

## When NOT to use

- Mid music performance / Whop campaign — the card covers the performer.
- Tilt too extreme (>~20°) — text inside the card gets hard to read.
- Card used in every segment — the card is a "frame", not the video content.

## Required inputs

- Clip/image to turn into a card.
- Plain background (light gray / white).

## Steps

### WHAT

Video/image shown as a tilted (perspective) "card", rounded corners,
soft shadow, on a plain background (usually light gray or white). Feels
like a floating card — tutorial / showcase editing style.

### EXAMPLE (from reference videos)

Ref 3 (marksoy): TILTED video card (3D perspective), rounded corners +
drop shadow, on a light-gray background. Ref 4 (Gaku Lange): clean white
background + rounded corners + soft shadow in almost every example.

### Remotion

`transform: perspective(1200px) rotateX(6deg) rotateY(-10deg)`,
`borderRadius: 32`, `boxShadow: 0 30px 80px rgba(0,0,0,0.35)`,
`overflow: hidden`. Animate `rotateY` -18°→-10° with a spring as the card
enters. (This is 2.5D, not a real 3D camera — see `../SKILL.md` §7.)
[from-repo]

### ffmpeg

`perspective` filter (test first — sensitive). Rounded corners + drop
shadow in ffmpeg is VERY complex (needs an alpha mask) — for cards like
this, build in Remotion.

Recipe status: [tested] — the `perspective` command below was run 4 Dec
2026 on synthetic input (testsrc 270x480, ffmpeg 8.1.2) with coordinates
scaled to 270x480; render succeeded. The original 1080x1920 coordinates
below have NOT been tested at full resolution [needs-verification] — test
on a short segment before a full render.

```bash
ffmpeg -i in.mp4 -vf "perspective=x0=60:y0=0:x1=1020:y1=0:x2=0:y2=1920:x3=1080:y3=1920,format=yuv420p" -c:a copy out.mp4
```

## Cost / effort

- Remotion: low — CSS only, 10 minutes.
- ffmpeg: high — `perspective` is sensitive + rounded corners/drop shadow
  need an alpha mask; rule of thumb: if it needs >30 minutes in ffmpeg,
  build in Remotion (`../SKILL.md` §7).

## Visual risks

- Perspective too strong → card content distorted, text unreadable.
- Card + rounded corners + shadow in ffmpeg without a mask → rough card
  edges / shadow missing.
- Card covers captions — leave an empty caption zone below the card.

## Output & pass criteria

- Card fully readable (no content cut off by the tilt), soft shadow
  visible, plain background clean.
- In Remotion: card enters with smooth `rotateY` animation, not a jump.

## Pitfalls

- Forcing rounded corners + drop shadow in ffmpeg — wasted time; move to
  Remotion.

## Working versions

- ffmpeg 8.1.2 [tested] — `perspective` filter (synthetic input 270x480,
  4 Dec 2026); 1080x1920 coordinates [needs-verification].
- Remotion 4.0.548 [tested] — `TiltCard.tsx` component rendered as an
  example 4 Dec 2026 (540p demo, frames checked). Rounded corners + drop
  shadow: Remotion is the recommended path [from-repo].

## References

- Parent: `../SKILL.md` §2 (principles), §3 (decision matrix), §7 (2.5D limits).
- Usage recipes: `../recipes/fakta-listicle.md` (intro card per fact).
- Reference videos: Ref 3, Ref 4 (`../SKILL.md` §9).
