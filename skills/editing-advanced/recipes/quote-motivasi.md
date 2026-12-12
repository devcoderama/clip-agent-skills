# Recipe: Quote / motivation — giant words + emotional grading

> Parent: [`../SKILL.md`](../SKILL.md). Style preset: `../styles/storytelling.yaml`.
> Example: 15-25 sec quote — one sentence, one emotion, one payoff.
> Series format: one quote = one episode (see fyp-strategy series playbook).
> Fact labels: `[tested]` = run/measured firsthand; `[from-repo]` = older
> claim, not retested; `[needs-verification]` = not yet confirmable.

## When to use

One standalone quote/sentence with a clear emotion (energized,
calm, angry, moved). If it needs long explanation, this is not the format —
use storytelling or listicle.

## Technique order

| Part | Technique | Notes |
|---|---|---|
| Hook (0-3 sec) | Kinetic typography, giant first word + dark grading | Start at the strongest word, not "Halo guys". |
| Middle | B-roll cutaway per phrase + dynamic captions | One phrase = one visual; change image per phrase. |
| Emotion | Per-segment color grading | Dark -> warm when the emotion shifts; DO NOT grade per word. |
| Payoff | Giant final keyword + grow + hit | Final word = what is remembered; give 0,5 sec silence after it. |
| Ending | Loop close to the opening frame | Final frame = same setup as the start (replay). |

Technique files: (a) `../references/teknik-a.md`, (c) `../references/teknik-c.md`,
(k) `../references/teknik-k.md`, (l) `../references/teknik-l.md`,
(m) `../references/teknik-m.md`, (o) `../references/teknik-o.md`,
(p) `../references/teknik-p.md`. SFX kit: `../sfx/README.md`.

## Beat sheet per second (20 sec example)

| Second | Visual | Audio / SFX | Technique |
|---|---|---|---|
| 0-2 | Giant word "GAGAL" (white, dark screen) | 0,5 sec silence, then soft narration | (a) |
| 2-5 | B-roll of a person walking alone (cold/blue grading) + caption "bukan akhir" | Narration; soft whoosh at the cut | (c)+(m)+(o) |
| 5-9 | Word "TAPI" in slanted script + sunrise B-roll | Soft 0,6 sec riser | (a)+(n) |
| 9-13 | Grading shifts cold -> warm; caption "AWAL YANG BARU" | Narration rises; swoosh at the grading shift | (m)+(o) |
| 13-17 | Final keyword "MULAI LAGI" grows in giant | Hit exactly on the final word | (a)+(k)+(p) |
| 17-20 | Silence + opening frame returns (loop close) + small quote-source pill | No SFX (deliberate dramatic pause) | (b) |

## Expected result

- One emotion, one remembered sentence — not 3 quotes in 1 video.
- The grading shift is FELT (cold -> warm), not just a filter.
- Loop close makes viewers replay without noticing.

## Pass criteria

- [ ] Rubric `../SKILL.md` §8.2 total ≥15 of 25.
- [ ] Final word fully readable within 0,5 seconds of appearing.
- [ ] Grading changes MAX 1x per video (emotion shift), not per word.
- [ ] SFX only at key moments (riser + hit); final dramatic pause WITHOUT SFX.
- [ ] Quote attribution correct (author name in final pill / description) — do not claim someone else's quote as your own.
- [ ] `pacing_report.py` on the shot list: pass (static shot max 3 sec — camera movement/zoom counts as change).
