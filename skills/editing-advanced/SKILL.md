---
name: editing-advanced
description: "Advanced visual editing techniques for Shorts/Reels (kinetic typography, B-roll takeover, UI mockup, freeze frame, grow effect, dynamic-position captions, color grading, transition SFX and matched SFX) — use when the base clip is done and needs tightening so it is hard to skip. Triggers: advanced editing, visual techniques, kinetic typography, dynamic captions, transition SFX, storytelling 3D."
version: 2.2.1
last_verified: 2026-12-09
---

# Advanced Editing — Short-Form Visual Techniques
> Language: see [CONVENTIONS.md](../../CONVENTIONS.md).

Catalog of advanced visual editing techniques for Shorts / Reels — what makes a video feel "AI-edited" (dense, smooth, hard to skip). Techniques here come from frame-by-frame analysis of 5 reference videos (see §9 References): 4 BEFORE/AFTER tutorials — podcast edit (grid background), marksoy (Premiere Pro + After Effects), and Gaku Lange ("Recent Visual Editing Trends") — plus 1 storytelling 3D (WarStoriesID, "Markas Bawah Tanah").

Use with:

- `../clip-production/SKILL.md` (render + subtitles + frame verification)
- `../clip-production/transitions.md` (basic transitions + SFX)
- `../clip-production/layouts.md` (v3 split, vertical crop, split in two)
- `../../references/platform-specs.md` (duration, safe zone, caption preset)
- `../../references/policies.md` (copyright, originality, ethics)

> **Fact labels (used throughout this skill):** `[tested]` = run/measured ourselves; `[from-repo]` = old claim, not retested; `[needs-verification]` = not yet confirmable. No technique here guarantees FYP/viral — what you can do is raise the odds via measurable signals (1–3 second hook, retention, completion, rewatch/loop, shares, comments) and measure them (see `../clip-performance-loop/` if it exists).

> **Ethics prohibitions (apply to all techniques):** no fake engagement / fake views, no misleading titles, no reposting others' videos without transformation, no copyrighted music without permission, no mass AI "slop" content, no false claims in forms. Detail: `../../references/policies.md`. Campaign/platform policy ALWAYS beats growth tactics.

## 1. Purpose

Give the agent the RIGHT visual technique for one specific moment — not stacking every effect at once. Rule: **pick 2–3 techniques from this catalog per video, never all at once.** The right technique at the right moment always beats an effect-packed but messy video.

### When to use

- Base clip (cut + caption + audio) is done and feels flat / easy to skip when watched muted.
- A key moment (punchline, big number, fact change, reveal) needs a visual or audio marker.
- Storytelling / listicle video needing a denser rhythm than a plain talking head.

### When NOT to use

- Whop campaign clips that prohibit effects covering live audio / required on-screen text — read the campaign brief first; if in doubt, hard cut only.
- Videos whose visuals are already rich (3D, detailed illustration) — added text and effects just cover the story (see technique 7.7 in `references/storytelling-3d.md`).

### Required input

- Source clip + word-level transcript (from `clip-production`).
- List of key moments (hook, punchline, numbers, fact changes) + emotion per moment.
- Assets: fonts (Montserrat ExtraBold, Anton, Poppins ExtraBold, script font), B-roll / textures / icon PNGs, SFX files (or ffmpeg synthesis, techniques (o)/(p)).

### Steps (how to use this skill)

1. Determine video type + retention goal → see the **decision matrix (§2)**, take 2–3 techniques.
2. Read the technique file in `references/teknik-*.md` (or a ready recipe in `recipes/` for mapped video types).
3. Apply on the easiest path (Remotion for text/UI/cards; ffmpeg for grading/overlay/SFX mixing).
4. Self-score with the **§8 rubric** before final render; total <15 of 25 → back to editing.
5. Verify frames (before/middle/after each transition + each caption change) before upload — see the §6 checklist.

### Output & pass criteria

- 1080x1920 clip with 2–3 techniques consistent start to finish.
- A visual change every 4 seconds; max 1 transition per ~5 seconds.
- Caption readable muted and not covered by title/description (caption preset: `../clip-production/references/caption-preset.md`).
- §8 rubric total ≥15 of 25.

