# Recipe: Before-after tutorial — tilted card + result reveal

> Parent: [`../SKILL.md`](../SKILL.md). Style preset: `../styles/storytelling.yaml`
> (slow pacing, minimal text) + card (f) from `podcast-clean` if needed.
> Example: editing / cooking / DIY tutorial 30-45 sec — "sebelum" bad, "sesudah" good.
> Fact labels: `[tested]` = run/measured ourselves; `[from-repo]` = old claim,
> not re-tested; `[needs-verification]` = not yet confirmable.

## When to use

A tutorial whose result CAN be seen (clear visual before-after). If
the result is abstract (e.g. "lebih produktif"), do not use this recipe —
use a listicle or problem → solution storytelling.

## Technique order

| Part | Technique | Notes |
|---|---|---|
| Hook (0-3 sec) | Tilted 3D card "SEBELUM" + big label | Slightly tilted card (rotateY -10°), clean plain background. |
| Problem | Cutout + illustrated background (theme change) | Narration moves place/theme = change the background. |
| Process | B-roll cutaway per step + dynamic captions | One shot per step; move captions if they cover hands/tools. |
| Reveal | Grow effect on final result + UI mockup | Object scales in ~1 sec; phone/YouTube mockup if the result is content. |
| Comparison | Matchcut split / SEBELUM vs SESUDAH cards | Two cards side by side; do NOT use split if the motion does not align (use a whip pan / hard cut). |
| CTA | Pill "COBAIN SENDIRI" + result UI mockup | One CTA only, 2-3 sec. |

Technique files: (f) `../references/teknik-f.md`, (g) `../references/teknik-g.md`,
(h) `../references/teknik-h.md`, (i) `../references/teknik-i.md`,
(k) `../references/teknik-k.md`, (l) `../references/teknik-l.md`.
SFX kit: `../sfx/README.md`.

## Beat sheet per second (40 sec example)

| Second | Visual | Audio / SFX | Technique |
|---|---|---|---|
| 0-3 | Tilted card "SEBELUM" (bad result) + big label | Narration: "Ini hasil pertamaku…" + whoosh in | (f)+(o) |
| 3-6 | Tilted card "SESUDAH" (good result) side by side | Pop as the second card appears | (f)+(p) |
| 6-8 | Giant words "BEDANYA 1 LANGKAH" | Hit on the last word | (a)+(p) |
| 8-14 | Step 1: B-roll of hands/tools + step caption | Step 1 narration; whoosh on each cut | (c)+(l)+(o) |
| 14-20 | Step 2: cutout + new illustrated background | Small riser before the main trick | (g)+(n) |
| 20-26 | Step 3 (main trick): zoom punch-in + pill "KUNCINYA INI" | Pop as the pill appears | (a)+(b)+(p) |
| 26-32 | REVEAL: grow effect, final result scales into the clean plate | Ding + sequential hit (one moment = one SFX — pick the ding ONLY if unsure) | (k)+(p) |
| 32-36 | Split SEBELUM vs SESUDAH (matchcut, aligned motion) | Whoosh at the split boundary | (i)+(o) |
| 36-40 | Final-result UI mockup on a phone + pill "COBAIN SENDIRI" | Pop; CTA narration | (h)+(b) |

## Expected result

- Viewers see the before-after difference CLEARLY in the first 6 seconds.
- The main trick (step 3) feels like a "secret" (pill + zoom + pop).
- The final-result reveal is the memorable moment (grow + ding).

## Pass criteria

- [ ] Rubric `../SKILL.md` §8.2 total ≥15 of 25.
- [ ] Tilted card ≤20°, card content not cropped, soft shadow visible.
- [ ] Grow effect 0,5-2 sec (not too fast/slow); object blends into the clean plate.
- [ ] Captions inside the preset (measure from a rendered frame).
- [ ] One moment = one SFX; max_volume < 0 dB.
- [ ] `pacing_report.py` on the shot list: pass.
