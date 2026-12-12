# Weekly Review — Clip Performance Loop

> Copy this file per week. Never overwrite last week's review.
> Fill it from `templates/metrics-log.csv` + `scripts/analyze_metrics.py`
> output. All example numbers in this file are generic/fictional
> and labeled CONTOH — replace with real numbers before use.
>
> Note: `CONTOH` labels, hook/rubric values in backticks (e.g. `kejutan`,
> `pertanyaan`, `angka`, `bisa dikutip`), and decision/status strings the
> script emits (e.g. `Lakukan lagi`, `Hentikan`, `Uji`,
> `USULAN — belum diterapkan`, `belum ada pemenang, n = …`) stay verbatim;
> glosses: do again / stop / test; proposal — not yet applied; no winner yet.

## 1. Review identity

- **Review period:** YYYY-MM-DD to YYYY-MM-DD (CONTOH: 2026-12-01 to 2026-12-07)
- **Clips published this week:** __ clips (__ Shorts / __ TikTok / __ Reels)
- **Clips that failed QA (not published):** __ clips
- **Metrics taken at age:** 24 hours / 48 hours / 7 days (circle the one used;
  never mix metric ages in one comparison)
- **Reviewer:** __________

## 2. Automatic summary (paste `analyze_metrics.py` output)

> Can be generated in one command (see
> `skills/clip-performance-loop/references/weekly-report.md` §1):
>
> ```bash
> python3 skills/clip-performance-loop/scripts/analyze_metrics.py templates/metrics-log.csv --weekly-report review-YYYY-MM-DD.md --period "YYYY-MM-DD s.d. YYYY-MM-DD"
> ```
>
> The automatic report contains the decision table + winners + calibration status —
> final decisions are still read with that week's context (§5 SKILL.md)
> before being written as final decisions in this file.

```text
(PASTE SCRIPT OUTPUT HERE)
```

## 3. Review questions (answer with numbers + n, not feelings)

1. Best clips this week (highest retention + completion) — what do the
   top 2–3 clips share? Hook? Duration? Time? Layout? Caption preset?
2. Worst clips this week — what do the bottom 2–3 clips share?
   Is the cause technical (broken audio, caption outside the safe zone, a
   QA failure that slipped through) before blaming hook/time?
3. Which hook averaged best / worst this week, and what is n (clip count)
   per hook?
4. Duration: do shorter / longer clips complete (completion)
   better? On which content type?
5. Posting time: is a newly tested time (if any) better than the
   07:00/19:00 WIB baseline on the same platform and content type? What is its n?
6. Layout / caption preset: any visible pattern? Or is n too small
   to conclude?
7. QA failures: which FAIL reason was most frequent this week? Did any
   reason appear ≥2 times (a process signal, not coincidence)?
8. Whop payout (if any paid out): which campaign's actual came in below /
   at / above estimate? What is the average difference?
9. Moment rubric (`youtube-clipping`): does any score criterion visibly
   separate good from bad clips this week (n ≥ 5 fully scored clips)?
   If yes, write it as a PROPOSAL in §5 — do not change the rubric here.
10. Retention curve (if imported this week — see
    `references/retention-curve.md`): at what second is the biggest drop-off,
    and what was checked manually at that second? Any bump (a part
    likely rewatched)?
11. This week's winners: which clips enter
    `skills/fyp-strategy/references/winners.md`, and what pattern repeats
    among them (hook? duration? style? time? layout?) — or write
    "belum ada pemenang, n = …" if the requirements are not met.

## 4. Best & worst clips

### 4.1 Best (2–3 clips)

| # | clip_id | Platform | Retention % | Completion % | What they share |
|---|---|---|---|---|---|
| 1 | CONTOH-001 | shorts | 63,3 (CONTOH) | 58,0 (CONTOH) | CONTOH: hook `kejutan`, duration 38–45 s |
| 2 | | | | | |

### 4.2 Worst (2–3 clips)

| # | clip_id | Platform | Retention % | Completion % | Suspected cause (check technical first) |
|---|---|---|---|---|---|
| 1 | CONTOH-002 | shorts | 41,0 (CONTOH) | 35,0 (CONTOH) | CONTOH: hook `angka` + duration >60 s |
| 2 | | | | | |

## 5. Decision table — "do again / stop / test"

> One row per variable decided this week. A decision without n and
> without a reason is INVALID — fill the columns or write "belum cukup data"
> (not enough data).

| Variable | Value tested | n | Average retention / completion | Decision | Reason + supporting data |
|---|---|---|---|---|---|
| Hook | `pertanyaan` | 4 (CONTOH) | 62% / 57% (CONTOH) | Lakukan lagi | CONTOH: consistently above hook `angka` (n=3) |
| Duration | >60 s | 3 (CONTOH) | 45% / 38% (CONTOH) | Hentikan (jenis konten ini) | CONTOH: consistently low completion |
| Posting time | 12:00 WIB | 2 (CONTOH) | campur (CONTOH) | Uji | CONTOH: n=2 < minimum 3 — add 1 more clip |
| Layout | `blur-bg` | 1 (CONTOH) | 70% / 65% (CONTOH) | Uji | CONTOH: n=1 is not enough; repeat with 2 more clips |
| Caption preset | `cross-post` | 5 (CONTOH) | 60% / 55% (CONTOH) | Lakukan lagi | CONTOH: no readability complaints |
| Whop campaign | CONTOH-Campaign | 2 (CONTOH) | actual − estimate: −US$2,50 (CONTOH) | Uji | CONTOH: small difference, n=2 — monitor 1 more week |

### 5.1 Moment-rubric weight proposals (to `youtube-clipping` — PROPOSALS, not changes)

| Rubric criterion | Proposed direction | Supporting data (n + numbers) | Status |
|---|---|---|---|
| `bisa dikutip` | Naik (CONTOH) | CONTOH: 5 clips — scores 4–5 on the top 3 clips, 1–2 on the bottom 2 | USULAN — belum diterapkan |
| | | | |

> The **copyright-risk criterion is never proposed downward** for performance.

### 5.2 This week's winners → `winners.md`

| clip_id | Hook | Variant | Duration | Style | Time WIB | Score |
|---|---|---|---|---|---|---|
| CONTOH-001 | `kejutan` (CONTOH) | A (CONTOH) | 45 s (CONTOH) | standar (CONTOH) | 19:00 (CONTOH) | 60,7 (CONTOH) |
| | | | | | | |

> Winners are written automatically by `analyze_metrics.py --winners` to
> `skills/fyp-strategy/references/winners.md`. If none meet the
> requirements yet, write "belum ada pemenang, n = …" — never fill this
> table from 1–2 clips.

## 6. Decision log (accumulating — copy from last week, add new rows)

| Date | Decision | Variable / value | Short reason |
|---|---|---|---|
| 2026-12-07 (CONTOH) | Uji | Time 12:00 WIB | n=2, add 1 more clip |
| | | | |

## 7. Next week's follow-ups

- [ ] Clips to make with "do again" variables: __________
- [ ] "Stop" variables that must NOT be repeated: __________
- [ ] "Test" experiments to continue (variable + target n): __________
- [ ] Process fix from the QA-failure pattern: __________
- [ ] Default posting-time change (if any — also record in `config.yaml`): __________

## 8. What cannot be concluded this week

> Write honestly here: groups with n < 3, mixed variables,
> metrics unavailable on one platform, payouts not yet paid.

- CONTOH: 21:00 WIB time is only n=1 — cannot conclude yet.
- CONTOH: retention % unavailable on one platform this week — column left blank, not filled with 0.
