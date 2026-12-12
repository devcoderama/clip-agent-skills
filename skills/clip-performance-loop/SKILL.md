---
name: clip-performance-loop
description: "Learn from clip performance data — record metrics per clip and per experiment variable (hook, duration, posting time, layout, caption), review weekly, and decide do again / stop / test. Use after clips air (triggers: metrics, retention, weekly review, Whop payout, moment rubric) and before picking the next moment."
version: 0.3.1
last_verified: 2026-12-11
---

# Clip Performance Loop — Learn from Data

> Language: see [CONVENTIONS.md](../../CONVENTIONS.md).
>
> **Growth honesty:** no technique guarantees FYP/viral. Algorithms are not public. This skill only makes decisions from data you measured yourself — not guesses, not feelings. Full rules: see [policies.md](../../references/policies.md) §6.
>
> **Fact labels:** `[tested]` = run/measured first-hand; `[from-repo]` = older claim, not retested; `[needs-verification]` = not yet confirmable, needs more data/testing.
>
> Note: decision/status strings the scripts emit (e.g. `lakukan lagi / hentikan / uji`, `belum cukup data`, `data tipis`, `belum ada pemenang`) and logged values (e.g. `skor-hook:…`, `FAIL:caption-keluar-safe-zone`, hook values `pertanyaan`/`angka`) stay verbatim; glosses are given where they first appear.

## 1. Purpose

- Turn clip performance numbers (views, retention, completion, shares, saves, follower gain) into executable decisions: **do again / stop / test** (script labels: `lakukan lagi / hentikan / uji`).
- Connect performance to three other places: actual Whop payout (`whop-clip-ship`), moment-rubric weights (`youtube-clipping`), and QA failures (`clip-qa-gate`).
- Prevent decisions from one coincidentally good/bad clip: every conclusion uses a **minimum sample** and is written with its limits.

## 2. When to use

- **After posting:** record each clip's metrics at 24 hours, 48 hours, and 7 days (§4.1).
- **Weekly:** run the weekly review (§5) — ideally the same day each week, after all that week's clips reach 48 hours old.
- **Before picking the next moment:** check last week's decision table; never repeat a variable already decided "stop".
- **After a Whop payout lands:** compare actual vs estimated payout (§6).
- **Do not use for:** judging clips under 48 hours old (Shorts verdict at 48 hours — §4.1), or comparing clips across platforms without recording the platform (cross-platform numbers are not directly comparable `[from-repo]`).

## 3. Required inputs

| Input | From where | Required? |
|---|---|---|
| `templates/metrics-log.csv` (filled) | This file, one row per clip | Yes |
| Per-clip metric numbers (views, avg watch, retention %, completion %, shares, saves, follower gain) | Platform analytics (YouTube Studio / TikTok Analytics / Instagram Insights) | Yes |
| Each clip's experiment variables (hook, duration, posting time, layout, caption preset) | Production/posting notes | Yes |
| `submission-tracker.csv` (Whop) | `skills/whop-clip-ship/references/submission-tracker.csv` | If the clip is a Whop submission |
| Last week's decision log | The filled `templates/weekly-review.md` | Yes (for the 2nd review onward) |

**Recording rule:** one clip = one row. Never merge two platforms into one row — the same clip airing on Shorts and Reels = two rows. Posting times are recorded in WIB. QA-failure reasons from `clip-qa-gate` reports are recorded too (§4.4).

## 4. Steps

### 4.1 Record each clip's metrics (24 hours / 48 hours / 7 days)

