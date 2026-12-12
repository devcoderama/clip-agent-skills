# (a) Kinetic typography — huge words + mixed fonts

> Parent: [`../SKILL.md`](../SKILL.md) (principles, decision matrix, index).
> Fact labels: `[tested]` = run/measured ourselves; `[from-repo]` = old
> claim, not re-tested; `[needs-verification]` = not yet confirmable.

## Goal

Key words/phrases shown LARGE (often filling the frame width), moving
in with spring/zoom, with different words in different fonts — so the
punchline, number, or key statement is impossible to miss for viewers
watching without sound.

## When to use

Punchlines, numbers/statistics, statements viewers must remember. Strongest
in the hook (first 3 sec) and at each fact change.

## When NOT to use

- In visually rich storytelling video (3D/detailed illustration) — huge text
  covers the visuals carrying the story; use minimal text only (see
  `storytelling-3d.md` §7.7).
- Mid music performance / Whop campaign if huge text covers the performer's
  face or mandatory on-screen text.
- For every word (not just keywords) — huge words lose
  meaning if they appear constantly.

## Required input

- Keywords per segment (1–3 words, not long sentences).
- Fonts: Anton (huge words), script font (Caveat / Dancing Script — add
  to `public/`), Montserrat ExtraBold (karaoke). Contrast color for
  keywords, e.g. `#FF3B30`.

## Steps

### WHAT

Key words/phrases shown LARGE (often filling the frame width),
moving in with spring/zoom, with different words in different fonts.
Keywords get a contrast color.

### EXAMPLES (from reference videos)

Ref 2 (marksoy): huge stacked words "QUALITY / QUANTITY"
(with underline); large word "INCORPORATE" over the blurred speaker.
Ref 3 (marksoy): MIXED fonts — "stays" bold sans, "consistent" slanted
script; keyword "their" in red.

### Variant: solid color-block highlight `[needs-verification]`

Keyword gets a **solid color-block highlight** (full-color box behind
the word, e.g. orange) over large bold capital text — a variant
of plain keyword coloring. Use for ONE keyword per
screen, especially in the hook (pattern 11A in `fyp-strategy` hook-library:
"CLAUDE UDAH JAGO / BIKIN MOTION GRAPHIC" — "MOTION GRAPHIC"
highlighted with an orange block; example from Reel @dikawbo, Dec 2026).
Don't highlight the whole sentence — the block loses its marker function if
used everywhere.

### Sync per phrase, not word-by-word karaoke

Kinetic text appears **per phrase**, synced to the spoken keyword
— NOT word-by-word karaoke (one word lighting up in turn).
Word-by-word karaoke is the subtitle job (`whisper-subtitles` /
`clip-production`); kinetic typography is a meaning marker: only
key phrases/words appear large, the rest is not shown as
text at all.

### Remotion

Words enter with `spring` (scale 0.6→1, opacity 0→1); each word may differ in
`fontFamily`/`color` — e.g. Anton 160px for huge words, script font
(Caveat / Dancing Script, add to `public/`) for slanted words,
`color: "#FF3B30"` for keywords only. [from-repo]

### ffmpeg

`drawtext` per word (change `fontfile` + `fontsize` + `fontcolor` per word;
`borderw` + `bordercolor=black` for outline). Script font = pick its italic
font file directly (drawtext has no italic option).

Recipe status: [tested] — command below run 4 Dec 2026 on synthetic
input (testsrc 270x480 + sine, ffmpeg 8.1.2) with DejaVu font as an
Anton stand-in; render succeeded, `drawtext` filter valid. Replace `fontfile`
with your own font file.

```bash
ffmpeg -i in.mp4 -vf "drawtext=text='QUALITY':fontfile=/path/Anton-Regular.ttf:fontsize=180:fontcolor=white:borderw=6:bordercolor=black:x=(w-text_w)/2:y=(h-text_h)/2-100,drawtext=text='QUANTITY':fontfile=/path/Anton-Regular.ttf:fontsize=180:fontcolor=white:borderw=6:bordercolor=black:x=(w-text_w)/2:y=(h-text_h)/2+100" -c:a copy out.mp4
```

## Cost / effort

- Remotion: low — div + `spring`, 10–15 min per keyword if
  timing constants already exist.
- ffmpeg: medium — one `drawtext` per word; `y` position must be computed manually
  per word (easy to mis-stack with long words).

## Visual risks

- Word too large → clipped at frame edge (check `x=(w-text_w)/2` and
  word length; words >2 lines split into 2 lines).
- Too many mixed fonts (3+ fonts on one screen) → looks
  tacky; limit 2 fonts per screen.
- Huge word covers face/subject — shrink it or move it to an
  empty zone of the frame.

## Output & pass criteria

- Keyword fully readable within 0,5 sec of appearing (check rendered
  frame).
- Keyword not clipped, doesn't cover the face, and appears only at
  key moments (hook, fact change, number).

## Pitfalls

- Using kinetic typography for long sentences (not keywords) —
  viewers have no time to read.
- Contrast color used for every word — the key color loses its
  marker function.

## Working versions

- ffmpeg 8.1.2 [tested] — command above (synthetic input, 4 Dec 2026).
- Remotion 4.0.548 [tested] — `KineticType.tsx` component sample-rendered 4 Dec 2026 (540p demo, frames checked).

## References

- Parent: `../SKILL.md` §2 (principles), §3 (decision matrix).
- Usage recipes: `../recipes/fakta-listicle.md`, `../recipes/podcast-talking-head.md`.
- Reference videos: Ref 2, Ref 3 (`../SKILL.md` §9).