## 2. Core principles (read before picking techniques)

1. **Cut every 1–2 seconds.** One static shot >3 seconds with no visual change = viewers have scrolled. (Cut ≠ transition: "1 transition per ~5 seconds" in `transitions.md` still applies — dense cuts use hard cuts, not transition effects.) **1–3 second visual rhythm:** each visual idea lasts only ~1–3 seconds before changing with the sentence; numbered structures get a clear visual marker per segment (Reel @dikawbo, Dec 2026). If one visual idea sits >3 seconds, viewers have scrolled.
2. **Every important word gets a visual.** Keyword = B-roll, giant text, graphic, or camera move. Do not let an important word pass as audio only.
3. **Captions never cover the action.** Captions may move following the action (technique (l)) — what matters is not covering faces, important text, or key movement.
4. **2–3 styles per video, never all at once.** One video = one visual language. Mixing 8 styles = tacky.
5. **Transitions follow the beat, not random cuts.** Cut on the music beat, at sentence ends, or at the punchline — not mid-word.
6. **Sound follows visuals.** Whoosh/riser/hit at every major change (techniques (n) + (o) + `transitions.md` §SFX). Transitions without sound feel "dry" — and SFX must be at EVERY transition, not just some. Beyond transition SFX, each key moment gets an SFX whose meaning fits the moment (technique (p)). **Frame-exact placement (sfx-sync):** each transition/event = 1 sound EXACTLY at the event frame, right volume, no stacking/lateness — verify it is audible + not double-mixed (see technique (o)).
7. **BEFORE/AFTER mindset.** Before rendering, ask per second: "what changes on screen vs the previous second?" If the answer is "nothing", add something (cut, text, zoom, graphic) — or drop that second.

## 3. Decision matrix — content type × retention goal → techniques

| Content type | Goal: 1–3 sec hook | Goal: hold the middle | Goal: payoff / ending |
|---|---|---|---|
| Fact listicle | (a) kinetic typography + zoom punch-in | (c) B-roll cutaway + (l) dynamic caption | (a) giant number + (k) grow + (p) moment SFX |
| Podcast / talking-head | (a) giant word + (e) blur-for-focus | (c) B-roll cutaway + (b) pill caption | (i) matchcut split + (o) transition SFX |
| Music / performance (Clip Ship) | (d) light graphic overlay | (m) chorus color grading + (l) dynamic caption | (c) texture takeover ONLY in intro/outro |
| Storytelling 3D / process | (7.1) consistent world + (7.4) color-only karaoke | (7.2) cross-section + (7.8) one shot per idea | (7.6) progressive reveal / zoom-out |
| Tutorial / BEFORE-AFTER | (f) tilted 3D card + big label | (g) cutout + illustration background | (h) final-result UI mockup |
| Analysis moment / small detail | (j) freeze frame + arrow/circle | (j) freeze frame + overlay | (k) grow effect object reveal |

Matrix rule: take **2–3 techniques from ONE row** (one content type), do not mix rows. If a technique feels "tacky" in review — drop it, use a hard cut. A well-timed hard cut always beats a misplaced effect.

## 4. Technique index (a)–(p)

Each technique has its own file in `references/` with full content (definition, reference example, how to build in Remotion + ffmpeg, when NOT to use, cost/effort, visual risks, working tool versions).

