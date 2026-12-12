# (c) B-roll cutaway + full-screen takeover (including texture takeover)

> Parent: [`../SKILL.md`](../SKILL.md) (principles, decision matrix, index).
> Fact labels: `[tested]` = run/measured firsthand; `[from-repo]` = old claim,
> not retested; `[needs-verification]` = not yet confirmable.

## Purpose

When narration mentions something, cut to a visual illustrating it
(cutaway) — or that visual takes over the ENTIRE screen (takeover)
for 1–2 seconds, then returns to the main subject. Every important
word gets a visual.

## When to use

Every visualizable noun/concept. Use takeover at the most important
moment (big number, topic change, beat drop).

## When NOT to use

- Full-screen takeover mid music performance / Whop campaign — mid
  performance = the performer on screen, not effects (takeover only in
  intro/outro; see `../recipes/musik-perform.md`).
- B-roll unrelated to the spoken word — viewers feel "random pasted
  image" and lose trust in the narration.
- B-roll with unclear licensing — check each image/footage license before
  use (`../../../references/policies.md` §4).

## Required inputs

- B-roll / image / texture relevant to the spoken word
  (clear license; save the source).
- Keyword timestamps from a word-level transcript.

## Steps

### WHAT

When narration mentions something, cut to a visual illustrating it
(cutaway) — or that visual takes over the ENTIRE screen (takeover)
for 1–2 seconds, then returns to the main subject.

### EXAMPLES (from reference videos)

Ref 1 (podcast): map B-roll + location pin + person icon + dashed
arrow (illustrating "lokasi"); woman writing notes; student group.
Ref 2 (marksoy): full-screen takeover, orange matrix number/letter background.
Ref 3 (marksoy): full-screen newspaper-texture takeover.

### Remotion

Show the B-roll `<Img>` only within a specific frame range
(`isInRange`), with spring zoom; texture takeover = div `backgroundImage`
texture + opacity 1 for 30–60 frames, then fade out. [from-repo]

### ffmpeg

Cutaway = replace the segment with B-roll, then join with `xfade`
(see `../../clip-production/transitions.md` §1 — tested `xfade` recipe);
texture takeover = full-screen texture-image overlay over a specific
time range.

Recipe status: [tested] — the takeover command below was run 4 Dec 2026
on synthetic input (testsrc 270x480, ffmpeg 8.1.2); render succeeded, overlay
active only in the `between(t,1,2)` window per `enable`.

```bash
ffmpeg -i in.mp4 -i texture.jpg -filter_complex "[1:v]scale=1080:1920,format=yuv420p[tex];[0:v][tex]overlay=0:0:enable='between(t,5,6)'[v]" -map "[v]" -c:a copy out.mp4
```

## Combination recipes

- Takeover + moment SFX (technique (p)): takeover on a big number + pop/ding
  exactly when the takeover appears.
- Cutaway + dynamic caption (technique (l)): B-roll plays, caption moves to
  a zone that does not cover the B-roll.

## Cost / effort

- Medium — needs per-word B-roll curation (finding/preparing truly
  relevant images is the main work, not the filter).
- Texture takeover: low — one image overlay.

## Visual risks

- Irrelevant B-roll → viewers confused ("kenapa tiba-tiba ada gambar
  ini?").
- Takeover too long (>2 seconds) → viewers forget the main subject.
- Changing image = changing to a truly different image (field rule);
  re-zooming/re-cropping the same photo does NOT count as a scene change.

## Output & pass criteria

- Every important noun/concept has a matching visual in the same frame
  as the word is spoken (A/V sync).
- Takeover 1–2 seconds, then back to the main subject with no black/broken frame.

## Pitfalls

- Using the same generic stock B-roll in every video — content feels
  templated and risks being judged unoriginal (see
  `../../../references/policies.md` §1).

## Working versions

- ffmpeg 8.1.2 [tested] — takeover command above (synthetic input,
  4 Dec 2026). Cutaway `xfade` recipe tested in `transitions.md` (audit §3.4).
- Remotion 4.0.548 [from-repo] — the `<Img>` + `isInRange` example above has not
  been re-rendered in this refactor [needs-verification].

## References

- Parent: `../SKILL.md` §2 (principles), §3 (decision matrix).
- Joining transitions: `../../clip-production/transitions.md` §1 (`xfade`).
- Usage recipes: `../recipes/fakta-listicle.md`, `../recipes/podcast-talking-head.md`.
- Video references: Ref 1, Ref 2, Ref 3 (`../SKILL.md` §9).
