# Subtitle Style Catalog — CapCut-Style, Mapped to libass

> Research 12 Dec 2026 (DeepSeek worker + lead researcher's render tests).
> Base numbers (PlayRes, FontSize, MarginV, outline) are NOT redefined
> here — the single source of truth stays
> [`../../../references/caption-preset.md`](../../../references/caption-preset.md).
> This file only picks styles on top of that preset.
>
> Fact labels: `[tested]` = rendered/measured ourselves 12 Dec 2026;
> `[needs-verification]` = not yet tested on a real clip.

## 1. Technical foundations (non-negotiable)

- **The `\t` tag is PROHIBITED.** In this libass pipeline `\t` is broken
  (sticky: colors every word after the tag, persists past its time)
  `[tested]` in production. All animation = separate Dialogue events per
  step, or static overrides per event.
- **Karaoke architecture:** one Dialogue event per word, full line shown in
  each event, only the active word changes color via
  `{\1c&H0000FFFF&}` (yellow; ASS format `&HAABBGGRR` — careful,
  `&H00E1FFFF` is pale near-white yellow, NOT yellow).
  Exactly one yellow word per frame — owner rule, frame-verified. For music,
  chunks of 2–3 words per event are allowed (active word = last word of the
  chunk), still one yellow word.
- **Active-word pop without `\t` `[tested]`:** add
  `\fscx112\fscy112` only to the active word in its event, reset
  `\fscx100\fscy100` after it. Render test 12 Dec 2026 (ffmpeg
  8.1.2, frames t=0,5/1,5): exactly one yellow word, enlarged,
  no sticky color on other words. Cost: 0 extra events.
- **Highlight box (BorderStyle=3) `[tested]`:** the opaque box follows the
  ENTIRE event text. Since karaoke events contain the full line, the box
  covers a full line — NOT one word.
  A per-word box is only correct if the event contains only the active
  word/chunk (music chunk style, or single-word events with computed
  `\pos`). Do not put BorderStyle=3 on a full-line style.
- **Emoji PROHIBITED in ASS.** Tofu/empty-box risk in libass without a
  matching emoji font. Use words/punctuation instead.
- **Position:** follow the preset — MarginV 360 (Shorts-only, glyph bottom
  edge ~y1535) or 672 (cross-post, ≤y1248). The research suggestion of
  MarginV 420–500 was rejected: preset numbers were measured `[tested]`,
  research numbers are unmeasured creator consensus.
- **Free fonts available on the VM:** Montserrat ExtraBold/Black,
  Anton, Poppins ExtraBold/Black, Archivo Black, Bangers, Bebas
  Neue, Lilita One, Luckiest Guy, Permanent Marker, Righteous,
  Titan One (all OFL/free). Do not propose paid fonts.

## 2. Style catalog

Styles below use the full V4+ format from caption-preset
(FontSize 88, outline 12, alignment 2, MarginL/R 40). Swap MarginV
360↔672 per platform preset.

### Style 1 — Classic Yellow (viral-sales default)

For: Karomah, Milkow, Teh Pucuk, Secret Clean. The 25 rb views clip style —
baseline, do not change without A/B data.

```text
Style: Default,Montserrat ExtraBold,88,&H00FFFFFF,&H0000FFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,12,0,2,40,40,360,1
Dialogue: 0,0:00:03.00,0:00:03.40,Default,,0,0,0,,SUSU {\1c&H0000FFFF&}KAMBING{\1c&H00FFFFFF&} VIRAL
```

Pop variant (A/B test first, `[needs-verification]` on a real clip):
active word `{\1c&H0000FFFF&\fscx112\fscy112}KAMBING{\1c&H00FFFFFF&\fscx100\fscy100}`.

### Style 2 — Firm Anton (crowd events, bright/busy footage)

For: Miranda Color Corner, events. Narrow-bold Anton stays readable over
crowds; active word stays yellow (owner rule).

```text
Style: Default,Anton,92,&H00FFFFFF,&H0000FFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,12,0,2,40,40,360,1
```

Black box per chunk (chunk mode only, not full line):
same style with BorderStyle 3, Outline 10 — event contains only the active
chunk, yellow fill inside a black box `[tested]` render.

### Style 3 — ALL CAPS Hook (first 1–2 seconds, all channels)

Montserrat ExtraBold Italic ALL CAPS, 4–7 words, fully shown on frame 1
(no fade-in). Two events = pop-in then settle:

```text
Style: Hook,Montserrat ExtraBold,100,&H00FFFFFF,&H0000FFFF,&H00000000,&H00000000,-1,1,0,0,100,100,0,0,1,12,0,8,40,40,300,1
Dialogue: 0,0:00:00.00,0:00:00.30,Hook,,0,0,0,,{\fscx108\fscy108}BELI SUSU MENANG EMAS
Dialogue: 0,0:00:00.30,0:00:01.60,Hook,,0,0,0,,BELI SUSU MENANG EMAS
```

Alignment 8 (top-center) + MarginV 300 puts the hook in the safe top zone;
do not center it on screen if it covers face/product. Check frames.

### Style 4 — Music Chunk (Nada Doaku + ClipRush English)

Word-by-word lyrics feel slow for music: chunks of 2–3 words per event
following the vocal beat, last word of the chunk yellow.
No pop for religious content (fade between chunks is enough); ClipRush may
use a soft Style 1 pop.

```text
Style: Default,Poppins ExtraBold,88,&H00FFFFFF,&H0000FFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,12,0,2,40,40,360,1
Dialogue: 0,0:00:05.00,0:00:05.90,Default,,0,0,0,,KU {\1c&H0000FFFF&}BERSYUKUR
```

ClipRush (English country): Bebas Neue 96 gives a country-poster feel;
still one yellow word. `[needs-verification]` readability of fast English
lyrics in Bebas — test 1 clip before adopting.

### Style 5 — Color-Outline Beauty (Miranda/Secret Clean)

Active word STAYS yellow (owner rule). Beauty accent comes from outline
color, not active-word color:

```text
Style: Default,Archivo Black,86,&H00FFFFFF,&H0000FFFF,&H00964FE1,&H00000000,-1,0,0,0,100,100,0,0,1,12,0,2,40,40,360,1
```

Pink outline (`&H00964FE1` = BBGGRR for RGB 225,79,150).
Mandatory QA: pink outline over pink footage/product collides —
fall back to black outline. Active-word colors other than yellow (pink/
cyan/green) = changing the owner rule; needs an owner decision first,
do not execute from this skill.

## 3. Rejected

- Multi-step bounce/skew (3+ events/word): hundreds of events/clip,
  flicker risk, manual QA explodes; benefit `[needs-verification]`.
- Per-word `\frz` rotation: looks like a bug in current viral patterns.
- BorderStyle=3 on a full-line style: full-line box, not per word.
- Emoji, `\t`, non-yellow active colors without an owner decision.

## 4. Frame QA (mandatory every clip)

Pause on the middle frame of 3 random events + first/last frames:
exactly one yellow word; no sticky color; caption does not cover
face/product; does not enter the bottom-right UI zone; readable at phone-size
preview (zoomed out). First use of a new style:
render 1 test clip + check frames before it enters daily production.
