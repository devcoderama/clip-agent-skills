# (l) Dynamic-position captions + safe zone

> Parent: [`../SKILL.md`](../SKILL.md) (principles, decision matrix, index).
>
> **Single source of truth for caption numbers:**
> [`../clip-production/references/caption-preset.md`](../../clip-production/references/caption-preset.md)
> + the two-variant preset in
> [`../../../references/platform-specs.md`](../../../references/platform-specs.md)
> §2.4. Numbers in this file FOLLOW those two sources; on any difference, the preset
> wins.
>
> Fact labels: `[tested]` = run/measured ourselves; `[from-repo]` = old
> claim, not re-tested; `[needs-verification]` = not yet confirmable.

## Goal

Word-by-word captions whose POSITION MOVES following the action —
sometimes at the top, sometimes lower-middle — so they never cover important
visuals. Plus the safe-zone rule: captions must NOT sit in the bottom strip where the
video title appears.

## When to use

Always. This isn't decoration — it decides whether viewers
can read the caption AND see the action at once.

## When NOT to use

- This technique is never "not used" — only the PRESET changes:
  Shorts-only if the clip airs ONLY on YouTube Shorts, cross-post if it
  airs on >1 platform (see § Preset below). Don't use the
  Shorts-only preset for cross-post clips.

## Required input

- Caption preset in use (Shorts-only or cross-post — see
  `../../../references/platform-specs.md` §2.4).
- Phone screenshot / render frame to verify position (green-circle
  method below).

## Steps

### WHAT

Word-by-word captions whose POSITION MOVES following the action —
sometimes at the top, sometimes lower-middle — so they never cover important
visuals. Plus the safe-zone rule: captions must NOT sit in the bottom strip where the
Shorts video title appears.

### EXAMPLE (from reference video)

Ref 4 (Gaku Lange): bold white captions + black outline whose
position keeps moving following the action. Lesson from a fact-listicle video
review: captions placed too low get COVERED by the title/description/channel name
in the Shorts UI (reviewer screenshot: caption "BARU DEWASA DI UMUR 150"
covered by title text).

### Caption presets (single source of truth)

| Preset | Caption bottom edge | Use when |
|---|---|---|
| **Shorts-only** | y1500–1560 (PASS up to 1600; Shorts title ~y1620) | Clip airs ONLY on YouTube Shorts |
| **Cross-post** | y≤1248 | Clip airs on >1 platform (TikTok/Reels/Shorts) |

Full details (Montserrat ExtraBold font, explicit ASS PlayRes 1080x1920,
per-preset values): see
[`../clip-production/references/caption-preset.md`](../../clip-production/references/caption-preset.md)
and `../../../references/platform-specs.md` §2.4 + `../../../config.example.yaml`
(`caption` section).

> **Honestly recorded conflict:** the Shorts-only zone (y1500–1560) is consistent
> with ORGANIC Shorts measurements `[tested — green-circle method]`, but
> VIOLATES the Google ad-template safe zone (safe only up to y1248). For
> cross-post, captions at y1500–1560 still barely pass on organic TikTok
> (safe up to y1586) but FAIL the TikTok ad template (safe up to y1260).
> Default = cross-post if the clip airs on >1 platform.

> **Old-numbers note (aligned, not deleted):** the old rule wrote
> "bottom edge y≈1500–1560 (~360–420px from frame bottom)" and "start from
> MarginV=350" — those numbers are the SHORTS-ONLY PRESET VALUES above,
> not separate rules. Don't use "360–420px" or "MarginV=350"
> as standalone numbers; use the preset (link above). The libass quirk
> (FontSize/MarginV scaled ~6,67x on 1920p video when PlayRes isn't
> explicit) still holds as the EXPLANATION for why the preset uses explicit
> PlayResX=1080/PlayResY=1920 [from-repo]; the explicit ASS PlayRes test
> → FontSize = real pixels is still [needs-verification] (audit §11.2).

### FINAL position rule (Shorts-only preset, 1080x1920 frame) — "hand" zone

- **Caption bottom edge y≈1500–1560.** This is the frame's lower-middle zone —
  below the subject's face/chest, above the Shorts title. Three requirements: (a) doesn't
  cover the subject's face/body (face generally in the top 2/3 of frame); (b)
  doesn't touch the Shorts title/description overlay (starts ~y1620 — keep
  ≥~50px gap); (c) no higher than y1450 (too high = covers the
  image again).
- If the action is at the bottom (hands/objects in the caption zone), move
  the caption to the TOP (y≈200–400) for that segment only.
- If using center captions (Ref 5), see the alternative below — the center
  zone needs empty-space composition, not just position.
- **Cross-post preset:** all numbers above are replaced by bottom edge y≤1248
  (see preset) — the "hand" zone doesn't apply to cross-post.

### Alternative: center captions + empty-space composition (Ref 5)

Captions don't have to be at the bottom — Ref 5 (WarStoriesID) puts karaoke in the
VERTICAL CENTER of the frame. The key isn't "up/down", it's COMPOSITION: visuals
deliberately built with EMPTY SPACE in the middle (e.g. plain orange ground),
characters above/below, and captions sitting in that empty space. If using
this approach, plan the caption zone FIRST when composing the scene (photo or
3D), then place subjects outside that zone. Center captions suit
storytelling videos (see `storytelling-3d.md` §7.3) — for listicles whose
subjects fill the frame, keep dynamic position + the safe zone above.

### KARAOKE RULE — active word ONLY changes color

