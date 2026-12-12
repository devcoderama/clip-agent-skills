# Layout — Split Bagi Dua, Blur-BG, PIP, Switching (§3–§6)

> Split from `layouts.md` (12 Dec 2026, parent file too long).
> Content unchanged; § numbers same as in the parent file.

## 3. Split Bagi Dua — talking / podcast **[draft — needs a real podcast clip test]**

> **Draft status at every mention: [draft — needs a real
> podcast clip test].** This layout is NOT a final rule. The definition below
> is **Option 1 (audit recommendation)**: two 1080x960 panels
> top+bottom, each full-width, speaker shown in full.
> Do not treat as final before 1 real podcast clip is tested
> and approved by a reviewer.

**Format rule (channel owner decision) `[from-repo]`:**
for clips where someone is **TALKING / podcast-style**
(NOT gameplay facecam stream): **DO NOT** use a split
gameplay-top / facecam-bottom. Use the **"split bagi dua"** format
(horizontal top+bottom split) so the speaker appears in
full. Applies to **FUTURE clips only** — finished clips are
left as is.

### 3.1 Draft specification (Option 1) [draft — needs a real podcast clip test]

| Element | Draft specification |
|---|---|
| Top panel | **1080x960** — speaker 1, full-width, shown in full (head to chest). |
| Bottom panel | **1080x960** — speaker 2, full-width, shown in full. |
| Separator | Thin line (4 px, black 50% or white 30%) at y=960. |
| Caption | In the **bottom panel**, **cross-post** preset (bottom edge ≤1248 — see `caption-preset.md`). Captions must not cover the bottom speaker's mouth. |
| Single speaker | Top panel = speaker (1080x960), bottom panel = reaction / B-roll / hook text — or two panels of the same person from different angles. |
| Audio | Full live audio (Whop campaign); no replacement music. |

### 3.2 ffmpeg template (draft)

`status: teruji` (on synthetic) `[tested]` — tested 4 Dec 2026 on
synthetic 1920x1080 5 sec input (top panel = left of frame, bottom panel
= right of frame as stand-ins for two speakers) → output **1080x1920,
5,015 sec**; both panels filled with different content (mean luma top panel
123,1 vs bottom 129,6). **Result on a real podcast clip is still
[needs-verification].**

```bash
# $TOP_CROP / $BOT_CROP = crop per speaker, e.g. "960:1080:0:0" and "960:1080:960:0"
ffmpeg -y -i in.mp4 -filter_complex \
"[0:v]split[a][b]; \
 [a]crop=$TOP_CROP,scale=1080:960[top]; \
 [b]crop=$BOT_CROP,scale=1080:960[bot]; \
 [top][bot]vstack,drawbox=x=0:y=958:w=1080:h=4:color=black@0.5:t=fill,format=yuv420p[v]" \
-map "[v]" -map 0:a -c:v libx264 -c:a aac split2.mp4
```

- If the source is TWO video files (one per speaker), replace
  `[0:v]split[a][b]` with two inputs `-i p1.mp4 -i p2.mp4` and
  `[0:v]...[top];[1:v]...[bot]`.
- **Expected result (synthetic):** 1080x1920; two equal-sized
  panels; separator line visible at y≈960; both speakers' faces
  intact.
- **Verification before locking in:** render 1 real podcast clip,
  check frames (faces intact? captions not covering mouths? separator
  line not distracting?), watch on a phone, get reviewer
  approval — only then remove the draft label.

## 4. Blur-BG — 16:9 content + blurred background

For **display-landscape 16:9 content that must show in full**
(no crop): the original frame fits width 1080 in the center, the
rest is filled with a blurred copy of the same frame.

**Precondition — check rotation first.** Decide orientation from
DISPLAY aspect: ffprobe `stream_side_data=rotation`; rotation ±90
swaps coded width/height (coded 1920x1080 + rotation -90 = display
portrait 1080x1920). Display portrait NEVER uses blur-bg — use
full-frame portrait crop/fit instead. Skipping this squashed a
portrait clip into a landscape band (aired 2026-12-12).

