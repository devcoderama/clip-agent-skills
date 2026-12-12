# (b) Pill caption — small caption in a pill

> Parent: [`../SKILL.md`](../SKILL.md) (principles, decision matrix, index).
> Fact labels: `[tested]` = run/measured first-hand; `[from-repo]` = old
> claim, not re-tested; `[needs-verification]` = not yet confirmable.

## Purpose

A short phrase (2–4 words) inside a pill (rounded box) — dark background,
white text. "Sticks" more than a plain caption and reads in 0,5 seconds.

## When to use

A phrase that must be remembered (quote, term, short punchline), or when a
full karaoke caption is too busy on screen.

## When NOT to use

- For long sentences (>4 words) — the pill gets too wide and covers the
  screen.
- Together with giant-word kinetic typography on the same screen — two large
  text elements fight for attention.
- In visually rich storytelling videos — the pill covers the visual (see
  `storytelling-3d.md` §7.7).

## Required inputs

- Short phrase (2–4 words).
- Montserrat ExtraBold font; pill background `rgba(0,0,0,0.85)`.

## Steps

### WHAT

A short phrase (2–4 words) inside a pill (rounded box) — dark background,
white text. "Sticks" more than a plain caption and reads in 0,5 seconds.

### EXAMPLE (from reference video)

Ref 2 (marksoy): black pill, white text reading "A BITCH TO"
appears above the speaker.

### Remotion

Div `background: rgba(0,0,0,0.85)`, `borderRadius: 999`,
`padding: 12px 28px`, Montserrat ExtraBold 44px, pop-in with `spring`.
[from-repo]

### ffmpeg

`drawtext` with `box=1:boxcolor=black@0.85:boxborderw=24`
(rough pill — square corners, not rounded; a truly rounded pill is only
possible in Remotion via `borderRadius`, or with a ready-made pill PNG overlay).

Recipe status: [tested] — command below run 4 Dec 2026 on synthetic input
(testsrc 270x480 + sine, ffmpeg 8.1.2) with DejaVu font substituting for
Montserrat; render succeeded.

```bash
ffmpeg -i in.mp4 -vf "drawtext=text='A BITCH TO':fontfile=/path/Montserrat-ExtraBold.ttf:fontsize=48:fontcolor=white:box=1:boxcolor=black@0.85:boxborderw=24:x=(w-text_w)/2:y=h*0.62" -c:a copy out.mp4
```

## Cost / effort

- Remotion: low — one div, 5 minutes.
- ffmpeg: low — one `drawtext`; but a rounded pill is NOT possible (square
  corners) — if rounded is needed, make a ready-made pill PNG or use Remotion.

## Visual risks

- Square-cornered ffmpeg pill → feels stiff vs a Remotion pill; do not claim
  "rounded pill" if made in ffmpeg.
- Pill too big / on screen too long (>2 seconds) → covers the action.
- `boxborderw` too small → text hugs the pill edge, hard to read.

## Output & pass criteria

- Phrase readable in 0,5 seconds; pill disappears after 1–2 seconds.
- Pill does not cover faces or other important on-screen text.

## Traps

- Pill used for every sentence — the pill loses its marker function and the
  screen fills with black boxes.

## Working versions

- ffmpeg 8.1.2 [tested] — command above (synthetic input, 4 Dec 2026).
- Remotion 4.0.548 [tested] — `PillCaption.tsx` component rendered an example 4 Dec 2026 (540p demo, frames checked).

## References

- Parent: `../SKILL.md` §2 (principles), §3 (decision matrix).
- Usage recipes: `../recipes/fakta-listicle.md` (intro card per fact),
  `../recipes/podcast-talking-head.md`, `storytelling-3d.md` §8 (CTA).
- Reference video: Ref 2 (`../SKILL.md` §9).
