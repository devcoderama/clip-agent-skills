# Clip Transitions — Catalog + Tested Recipes

Transitions that make a clip feel "AI-edited" (smooth, professional): **not
the busiest transition, but the one that fits the moment** — smooth,
fast, and aligned with the beat/audio.

> **Top rule:** campaign and platform policy ALWAYS beats
> growth tactics. For Whop campaigns, transitions are VISUAL edits —
> allowed as long as: live audio is preserved, required on-screen text
> stays readable, and no extra watermark is added. Policy details:
> [`../../references/policies.md`](../../references/policies.md).
>
> Fact labels: `[tested]` = run/measured firsthand (4 Dec 2026,
> ffmpeg 8.1.2, synthetic `testsrc` 270x480 + `sine` 440 Hz input,
> unless stated otherwise); `[from-repo]` = old claim, not retested;
> `[needs-verification]` = not yet confirmable.

## Principles

1. **Transitions follow the beat, not random cuts.** Cuts land on
   the music beat / sentence end / punchline moment — not mid-word.
2. **Transitions are short.** 0,2–0,4 seconds. Over 0,5 seconds feels
   slow for Shorts/Reels.
3. **One style per video.** Pick 2–3 go-to transitions, use them consistently
   throughout the clip. Do not mix 8 styles at once.
4. **Transitions hide the cut, not show it off.** Viewers
   should feel the energy, not notice the effect.
5. **Sound joins the transition.** A short whoosh/SFX on each transition makes
   the effect feel 2x smoother (see §SFX).

## Density rules + "cut" vs "transition"

- **Max 1 transition per ±5 seconds; hard cut is the default.**
  Only 2–3 styles per video. If a transition feels "tacky" in review —
  drop it, replace it with a clean cut (hard cut). A well-timed hard cut
  always beats a misplaced transition.
- **"Cut every 1–2 seconds" ≠ "1 transition per ~5 seconds".**
  A *cut* is a picture change — high-retention clips do
  cut every 1–2 seconds (pattern interrupts: cuts, zooms,
  text, B-roll). A *transition* is the EFFECT bridging a cut
  (crossfade, whip pan, flash). Most cuts use a
  **hard cut** (no effect); only ~1 of 3–5 cuts gets a
  transition effect. Do not add effects to every cut — the video
  will feel cheap.

## Matrix: transition → emotion / content type → when prohibited

| Transition | Feel / emotion | Suits | PROHIBITED when |
|---|---|---|---|
| Zoom punch-in | Rising energy, focus on the moment | All clips (most used) | The moment needs calm / grief |
| Zoom punch-out | Breathing room, topic change | All clips | Mid-sentence |
| Whip pan / slide | Fast, dynamic | Fact listicles, podcasts, split-screen | Live audio that must be heard intact without gaps |
| Flash (white) | Impact, beat drop | Music/live, viral challenge clips | In tight succession (photosensitive / tacky risk); covering required campaign text |
| Dip to black | Emotional, pause | Mumford/Ella (live), sad/serious moments | Too often (the clip feels choppy) |
| Crossfade / dissolve | Smooth, flowing | Fact listicles, live, connected scenes | Cuts that need energy / punch |
| Speed ramp | Dramatic, cinematic | Sport, viral challenge clips, COD | Live audio (pitch/tempo changes) — except very short segments |
| Blur in/out | Modern, clean | All clips | Faces/subjects must stay sharp and readable |
| Shake (impact) | Hard impact | Gaming, "MATI!", goals, explosions | Duration >0,2 sec; calm clips; text being read |
| Glitch / RGB split | Energetic, Gen Z | Fact listicles, memes, funny moments | Serious / emotional content; campaigns demanding clean text |
| Circle open / iris | Classic, focus | Clip openers, reveals | Mid-clip (feels dated) |
| Spin | Playful | Between facts (sparingly — max 1x/clip) | More than 1x per clip |

**Do NOT use in Whop clips:** transitions that cover live audio,
cover required on-screen text, or add a watermark.
**Do NOT overuse:** spin + glitch + flash in one clip = tacky.

## Index (file split 12 Dec 2026)

- ffmpeg recipe catalog (zoom punch-in, whip pan, flash, speed ramp,
  shake, etc.): [`references/transitions-resep.md`](references/transitions-resep.md)
- SFX kit — synthesis + mixing (riser, whoosh, hit, pop, ducking):
  [`references/transitions-sfx.md`](references/transitions-sfx.md)

## Boundary with editing-advanced

This file = **transition catalog + recipes + SFX mixing**.
[`../editing-advanced/SKILL.md`](../editing-advanced/SKILL.md) =
**when to use each technique + emotion + combinations per video type**
(techniques a–p, 3D storytelling, decision matrix). Do not duplicate
recipes from there to here or vice versa — just link.

Advanced visual techniques (kinetic typography, pill captions, B-roll
takeover, graphic overlays, tilted 3D cards, cutout + illustrated
background, UI mockups, matchcut split screen, freeze frame, grow
effect, dynamic-position captions) live in `editing-advanced`.

**Caption position:** the "at least 350px above the frame bottom" figure in the old
version of this file HAS BEEN REMOVED — the single source of truth for caption position
is
[`../../references/caption-preset.md`](../../references/caption-preset.md)
(Shorts-only bottom edge y1500–1560; cross-post ≤1248).

## Remotion recipes

Remotion recipes (slide, punch-in spring, blur, flash, shake) moved
to a renderable example file:
[`examples/Transitions.tsx`](examples/Transitions.tsx)
(components `Transition`, `PunchIn`, `Shake`, `Flash` — complete with
imports; status `[from-repo]`, render not yet tested).

## Pre-render checklist

- [ ] Transitions placed on the beat / sentence end / punchline — not mid-word.
- [ ] Each transition 0,2–0,4 seconds (flash 0,1–0,15; dip to black 0,3).
- [ ] Max 1 transition per ~5 seconds; only 2–3 styles per video; hard cut as default.
- [ ] Live audio stays intact (Whop campaigns); SFX only at transition points, volume below live audio.
- [ ] Required on-screen text stays readable during transitions (Mumford/Ella).
- [ ] Verify frames at each transition (before, middle, after) — no black/broken frames or cut-off text.
- [ ] Verify A/V duration (speed ramp) and luma (flash/dip) per §1–§5.
- [ ] Check clipping after mixing (`volumedetect` max ≤ −1 dB).
- [ ] If a transition feels "tacky" in review — drop it, replace it with a clean cut (hard cut).
