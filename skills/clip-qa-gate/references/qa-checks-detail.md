# QA Gate Check Detail v0.2.0 — Reference

> Detail moved from `../SKILL.md` so SKILL.md stays ≤280 lines. SKILL.md is
> the operational summary; this file is the full method + validation numbers
> record. If numbers here change, update the summary line in SKILL.md too.
>
> Fact labels: `[tested]` = run/measured ourselves (4 Dec 2026,
> ffmpeg 8.1.2); `[from-repo]` = old claim; `[needs-verification]` =
> not yet confirmable.

## 1. Check-count definition (official v0.2.0)

One check = one `check` name in the `qa_check.py` JSON output. Groupings
that make the numbers look different:

- `check_container` emits 5 names: `audio_codec`, `durasi`,
  `resolusi`, `codec_pixfmt`, `fps`.
- `check_true_peak_and_clipping` emits 2 names: `true_peak`,
  `clipping`.
- 9 other checks emit 1 name each: `blackdetect`, `freezedetect`,
  `silencedetect`, `loudness`, `caption_ass`, `moments_json`,
  `contact_sheet`, plus 6 new in v0.2.0: `caption_pixels`,
  `caption_readability`, `ui_overlay`, `hook_auto`, `pacing`,
  `compliance`.

Full v2 run = **14 names** (not 16 as the v3 prompt said — verified
empirically 4 Dec 2026, and matches "PASS 14/14" in
`docs/TESTING.md` §3.1). Full v3 run = **20 names** (14 old + 6 new).
Checks whose input was not given are still emitted as `SKIP`, not dropped —
except `contact_sheet` with `--no-contact-sheet`.
`total_checks` in the JSON = number of check names.

## 2. Caption pixel measurement method (NOT OCR)

Tesseract is NOT on this VM (checked 4 Dec 2026: no binary), so letters are
not read — position and contrast are measured.
Luma-threshold method `[tested]`:

- Candidate pixels = bright pixels (luma >200) with a dark pixel
  (luma <60) within a 6 px radius — that is the black caption outline
  (~12 px thick, see `caption-preset.md` §4).
- Search is narrowed to a band around the ASS estimate (not the whole
  frame) so other bright objects are not counted.
- Rows with ≥25 candidate pixels per row are grouped (gap ≤3 rows);
  groups whose total pixels are <25% of the largest group are dropped as
  outline-halo artifacts on busy backgrounds.
- Reported bottom edge = lowest glyph row, INCLUDING descenders
  (letters g/j/p/q/y).
- Contrast = max(glyph/background ratio, background/outline ratio) — text
  is readable if the glyph OR its outline stands out from the background.
- All y values are returned in 1080x1920 space (scaled if the video is not
  1080x1920, e.g. 540x960 in tests).

Validation numbers `[tested]`:

- Cross-post caption over testsrc 1080x1920: measured y1221–1222
  (no descender), y1240 (with descender `g` in "oke lanjut
  lagi gas") — limit y1248, passes narrowly but passes.
- Shorts-only caption: measured y1544 (limit y1600).
- No-caption control: no group detected (WARN, not FAIL).
- Estimated cap height = FontSize x 0,49 (88 -> 43 px; 48 -> 26 px,
  "terlalu kecil" — see `caption-preset.md` §4).

Deliberately NOT done: a fill step from the glyph edge — tested and
REJECTED because it expands the outline halo below the glyph
(descender events measured y1255, not the correct y1240).

Requirement: the caption must already be burned into the video
(`clip-production` render burns the ASS). If not, `caption_pixels` = WARN
and only the ASS estimate applies; `ui_overlay` falls back to the ASS
estimate (safe-zone width x120–888, only vertical position is checked).

## 3. Platform UI zones (mock overlay)

Zones in 1080x1920 space (source: `RESEARCH-2026-12.md` §1.2).
Button columns use ORGANIC measurements (TikTok right ~140 px,
Shorts right ~135 px) — the TikTok ad template is stricter (column
x780–960); the repo's standard caption chunk (4 words, FontSize 88, ending
~x881) touches that template column but does NOT hit organic buttons, and
this gate checks organic posts. The `--platform auto` overlay uses TikTok
(strictest: button column + bottom caption y1260).

| Platform | Top | Right buttons | Bottom |
|---|---|---|---|
| Shorts | y0–221 | x945–1080, y600–1620 | title y1603–1776, tab bar y1824–1920 |
| TikTok | y0–240 | x940–1080, y840–1560 | caption y1260–1586, nav y1800–1920 |
| Reels | y0–269 | x960–1080, y900–1600 | y1500–1920 `[needs-verification]` |

Zones are drawn with `drawbox` (no `drawtext` — the font path contains `:`
which breaks `filter_complex` parsing) and scaled to the video frame size
(zones in 1080x1920 space; a 540x960 video scales 0,5 — without scaling,
boxes fall outside the frame and the overlay is empty).