| # | Technique | File | Use when |
|---|---|---|---|
| (a) | Kinetic typography — giant words + mixed fonts | `references/teknik-a.md` | Punchline, numbers, hook |
| (b) | Pill caption — small caption in a pill | `references/teknik-b.md` | Quote / phrase that must be remembered |
| (c) | B-roll cutaway + full-screen takeover | `references/teknik-c.md` | Every noun/concept that can be visualized |
| (d) | Graphic overlay — notifications, emoji, icons, arrows, pins | `references/teknik-d.md` | Numbers/reactions/locations named in narration |
| (e) | Blur-for-focus | `references/teknik-e.md` | Keyword over a blurred subject |
| (f) | Tilted 3D card + rounded corners + drop shadow | `references/teknik-f.md` | Opening a clip, video examples, BEFORE/AFTER |
| (g) | Cutout + illustration background | `references/teknik-g.md` | Narration moves place/theme |
| (h) | UI mockup — clip inside a phone / YouTube / Pinterest | `references/teknik-h.md` | "This is content being viewed in an app" |
| (i) | Matchcut split screen | `references/teknik-i.md` | Comparisons, connected movement |
| (j) | Freeze frame — freeze + overlay | `references/teknik-j.md` | Detail viewers must analyze |
| (k) | Grow effect — object scales into frame | `references/teknik-k.md` | Object/character reveal |
| (l) | Dynamic-position caption + safe zone | `references/teknik-l.md` | Always — captions must not cover the action |
| (m) | Per-segment color grading | `references/teknik-m.md` | Fact/topic changes, emotional moments |
| (n) | Sound design — whoosh / riser / hit | `references/teknik-n.md` | Every major visual change |
| (o) | Transition SFX — at EVERY scene change | `references/teknik-o.md` | Every transition (not just some) |
| (p) | Content-matched SFX (matched SFX) | `references/teknik-p.md` | Key moments — sound whose meaning fits |

> **Boundary with `transitions.md`:** editing-advanced = WHEN to use a technique + target emotion; `../clip-production/transitions.md` = transition catalog + SFX mixing recipes. For (o)/(p), full mixing recipes are in their technique files; the catalog + ducking + `volumedetect` are in `transitions.md` — do not duplicate mixing recipes in two places.

## 5. Storytelling 3D + combination recipes + ready library (v2.1.0)

- **Storytelling 3D (old §7, complete):** `references/storytelling-3d.md` — 8 techniques from WarStoriesID "Markas Bawah Tanah": consistent world (7.1), cross-section (7.2), center caption + empty space (7.3), color-change-only karaoke (7.4), problem → solution → escalation structure (7.5), progressive reveal (7.6), minimal text (7.7), one shot per idea (7.8).
- **Combination recipes (moved + tidied from old §8 and §3):**
  - `recipes/fakta-listicle.md` — hook + 3 facts + CTA.
  - `recipes/podcast-talking-head.md` — split in two + B-roll + kinetic typography.
  - `recipes/musik-perform.md` — keep live audio + overlay + hashtags (Whop Clip Ship campaigns).
  - Problem → solution storytelling recipe is in `references/storytelling-3d.md` §8.
- **New recipes (v2.1.0, each with a per-second beat sheet):**
  - `recipes/gaming-stream-reaction.md` — clutch + freeze + overlay (preset `gaming-hype`).
  - `recipes/tutorial-before-after.md` — tilted card + result reveal (preset `storytelling`).
  - `recipes/quote-motivasi.md` — giant words + emotional grading + loop close.
  - `recipes/review-produk-singkat.md` — problem hook + demo + honest verdict.

### 5.1 Remotion component library [tested]

Eight techniques now have prop-based components in
`../../remotion-shorts/template/src/components/` (not just documentation).
Each rendered its example at 540p + frames checked (4 Dec 2026,
Remotion 4.0.548, Node 24 — 8-sec demo, 240/240 frames; demo composition only
in the test copy, not in the repo):

| Technique | Component | Key props |
|---|---|---|
| (a) kinetic typography | `KineticType.tsx` | `words[{text, font?, color?, size?}]`, `top`, `gap` |
| (b) pill caption | `PillCaption.tsx` | `text`, `top`, `fontSize`, `accent?`, `durationInFrames` |
| (d) graphic overlay | `OverlayGraphic.tsx` | `kind` (heart/pin/arrow/magnifier/cube/vinyl/check), `x`, `y`, `label?`, `spin?` |
| (e) blur-focus | `BlurFocus.tsx` | `children` (background), `keyword`, `blur` (default 8), `keywordSize` |
| (f) tilted 3D card | `TiltCard.tsx` | `children`, `label?`, `rotateY` (default -10°), `radius` |
| (j) freeze frame | `FreezeFrame.tsx` | `src` (extracted frame), `arrow?`, `circle?`, `caption?` |
| (k) grow effect | `GrowEffect.tsx` | `src` (PNG cutout), `children` (clean plate), `width`, `label?` |
| (l) dynamic caption | `DynamicCaption.tsx` | `words`, `fps`, `preset`, `segments[{start, end, top}]` |