1. Fill one row in `templates/metrics-log.csv` when the clip posts (identity columns + experiment variables + `qa_result`).
2. Return at **24 hours, 48 hours, and 7 days** after posting; fill `views`, `avg_watch_s`, `retention_pct`, `completion_pct`, `shares`, `saves`, `follower_gain`. Write numbers exactly as analytics shows them — never round to "about".
3. If a platform's analytics does not show a metric, leave its column blank and write why in `notes` — never enter 0 and never guess the number `[needs-verification]` (per-platform metric availability is not fully mapped; see §8).
4. For Whop clips, also fill the submission columns (`campaign`, `submission_id`, `payout_estimate_usd`) at submit, and `payout_actual_usd` after payout lands (§6).
5. **Verdict at 48 hours, not 24** — Shorts distribution testing runs in 24–72-hour waves and public view counts lag; a clip flat at 24 hours is not necessarily a failure. "Do again / stop" decisions use **48-hour** metrics as the first verdict point (7-day metrics are still recorded, item 7).
6. **Stuck-Shorts diagnosis (Studio — not public numbers):** open Analytics → Content → Shorts per clip; record `Shown in feed` and `How many chose to view` in `notes`. Low `Shown in feed` = distribution/topic/restriction problem (check the Restrictions column on the Content page); shown OK but chose-to-view low = hook problem. Write the diagnosis in the weekly review — without it, fixes are guesswork. Detail: `../../docs/RESEARCH-SHORTS-VIEWS-2026-12.md` §3.
7. **Compare against your own channel's median, not absolute numbers** — YouTube publishes no good viewed/APV threshold; vendor numbers (65%/70%/75%) contradict each other and are not rules. Use that channel's median from §4.2 as the baseline. **Late surges are normal:** Socialinsider vendor data (3 jt Shorts, 2025) — the largest average views land on days 25–30; a clip flat at 48 hours is still monitored to 7 days before a "stop" decision.

**Column definitions** — see [references/metrics-columns.md](references/metrics-columns.md). New columns (§5.7): `style_preset` (edit style), `hook_variant` (A/B/C), `cut_count` (cut count), `qa_score` (QA score 0–30), `metric_age` (`24h`/`48h`/`7d`). Original moment-rubric scores are recorded in `notes` as `skor-hook:16, skor-emosi:14, ...` (all seven criteria, for §7 calibration).

### 4.2 Run the automatic analysis

```bash
python3 scripts/analyze_metrics.py templates/metrics-log.csv
```

The script (stdlib only, no dependencies) outputs: best/worst clips by retention + completion, **median + IQR** per hook / duration / posting time / layout / platform / preset / style / hook variant / cut count / QA score, outlier detection (1,5x IQR fence), and initial "do again / stop / test" suggestions with reasons (n, median, IQR). **The script never decides alone** — its suggestions must be read with that week's context (§5). Compare two variants with `--compare A B --by hook_variant` (simple Mann-Whitney U test, see [references/weekly-report.md](references/weekly-report.md) §3).

**Honest limits `[tested]`:** on small samples (under 3 clips per group), per-group averages are unstable — one extreme clip can flip the conclusion. The script marks groups with n < 3 as "data tipis, jangan putuskan dari sini" (thin data, do not decide from this) and uses the median (more extreme-resistant than the mean). What this script CANNOT compute: mixed-variable effects (e.g. good hook + good time in one clip) and platform distribution effects invisible in the numbers. Its Mann-Whitney is a SIMPLE test (not causal proof; p is only somewhat stable at n ≥ 5 per variant). For that, use §5 (human judgment + decision log), not raw numbers.

### 4.3 Test posting times as experiments (not fixed times)

**Owner decision, 4 Dec 2026:** the 07:00 + 19:00 WIB schedule (`config.example.yaml` → `posting.default_times_wib`) is an **experiment variable**, not a fixed time without data `[from-repo]`. How to test another time (one variable changes, the rest stay):

1. **Test one new time** (e.g. 12:00 or 21:00 WIB) while keeping hook, duration, layout, and content type comparable. Never change time + hook at once — the result cannot be attributed to time.
2. **Minimum sample: 3 clips per tested time**, on the same platform (19:00 on Shorts vs on Reels = two different experiments). Under 3 clips, write "belum cukup data" (not enough data) — never conclude.
3. **Decision:** a new time becomes the default only if its 3 clips' retention + completion are **better than the 07:00/19:00 baseline on the same platform and content type**, and the difference is consistent (not 1 good clip + 2 ordinary ones). If in doubt, test 3 more clips. Record default changes in the review `notes` + (if present) `config.yaml` — never change silently.

### 4.4 Record QA failures as data

Clips that fail QA (`clip-qa-gate`) are **not uploaded, but their reasons are recorded** — unrecorded failures repeat.

