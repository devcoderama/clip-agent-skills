# Automatic Weekly Report, Winners & Calibration

> How `--weekly-report`, `--winners`, and `--compare` work in
> [`scripts/analyze_metrics.py`](../scripts/analyze_metrics.py), plus the rules
> for when a calibration proposal may be written.
>
> `last_verified: 2026-12-04`.

## 1. One-command weekly report

```bash
python3 scripts/analyze_metrics.py templates/metrics-log.csv \
  --weekly-report review-2026-12-07.md --period "2026-12-01 s.d. 2026-12-07"
```

The report contains: best/worst clips, an automatic decision table per
variable (hook, time, duration, layout, platform, preset, style, hook variant,
cut count, QA score), QA failure patterns, winners, and calibration status.
**Automatic decisions are NOT final decisions** — read each clip's context
(SKILL.md §5), then copy approved items into `templates/weekly-review.md`.
Do not overwrite last week's review.

## 2. Statistics used (and why median)

- **Median + IQR** are reported beside the mean for each group.
  The median resists a single extreme clip better than the mean; IQR
  (interquartile range) shows how varied results are within
  the group — wide IQR = conclusion not yet solid even if the median is good.
- **"Repeat / stop / test" suggestions** use the median combined score
  `(retention + completion) / 2` vs the overall median, threshold **±5 points**
  (repo working threshold, not an official platform threshold) and **n >= 3** per
  group. Below n = 3: only "test".
- **Outliers** are detected via the 1,5x IQR fence on the combined score (only when
  total n >= 5). Check an outlier's technical/data cause first before
  using it as pattern evidence — one extreme clip is not a pattern.

## 3. Variant test — `--compare A B --by <variabel>`

```bash
python3 scripts/analyze_metrics.py metrics-log.csv --compare A B --by hook_variant
python3 scripts/analyze_metrics.py metrics-log.csv --compare 07:00 19:00 --by post_time_wib
```

Test used: **Mann-Whitney U** (non-parametric, two-sided,
normal approximation + ties correction) on the combined score. This is a SIMPLE TEST,
not causal proof: it does not separate mixed variables (good hook
+ good time in one clip still cannot be attributed), and p is only
somewhat stable at **n >= 5 per variant** (below that the script writes an
explicit warning).

Repo verdicts:

| Condition | Verdict |
|---|---|
| Any n < 3 | `belum cukup data` |
| \|median difference\| >= 5 AND p < 0,05 AND n >= 5 per variant | `beda konsisten` |
| \|median difference\| >= 5 but p >= 0,05 or n < 5 | `beda terlihat tapi belum meyakinkan` |
| \|median difference\| < 5 | `tidak ada beda yang jelas` |

## 4. Winners → `winners.md`

```bash
python3 scripts/analyze_metrics.py templates/metrics-log.csv \
  --winners ../fyp-strategy/references/winners.md
```

**Winner definition:** a published clip with combined score **>= median + 5**
AND retention **>= median retention** (own channel median — not a
universal threshold; platforms publish no threshold, see
docs/RESEARCH-2026-12.md §2.4). Requires total **n >= 3 published clips**;
before that the file contains "belum ada pemenang — n = …".

The `winners.md` file is written AUTOMATICALLY by the script (do not edit manually —
rerun the script). Contents: winner list + patterns recurring among
them (hook, duration, style, time, layout, variant) + calibration
status. Winners are a MEASURED pattern, not an FYP/viral promise.

If metric age (`metric_age`) in the data is not uniform, the script writes
that warning in the file — winners are preliminary until all clips
reach 7 days.

## 5. Rubric weight calibration — when a proposal may be written

Requirements (from `youtube-clipping/references/calibration.md` §2 — obeyed
here, not re-memorized):

1. **>= 5 clips** with all seven rubric scores complete in `notes`
   (`skor-hook:…` etc., see [metrics-columns.md](metrics-columns.md) §2)
   AND `metric_age = 7d` AND retention + completion filled.
2. Those clips from **>= 2 platforms**; if only 1 platform, the proposal
   applies only to that platform (written explicitly in the status).
3. Compared clips are alike (same content type/campaign, or
   differences recorded).

**How the proposal is calculated:** clips split into upper group (score >= median) vs
lower. A criterion is proposed **up** when the upper group's mean exceeds the
lower by **>= 20% of that criterion's score range**, **down** when the reverse.
The **copyright-risk criterion is never proposed down** — if
the calculation points that way, the script writes "TIDAK DIUSULKAN" + the reason.

**Before requirements are met**, the script writes in the console, weekly report,
and winners.md: **"belum memenuhi syarat, n = …"** — not a fake proposal.
A passing proposal stays **PROPOSAL — not yet applied**; rubric changes
are decided and made in the `youtube-clipping` skill, not here.
