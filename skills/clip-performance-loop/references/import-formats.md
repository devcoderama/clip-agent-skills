# Data Import — Export Formats per Platform

> Procedure for importing metrics-log from local export files. Script:
> [`scripts/import_metrics.py`](../scripts/import_metrics.py) (stdlib only).
>
> **Hard rule:** import ONLY from local export files the account owner
> downloaded themselves. The script does NOT call any API and NEVER reads /
> stores credentials (API key / token / OAuth). If direct API access is ever
> needed (YouTube Analytics API), credentials stay with the account owner
> and NEVER enter the repo — see §5.
>
> `last_verified: 2026-12-04`.

## 0. Principles

1. **One row = one clip on one platform.** The same clip airing on Shorts and
   Reels = two rows (different platforms).
2. **One metric-age snapshot per import.** Export numbers are a snapshot at a
   given age — record it in `--age` (`24h` / `48h` / `7d`, default `48h`).
   The `metric_age` + `notes` columns record it. Do not mix metric ages in
   one comparison.
3. **Columns absent from the export stay EMPTY** (hook, layout, preset, hook
   variant, cut count, QA score, campaign). Fill manually from production
   notes — do not fill 0, do not guess.
4. **Export formats CHANGE without notice.** The importer uses column aliases
   + auto-detection and FAILS with a clear message if headers are not
   recognized. If that happens: open the export file, read the actual
   headers, fix the aliases in `import_metrics.py`, re-test — do not guess
   the mapping.

## 1. YouTube Studio — `youtube-studio`

**Download path:** YouTube Studio → Analytics → Advanced Mode → pick date
range + metrics → download button → CSV (or Google Sheets). The download is
a ZIP containing `Chart data.csv`, `Table data.csv`, `Totals.csv` — import
**`Table data.csv`**.

**Columns the importer uses** (other columns in the file are ignored):

| Export column | -> metrics-log | Notes |
|---|---|---|
| `Content` | `clip_id` | YouTube video ID |
| `Video title` | `title` | |
| `Video publish time` | `posted_at` | Date only; post time is NOT in the export — fill `post_time_wib` manually |
| `Duration` | `duration_s` | Seconds |
| `Views` | `views` | |
| `Average view duration` | `avg_watch_s` | Written as clock `M:SS` / `H:MM:SS` in the export — importer parses to seconds |
| `Average percentage viewed (%)` | `retention_pct` | Average % of duration watched |
| `Shares` | `shares` | |
| `Subscribers` | `follower_gain` | Net subscribers (gained − lost) over the export date range |

**NOT available in this export:** `completion_pct` (% who watch to the end —
NOT the same as average % viewed; do not compute it from
`avg_watch_s / duration_s`), `saves`, `hook`, `layout`, `preset`, `varian`,
`cut`, `skor QA`. Left empty.

**Traps the importer handles:** first `Total` row skipped; export capped at
**500 videos** per report (no warning from YouTube — if the channel has
>500 videos, export per date range); metrics only final after **48–72 hours**
(last 2–3 days of data not yet final).

**Verification status:** columns above are backed by 3 independent public
sources (freecodecamp, thinkermetrics, exploremydata — all describing the
same `Table data.csv` columns). NOT from an own-account export, so **check
the first real file's headers** before fully trusting this mapping. If a
column mismatches, the importer fails listing the headers it found.

## 2. YouTube Analytics API — `youtube-analytics-api`

**Path:** the account owner runs their own Analytics API query (dimension
`video`; metrics `views`, `averageViewDuration`, `averagePercentageViewed`,
`shares`, `subscribersGained`) and saves the result as CSV. **The repo
script does NOT call the API** — it only reads that local CSV file.

**Columns used:** `video` / `videoId` -> `clip_id`; `views`;
`averageViewDuration` (seconds) -> `avg_watch_s`; `averagePercentageViewed`
-> `retention_pct`; `shares`; `subscribersGained` -> `follower_gain`;
`Video title` / `Video publish time` / `Duration` if present in the file.

**Verification status:** dimension/metric names are the OFFICIAL YouTube
Analytics API names (Google for Developers documentation). `completion_pct`
is still unavailable via these metrics — left empty.