1. Add one row in `metrics-log.csv` for the QA-failed clip with `qa_result` = `FAIL:<short reason>` (e.g. `FAIL:caption-keluar-safe-zone`).
2. Metric columns (`views` etc.) stay blank — the clip never aired, so there are no metrics. Fill `notes` with what was fixed before re-rendering (or "dibuang, tidak di-render ulang" — discarded, not re-rendered).
3. In the weekly review, count the **number + pattern of QA-failure reasons** that week. If one reason appears ≥2 times, it is a process signal (not coincidence): fix the production step, not just the clip. Generic example: twice `FAIL:caption-keluar-safe-zone` → check the caption preset before the next render.

### 4.5 Weekly review (procedure)

Use [templates/weekly-review.md](templates/weekly-review.md) — or auto-draft it with `--weekly-report` (§4.8). Fixed order:

1. Run `analyze_metrics.py`, copy its summary into the template.
2. **Best / worst clips:** 2–3 clips at each end — write WHAT they share (hook? duration? time? layout? style?). For the worst, check technical causes first (a QA failure that slipped through, broken audio) before blaming hook/time.
3. **Per-variable patterns + decisions** `lakukan lagi` / `hentikan` / `uji` (see §5.1) — one conclusion row per variable, with n.
4. **Whop payout** (§6), **rubric-weight proposals** (§7), **winners** (§4.8) if relevant that week.
5. Save the review dated; never overwrite last week's review.

### 4.6 Import data from platform exports

Never copy numbers manually when an export exists — import from a local file: `python3 scripts/import_metrics.py ekspor.csv --age 48h --append templates/metrics-log.csv`. Supported: YouTube Studio (`Table data.csv`), YouTube Analytics API (query results saved as CSV), TikTok Studio, Meta Business Suite. **Never calls an API, never reads/stores credentials.** Columns absent from the export (hook, layout, preset, variant, cuts, QA score) stay blank, filled manually. Procedure + format verification status: [references/import-formats.md](references/import-formats.md).

### 4.7 Retention curve → per-second edit suggestions

`python3 scripts/retention_curve.py kurva.csv --duration 45 --clip-id CONTOH-001` — the script marks the biggest drop-offs + hook drop (0–3 s) and maps them to clip seconds ("hook gagal di detik 2", "drop-off di detik 14 — cek dead air di detik itu" — hook failed early; drop-off later, check dead air there). **A curve explains WHEN viewers leave, not WHY** — its suggestions are hypotheses to check manually. Currently only YouTube provides a curve (TikTok/IG do not — `[needs-verification]`). Detail: [references/retention-curve.md](references/retention-curve.md).

### 4.8 Automatic weekly report + winners