Render notes: `BlurFocus` needs a small `keywordSize` for long single words
("INCORPORATE" at 140px was cut off; 100px passed). `FreezeFrame` needs
`src` = a frame extracted with ffmpeg `select` (same angle as the clip).
`OverlayGraphic` icons are drawn as inline SVG (not emoji text) so they
render identically headless. Other techniques (c, g, h, i, m, n, o, p) stay
documentation + ffmpeg/SFX recipes — their implementations are already [tested] on
their own paths (ffmpeg / SFX kit), not new Remotion components in v2.1.0.

### 5.2 Style presets (`styles/*.yaml`)

Five presets map content type → 2–3 techniques + caption + pacing + SFX:
`podcast-clean`, `gaming-hype`, `fakta-listicle`, `musik-perform`,
`storytelling`. Field schema + validation rules: `styles/README.md`
(clipkit Wave C uses `clipkit.py --style <nama>`). Preset status:
[needs-verification] on real clips — mapping from the §3 matrix [from-repo].

### 5.3 SFX kit (`sfx/`)

- `sfx/synth_sfx.sh` — ffmpeg synthesis of 7 SFX (whoosh/swoosh/pop/thump/
  riser/ding/error-sting); 7/7 PASSED duration + peak < 0 dB verification
  (4 Dec 2026). First five = `teknik-o.md` recipes [tested]; ding +
  error-sting = new recipes [tested] by this script.
- `sfx/assets.yaml` — license-safe assets per role (Pixabay + Mixkit +
  Freesound-CC0 ONLY; entries [needs-verification] until the specific file is downloaded
  + sha256 recorded).
- `sfx/README.md` — mixing + ducking rules [tested]: SFX 0,2–0,3 below
  narration (-18 to -12 dB); dialogue ducking via volume envelope (not
  `sidechaincompress` — slow for short SFX); post-render mixing
  `adelay` + `amix` + `loudnorm`; final verification `volumedetect`
  max_volume < 0 dB. Kit mixing proof: 6-sec synthetic clip + 3 SFX →
  max_volume -3,9 dB. Full recipes: `../clip-production/transitions.md`.

### 5.4 Pacing report (`scripts/pacing_report.py`)

Measure pacing from a shot/cut list or video (`--video` = ffmpeg scene
detection): cuts/minute, longest shot, intervals without visual change,
max effected cuts/transitions per 5 sec. Warnings: static shot >3 sec
(`LONG_STATIC_SHOT`), >1 effected transition per 5 sec (`TOO_MANY_TRANSITIONS`),
no-change interval >4 sec (`SPARSE_VISUAL_CHANGE`). Dense hard cuts
every 1–2 sec are ALLOWED — only effected transitions are limited. JSON output +
summary; `--fail-on-warning` for the qa-gate. Tests:
`tests/test_pacing_report.py` (12 tests, green 4 Dec 2026).

## 6. Pre-render checklist

