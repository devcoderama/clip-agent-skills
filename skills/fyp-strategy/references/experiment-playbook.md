# Experiment Playbook — Experiment Template & 4-Week Test Calendar

> Detail from `fyp-strategy/SKILL.md` §5.4. Principles: 1 variable, 2 conditions,
> minimum sample ≥5 per condition, decide by MEDIAN (not mean),
> and "cannot decide yet" is a valid answer.
>
> Fact labels: `[needs-verification]` for practical numbers (minimum sample,
> 5-point threshold) — practical numbers, not formal statistical test results
> (short-form views vary hugely between clips).

## 1. Experiment template — copy & fill in before posting

| Field | Value |
|---|---|
| Experiment name | (e.g. EXP-07 Question hook vs claim) |
| Variable (ONE only) | Hook / posting time / duration / cover / title |
| Condition A (current default) | (e.g. A = direct claim hook) |
| Condition B (new variant) | (e.g. B = question hook) |
| Kept the SAME | Channel, platform, clip/moment type, duration ±5 sec, alternating posting days |
| Posting order | A / B / A / B / ... (alternating — do NOT post all A first then all B; daily/weekly trends will confound the result) |
| Minimum sample | ≥5 clips per condition (≥10 better if the channel produces enough clips) |
| Decision metrics (order matters) | 1. 3-second retention → 2. completion % → 3. avg watch time → 4. shares/saves → 5. meaningful comments → 6. views (LAST) |
| Measurement points | 24 hours / 48 hours / 7 days after posting (same for all clips) |
| Decision rule | Adopt B only if MEDIAN 3-second retention OR completion rises ≥5 percentage points at minimum sample, with no compliance violations. Difference <5 points or sample insufficient = "cannot decide yet — continue sampling" |
| Notes | Date, time, variant, metrics — recorded in `clip-performance-loop` |
| Result | (fill in after enough sample) |
| Decision | Adopt B / keep A / cannot decide yet |

**Filled example (EXP-07):**

| Field | Value |
|---|---|
| Experiment name | EXP-07 Question hook vs claim (Media Reactor channel) |
| Variable | Hook (hook text only; visual + duration same) |
| Condition A | Claim hook: "Dia bilang ini mustahil. Sepuluh detik kemudian..." |
| Condition B | Question hook: "Apa jadinya kalau dia coba trik mustahil ini?" |
| Kept the SAME | Speed stream clips, YouTube Shorts, duration 36–40 sec, peak-frame cover |
| Posting order | A/B/A/B/A/B/A/B/A/B (10 clips, 5 per condition) |
| Minimum sample | 5 per condition |
| Decision metrics | 3-second retention (median) → completion % (median) → shares → views |
| Measurement point | 48 hours after posting |
| Decision rule | Adopt B if median 3-second retention rises ≥5 points vs A |
| Result | (fill in after 10 clips) |
| Decision | (fill in after results) |

## 2. Variables that MAY vs MAY NOT be tested

**MAY test:** hook (text/angle), posting time, duration (long vs short for
similar moments), cover (frame/text), title.

**MAY NOT test by breaking rules:** anything violating the campaign brief,
platform policy, or ethics prohibitions (`../SKILL.md` §4) — e.g. testing a
misleading title "for the data" stays prohibited; testing copyrighted music
stays prohibited; testing engagement-bait CTA ("komen X") stays prohibited.

## 3. Most common mistakes

| Mistake | Why fatal | Fix |
|---|---|---|
| Changing 2 things at once (hook + time) then claiming "the new time is better" | Cause of the change unknown | Single variable; keep the rest the same |
| Judging by clip views | Views are driven by distribution, not only quality | Judge by 3-second retention + completion |
| Changing posting time after 1 quiet clip | 1 clip = noise, not signal | Wait for minimum sample; alternate A/B |
| Reading mean views, not median | 1 viral clip hides 9 quiet clips | Use median for adoption decisions |
| All A first, then all B | Daily/weekly trends confound results | Alternate A/B/A/B |
| Declaring a winner before enough sample | Deciding from noise | "Cannot decide yet" is a valid answer |

## 4. 4-week test calendar (repeating cycle)

Default posting schedule 07:00 + 19:00 WIB keeps running during this calendar
(D7 — operational default, NOT proof of optimal times; the time itself is
tested in Week 2).

| Week | Experiment focus | Activity |
|---|---|---|
| Week 1 — Research + hook | Hook (text/angle) | Trend research 30 minutes (`references/trend-research.md` §2); pick 1 new hook pattern from `references/hook-library.md`; score each hook with `../scripts/score_hook.py` (score <60 = rewrite); post alternating A/B hooks |
| Week 2 — Posting time | Posting time | A = 19:00 (default), B = 21:00 (or another time hypothesized from channel data); similar clips, same hook; alternating; sample ≥5 per condition |
| Week 3 — Duration + cover | Duration, then cover | First half: short vs medium duration for similar moments (hypothesis in `references/series-playbook.md` §5). Second half: peak-frame cover vs reaction-frame cover (same cover text). Do NOT test duration + cover together — one variable per experiment |
| Week 4 — Title + evaluation | Title/caption + recap | A = direct-promise title, B = question title (same keywords up front); end of week: recap all this month's experiments in `clip-performance-loop` — adopt winners (median ≥5 points), stop losers, continue sampling the undecided |

**After 4 weeks:** repeat the cycle with the next variable (new series
format, another hook pattern, another time). Decided experiments are NOT
repeated without a new reason — the channel learns from notes, not from
rerunning the same test.
