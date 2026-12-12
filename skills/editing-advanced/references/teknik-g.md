# (g) Cutout + illustrated background

> Parent: [`../SKILL.md`](../SKILL.md) (principles, decision matrix, index).
> Fact labels: `[tested]` = run/measured ourselves; `[from-repo]` = old claim,
> not re-tested; `[needs-verification]` = not yet confirmable.

## Purpose

The subject is cut out from its original background (cutout/rotoscope), then
placed over an illustrated background that CHANGES with the spoken
words (forest, mountain, city, texture).

## When to use

When the narration moves place/theme and you want viewers to instantly
"feel" the move without video B-roll.

## When NOT to use

- Without a clean cutout — jagged cutout edges / leftover background
  ruin the illusion worse than not using a cutout at all.
- Full frame-by-frame rotoscope — NOT possible 1:1 in Remotion/ffmpeg;
  needs After Effects (see `../SKILL.md` §7). Use a ready-made PNG cutout
  or green screen + `chromakey`.
- Illustrated background with an unclear license — check the license
  (`../../../references/policies.md` §4).

## Required input

- Subject cutout: transparent PNG (remove.bg / Photoshop / green screen).
- Illustrated background per theme (forest, mountain, city, texture).

## Steps

### WHAT

The subject is cut out from its original background (cutout/rotoscope), then
placed over an illustrated background that CHANGES with the spoken
words (forest, mountain, city, texture).

### EXAMPLE (from reference video)

Ref 3 (marksoy): subject cut out, green forest/mountain illustrated
background changing with the words.

### Remotion

Cutout = transparent PNG (made in remove.bg / Photoshop /
green screen); illustrated background swapped per segment (0,3 sec crossfade);
cutout `<Img>` absolute on top. [from-repo]

### ffmpeg

Green screen → `chromakey`, then overlay onto the illustrated
background. Without green screen, the cutout must be a ready-made PNG — ffmpeg cannot
rotoscope automatically.

Recipe status: [tested] — the command below was run 4 Dec 2026 on synthetic
input (solid green screen + testsrc as background, ffmpeg 8.1.2);
render succeeded, `chromakey` + overlay worked.

```bash
ffmpeg -i subject-greenscreen.mp4 -i forest.jpg -filter_complex "[0:v]chromakey=0x00FF00:0.3:0.1[cut];[1:v]scale=1080:1920[bg];[bg][cut]overlay=0:0[v]" -map "[v]" -c:a aac out.mp4
```

## Cost / effort

- High — the main work is MAKING a clean cutout (remove.bg /
  Photoshop / green screen while filming). The filter itself is low.
- Swapping background per segment: low (0,3 sec crossfade).

## Visual risks

- Jagged cutout edges / green spill (green residue on hair/edges) → subject
  looks "pasted on".
- Illustrated background changing too fast (<1 second per theme) →
  viewers get dizzy; change only when the narration theme truly moves.
- Subject scale vs background inconsistent between segments → subject
  suddenly grows/shrinks for no reason.

## Output & pass criteria

- Clean cutout edges in a rendered frame (zoom the frame, check hair/clothes edges).
- Background changes exactly when the narration theme moves, with a 0,3 sec
  crossfade.

## Traps

- Assuming ffmpeg can rotoscope automatically — it cannot; without green screen
  or a ready-made PNG, this technique does not work in ffmpeg.

## Working versions

- ffmpeg 8.1.2 [tested] — the `chromakey` command above (synthetic input,
  4 Dec 2026). Cutout quality on real footage [needs-verification]
  (depends on green-screen lighting).
- Remotion 4.0.548 [from-repo] — the PNG cutout + crossfade example above
  has not been re-rendered in this refactor [needs-verification].

## References

- Parent: `../SKILL.md` §2 (principles), §3 (decision matrix), §7 (rotoscope
  limits).
- Reference video: Ref 3 (`../SKILL.md` §9).
