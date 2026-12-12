# Winners — Best-Performing Clip Patterns

> This file is written AUTOMATICALLY by
> `clip-performance-loop/scripts/analyze_metrics.py --winners` from
> `templates/metrics-log.csv` once real data exists. **The content below
> is the INITIAL STATUS (4 Dec 2026), not an analysis result** — don't
> read it as a pattern. A winner here is a pattern MEASURED better than
> the channel's own median, NOT a promise of FYP/viral (see
> `references/policies.md` §6).

- Data source: `skills/clip-performance-loop/templates/metrics-log.csv`
- Real clips counted: **0** (the template only contains fictional
  EXAMPLE rows)
- Status: **no data yet** — no winners yet.

## Winners

No winners yet — no data meets the requirements (needs >= 3 real
published clips; winner = combined score >= median + 5 and retention >=
the channel's own median retention).

## Patterns recurring among winners

No patterns yet — no winners yet.

## How winners are determined (once data exists)

1. Run:
   `python3 skills/clip-performance-loop/scripts/analyze_metrics.py templates/metrics-log.csv --winners skills/fyp-strategy/references/winners.md`
2. The script overwrites this file with: the winner list (hook, hook
   variant, duration, layout, style, posting time, retention,
   completion, score) + the patterns recurring among them.
3. If metric age (`metric_age`) in the data is not uniform, the script
   writes that warning — winners are preliminary until all clips reach
   7 days.
4. Don't edit this file manually — rerun the script.

## Proposed rubric weights (youtube-clipping calibration)

Status: **requirements not met, n = 0** clips (needs >= 5 clips with a
complete rubric score + 7-day metrics + >= 2 platforms — see
`skills/youtube-clipping/references/calibration.md` §2).

No proposal yet: the sample does not meet the requirements. A proposal
that passes later stays **PROPOSAL — not yet applied**; rubric changes
are decided and made in the `youtube-clipping` skill, not here.
Copyright-risk criteria are never proposed for lowering.
