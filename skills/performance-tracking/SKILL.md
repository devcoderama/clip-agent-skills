---
name: performance-tracking
description: "Track posted-clip performance at 48 hours and 7 days — views, approval status, rejection reason — on the clip-performance-loop metrics schema, then write a weekly summary of which hook/layout/campaign was approved most and got the most views with 3 suggested changes. Use after every post, at the 48h/7d check points, and for the weekly review."
version: 0.1.0
last_verified: 2026-12-12
---
> Language: see [CONVENTIONS.md](../../CONVENTIONS.md).

# Performance Tracking — 48h / 7d Log + Weekly Summary

> Fact labels: `[tested]` = run/measured ourselves; `[from-repo]` =
> old claim, not re-tested; `[needs-verification]` = not yet
> confirmable. Nothing here guarantees FYP/viral; decisions come
> from measured data with stated sample sizes.

## When to use

- Step 6 (performance log) of the agent protocol in
  `CONVENTIONS.md` (verified 2026-12-12): after posting, record at
  **48 hours** and **7 days**; summarize weekly.
- Relation to
  [`../clip-performance-loop/SKILL.md`](../clip-performance-loop/SKILL.md):
  that skill owns the schema, analysis scripts, and decision rules.
  This skill is the lightweight per-clip log + weekly summary the
  protocol requires. **Do not invent a rival schema** — write into
  the existing template and let clip-performance-loop analyze it.

## Schema (existing — do not fork)

Log file: `skills/clip-performance-loop/templates/metrics-log.csv`
(one row per clip per platform; same clip on Shorts + Reels = two
rows). Header verified 2026-12-12:

```text
clip_id,title,platform,posted_at,post_time_wib,hook,duration_s,layout,caption_preset,views,avg_watch_s,retention_pct,completion_pct,shares,saves,follower_gain,qa_result,notes,campaign,submission_id,payout_estimate_usd,payout_actual_usd,style_preset,hook_variant,cut_count,qa_score,metric_age
```

Protocol fields map onto it (verified 2026-12-12):

| Protocol field | Column(s) |
|---|---|
| Date posted | `posted_at` + `post_time_wib` (WIB) |
| Campaign | `campaign` (+ `submission_id` when submitted) |
| Channel | record in `notes` (no dedicated column; never write real account names in committed examples) |
| URL | `notes`, or the campaign tracker (`submission-tracker.csv` has `url`) |
| Hook type | `hook` (+ `hook_variant`) |
| Layout | `layout` (+ `style_preset`, `caption_preset`) |
| Views 48h / 7d | `views` with `metric_age` = `48h`, then update at `7d` |
| Approval status | `notes` (e.g. `approval: approved/pending/rejected`) until payout columns apply |
| Rejection reason | `notes` verbatim from the platform/campaign; QA failures use `qa_result` = `FAIL:<short reason>` |

Column definitions:
[`../clip-performance-loop/references/metrics-columns.md`](../clip-performance-loop/references/metrics-columns.md).

## Steps

### 1. At posting time

Add the row immediately: identity + experiment variables
(`hook`, `layout`, `duration_s`, `caption_preset`, `qa_result`
from [`../qa-checklist/SKILL.md`](../qa-checklist/SKILL.md)).
Update `state.json` with the posted URL + submit status
(protocol step 2, verified 2026-12-12).

### 2. At 48 hours (first verdict point)

Fill `views`, `avg_watch_s`, `retention_pct`, `completion_pct`,
`shares`, `saves`, `follower_gain`, set `metric_age` = `48h`,
record approval status + rejection reason if decided. Rules
(verified 2026-12-12, from clip-performance-loop §4.1):

- Verdict at 48 hours, not 24 — Shorts distribution testing runs
  in 24–72-hour waves and public counts lag `[from-repo]`.
- Compare against the channel's own median, not absolute numbers;
  no official good viewed/APV threshold exists.