`python3 scripts/analyze_metrics.py templates/metrics-log.csv --weekly-report review-2026-12-07.md --period "2026-12-01 s.d. 2026-12-07"` and `python3 scripts/analyze_metrics.py templates/metrics-log.csv --winners ../fyp-strategy/references/winners.md`. Winner = combined score ≥ median + 5 and retention ≥ median (own channel's median; needs n ≥ 3 aired clips) — recorded automatically to `skills/fyp-strategy/references/winners.md` + repeating patterns (hook, duration, style, time). Until requirements are met, that file reads "belum ada data / belum ada pemenang" (no data yet / no winner yet). Full rules: [references/weekly-report.md](references/weekly-report.md).

## 5. Outputs & pass criteria

**Weekly outputs:**

- `metrics-log.csv` filled (one row per clip + per QA-failed clip).
- One filled `weekly-review.md`: script summary + decision table + decision log (draftable via `--weekly-report`, §4.8).
- `winners.md` (`fyp-strategy/references/`) updated from data — or honestly reading "belum ada data / belum ada pemenang" if requirements are unmet.
- If a payout landed: `payout_actual_usd` filled + difference vs estimate recorded.
- If there is a rubric-weight proposal: written as a **proposal** (not a rubric change) with supporting data.

**Pass criteria (weekly review counts as done):**

- [ ] Every clip that week has a row (including QA failures).
- [ ] 48-hour metrics filled for every clip aged ≥48 hours.
- [ ] Every conclusion states n (clip count) — no claims from 1 clip.
- [ ] Every `lakukan lagi / hentikan / uji` decision has a reason + supporting data (not "feeling").
- [ ] No "pasti FYP/viral" (guaranteed FYP/viral) sentence in any review.

### 5.1 Generic decision examples (CONTOH — not real data)

| Variable | Observation (example) | Decision | Reason |
|---|---|---|---|
| Hook `pertanyaan` | 4 clips, average retention higher than hook `angka` (3 clips) | **Lakukan lagi** | Consistent pattern at n=4 vs n=3, same platform |
| Duration >60 s | 3 clips, completion under 40% on all | **Hentikan** (for this content type) | Consistently low completion; try cutting shorter |
| Time 12:00 WIB | 2 clips, mixed results (1 good, 1 ordinary) | **Uji** | n=2, under the minimum sample of 3 — add 1 more clip |

## 6. Link to whop-clip-ship — actual vs estimated payout

1. **Payout data source:** [submission-tracker.csv](../whop-clip-ship/references/submission-tracker.csv) — its header `[tested]` matches the agreed one exactly (checked 4 Dec 2026): `campaign,submission_id,platform,url,posted_at,status,views_24h,views_48h,views_7d,payout_estimate_usd`.
2. **Join key:** `submission_id` — the same value in `metrics-log.csv` and `submission-tracker.csv`. If IDs do not match, never merge the numbers; fix the ID first.
3. **Payout estimate** (filled at submit): `views` × campaign rate / 1.000, capped by the per-clip min/max payout from `campaign-rules.md`. An estimate is NOT a payment promise — views count AFTER the clip is approved `[from-repo]`, and campaigns stop paying when the budget runs out.
4. **Actual payout** (filled after it lands): the number from Content Rewards / Whop. Compute **difference = actual − estimate** per clip and the per-campaign average. If the difference is consistently negative, check causes first (views counted after approval? A max-payout cap? Budget exhausted?). **Decision:** campaigns whose actuals consistently trail estimates → lower next week's priority (record in the review); those matching / beating estimates → keep. Never decide from 1 clip.
5. **Prohibitions:** never make false claims on submission forms, never report unapproved views as final views. Full rules: [policies.md](../../references/policies.md) §5 and [whop-clip-ship/SKILL.md](../whop-clip-ship/SKILL.md).

## 7. Link to youtube-clipping — rubric-weight adjustment proposals

The moment-candidate scoring rubric (`youtube-clipping`, 7 criteria: hook kuat, puncak emosi, berdiri sendiri tanpa konteks, payoff jelas, bisa dikutip, dinamika visual, risiko hak cipta — strong hook, emotion peak, stands alone without context, clear payoff, quotable, visual dynamics, copyright risk) is **not changed by this skill**. What this skill does: **propose** weight adjustments from real results, by this procedure:

1. For each aired clip, record its original moment scores (from `moments.json`) in the metrics-log `notes` (e.g. `skor-hook:16, skor-emosi:14, ...` — all seven criteria; exact format in [references/metrics-columns.md](references/metrics-columns.md) §2) and set `metric_age` = `7d` when 7-day metrics are recorded.
2. After ≥5 clips with complete scores and 7-day metrics, compare: which criteria score high on high-retention clips, and which fail to separate good from bad clips. Complete-sample requirements (including ≥2 platforms) are in [references/weekly-report.md](references/weekly-report.md) §5 — until met, `analyze_metrics.py` writes "belum memenuhi syarat, n = …" (requirements unmet), not a proposal.
3. A **valid proposal** must state: criterion, weight-change direction (up/down), supporting data (n clips + average numbers), and example clips. **INVALID proposals:** from n < 5 clips; from one platform generalized to all; without numbers. Write proposals in the weekly review as "USULAN — belum diterapkan" (proposal — not yet applied); the rubric change itself is decided and made in the `youtube-clipping` skill, not here.
4. The **copyright-risk criterion's weight is never lowered** for performance — policy beats growth tactics ([policies.md](../../references/policies.md)).

## 8. Pitfalls

- **One viral clip ≠ a pattern.** Never change strategy from one clip. Wait for n ≥ 3 per group, and write the n.
- **Verdicts under 48 hours.** A Shorts clip flat at 24 hours is not necessarily a failure — distribution testing waves run 24–72 hours and public numbers lag. Verdict at 48 hours vs your own channel's median (§4.1).
- **Comparing apples to oranges / mixed variables.** Clips differing in platform, content type, or campaign cannot be compared directly without recording the differences; a clip that changed hook + time + duration at once cannot show which variable mattered.
- **Vanity metrics.** High views + low retention = people click then leave. Read retention/completion/shares first, views last.
- **Misleading hooks.** A hook promising more than the clip delivers can raise clicks but wreck completion and viewer trust — never repeat such a hook even if its views were high (clickbait ban: [policies.md](../../references/policies.md) §5).
- **Survivorship bias.** QA-failed clips never air and have no metrics — but their reasons are still data (§4.4). Never learn only from clips that passed.
- **Payout estimate ≠ promise.** Pre-approval views do not count `[from-repo]`; campaign budgets can run out. Never report an estimate as income.
- **Platform numbers change.** Metric definitions and per-platform analytics availability can change `[needs-verification]` — recheck if a column suddenly empties/differs.
- **Ethics prohibitions (explicit):** no fake engagement/views, misleading titles, reposts without transformation, copyrighted music without permission, mass AI "slop" content, false form claims, or storing/guessing/re-sending login/OTP codes. Login is always done by the account owner. Detail: [policies.md](../../references/policies.md) §5.
- **Privacy:** never write emails, account names, or real channel names in `metrics-log.csv` or reviews. Example data must be generic/fictional and labeled CONTOH.

## 9. References

- [templates/metrics-log.csv](templates/metrics-log.csv) — metrics recording template + Whop submission columns.
- [templates/weekly-review.md](templates/weekly-review.md) — weekly review template.
- [scripts/analyze_metrics.py](scripts/analyze_metrics.py) — automatic analysis (stdlib only): median/IQR, variant tests, outliers, `--weekly-report`, `--winners`.
- [scripts/import_metrics.py](scripts/import_metrics.py) — platform CSV export import into metrics-log (no API, no credentials).
- [scripts/retention_curve.py](scripts/retention_curve.py) — retention-curve import + drop-off → per-second edit suggestions.
- [references/import-formats.md](references/import-formats.md) — per-platform import procedure + format verification status.
- [references/retention-curve.md](references/retention-curve.md) — retention curve: what can/cannot be imported + drop-off to edit suggestions.
- [references/metrics-columns.md](references/metrics-columns.md) — all metrics-log column definitions (including new §5.7 columns).
- [references/weekly-report.md](references/weekly-report.md) — automatic weekly report, winner definition, calibration rules.
- [templates/examples/README.md](templates/examples/README.md) — SYNTHETIC export example files for import practice.
- [../fyp-strategy/references/winners.md](../fyp-strategy/references/winners.md) — winners (written automatically by `--winners`; no real data yet).
- [platform-specs.md](../../references/platform-specs.md) — maximum durations, safe zones, caption presets (`shorts-only` / `cross-post`), loudness (last_verified 2026-12-03).
- [docs/RESEARCH-SHORTS-VIEWS-2026-12.md](../../docs/RESEARCH-SHORTS-VIEWS-2026-12.md) — Dec 2026 research: why Shorts get stuck (1 Oct 2026 originality rule, duration dead zone, 48-hour verdict) + Studio diagnosis vs own-channel median.
- [policies.md](../../references/policies.md) — copyright, originality, ethics prohibitions, growth honesty.
- [config.example.yaml](../../config.example.yaml) — default 07:00 + 19:00 WIB schedule (experiment variable, §4.3).
- [whop-clip-ship/SKILL.md](../whop-clip-ship/SKILL.md) — campaign flow, submission, and tracker (`references/submission-tracker.csv`).
- [youtube-clipping/SKILL.md](../youtube-clipping/SKILL.md) — moment-candidate scoring rubric + `moments.json` output.
- [clip-qa-gate/SKILL.md](../clip-qa-gate/SKILL.md) — pre-upload QA gate (score + FAIL reports recorded here, §4.4).
- [fyp-strategy/SKILL.md](../fyp-strategy/SKILL.md) — distribution strategy / experiment design (hook library, metadata as experiment).
