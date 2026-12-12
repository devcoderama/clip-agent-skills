# (e) Blur-for-focus

> Parent: [`../SKILL.md`](../SKILL.md) (principles, decision matrix, index).
> Fact labels: `[tested]` = run/measured ourselves; `[from-repo]` = old claim,
> not re-tested; `[needs-verification]` = not yet confirmable.

## Purpose

The background/subject is blurred while one element (word, face, object)
stays sharp in front. The viewer's brain instantly knows where to look.

## When to use

When a keyword appears (kinetic typography over a blurred subject),
or when you want to hide distracting background detail.

## When NOT to use

- Blur across the whole clip (not just the keyword moment) — the video looks
  broken / out of focus.
- Blur covering the very action that must be seen (hand movement, the object
  the narration discusses).
- In Whop campaigns if the blur covers mandatory on-screen text.

## Required input

- Keyword + its appearance timestamp.
- Blur value (sigma) — start at 8, adjust from a rendered frame.

## Steps

### WHAT

The background/subject is blurred while one element (word, face, object)
stays sharp in front. The viewer's brain instantly knows where to look.

### EXAMPLE (from reference video)

Ref 2 (marksoy): speaker blurred, the word "INCORPORATE" large and sharp
in front of him.

### Remotion

`filter: blur(Xpx)` on the background layer, X `interpolate`d
0→8 as the keyword appears; keyword in a separate div (not blurred).
[from-repo]

### ffmpeg

`gblur` on the video, then sharp keyword `drawtext` on top.
Blur only part of the frame: split + crop + `gblur` + overlay back.

Recipe status: [tested] — the command below was run 4 Dec 2026 on synthetic
input (testsrc 270x480 + sine, ffmpeg 8.1.2) with the DejaVu font as an
Anton substitute; render succeeded, video blurred with sharp text on top.

```bash
ffmpeg -i in.mp4 -filter_complex "[0:v]gblur=sigma=8[blurred];[blurred]drawtext=text='INCORPORATE':fontfile=/path/Anton-Regular.ttf:fontsize=140:fontcolor=white:borderw=5:bordercolor=black:x=(w-text_w)/2:y=(h-text_h)/2[v]" -map "[v]" -c:a copy out.mp4
```

## Combination recipes

- Blur + kinetic typography (technique (a)): giant word over a blurred
  subject — the standard combination for a key statement in a podcast
  (`../recipes/podcast-talking-head.md`).

## Cost / effort

- Low — one `gblur` filter / one CSS property.

## Visual risks

- Sigma too large (>12) → subject no longer recognizable, viewers
  think the video is broken.
- Blur with no keyword in front → there is no "focus" to aim at; the blur
  is just a blurry video.
- Partial-frame blur in ffmpeg (split+crop+overlay) risks a visible seam
  line — test on a rendered frame.

## Output & pass criteria

- Keyword sharp and readable; background blurred enough not to distract
  but still recognizable.
- Blur only at the keyword moment (0,5–2 seconds), not throughout the clip.

## Traps

- Forgetting to return blur to 0 after the keyword disappears — blur "leaks" into
  the next segment.

## Working versions

- ffmpeg 8.1.2 [tested] — the command above (synthetic input, 4 Dec 2026).
- Remotion 4.0.548 [tested] — `BlurFocus.tsx` component rendered as an example 4 Dec 2026 (540p demo, frames checked; long words need a small keywordSize).

## References

- Parent: `../SKILL.md` §2 (principles), §3 (decision matrix).
- Usage recipe: `../recipes/podcast-talking-head.md`.
- Reference video: Ref 2 (`../SKILL.md` §9).
