# metrics-log.csv Column Definitions

> One row = one clip on one platform. Same clip on Shorts and Reels =
> two rows. Posting time in WIB. File:
> [`templates/metrics-log.csv`](../templates/metrics-log.csv).
>
> `last_verified: 2026-12-04`.

## 1. Identity + experiment-variable columns

| Column | Meaning | Values |
|---|---|---|
| `clip_id` | Unique clip ID | Free format, consistent (e.g. `CONTOH-001`; from import: video ID / platform Post ID) |
| `title` | Clip title | Generic in examples; never use a real title in the template |
| `platform` | Posting platform | `shorts` / `tiktok` / `reels` |
| `posted_at` / `post_time_wib` | Date (`YYYY-MM-DD`) / WIB posting time (`HH:MM`) | |
| `hook` | Hook text ≤3 seconds, short-coded | E.g. `pertanyaan`, `kejutan`, `angka` |
| `hook_variant` | **(new §5.7)** Hook variant tested | `A` / `B` / `C`, or short variant text. Change one variable per clip — never hook + time + duration at once |
| `duration_s` | Clip duration (seconds) | |
| `layout` | Clip layout | `v3-split` / `vertical-crop` / `split-dua` / `blur-bg` / other |
| `caption_preset` | Caption preset | `shorts-only` / `cross-post` (see [platform-specs.md](../../../references/platform-specs.md) §2.4) |
| `style_preset` | **(new §5.7)** Edit style/preset used | Free value, consistent — e.g. `standar`, `podcast-clean`, `gaming-hype`, `musik-perform`, `storytelling` (style names from `editing-advanced/styles/`) |
| `cut_count` | **(new §5.7)** Number of cuts in the clip | Integer (0 if one take, no cuts). For pacing vs completion correlation |
| `qa_score` | **(new §5.7)** QA gate score | Number 0–30 (`27/30` allowed — importer/script takes the numerator). Pass threshold ≥18 (clip-qa-gate) |

## 2. Metric columns (from platform analytics — copy exactly, never round)

| Column | Meaning |
|---|---|
| `views`, `avg_watch_s`, `retention_pct`, `completion_pct`, `shares`, `saves`, `follower_gain` | Numbers from platform analytics |
| `metric_age` | **(new §5.7)** Age of this row's metric snapshot: `24h` / `48h` / `7d`. Numbers in one row = ONE age — never mix ages in one comparison. Rubric-weight calibration uses only `7d` rows |

**Recording rule:** fill one row when the clip is posted (identity +
variables + `qa_result`); return at **24 hours, 48 hours, and 7 days**
to fill metrics. If analytics lacks a metric, leave the column empty
and give the reason in `notes` — never enter 0, never guess
`[needs-verification]` (per-platform metric availability not fully mapped).

**Numbers recorded in `notes` (script-read format):**

- **Source-moment rubric scores** (from `moments.json`, for calibration):
  `skor-hook:16, skor-emosi:14, skor-mandiri:12, skor-payoff:12,
  skor-kutip:7, skor-visual:8, skor-risiko:10` — the seven
  youtube-clipping rubric criteria (ranges: hook 0–20, emosi 0–20, mandiri
  0–15, payoff 0–15, kutip 0–10, visual 0–10, risiko 0–10).
  `analyze_metrics.py` reads these tokens for calibration proposals.
- **Metric age** (if `metric_age` empty, e.g. old rows): write
  `metrik 7 hari` / `metrik 48 jam` in notes — but calibration counts
  only `metric_age = 7d`, so fill the column when possible.

## 3. QA + Whop columns

| Column | Meaning |
|---|---|
| `qa_result` | `PASS` / `FAIL:<alasan>` (e.g. `FAIL:caption-keluar-safe-zone`). QA-failed clips still get a row — metrics left empty |
| `notes` | Free notes (reason metrics are empty, fix after FAIL, rubric scores — see §2) |
| `campaign`, `submission_id`, `payout_estimate_usd`, `payout_actual_usd` | Refer to the Whop tracker (see SKILL.md §6). An estimate is NOT a payment promise |

## 4. Privacy

Never write emails, account names, or real channel names in metrics-log
or reviews. Example data must be generic/fictional and labeled CONTOH.