`status: teruji` `[tested]` — tested 4 Dec 2026 on synthetic
1920x1080 5 sec input → output **1080x1920, 5,015 sec**.

```bash
ffmpeg -y -i in.mp4 -filter_complex \
"[0:v]split[bg][fg]; \
 [bg]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=40[bg2]; \
 [fg]scale=1080:-2[fg2]; \
 [bg2][fg2]overlay=(W-w)/2:(H-h)/2,format=yuv420p[v]" \
-map "[v]" -map 0:a -c:v libx264 -c:a aac blurbg.mp4
```

- Foreground is `scale=1080:-2` — aspect preserved, height
  auto (16:9 → 1080x608, 4:3 → 1080x810). **Never force both
  dimensions** (`scale=1080:607`): on a display-portrait source it
  squashes vertically ~3.16x. If `scale=1080:-2` yields a tall
  foreground (e.g. 1080x1920), the source is portrait — stop,
  blur-bg does not apply.
- `gblur=sigma=40` — raise if the background is still too sharp,
  lower if too "foggy".
- **Expected result:** 1080x1920; content intact without crop;
  no plain black bars (filled with blur).
- **Verification:** `ffprobe` resolution; check frames — content not
  cut off, blurred background does not hurt readability.

## 5. Full Gameplay + Small Facecam (PIP)

For clips where **gameplay is the focus** and the face is only supporting
reaction (not equal as in v3).

`status: teruji` `[tested]` — tested 4 Dec 2026 on synthetic
1920x1080 5 sec input → output **1080x1920**.

```bash
# Small facecam 480x270 at bottom-right, 40 px margin
ffmpeg -y -i in.mp4 -filter_complex \
"[0:v]split[g][f]; \
 [g]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920[game]; \
 [f]crop=$FACE_CROP,scale=480:270[face]; \
 [game][face]overlay=W-w-40:H-h-40,format=yuv420p[v]" \
-map "[v]" -map 0:a -c:v libx264 -c:a aac pip.mp4
```

- `$FACE_CROP` from detection §1.1 / fallback §1.2.
- Facecam size can change (e.g. 360x202 for a very small
  reaction); position can be bottom-left (`overlay=40:H-h-40`).
- Add a border to the facecam if needed:
  `...scale=480:270,drawbox=x=0:y=0:w=480:h=270:color=white@0.8:t=4[face]`.
- **Expected result:** 1080x1920; gameplay fills the frame;
  small facecam does not cover important gameplay elements (check frames!).
- **Verification:** extract frames — facecam does not cover HUD/important
  text; if it does, move position or shrink it.

## 6. Layout switching — static talking-head `[needs-verification]`

For static talking-head material (one person talking to camera without
movement — e.g. King Cello material), one monotonous layout for 30 seconds
feels boring. The pattern: **switch layout following sentences** —
split-screen (illustration/graphics on top, talking head below), occasionally
full screen (talking head only or graphics only) — so static
footage feels dynamic (Reel @dikawbo, Dec 2026).

- **Split-screen (default):** top panel = illustration/graphics
  relevant to the spoken sentence; bottom panel = talking head.
  Use the split-bagi-dua specification (§3) as the base.
- **Full screen (occasionally):** at punchlines / key numbers — full talking head
  or full graphics, 1–3 seconds, then back to split-screen.
- **Switches follow sentences** (not a random timer) — each visual idea
  1–3 seconds, in line with the rhythm principle in
  `../editing-advanced/SKILL.md` §2.
- **SFX follows layout switches** — each layout switch gets a transition SFX
  (see `transitions.md` §SFX + frame-exact in
  `../editing-advanced/references/teknik-o.md`).
- Status `[needs-verification]` — this pattern was observed from one reference Reel,
  not yet tested on a real King Cello clip.