- Metric not shown by analytics: leave blank + say why in `notes`.
  Never enter 0, never guess.
- Stuck clip: record Studio `Shown in feed` + `How many chose to
  view` in `notes` (low shown = distribution problem; shown OK,
  chose-to-view low = hook problem).

### 3. At 7 days

Update the same row's metrics, set `metric_age` = `7d`, finalize
approval status + rejection reason, fill `payout_actual_usd` when
payout lands. Late surges are normal; do not decide "stop" from
the 48-hour number alone (verified 2026-12-12).

### 4. Weekly summary

Run the existing analysis first `[from-repo]` (script in
clip-performance-loop; stdlib only):

```bash
python3 skills/clip-performance-loop/scripts/analyze_metrics.py \
  skills/clip-performance-loop/templates/metrics-log.csv
```

Then write the summary (template:
`skills/clip-performance-loop/templates/weekly-review.md`):

```text
Weekly summary — YYYY-MM-DD
Clips logged: N (48h complete: N, 7d complete: N)
Most approved: hook ___ (a/b), layout ___ (a/b), campaign ___ (a/b)
Most views: hook ___ (median ___), layout ___ (median ___),
  campaign ___ (median ___)
Rejections: N — reasons: ___
QA failures: N — pattern: ___
3 suggested changes:
1. ___ (evidence: n=___, median ___)
2. ___ (evidence: n=___)
3. ___ (evidence: n=___)
Uncertainties: ___
```

Decision rules (verified 2026-12-12): minimum sample 3 clips per
group before concluding; groups under 3 are "thin data — do not
decide"; every conclusion states n; one viral clip is not a
pattern. Full procedure: clip-performance-loop §4.5 + §5.

## Example output

```text
Weekly summary — 2026-12-12 (CONTOH — fictional numbers)
Clips logged: 10 (48h complete: 10, 7d complete: 4)
Most approved: hook pertanyaan (4/5), layout vertical-crop (6/7),
  campaign CONTOH-Campaign (5/6)
Most views: hook pertanyaan (median 8.200), layout vertical-crop
  (median 6.400), campaign CONTOH-Campaign (median 7.100)
Rejections: 1 — reasons: mandatory text missing
QA failures: 2 — pattern: FAIL:caption-keluar-safe-zone x2
3 suggested changes:
1. Default hook pertanyaan for this campaign (evidence: n=5)
2. Check caption preset before render (evidence: 2 QA failures)
3. Test 12:00 WIB posting time, 3 clips (evidence: n=2 so far)
Uncertainties: 7d numbers incomplete for 6 clips
```

## Common mistakes

- **Rival CSV schema.** A second `performance.csv` with different
  columns breaks `analyze_metrics.py`. Use `metrics-log.csv`.
- **Verdict at 24 hours.** Flat at 24h is not a failure; first
  verdict is 48h vs own-channel median.
- **Views without approval status.** Paid campaigns pay on
  approved views; log approval + rejection reason every time.
- **0 for missing metrics.** Blank + reason in `notes`; 0 poisons
  medians.
- **Merged platforms in one row.** One clip, one platform, one row.
- **Weekly summary without n.** Every claim states its sample size;
  suggestions without evidence are opinions.
- **Real account names in committed logs.** Examples stay generic
  and labeled CONTOH.

## References

- Agent protocol: [`../../CONVENTIONS.md`](../../CONVENTIONS.md)
- Schema, analysis, decision rules:
  [`../clip-performance-loop/SKILL.md`](../clip-performance-loop/SKILL.md)
- Metrics template:
  [`../clip-performance-loop/templates/metrics-log.csv`](../clip-performance-loop/templates/metrics-log.csv)
- Weekly review template:
  [`../clip-performance-loop/templates/weekly-review.md`](../clip-performance-loop/templates/weekly-review.md)
- QA checklist feeding `qa_result`:
  [`../qa-checklist/SKILL.md`](../qa-checklist/SKILL.md)
