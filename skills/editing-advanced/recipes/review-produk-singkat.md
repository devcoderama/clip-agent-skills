# Recipe: Short product review — problem hook + demo + verdict

> Parent: [`../SKILL.md`](../SKILL.md). Style preset: `../styles/podcast-clean.yaml`
> (keywords + pills) + card (f) for price.
> Example: a 30-40 s review — one product, one problem solved,
> one honest verdict. Not an ad: name a downside too.
> Fact labels: `[tested]` = run/measured first-hand; `[from-repo]` = older
> claim, not retested; `[needs-verification]` = not yet confirmable.
>
> Note: quoted on-screen/narration texts are audience-facing examples and
> stay verbatim in Indonesian.

## When to use

Products that can be DEMOED on camera in <40 s. If a product needs
>1 minute of explanation, make a series (one episode = one feature), not one
long clip.

## Technique sequence

| Part | Technique | Notes |
|---|---|---|
| Hook (0-3 s) | Kinetic typography of the problem ("MAHAL?") + product in hand | Problem first, product second — not the reverse. |
| Demo | B-roll cutaway per feature + price/feature caption pill | One feature = one shot; pills for numbers (price, size, battery). |
| Detail | Freeze frame + arrow to a small detail | Detail invisible while moving (port, stitching, texture). |
| Verdict | Tilted 3D score card + giant verdict word | Honest score (e.g. 8/10) + ONE downside named. |
| CTA | Pill "LINK DI BIO" / "KOMEN BUAT PART 2" | One CTA only. |

Technique files: (a) `../references/teknik-a.md`, (b) `../references/teknik-b.md`,
(c) `../references/teknik-c.md`, (f) `../references/teknik-f.md`,
(j) `../references/teknik-j.md`, (l) `../references/teknik-l.md`,
(o) `../references/teknik-o.md`, (p) `../references/teknik-p.md`.
SFX kit: `../sfx/README.md`.

## Beat sheet by second (35 s example)

| Second | Visual | Audio / SFX | Technique |
|---|---|---|---|
| 0-3 | Giant word "MAHAL?" + product in hand, punch-in zoom | Narration: "Rp500 ribu buat ini?" + hit | (a)+(p) |
| 3-6 | Pill "Rp499.000" + tilted product card | Pop as the pill appears | (b)+(f)+(p) |
| 6-12 | Feature 1 demo: B-roll of hands using the product + dynamic caption | Feature 1 narration; whoosh per cut | (c)+(l)+(o) |
| 12-18 | Feature 2 demo: close-up B-roll + pill "BATERAI 40 JAM" | Pop as the number appears | (c)+(b)+(p) |
| 18-22 | FREEZE on a small detail (port/stitching) + arrow + circle | Hit on the frozen frame; narration explains the detail | (j)+(p) |
| 22-27 | Downside: giant word "TAPI…" + B-roll of the problem | Soft error sting ("pity" emotion) | (a)+(p) |
| 27-32 | Verdict: tilted score card "8/10" + word "WORTH IT" | Ding as the score appears | (f)+(a)+(p) |
| 32-35 | Pill "LINK DI BIO" + product in hand (loop to the opening frame) | Pop; CTA narration | (b) |

## Expected result

- Viewers learn the price + 2 features + 1 downside + verdict in 35 seconds.
- The verdict feels honest because the downside is named (not an ad).
- The detail freeze gives a reason to rewatch ("oh, itu port-nya").

## Pass criteria

- [ ] `../SKILL.md` §8.2 rubric total ≥15 of 25.
- [ ] Price/feature in the pill readable within 0,5 seconds; does not cover the product.
- [ ] Verdict names ONE real downside (not "kekurangannya tidak ada").
- [ ] If there is an affiliate link / sponsor: disclosed in the video + description (platform policy).
- [ ] SFX at every transition + matched SFX on numbers/verdict; max_volume < 0 dB.
- [ ] `pacing_report.py` on the shot list: passes.