- [ ] Caption not covered by title/description/channel name? (Caption preset: `../clip-production/references/caption-preset.md`; Shorts-only bottom edge y1500–1560, cross-post ≤1248 — see `../../references/platform-specs.md` §2.4. Measure from the rendered frame, do not estimate.)
- [ ] A visual change every 4 seconds? (cut / B-roll / text / movement / grading — if none, add one or drop that second.)
- [ ] Pacing measured (`scripts/pacing_report.py` from the shot/cut list): no `LONG_STATIC_SHOT` / `TOO_MANY_TRANSITIONS` / `SPARSE_VISUAL_CHANGE`?
- [ ] Max 1 transition per ~5 seconds; only 2–3 styles per video?
- [ ] Every important word gets a visual? (B-roll / giant text / graphic.)
- [ ] Audio in sync? (spoken word = visual shown at the same time.)
- [ ] SFX at EVERY transition? (technique (o): one SFX type per transition type, subtle volume, no clipping — check `volumedetect` max_volume < 0 dB, narration stays clear.)
- [ ] Key-moment SFX present + timing exact? (technique (p): one moment = one SFX, exactly at the element's appearance frame, emotion fits; no SFX on every word.)
- [ ] On-screen text readable during transitions? (not covered by effects/blur/takeover.)
- [ ] No added watermark? (except own brand watermark: small, consistent, same corner.)
- [ ] Frames verified at every transition + every caption change? (before, middle, after frames — no black/broken frames/cut-off text.)

## 7. Limits + honesty — what CAN and CANNOT be done (Remotion)

**CAN in Remotion (simple versions of the techniques above):** all techniques (a)–(p) in simple form — freeze + scale (not rotoscope masking), CSS 2.5D tilt (not a 3D camera), ready-made PNG cutouts (not automatic masking), UI mockups from divs, matchcut from moment selection (not motion tracking). Cross-section: layered SVG/CSS diagrams or ready photos/diagrams; progressive reveal: zoom-out `interpolate` scale at the final frames. Kinetic typography, pill captions, B-roll, graphic overlays, blur, grading, dynamic captions, sound design — all fully doable in Remotion. SFX (o)/(p): CAN via `<Audio>`, but BETTER mixed in ffmpeg AFTER rendering — if SFX are wrong, just redo the ffmpeg mixing (seconds) without re-rendering video (minutes).

**CANNOT 1:1 in Remotion — and allowed alternatives:**

| Limitation | Allowed alternative |
|---|---|
| Full rotoscope (frame-by-frame object masking) | Freeze + scale (technique (j)), or ready-made PNG cutout (remove.bg / Photoshop / green screen + chromakey) — techniques (g)/(k) |
| After Effects 3D camera (tracking, depth, real parallax) | CSS 2.5D tilt (`perspective` + `rotateX`/`rotateY`) — similar from afar, not real 3D; or render 3D in Blender then assemble in Remotion |
| Object motion tracking (graphic sticks to a moving object) | Animate graphic position manually following estimated movement (rough keyframes), or use a fixed position |
| Perfect matchcut | Needs two clips with truly aligned movement. If not aligned, do NOT force it: use a whip pan or hard cut |

**CAN in ffmpeg, but easier in Remotion:** UI mockups, 3D cards + rounded corners + drop shadows, rounded pills, multi-font kinetic typography — all need many filters + PNG overlays in ffmpeg, while in Remotion they are just divs + CSS.

**Practical rule:** if an effect needs over 30 minutes to build in ffmpeg, build it in Remotion. If it needs real rotoscope/motion tracking, do it in After Effects — do not force Remotion/ffmpeg.

## 8. Anecdote: review loop → score rises + quantitative review rubric

### 8.1 Anecdote (NOT evidence)

> The scores below are an **anecdote, not evidence**: 0–100 scores from ONE reviewer, 4 videos, no control, no comparison group. Rising scores do not prove a technique works in general — the only takeaway is the process lesson.

Reviewer scores for fact-listicle videos (0–100 scale, judged from phone viewing):

- v3 immortal animals: **70** — transitions + animation good, subtitles too low (covered by title).
- Gen Z v1: **75** (+5) — caption raised + richer transitions/animation, but caption too high (covering the image) + flickering karaoke.
- Gen Z v2: **77** (+2) — after caption-position feedback (green-circle method, technique (l)) + SFX at every transition (technique (o)).
- Gen Z v3: **78** (+1) — caption sits in the green-circle zone (bottom edge y≈1550–1561) + color-change-only karaoke (no flicker) + font raised 62→70px + transition SFX at 8 moments. Path to **80** = content-matched SFX (technique (p)): error sound when the skull appears, pop at big numbers, ding at notifications — one SFX per key moment, meaning fits.

Lesson: the "reviewer review → fix ONE specific problem → score rises" loop works. Each round fixes only 1–2 things the reviewer pointed at — not a total overhaul. Record each version's score; if scores stop rising, the problem is no longer technique but script/hook.

### 8.2 Quantitative review rubric 0–5 (self-score before final render)

| # | Item | 0 | 3 | 5 |
|---|---|---|---|---|
| 1 | Hook (1–3 sec) | No hook; starts from intro | Strong moment but hook text unclear | Strongest moment + hook text readable muted |
| 2 | Visual density | Static shot >3 sec with no change | Change every ~4 sec, some empty seconds | Cut/text/movement following content every 1–2 sec |
| 3 | Caption readability | Covered by title/action, >2 lines | Readable, sometimes covers action | Inside caption preset, ≤2 lines, 3–5 words/chunk, does not cover action |
| 4 | Audio | SFX cover narration / clipping | SFX present but inconsistent | SFX at every transition + key moment, subtle, max_volume < 0 dB |
| 5 | Payoff / ending | Long outro, no closer | Closer exists but flat | Loop to start / fast punchline / progressive reveal |

**How to use:** score each item 0–5, max total 25. **Total <15 → back to editing, not final render.** Record score + 1–2 fixes per round (like the §8.1 anecdote) so the review loop is traceable.

### 8.3 The rubric is NOT evidence — the performance loop tests (v2.1.0)

The §8.2 rubric is a **working tool** (pre-final-render checklist), not
evidence that a technique raises retention. Rubric scores, §8.1 anecdote
scores, and "feels better" must NOT be written as proof of technique
effectiveness. What tests techniques is the **performance loop**
(`../clip-performance-loop/`):

1. **One variable per test.** Vary ONE thing (e.g. preset `gaming-hype`
   vs `podcast-clean`, or freeze frame present vs absent), hold the rest.
2. **Compare against your own channel median**, not a universal threshold
   (no official percent threshold exists — RESEARCH-2026-12 §2.4). Measure: 1–3
   sec hook (viewed vs swiped away), average percentage viewed, completion,
   rewatch/loop, shares, comments.
3. **Record winners in the performance-loop `winners.md`** + rubric-weight
   proposals ONLY if the sample meets calibration requirements (do not invent
   weights from 1–2 videos). **Techniques that lose A/B tests are dropped.** Techniques that win
   2+ similar tests may rise to [tested] — with test data recorded.

## 9. References

Techniques in this skill were analyzed frame-by-frame from these 5 reference videos (4 BEFORE/AFTER tutorials + 1 storytelling 3D, all public):

1. **Podcast edit — BEFORE/AFTER, grid background** (B-roll cutaway, big BEFORE/AFTER labels). https://youtube.com/shorts/V3XkiRzyIZI
2. **marksoy — Premiere Pro, kinetic typography** (giant words "QUALITY / QUANTITY", pill caption, orange matrix takeover, heart notification, blur-for-focus, warm AFTER grade). https://youtube.com/shorts/LyAoEo4NnDc
3. **marksoy — Premiere + After Effects, 3D + mixed fonts** (tilted 3D card, cutout + illustration background, sans + script fonts, red keywords, newspaper-texture takeover, minimal text card, small watermark). https://youtube.com/shorts/MoVlt-ptxIk
4. **Gaku Lange — "Recent Visual Editing Trends"** (3 trends: Freeze Frame Rotoscope, Grow Effect, Match Cut Split Screen; iOS/YouTube/Pinterest UI mockups; floating circle icons; dynamic-position captions; spinning vinyl). https://youtube.com/shorts/SmsNAtaLR9I
5. **WarStoriesID — "Markas Bawah Tanah"** (low-poly storytelling 3D, 51,5 sec; full detail in `references/storytelling-3d.md`). https://youtube.com/shorts/OUWMR938jVs

Other public creators named as EXAMPLES only (not reader channels): IShowSpeed (viral streamer), MrBeast (viral challenge creator), Windah Basudara (Indonesian gaming streamer), Nike (matchcut ads).

## Common pitfalls

- Using all 16 techniques in one video (mixing 8 styles = tacky).
- SFX on every word (technique (p) is key moments only; if everything sounds, nothing stands out).
- Guessing caption position ("up/down how many px") without the green-circle method + rendered-frame verification (technique (l)).
- Effects covering required campaign on-screen text or the performer's face.
- Claiming a technique "definitely" raises retention — measure via the §8.2 rubric and performance loop, not claims.
