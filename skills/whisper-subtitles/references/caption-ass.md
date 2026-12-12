# Caption ASS — preset from real repo use

> Numbers here are **copied** from the repo subtitle preset's single
> source of truth (`references/caption-preset.md` in the
> `clip-agent-skills` repo) and the `make_ass.py` generator — not
> invented numbers. If the repo preset changes, this copy must be
> updated and retested too.

## 1. Principle: explicit PlayRes, FontSize = real pixels

Every ASS file MUST write in `[Script Info]` `[from-repo]`:

```text
PlayResX: 1080
PlayResY: 1920
```

That makes `FontSize` **real pixels** on a
1080x1920 frame. Without PlayRes, libass uses the 384x288 default and
every size scales ~6,67x — the old quirk that made
`FontSize=13` render a cap height of ~42 px. **Do not "fix"
FontSize=13 to 40 in old ASS files** — old files use
that quirk; new files use explicit PlayRes + the numbers below.

## 2. Two presets

| | **Shorts-only** | **Cross-post** |
|---|---|---|
| Use when | Clip ONLY on YouTube Shorts | Clip on >1 platform (TikTok/Reels/Shorts) |
| Caption bottom edge (white glyph) | y1500–1560 | ≤1248 |
| Font | Montserrat ExtraBold | Montserrat ExtraBold |
| FontSize (real px) | **88** | **88** |
| Outline (real px) | 12 | 12 |
| Shadow | 0 | 0 |
| MarginV (real px) | **360** | **672** |
| MarginL / MarginR | 40 / 40 | 40 / 40 |
| Alignment | 2 (bottom-center) | 2 (bottom-center) |
| ALL CAPS | yes | yes |
| Color | white `&HFFFFFF`, black outline `&H000000` | same |
| Max lines | 2 | 2 |
| Words per chunk | 3–5 | 3–5 |

Full ASS style (Shorts-only preset — change `MarginV` to 672
for cross-post) `[from-repo]`:

```text
Style: Default,Montserrat ExtraBold,88,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,12,0,2,40,40,360,1
```

- **Karaoke:** active word yellow `&H00FFFF` (ASS format:
  `&HBBGGRR`); past words white; no blink/pop-in/scale.
- **Width chunking:** chunk max 4 words AND max render width
  760 px (xmax ≤ x920, below the TikTok rail x940) — long words
  can push 4 words past the limit; a single word that alone
  exceeds the limit cannot be split `[from-repo]`.
- **FontSize=88 measured** `[from-repo]`: cap height 43 px, glyph
  bottom edge y1535 (Shorts-only) / y1223 (cross-post) —
  equal to the old FontSize=13 quirk look.
- Montserrat ExtraBold font: free on Google Fonts, SIL
  OFL license (safe for monetized video) `[from-repo]`.
- Hook style (hook text 0–3 sec, top position): `MarginV=300`
  puts text at y313–383, inside the cross-post safe zone
  y288–1248 `[tested]` in the repo; the old `MarginV=200` put text
  at y213–283, ABOVE the safe zone — wrong, do not restore it.

## 3. Render rule: pre-trim, no seeking

**Do not use output seeking (`-ss` after `-i`) when rendering
with the `subtitles`/`ass` filter** `[from-repo]`: timestamps do not
reset and subtitles shift. Procedure: pre-trim the source to a
clean file first, then render from that file **WITHOUT seeking**,
with ASS based on time 0.

## 4. Preset verification (recipe from the repo, not retested in this skill)

The commands below are `[from-repo]` — from the repo preset's measurement
evidence (ffmpeg 8.1.2, Montserrat ExtraBold installed):

```bash
# [from-repo] — render ASS over black 1080x1920 video, check frame t=2 s
ffmpeg -y -v error -f lavfi -i color=c=black:size=1080x1920:duration=5:rate=30 \
  -vf "ass=preset.ass" -c:v libx264 -pix_fmt yuv420p preset_test.mp4
ffmpeg -y -v error -i preset_test.mp4 -vf "select=eq(n\,60)" -vframes 1 preset_frame.png
```

Then measure the text pixel bounding box in `preset_frame.png`
(Python + PIL + numpy, luma threshold >10 for white glyphs).
The glyph bottom edge (not the total bbox) is compared against
y1500–1560 / ≤1248. Testing on a real clip (not synthetic `color`
video) is still `[needs-verification]`.