## 3. TikTok Studio — `tiktok-studio`

**Download path:** TikTok.com (desktop) → profile icon → TikTok Studio →
Analytics → set date range → **Export Data** → CSV. Desktop only; the phone
app gives no CSV. Rolling **60-day** data window — a missed export cannot
be retrieved later.

**Columns the importer uses** (aliases tolerated because header names vary
by region):

| Export column (aliases) | -> metrics-log |
|---|---|
| `Video title` / `Video name` / `Video caption` | `title` |
| `Video post time` / `Posted date` / `Date` | `posted_at` + `post_time_wib` |
| `Video duration` / `Duration` | `duration_s` |
| `Views` / `Video views` | `views` |
| `Average watch duration` / `Average time watched` | `avg_watch_s` (seconds) |
| `Watched full video rate` | `completion_pct` |
| `Shares` | `shares` |
| `Favorites` / `Saves` | `saves` |
| `New followers` | `follower_gain` |
| `Video ID` | `clip_id` (if absent, importer creates a temporary `TI-<n>` + warning — fill the real ID manually) |

**NOT available:** `retention_pct` (TikTok gives no retention % in the
export; only average duration + watched-full rate). **Per-second retention
curve is NOT in the TikTok export** — see
[retention-curve.md](retention-curve.md).

**Verification status:** path + file contents backed by 3 independent public
sources; **exact header names `[needs-verification]`** (sources note
`Video title` vs `Video name` across exports and regions). If a real file's
headers differ, the importer reports unknown columns — add the alias, do
not guess.

## 4. Instagram / Meta Business Suite — `instagram-business-suite`

**Download path:** business.facebook.com (desktop) → pick the Instagram
account → Insights → Content → filter Instagram → set date range → Export →
CSV. Content file = one row per Reel/post.

**Columns the importer uses:**

| Export column (aliases) | -> metrics-log |
|---|---|
| `Description` | `title` (Reel caption) |
| `Publication time` / `Publish time` | `posted_at` + `post_time_wib` |
| `Duration` | `duration_s` |
| `Views` | `views` |
| `Shares` | `shares` |
| `Saves` | `saves` |
| `Followers gained` | `follower_gain` |
| `Post ID` / `Permalink` | `clip_id` (if absent, temporary `IG-<n>`) |

`Reach` (if present in the file) is recorded in `notes` as `reach:<n>` — not
a metrics-log column.

**NOT available:** `avg_watch_s`, `retention_pct`, `completion_pct` (not in
the Business Suite content export; average Reels watch duration only via
the Instagram Graph API — that path is `[needs-verification]`, not yet
tested in this repo). Left empty.

**Traps the importer handles:** file encoding can be **UTF-16** (tried
automatically after utf-8-sig); dates/times use several formats (tried in
order, see `parse_datetime`).

**Verification status:** path + columns backed by 2 independent public
sources (instapipe, gainsty). **Exact header names `[needs-verification]`**
— check the first real file.

## 5. What the importer does NOT do (deliberately)

- **No API calls.** YouTube Analytics API / TikTok Display API / Instagram
  Graph API need owner credentials (OAuth). If ever needed, build a separate
  script reading the token from the owner's environment (NOT from the repo,
  NOT from chat) — outside this upgrade's scope (decision D5 in
  UPGRADE-PLAN.md: start from manual CSV exports).
- **No data sent anywhere.** All processing is local.
- **No metric guessing.** Absent column = empty.

## 6. Commands

```bash
# Auto-detect format, print result to stdout (check before writing)
python3 scripts/import_metrics.py ekspor.csv --age 48h

# Write to a new file / append to metrics-log (duplicate clip_id+platform skipped)
python3 scripts/import_metrics.py ekspor.csv --format youtube-studio --age 7d --out metrics-baru.csv
python3 scripts/import_metrics.py ekspor.csv --format tiktok-studio --age 48h --append templates/metrics-log.csv

# Example file (SYNTHETIC, fictional numbers) for practice — see templates/examples/README.md
python3 scripts/import_metrics.py templates/examples/youtube-studio-table-data-contoh.csv --format youtube-studio --age 48h
```
