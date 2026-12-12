# (i) Matchcut split screen — motion continues across the split

> Parent: [`../SKILL.md`](../SKILL.md) (principles, decision matrix, index).
> Fact labels: `[tested]` = run/measured firsthand; `[from-repo]` = old claim,
> not retested; `[needs-verification]` = not yet confirmable.

## Purpose

Two different scenes are shown side by side (split screen), and the
same MOTION continues from one side to the other — as if one
motion were happening in two worlds.

## When to use

Comparisons (before vs now, two people, two places), or
transitions between thematically related scenes.

## When NOT to use

- The two clips' motions are NOT aligned (different direction/speed) — the matchcut fails
  and looks like two randomly pasted videos. If the motions are not
  aligned, do NOT force it: use a whip pan or hard cut instead
  (`../SKILL.md` §7).
- The split covers captions or faces — each side is only half the frame width.

## Required input

- Two clips with same-direction motion at the cut point (choose the moment first —
  continuing motion is about moment SELECTION, not filters).

## Steps

### WHAT

Two different scenes are shown side by side (split screen), and the
same MOTION continues from one side to the other — as if one
motion were happening in two worlds.

### EXAMPLE (from a reference video)

Ref 4 (Gaku Lange): a Nike ad example — a ball kick (soccer)
continues into a jump (basketball), the motion carrying across the split
line.

### Remotion

Two `<Video>`/`<Img>` side by side (`display: flex`), divider line
animated; the key = motion timing in both clips must be ALIGNED —
choose moments with similar motion. [from-repo]

### ffmpeg

`hstack` two clips, each scaled to half width.
Continuing motion = a matter of moment SELECTION (both clips must have
same-direction motion at the cut point). No filter can "fix" motion
that is not aligned.

Recipe status: [tested] — the command below was run on 4 Dec 2026 on synthetic
input (two testsrc 270x480, ffmpeg 8.1.2, scaled to 135x480 per side);
render succeeded. Motion alignment on real footage [needs-verification]
(a matter of moment selection, not filters).

```bash
ffmpeg -i clipA.mp4 -i clipB.mp4 -filter_complex "[0:v]scale=540:1920[left];[1:v]scale=540:1920[right];[left][right]hstack=inputs=2[v]" -map "[v]" -c:a aac out.mp4
```

## Cost / effort

- Medium — the main work is FINDING two moments with aligned
  motion (watching + marking), not the filter.
- High if the motion is misaligned and still forced (the result stays
  bad — do not).

## Visual risks

- Misaligned motion → viewers feel a "break" at the split line.
- Two audios at once → noisy; pick ONE audio (usually the clip whose
  motion "lands") or mute one of them.
- A center split line cuts through faces/subjects — adjust each side's crop so
  the subject is not cut by the line.

## Output & pass criteria

- Motion visibly continues across the split line at normal playback
  (check at normal speed, not frame-by-frame only).
- No subject cut by the split line; single, clear audio.

## Pitfalls

- Assuming a filter can "fix" misaligned motion — none can.

## Working versions

- ffmpeg 8.1.2 [tested] — the `hstack` command above (synthetic input,
  4 Dec 2026).
- Remotion 4.0.548 [from-repo] — the two-`<Video>` side-by-side example above
  has not been re-rendered in this refactor [needs-verification].

## References

- Parent: `../SKILL.md` §2 (principles), §3 (decision matrix), §7 (matchcut
  limits).
- Reference video: Ref 4 (`../SKILL.md` §9).
