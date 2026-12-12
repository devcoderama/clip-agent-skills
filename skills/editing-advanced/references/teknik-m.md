# (m) Per-segment color grading

> Parent: [`../SKILL.md`](../SKILL.md) (principles, decision matrix, index).
> Fact labels: `[tested]` = run/measured ourselves; `[from-repo]` = old claim,
> not re-tested; `[needs-verification]` = not yet certain.

## Purpose

Each segment/fact has its own color grade (warmer, cooler, more saturated,
redder) — viewers feel the segment change even before reading the text.

## When to use

Fact/topic changes, BEFORE vs AFTER, emotional moments
(warm = comfortable, cool = serious, red = angry/urgent).

## When NOT to use

- Grade changes performer skin color unnaturally (especially music clips /
  Whop campaigns — see `../recipes/musik-perform.md`).
- Different grades within ONE segment without reason — grade marks segment
  changes, not random decoration.
- Grade too strong (saturation >~1,4) → video looks like a wrongly chosen
  Instagram filter.

## Required inputs

- Emotion / temperature of each segment (warm / cool / neutral / red-urgent).
- Grade values per segment (see examples below).

## Steps

### WHAT

Each segment/fact has its own color grade (warmer, cooler, more saturated,
redder) — viewers feel the segment change even before reading the text.

### EXAMPLE (from reference videos)

Ref 2 (marksoy): AFTER side warmer/redder than BEFORE. Ref 3 (marksoy):
illustration background changes color following the word.

### Remotion

Per-segment CSS filters — `saturate` / `hue-rotate` / `brightness`
`interpolate`d during transitions between segments; or a color overlay
with `mixBlendMode: "overlay"` + opacity 0.15–0.25. [from-repo]

### ffmpeg

`colorbalance` + `eq` per segment (cut first), then join with `xfade`.
Warm/red: `colorbalance=rs=0.15:gs=0.02:bs=-0.12,
eq=saturation=1.25:brightness=0.03`. Cool: `colorbalance=rs=-0.10:bs=0.12,
eq=saturation=0.9`.

Recipe status: [tested] — the warm command below was run 4 Dec 2026 on
synthetic input (testsrc 270x480, ffmpeg 8.1.2); render succeeded. The
cool variant below has NOT been run in this refactor [needs-verification].

```bash
ffmpeg -i in.mp4 -vf "colorbalance=rs=0.15:gs=0.02:bs=-0.12,eq=saturation=1.25:brightness=0.03" -c:a copy out.mp4
```

## Cost / effort

- Low — one filter per segment; the main work is deciding each segment's
  grade consistently (one "color language" per video).

## Visual risks

- Inconsistent grade (segment 1 warm, segment 2 also warm but different
  values) → segment change not felt.
- Skin turns unnatural orange/red — check a face frame per segment.
- Grade + color overlay (`mixBlendMode`) stacked → colors "break" / clip
  in bright areas.

## Output & pass criteria

- Each segment change is felt from color before reading text (check by
  watching muted, 2x speed).
- Skin color stays natural in all segments (check face frames).

## Pitfalls

- Changing grade mid-sentence (not at a segment boundary) — viewers feel a
  reasonless "color blink".

## Working versions

- ffmpeg 8.1.2 [tested] — warm recipe above (synthetic input, 4 Dec 2026);
  cool recipe [needs-verification].
- Remotion 4.0.548 [from-repo] — CSS filter example above not re-rendered
  in this refactor [needs-verification].

## References

- Parent: `../SKILL.md` §2 (principles), §3 (decision matrix).
- Usage recipes: `../recipes/fakta-listicle.md` (different grading per fact),
  `../recipes/musik-perform.md` (warm grading in chorus).
- Reference videos: Ref 2, Ref 3 (`../SKILL.md` §9).