No blink, no pop-in scale, no animation of any kind on words. Ref 5
evidence: active word colored (cyan "LUBANG", pink "TETAP"/"GAS"/"KECIL", red
"DARI"/"CURIGA", green "ADA", yellow "DIMASUKI"), other words white, black
outline, ALL CAPS, 2–3 words per line, centered — only color changes
when the word is spoken. Field review confirms: karaoke that BLINKS
on color change (pop-in scale + color change together) hurts the eyes and
confuses — remove the blink, color change only. Active color may
cycle (yellow→cyan→pink→lime), but the change must be instant/smooth,
not a blink.

### Green-circle method — fastest way to lock caption position

Don't guess "up/down how many px" — ask the reviewer to mark the position
they want DIRECTLY on a phone screenshot (circle/scribble in the desired
area), then translate the screenshot position to frame coordinates. Two
rounds of position revision (v3 animals: caption too low, covered by title →
raised to max y≈1400; Gen Z v1/v2: too high, covering the image)
were solved by ONE screenshot: the reviewer circled the area of a woman's hand
holding a phone in the frame's lower-middle — frame zone y≈1470–1720, center ~y1600 —
and the final rule above was set from that.

- Formula: `frame_y = (screenshot_y - video_top) / video_height × 1920`
  (`video_top`/`video_height` = top edge + height of the video area in the
  screenshot, screenshot px).
- Example: phone screenshot 1080x2400, video area y=300–2220 (height 1920px),
  green circle y=1770–2020 → frame_y = (1770-300)/1920×1920 = 1470
  to (2020-300)/1920×1920 = 1720. (Example numbers — measure from the
  actual screenshot.)
- After translating, round to the final rule (Shorts-only preset:
  bottom edge 1500–1560; cross-post preset: ≤1248) and verify from the
  render frame (below).

### Verifying caption position — measure from the render frame, not estimates

Extract a frame in each segment, measure the caption text's bottom edge (bright-pixel
analysis: last bright pixel row of the text).

- **Shorts-only preset — PASS: bottom edge 1500–1600. FAIL: >1620
  (touching the title) or <1450 (too high, covering the image).**
- **Cross-post preset — PASS: bottom edge ≤1248. FAIL: >1248.**
- Also test with a phone screenshot: open the video in the Shorts/TikTok/
  Reels app, check whether captions are covered by title/description.

### Remotion

Caption position is driven by per-segment config — e.g. `CAPTION_POS`
with `top` = caption container top position, px, 1080x1920 frame. Default
values 1330–1380 place a 2-line caption's bottom edge at y≈1500–1560
= the Shorts-only preset's final zone. Exception when action is at the bottom: caption
moves to the top for that segment only (e.g. `top: 300`). Never set
`top` > 1450 on the Shorts-only preset — the caption bottom edge will touch the
Shorts title. For the cross-post preset, compute `top` from the ≤1248 limit
(see preset). [from-repo]

```text
CAPTION_POS = { hook: { top: 1330 }, fact1: { top: 1350 }, fact2: { top: 300 }, cta: { top: 1330 } }
```

### ffmpeg

Per-segment subtitle position = render separate segments with different
MarginV, then assemble with `xfade` (the `subtitles` filter can't
change MarginV mid-way). Top captions: `Alignment=8` + MarginV=200.
Final-zone captions (Shorts-only preset): `Alignment=2` + MarginV placing
the bottom edge at y≈1500–1560 — historical starting value MarginV=350
[from-repo], then MEASURE from the render frame and adjust until inside the
preset's PASS range (not the number itself). Remember the libass quirk:
FontSize AND MarginV are scaled ~6,67x on 1920p video when PlayRes isn't
explicit — that's why the preset uses explicit ASS PlayResX=1080/PlayResY=1920
(see preset; PlayRes test [needs-verification]).

## Cost / effort

- Low if the preset is used from the start — caption position is
  config, not an effect.
- High if caption position is guessed without the green-circle method
  (endless up/down revisions by tens of pixels).

## Visual risks

- Wrong preset (Shorts-only used for cross-post) → captions covered by
  TikTok/Reels UI.
- Caption changes position too often (every word) → viewers get dizzy;
  move only when the action is truly in the caption zone.
- Center captions without planned empty space → captions cover the
  subject.

## Output & pass criteria

- Caption bottom edge inside the PASS range of the preset in use (measured from
  the render frame, every segment).
- Captions don't cover the face, action, or mandatory on-screen text in any
  segment (check a phone screenshot in the target app).

## Traps

- Guessing caption position from estimates ("up 50px") without a screenshot +
  the green-circle method.
- Using the old numbers "360–420px" / "MarginV=350" as standalone rules —
  use the preset (link above).

## Working versions

- ffmpeg 8.1.2 [from-repo] — the `subtitles` filter + MarginV above are
  old claims; explicit ASS PlayRes test [needs-verification] (audit §11.2).
- Remotion 4.0.548 [tested] — `DynamicCaption.tsx` component rendered as an example 4 Dec 2026 (540p demo, frames checked; caption moves to top in segment 2). Old `CAPTION_POS` config replaced by the `segments` prop.

## References

- Caption preset (single source of truth):
  `../../clip-production/references/caption-preset.md`.
- Two-variant preset + safe zone:
  `../../../references/platform-specs.md` §2.4.
- Parent: `../SKILL.md` §2 (principle 3), §3 (decision matrix), §8.1 (green-circle
  anecdote).
- Center captions + empty space: `storytelling-3d.md` §7.3.
- Reference videos: Ref 4, Ref 5 (`../SKILL.md` §9).
