# Retention Curve — Import + Drop-off → Edit Suggestions

> Script: [`scripts/retention_curve.py`](../scripts/retention_curve.py)
> (stdlib only). Input: a local CSV file; no API, no credentials.
>
> `last_verified: 2026-12-04`.

## 1. What can (and cannot) be imported

| Platform | Per-second curve available? | Route |
|---|---|---|
| YouTube (Shorts) | **Yes** — 100 points (`elapsedVideoTimeRatio` 0,01–1,0) | YouTube Analytics API (`elapsedVideoTimeRatio` dimension, `audienceWatchRatio` + `relativeRetentionPerformance` metrics) — the user saves the query result as CSV; the script only reads that file |
| TikTok | **No** `[needs-verification]` | TikTok Studio exports give only average watch duration + "watched full video rate" — no per-second curve |
| Instagram | **No** `[needs-verification]` | Business Suite exports give no curve; the Graph API also provides no 100-point curve like YouTube |

**Never fabricate a curve** for TikTok/IG from aggregate numbers. For
those platforms, diagnosis uses the aggregate metrics in metrics-log only
(retention %, completion %, avg watch).

## 2. Accepted input shapes

**A. Generic per-second** — `second` + `retention_pct` columns (or
`audience_pct`). One row per second (or per second bucket). Used when the
curve is copied manually from a Studio graph or another tool.

**B. YouTube Analytics API** — `elapsedVideoTimeRatio`,
`audienceWatchRatio` columns, optional `relativeRetentionPerformance`. `--duration SECONDS`
(clip duration) is REQUIRED because the ratio must be multiplied by duration to
become seconds. `audienceWatchRatio` can be **>1** — normal on Shorts
(viewers replay / loop); the importer converts it to percent as-is,
never cap it at 100. `relativeRetentionPerformance` 0–1
(0,5 = median of similar videos; >0,5 = above median).

Example files (SYNTHETIC): `templates/examples/retention-seconds-contoh.csv`
and `templates/examples/youtube-analytics-retention-contoh.csv`.

## 3. Reading the results

The script computes from differences between consecutive points (percentage points):

| Measure | Meaning |
|---|---|
| **Hook drop (0–3 s)** | Initial retention vs the point at/nearest 3 seconds. A drop ≥5 points = problem hook (repo working threshold, not an official one — platforms publish no threshold) |
| **Biggest drop-offs** | The 3 largest point-to-point drops (≥ `--min-drop`, default 5 points). Mapped to clip seconds |
| **Bump** | A rise ≥3 points between points — that part was likely rewatched; a "winner" candidate |
| **Crossing 50% / 30%** | First second retention falls below 50% / 30% of initial retention |
| **Relative retention** | (Shape B only) median `relativeRetentionPerformance` vs similar videos |

**A curve explains WHEN viewers leave, not WHY.** Every edit suggestion
is a hypothesis to check manually at that second — not a diagnosis:

| Finding | Edit suggestion (check manually at that second) |
|---|---|
| Hook drop ≥5 points at 0–3 s | "Hook failed at seconds 0–3" — check whether the first 3 seconds hold the strongest visual/claim; test another hook variant (`score_hook.py`) before blaming the content |
| Big drop-off mid-clip | Check that second: dead air? Abrupt topic change? Caption gone / static visual? If dead air: cut it (`remove_deadair.py`). If the topic changes: trim the transition or move the payoff earlier |
| Drop-off at clip end | Normal if the payoff already passed; check whether the ending gives a reason to rewatch (loop close) |
| Bump (rise) | Note what happens at that second as a "winner" candidate — a pattern worth repeating |
| No drop-off ≥ threshold | Flat curve — if views are still low, the problem may be distribution/title, not clip content |

## 4. Honest limits

- A curve from a video with very few views is unstable — the script
  prints n points + range, and warns when points < 5.
- One curve = one clip. Never change strategy from one curve; wait for
  the same pattern in ≥3 clips.
- Initial 100% retention is the curve's first point (not "all viewers") —
  read drops RELATIVE to the starting point, not as absolute numbers.

## 5. Commands

```bash
python3 scripts/retention_curve.py kurva.csv --duration 45 --clip-id CONTOH-001
python3 scripts/retention_curve.py kurva-api.csv --duration 45 --clip-id CONTOH-001 --out retention-report.md
python3 scripts/retention_curve.py kurva.csv --duration 45 --json
python3 scripts/retention_curve.py kurva.csv --duration 45 --min-drop 8
```
