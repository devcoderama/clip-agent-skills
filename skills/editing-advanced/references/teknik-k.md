# (k) Grow effect — object scales into frame

> Parent: [`../SKILL.md`](../SKILL.md) (principles, decision matrix, index).
> Fact labels: `[tested]` = run/measured ourselves; `[from-repo]` = old
> claim, not re-tested; `[needs-verification]` = not yet confirmable.

## Goal

Take an object from one clip (rotoscope), then scale it into
another frame that was empty (clean plate). The object "grows" into the
scene.

## When to use

Object/character reveal, or when one element should appear
dramatically in the middle of a calm scene.

## When NOT to use

- Without a clean plate (matching empty frame) — an object "growing" over
  a busy scene looks pasted on.
- Full rotoscope (per-frame animated mask) — needs After Effects; here
  use a ready-made PNG cutout (`../SKILL.md` §7).
- Object reappears repeatedly with the same grow — the reveal loses
  its surprise effect.

## Required input

- Object: ready-made PNG cutout (full rotoscope is NOT possible in ffmpeg).
- Clean plate: plain background/empty photo matching the object.

## Steps

### WHAT

Take an object from one clip (rotoscope), then scale it into
another frame that was empty (clean plate). The object "grows" into the
scene.

### EXAMPLE (from reference video)

Ref 4 (Gaku Lange) — trend #2 "GROW EFFECT": two clips (one
with the object in frame, one empty clean plate); rotoscope the object then
scale it in.

### Remotion

Object = PNG cutout; clean plate = plain background/empty
photo; scale 0→1 with `spring` (slight overshoot = feels like "growing",
`damping: 14, stiffness: 160`). [from-repo]

### ffmpeg

Overlay the PNG object with animated scale (`scale` expression
with `t`) over the clean plate. Full rotoscope (per-frame animated mask)
needs After Effects — here use a ready-made PNG cutout.

> **Old recipe correction [tested]:** the old recipe used `-loop 1` only on
> the background + `shortest=1` on the overlay — tested 4 Dec 2026 (ffmpeg 8.1.2)
> and FAILED: output was only 1 frame (0,04 seconds), because `shortest=1`
> cuts at the shortest input (object PNG = 1 frame). Tested fix:
> put `-loop 1` on BOTH inputs and REMOVE `shortest=1`; duration set by
> `-t`. Don't use the old recipe.

Recipe status (fixed version): [tested] — run 4 Dec 2026 on synthetic
input (1080x1920 image + object PNG, ffmpeg 8.1.2); output 3,0 seconds /
75 frames, object scale grows with `t`.

```bash
ffmpeg -y -loop 1 -t 3 -i bg.jpg -loop 1 -t 3 -i object.png -filter_complex "[1:v]scale=w='800*min(1,0.1+0.9*t/1)':h=-1:eval=frame[obj];[0:v][obj]overlay=(W-w)/2:(H-h)/2[v]" -map "[v]" -t 3 -c:a copy out.mp4
```

Note: `eval=frame` is MANDATORY on `scale` when the expression uses `t` — without
it ffmpeg rejects it ("Expressions with frame variables 'n', 't', 'pos' are
not valid in init eval_mode") [tested].

## Cost / effort

- Medium — preparing the PNG cutout + matching clean plate is the main
  work; the filter is low.
- High if the cutout must be made from moving footage (rotoscope) — that's
  After Effects work, not ffmpeg.

## Visual risks

- Object grows too fast (<0,5 seconds) → viewers can't
  recognize the object in time; too slow (>2 seconds) → feels limp.
- Clean plate doesn't match (lighting/shadow direction differs from object) →
  object looks like it's "floating", not integrated into the scene.
- Scale without spring overshoot (in Remotion) → growth feels stiff/mechanical.

## Output & pass criteria

- Object scales 0→1 in ~1 second, lands in a position integrated with the
  clean plate (check final frame: shadow/scale plausible).
- Output duration matches `-t` (not 1 frame — verify with `ffprobe`).

## Traps

- Copying the old recipe (`shortest=1` + one `-loop 1`) — 1-frame output.
  Always verify output duration with `ffprobe` after render.

## Working versions

- ffmpeg 8.1.2 [tested] — fixed version above (synthetic input,
  4 Dec 2026). Old recipe (with `shortest=1`) [tested] FAILED — don't
  use it.
- Remotion 4.0.548 [tested] — `GrowEffect.tsx` component rendered as an example 4 Dec 2026 (540p demo, frames checked; spring damping 14, stiffness 160).

## References

- Parent: `../SKILL.md` §2 (principles), §3 (decision matrix), §7 (rotoscope
  limits).
- Reference video: Ref 4 (`../SKILL.md` §9).
