#!/usr/bin/env python3
"""Short-form clip metrics analysis — clip-performance-loop.

Reads templates/metrics-log.csv and prints:
  1. Best / worst clips by retention + completion.
  2. Patterns by hook / duration / posting hour / layout / platform /
     caption preset / style / hook variant / cut count / QA score —
     mean + MEDIAN + IQR (median resists one extreme clip better
     than the mean).
  3. Simple two-variant test (Mann-Whitney U, normal approximation)
     + outlier detection (1,5x IQR fence).
  4. Initial "do again / stop / test" advice per group, with reasons
     (n, median, IQR) — not just numbers.
  5. Weekly Markdown report (--weekly-report) and winners file
     (--winners) for skills/fyp-strategy/references/winners.md.

Stdlib only (csv, argparse, statistics, math, re, json). No dependencies.

Sample honesty [teruji on synthetic CSV — see docs/TESTING.md if
recorded there]:
  - Groups with n < --min-n (default 3) are flagged "thin data" and get
    NO "do again / stop" advice — only "test".
  - FAIL QA rows (qa_result starts with "FAIL") do NOT enter performance
    stats (unpublished clip = no metrics); counted separately as QA
    failure patterns.
  - The Mann-Whitney test here is a SIMPLE TEST, not causal proof:
    needs n >= 5 per variant for a fairly stable p; below that p is
    reported as-is with a warning. Decision thresholds (+/-5 points
    from median, p < 0,05) are REPO WORKING THRESHOLDS — not official
    platform thresholds (platforms publish none; see
    docs/RESEARCH-2026-12.md §2.4).
  - This script does NOT separate confounded variables (e.g. good hook
    + good hour in one clip) and does NOT see platform distribution
    effects. Advice here is a starting point for the weekly review
    (SKILL.md §5), not a final decision.
  - Rubric-weight calibration (proposal to youtube-clipping) is ONLY
    valid if the sample meets calibration.md: >= 5 clips with full
    rubric scores + 7-day metrics + >= 2 platforms. Before that the
    script writes "not yet eligible, n = ..." — not a fake proposal.

Usage:
    python3 scripts/analyze_metrics.py templates/metrics-log.csv
    python3 scripts/analyze_metrics.py --min-n 5 path/to/metrics-log.csv
    python3 scripts/analyze_metrics.py metrics-log.csv --compare A B --by hook
    python3 scripts/analyze_metrics.py metrics-log.csv \\
        --weekly-report review-2026-12-07.md --period "2026-12-01 s.d. 2026-12-07"
    python3 scripts/analyze_metrics.py metrics-log.csv \\
        --winners ../fyp-strategy/references/winners.md
"""

import argparse
import csv
import json
import math
import re
import sys
from collections import defaultdict
from statistics import median, quantiles

REQUIRED_COLUMNS = {
    "clip_id", "platform", "posted_at", "post_time_wib", "hook",
    "duration_s", "layout", "caption_preset", "views", "avg_watch_s",
    "retention_pct", "completion_pct", "shares", "saves",
    "follower_gain", "qa_result",
}

# Optional columns (may be empty in old CSVs). New §5.7 columns: style_preset,
# hook_variant, cut_count, qa_score + metric_age (metric snapshot age).
OPTIONAL_COLUMNS = {
    "notes", "campaign", "submission_id", "payout_estimate_usd",
    "payout_actual_usd", "style_preset", "hook_variant", "cut_count",
    "qa_score", "metric_age",
}

# metrics-log.csv header — MUST MATCH templates/metrics-log.csv and
# METRICS_COLUMNS in import_metrics.py (tested in tests/test_analyze_metrics.py).
METRICS_COLUMNS = [
    "clip_id", "title", "platform", "posted_at", "post_time_wib", "hook",
    "duration_s", "layout", "caption_preset", "views", "avg_watch_s",
    "retention_pct", "completion_pct", "shares", "saves", "follower_gain",
    "qa_result", "notes", "campaign", "submission_id",
    "payout_estimate_usd", "payout_actual_usd",
    "style_preset", "hook_variant", "cut_count", "qa_score", "metric_age",
]

# 7 youtube-clipping rubric criteria: (token in notes, label, max score).
# Tokens are recorded in metrics-log notes, e.g. "skor-hook:16, skor-emosi:14".
RUBRIC_CRITERIA = [
    ("skor-hook", "Hook kuat", 20),
    ("skor-emosi", "Puncak emosi", 20),
    ("skor-mandiri", "Berdiri sendiri tanpa konteks", 15),
    ("skor-payoff", "Payoff jelas", 15),
    ("skor-kutip", "Bisa dikutip", 10),
    ("skor-visual", "Dinamika visual", 10),
    ("skor-risiko", "Risiko hak cipta (tinggi = skor tinggi)", 10),
]
# Long key names (from find_moments.py) are also accepted as tokens.
RUBRIC_ALIASES = {
    "skor-hook_kuat": "skor-hook", "skor-puncak_emosi": "skor-emosi",
    "skor-berdiri_sendiri": "skor-mandiri", "skor-payoff_jelas": "skor-payoff",
    "skor-bisa_dikutip": "skor-kutip", "skor-dinamika_visual": "skor-visual",
    "skor-risiko_hak_cipta": "skor-risiko",
}

SCORE_TOKEN_RE = re.compile(r"skor-([a-z_]+)\s*:\s*(\d+(?:[.,]\d+)?)")


def to_float(value):
    """Return float or None if empty / not a number."""
    if value is None:
        return None
    value = str(value).strip()
    if not value:
        return None
    # QA score may be written "27/30" -> take the numerator.
    if "/" in value:
        value = value.split("/", 1)[0].strip()
    try:
        return float(value.replace(",", "."))
    except ValueError:
        return None


def duration_bucket(seconds):
    """Bucket duration into a readable range."""
    if seconds is None:
        return "tidak diketahui"
    if seconds <= 30:
        return "<=30 dtk"
    if seconds <= 47:
        return "31-47 dtk"
    if seconds <= 60:
        return "48-60 dtk"
    return ">60 dtk"


def cut_bucket(cuts):
    """Bucket cut count."""
    if cuts is None:
        return "tidak diketahui"
    if cuts <= 5:
        return "0-5 cut"
    if cuts <= 10:
        return "6-10 cut"
    if cuts <= 20:
        return "11-20 cut"
    return ">20 cut"


def qa_bucket(score):
    """Bucket QA score (0-30; pass threshold >= 18, SKILL.md clip-qa-gate)."""
    if score is None:
        return "tidak diketahui"
    if score >= 24:
        return "skor QA >=24"
    if score >= 18:
        return "skor QA 18-23"
    return "skor QA <18"


def median_iqr(values):
    """(median, Q1, Q3, IQR) or (None, None, None, None) if n < 2.

    Quartiles use the inclusive method (statistics.quantiles, n=4) —
    interpolation INSIDE the data range, no extrapolation (the exclusive
    method inflates IQR beyond the data range at n=2).
    For n = 2, Q1/Q3 = quarter / three-quarter points of the range.
    """
    vals = sorted(v for v in values if v is not None)
    if not vals:
        return None, None, None, None
    med = median(vals)
    if len(vals) < 2:
        return med, None, None, None
    q1, _, q3 = quantiles(vals, n=4, method="inclusive")
    return med, q1, q3, q3 - q1


def group_stats(rows, key_fn):
    """Per-group statistics. Return dict by key.

    Old keys kept (n, retention, completion, views = means); median_* +
    iqr_* added so readers see spread, not just a mean one extreme clip
    can drag.
    """
    groups = defaultdict(list)
    for row in rows:
        groups[key_fn(row)].append(row)
    out = {}
    for key, members in groups.items():
        rets = [m["_retention"] for m in members if m["_retention"] is not None]
        comps = [m["_completion"] for m in members if m["_completion"] is not None]
        views = [m["_views"] for m in members if m["_views"] is not None]
        # _score may be absent (old usage / unit tests) — score median/IQR
        # become None, other stats still computed.
        scores = [m["_score"] for m in members
                  if m.get("_score") is not None]
        med_ret, _, _, iqr_ret = median_iqr(rets)
        med_comp, _, _, iqr_comp = median_iqr(comps)
        med_score, _, _, iqr_score = median_iqr(scores)
        out[key] = {
            "n": len(members),
            "retention": sum(rets) / len(rets) if rets else None,
            "completion": sum(comps) / len(comps) if comps else None,
            "views": sum(views) / len(views) if views else None,
            "median_retention": med_ret,
            "iqr_retention": iqr_ret,
            "median_completion": med_comp,
            "iqr_completion": iqr_comp,
            "median_score": med_score,
            "iqr_score": iqr_score,
        }
    return out


def mann_whitney_u(sample_a, sample_b):
    """Two-sided Mann-Whitney U test (normal approximation, tie correction).

    Return dict {u, z, p, n1, n2, warning} or None if either sample is
    empty. p uses the normal approximation — for n1, n2 >= 5 stable
    enough as a SIMPLE TEST; below that warning is written explicitly.
    """
    a = sorted(sample_a)
    b = sorted(sample_b)
    n1, n2 = len(a), len(b)
    if n1 == 0 or n2 == 0:
        return None
    combined = sorted([(v, 0) for v in a] + [(v, 1) for v in b])
    ranks = {}
    i = 0
    rank_sum_a = 0.0
    while i < len(combined):
        j = i
        while j < len(combined) and combined[j][0] == combined[i][0]:
            j += 1
        avg_rank = (i + j + 1) / 2.0  # rank 1-based
        for k in range(i, j):
            if combined[k][1] == 0:
                rank_sum_a += avg_rank
        i = j
    u1 = rank_sum_a - n1 * (n1 + 1) / 2.0
    u = min(u1, n1 * n2 - u1)
    mean_u = n1 * n2 / 2.0
    # Tie correction for standard deviation.
    tie_sum = 0.0
    i = 0
    while i < len(combined):
        j = i
        while j < len(combined) and combined[j][0] == combined[i][0]:
            j += 1
        t = j - i
        if t > 1:
            tie_sum += t ** 3 - t
        i = j
    n = n1 + n2
    var_u = n1 * n2 / 12.0 * ((n + 1) - tie_sum / (n * (n - 1)) if n > 1
                              else (n + 1))
    sd_u = math.sqrt(max(var_u, 0.0))
    if sd_u == 0:
        z, p = 0.0, 1.0
    else:
        z = (u - mean_u) / sd_u
        p = math.erfc(abs(z) / math.sqrt(2.0))  # two-sided
    warning = None
    if min(n1, n2) < 5:
        warning = (f"small n (n1={n1}, n2={n2} < 5) — p unstable, "
                   "treat as an early signal only")
    return {"u": u, "z": round(z, 2), "p": round(p, 4), "n1": n1, "n2": n2,
            "warning": warning}


def compare_groups(rows, key_fn, group_a, group_b):
    """Compare two group values (e.g. hook A vs B) on combined score.

    Return dict with each group median, difference, Mann-Whitney result,
    and repo verdict:
      - "belum cukup data" if either n < 3
      - "beda konsisten" if |median difference| >= 5 AND p < 0,05 AND n >= 5
      - otherwise "beda terlihat tapi belum meyakinkan" / "tidak ada beda"
    """
    groups = defaultdict(list)
    for row in rows:
        groups[key_fn(row)].append(row["_score"])
    a = groups.get(group_a, [])
    b = groups.get(group_b, [])
    if len(a) < 3 or len(b) < 3:
        return {"a": group_a, "b": group_b, "n_a": len(a), "n_b": len(b),
                "verdict": "belum cukup data",
                "reason": f"n({group_a})={len(a)}, n({group_b})={len(b)} — "
                          "need n >= 3 per variant"}
    med_a, _, _, iqr_a = median_iqr(a)
    med_b, _, _, iqr_b = median_iqr(b)
    diff = med_a - med_b
    test = mann_whitney_u(a, b)
    if abs(diff) >= 5 and test["p"] < 0.05 and min(len(a), len(b)) >= 5:
        verdict = "beda konsisten"
    elif abs(diff) >= 5:
        verdict = "beda terlihat tapi belum meyakinkan"
    else:
        verdict = "tidak ada beda yang jelas"
    return {"a": group_a, "b": group_b, "n_a": len(a), "n_b": len(b),
            "median_a": med_a, "median_b": med_b,
            "iqr_a": iqr_a, "iqr_b": iqr_b, "diff": round(diff, 1),
            "test": test, "verdict": verdict}


def detect_outliers(rows):
    """Combined-score outliers via 1,5x IQR fence. Only if n >= 5.

    Return list (clip_id, score, direction) — direction 'tinggi'/'rendah'.
    """
    if len(rows) < 5:
        return []
    scores = sorted(r["_score"] for r in rows)
    _, q1, q3, iqr = median_iqr(scores)
    if iqr is None or iqr == 0:
        return []
    lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    out = []
    for row in rows:
        if row["_score"] < lo:
            out.append((row.get("clip_id"), row["_score"], "rendah"))
        elif row["_score"] > hi:
            out.append((row.get("clip_id"), row["_score"], "tinggi"))
    return out


def parse_rubric_scores(notes):
    """Rubric scores from notes: `skor-hook:16, skor-emosi:14, ...`.

    Return dict token->float (only the 7 known criteria); alias tokens
    (skor-hook_kuat etc.) map to short tokens. If notes empty / no
    tokens, return {}.
    """
    scores = {}
    for token, value in SCORE_TOKEN_RE.findall(notes or ""):
        key = f"skor-{token}"
        key = RUBRIC_ALIASES.get(key, key)
        if key in {c[0] for c in RUBRIC_CRITERIA}:
            try:
                scores[key] = float(value.replace(",", "."))
            except ValueError:
                pass
    return scores


def calibration_status(rows):
    """Rubric-weight calibration status (calibration.md §2).

    Requires: >= 5 clips with all seven rubric scores + metric_age 7d +
    retention/completion; >= 2 platforms (if 1 platform, proposals apply
    only to that platform).
    Return dict: eligible, n, platforms, note, proposals[].
    Proposal: criterion whose mean in the top group (score >= median)
    differs by >= 20% of its score range vs the bottom group. Copyright
    risk is NEVER proposed to decrease.
    """
    eligible_rows = []
    for row in rows:
        if (row.get("metric_age") or "").strip() != "7d":
            continue
        if row["_retention"] is None or row["_completion"] is None:
            continue
        scores = parse_rubric_scores(row.get("notes"))
        if len(scores) == len(RUBRIC_CRITERIA):
            eligible_rows.append((row, scores))
    n = len(eligible_rows)
    platforms = sorted({r.get("platform") for r, _ in eligible_rows})
    if n < 5:
        return {"eligible": False, "n": n, "platforms": platforms,
                "note": f"not yet eligible, n = {n} clips (need >= 5 "
                        "clips with full rubric scores + 7-day metrics)",
                "proposals": []}
    scores_all = sorted(r["_score"] for r, _ in eligible_rows)
    med = median(scores_all)
    top = [s for (r, s) in eligible_rows if r["_score"] >= med]
    bottom = [s for (r, s) in eligible_rows if r["_score"] < med]
    if not bottom:
        return {"eligible": False, "n": n, "platforms": platforms,
                "note": f"not yet eligible, n = {n} — all clips have "
                        "the same score, no top/bottom groups",
                "proposals": []}
    proposals = []
    for token, label, max_score in RUBRIC_CRITERIA:
        mean_top = sum(s[token] for s in top) / len(top)
        mean_bottom = sum(s[token] for s in bottom) / len(bottom)
        diff = mean_top - mean_bottom
        if abs(diff) < 0.2 * max_score:
            continue
        direction = "naik" if diff > 0 else "turun"
        if token == "skor-risiko" and direction == "turun":
            proposals.append({
                "criterion": label, "direction": "TIDAK DIUSULKAN",
                "reason": "copyright-risk criterion weight is never "
                          "lowered for performance"})
            continue
        proposals.append({
            "criterion": label, "direction": direction,
            "mean_top": round(mean_top, 1), "mean_bottom": round(mean_bottom, 1),
            "diff": round(diff, 1), "n_top": len(top),
            "n_bottom": len(bottom)})
    scope = ("all platforms" if len(platforms) >= 2
             else f"platform {platforms[0]} only")
    return {"eligible": True, "n": n, "platforms": platforms,
            "note": f"eligible, n = {n} clips ({scope})",
            "proposals": proposals}


def find_winners(rows, min_n=3):
    """Winners = clips with combined score >= median + 5 AND retention
    >= median retention (among published clips). Needs total n >= min_n;
    if less, return [] + reason. Sorted highest score first."""
    if len(rows) < min_n:
        return [], (f"no winners yet — total published clips n = {len(rows)} "
                    f"(need >= {min_n})")
    scores = [r["_score"] for r in rows]
    med_score = median(scores)
    rets = [r["_retention"] for r in rows if r["_retention"] is not None]
    med_ret = median(rets) if rets else None
    winners = []
    for row in rows:
        if row["_score"] < med_score + 5:
            continue
        if med_ret is not None and (row["_retention"] or 0) < med_ret:
            continue
        winners.append(row)
    winners.sort(key=lambda r: r["_score"], reverse=True)
    ages = sorted({(r.get("metric_age") or "-") for r in rows})
    note = (f"median score {med_score:.1f} (n={len(rows)}); winners = score "
            f">= median+5. Metric ages in data: {', '.join(ages)}"
            + (" — mixed metric ages, winners are preliminary; re-verify "
               "once all reach 7 days." if len(ages) > 1 else "."))
    return winners, note


def fmt(value, suffix=""):
    return f"{value:.1f}{suffix}" if value is not None else "-"


def print_group(title, stats, min_n, overall_median):
    print(f"\n-- {title} --")
    for key in sorted(stats, key=lambda k: str(k)):
        s = stats[key]
        score = s["median_score"]
        thin = "  [thin data: n<%d — do not decide from this]" % min_n \
            if s["n"] < min_n else ""
        print(f"  {key}: n={s['n']}, retention {fmt(s['retention'], '%')} "
              f"(median {fmt(s['median_retention'], '%')}, "
              f"IQR {fmt(s['iqr_retention'])}), completion "
              f"{fmt(s['completion'], '%')} (median "
              f"{fmt(s['median_completion'], '%')}, IQR "
              f"{fmt(s['iqr_completion'])}), mean views "
              f"{fmt(s['views'])}{thin}")
        if score is not None and overall_median is not None and s["n"] >= min_n:
            if score >= overall_median + 5:
                print(f"    -> advice: LAKUKAN LAGI (median score {score:.1f} "
                      f"vs overall median {overall_median:.1f}; "
                      f"IQR {fmt(s['iqr_score'])})")
            elif score <= overall_median - 5:
                print(f"    -> advice: HENTIKAN / perbaiki (median score "
                      f"{score:.1f} vs overall median "
                      f"{overall_median:.1f}; IQR {fmt(s['iqr_score'])})")
            else:
                print(f"    -> advice: UJI (median score {score:.1f} within "
                      f"5 points of median {overall_median:.1f} — not yet "
                      f"clearly better/worse)")


def load_metrics(csv_path):
    """Read metrics-log.csv -> (rows, qa_failures, perf_rows).

    rows = all rows; qa_failures = FAIL QA rows; perf_rows = published
    clips with retention/completion (ready for stats, have _score).
    Fails (ValueError/FileNotFoundError) if file missing / header short.
    """
    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            raise ValueError(f"{csv_path} empty / no header.")
        missing = REQUIRED_COLUMNS - set(reader.fieldnames)
        if missing:
            raise ValueError("missing required columns: "
                             + ", ".join(sorted(missing)))
        rows = list(reader)
    qa_failures = []
    perf_rows = []
    for row in rows:
        qa = (row.get("qa_result") or "").strip()
        if qa.upper().startswith("FAIL"):
            qa_failures.append(row)
            continue
        row["_retention"] = to_float(row.get("retention_pct"))
        row["_completion"] = to_float(row.get("completion_pct"))
        row["_views"] = to_float(row.get("views"))
        row["_duration"] = to_float(row.get("duration_s"))
        row["_cuts"] = to_float(row.get("cut_count"))
        row["_qa_score"] = to_float(row.get("qa_score"))
        if row["_retention"] is None and row["_completion"] is None:
            print(f"WARNING: {row.get('clip_id')} has no retention & "
                  f"completion — skipped from ranking.")
            continue
        row["_score"] = (
            (row["_retention"] or 0) + (row["_completion"] or 0)
        ) / 2
        perf_rows.append(row)
    return rows, qa_failures, perf_rows


def decision_for_group(stat, overall_median, min_n):
    """Automatic per-group decision + reason (for weekly report)."""
    if stat["n"] < min_n:
        return ("Uji", f"n={stat['n']} < minimum {min_n} — add more clips")
    score = stat["median_score"]
    if score is None or overall_median is None:
        return ("Uji", "median score cannot be computed (empty metrics)")
    if score >= overall_median + 5:
        return ("Lakukan lagi",
                f"median score {score:.1f} vs median {overall_median:.1f} "
                f"(IQR {fmt(stat['iqr_score'])})")
    if score <= overall_median - 5:
        return ("Hentikan / perbaiki",
                f"median score {score:.1f} vs median {overall_median:.1f} "
                f"(IQR {fmt(stat['iqr_score'])})")
    return ("Uji", f"median score {score:.1f} within 5 points of median "
                   f"{overall_median:.1f} — unclear yet")


def render_weekly_report(csv_path, rows, qa_failures, perf_rows, period,
                         min_n):
    """Weekly Markdown report (ready to paste/save as review)."""
    scores = [r["_score"] for r in perf_rows]
    overall_med = median(scores) if scores else None
    _, _, _, iqr_all = median_iqr(scores)
    ranked = sorted(perf_rows, key=lambda r: r["_score"], reverse=True)
    winners, winners_note = find_winners(perf_rows, min_n=min_n)
    calib = calibration_status(perf_rows)
    lines = []
    lines.append("# Weekly Review — Clip Performance Loop (automatic)")
    lines.append("")
    lines.append(f"- Review period: {period or '— (fill in manually)'}")
    lines.append(f"- Data source: `{csv_path}`")
    lines.append(f"- Published clips: {len(perf_rows)} clips "
                 f"({len(rows)} rows total, {len(qa_failures)} QA failures)")
    if overall_med is not None:
        lines.append(f"- Median combined score (retention+completion)/2: "
                     f"{overall_med:.1f} (IQR {fmt(iqr_all)})")
    lines.append(f"- Minimum sample per group: n >= {min_n}")
    lines.append("")
    lines.append("## 1. Best & worst clips")
    lines.append("")
    lines.append("| # | clip_id | Platform | Hour WIB | Hook | Duration | "
                 "Retention | Completion | Skor |")
    lines.append("|---|---|---|---|---|---|---|---|---|")
    for i, row in enumerate(ranked[:3], 1):
        lines.append(f"| {i} | {row.get('clip_id')} | {row.get('platform')} | "
                     f"{row.get('post_time_wib')} | {row.get('hook')} | "
                     f"{row.get('duration_s')} dtk | "
                     f"{fmt(row['_retention'], '%')} | "
                     f"{fmt(row['_completion'], '%')} | "
                     f"{row['_score']:.1f} |")
    for i, row in enumerate(ranked[-3:][::-1], 1):
        lines.append(f"| T{i} | {row.get('clip_id')} | {row.get('platform')} | "
                     f"{row.get('post_time_wib')} | {row.get('hook')} | "
                     f"{row.get('duration_s')} dtk | "
                     f"{fmt(row['_retention'], '%')} | "
                     f"{fmt(row['_completion'], '%')} | "
                     f"{row['_score']:.1f} |")
    lines.append("")
    lines.append("## 2. Decision table (automatic — read each clip's context "
                 "before finalizing, SKILL.md §5)")
    lines.append("")
    lines.append("| Variable | Value | n | Median score | Decision | Reason |")
    lines.append("|---|---|---|---|---|---|")
    group_defs = [
        ("Hook", lambda r: r.get("hook") or "?"),
        ("Posting hour", lambda r: r.get("post_time_wib") or "?"),
        ("Duration", lambda r: duration_bucket(r["_duration"])),
        ("Layout", lambda r: r.get("layout") or "?"),
        ("Platform", lambda r: r.get("platform") or "?"),
        ("Caption preset", lambda r: r.get("caption_preset") or "?"),
        ("Style/preset", lambda r: r.get("style_preset") or "?"),
        ("Hook variant", lambda r: r.get("hook_variant") or "?"),
        ("Cut count", lambda r: cut_bucket(r["_cuts"])),
        ("QA score", lambda r: qa_bucket(r["_qa_score"])),
    ]
    for label, key_fn in group_defs:
        stats = group_stats(perf_rows, key_fn)
        for key in sorted(stats, key=lambda k: str(k)):
            s = stats[key]
            if key in ("?", "tidak diketahui") and s["n"] == len(perf_rows):
                continue  # column empty in all rows — uninformative
            decision, reason = decision_for_group(s, overall_med, min_n)
            lines.append(f"| {label} | `{key}` | {s['n']} | "
                         f"{fmt(s['median_score'])} | {decision} | {reason} |")
    lines.append("")
    lines.append("## 3. QA failures")
    lines.append("")
    if qa_failures:
        reasons = defaultdict(int)
        for row in qa_failures:
            reasons[(row.get("qa_result") or "").strip()] += 1
        for reason, count in sorted(reasons.items()):
            flag = " — PATTERN: fix the production step" if count >= 2 else ""
            lines.append(f"- {reason}: {count}x{flag}")
    else:
        lines.append("No QA-failed clips this week.")
    lines.append("")
    lines.append("## 4. This week's winners")
    lines.append("")
    lines.append(winners_note)
    if winners:
        for row in winners:
            lines.append(f"- {row.get('clip_id')} [{row.get('platform')}, "
                         f"hook={row.get('hook')}, "
                         f"variant={row.get('hook_variant') or '-'}, "
                         f"{row.get('duration_s')} dtk, "
                         f"layout={row.get('layout')}, "
                         f"style={row.get('style_preset') or '-'}, "
                         f"hour {row.get('post_time_wib')} WIB] score "
                         f"{row['_score']:.1f}")
    lines.append("")
    lines.append("## 5. Rubric-weight proposals (calibration)")
    lines.append("")
    lines.append(f"Status: {calib['note']}")
    if calib["eligible"] and calib["proposals"]:
        for p in calib["proposals"]:
            lines.append(f"- {p['criterion']}: proposed weight {p['direction']} "
                         f"(top-group mean {p['mean_top']} vs bottom "
                         f"{p['mean_bottom']}; n top {p['n_top']}, bottom "
                         f"{p['n_bottom']}) — PROPOSAL, not applied")
    elif calib["eligible"]:
        lines.append("- No criterion distinguishes top vs bottom groups "
                     "(>= 20% of score range) — no proposals.")
    lines.append("")
    lines.append("> This report is generated automatically by analyze_metrics.py. "
                 "Every decision in §2 must be read with that week's context "
                 "before being written as a final decision in "
                 "templates/weekly-review.md.")
    return "\n".join(lines) + "\n"


def render_winners_md(csv_path, perf_rows, min_n):
    """Contents of skills/fyp-strategy/references/winners.md from real data."""
    winners, note = find_winners(perf_rows, min_n=min_n)
    calib = calibration_status(perf_rows)
    lines = []
    lines.append("# Winners — Best-Performing Clip Patterns")
    lines.append("")
    lines.append("> This file is written AUTOMATICALLY by "
                 "`clip-performance-loop/scripts/analyze_metrics.py --winners` "
                 "from `templates/metrics-log.csv`. Do not edit manually — "
                 "rerun the script. Winners here are patterns MEASURED better "
                 "than the channel's own median, NOT an FYP/viral promise "
                 "(see references/policies.md §6).")
    lines.append("")
    lines.append(f"- Data source: `{csv_path}`")
    lines.append(f"- Published clips counted: {len(perf_rows)}")
    lines.append(f"- Status: {note}")
    lines.append("")
    lines.append("## Winners")
    lines.append("")
    if not winners:
        lines.append("No winners yet — no data meets the requirements "
                     "(need >= 3 published clips; winner = combined score "
                     ">= median + 5 and retention >= median).")
    else:
        lines.append("| clip_id | Platform | Hook | Hook variant | Duration | "
                     "Layout | Style | Hour WIB | Retention | Completion | Score |")
        lines.append("|---|---|---|---|---|---|---|---|---|---|---|")
        for row in winners:
            lines.append(f"| {row.get('clip_id')} | {row.get('platform')} | "
                         f"{row.get('hook')} | {row.get('hook_variant') or '-'} | "
                         f"{row.get('duration_s')} dtk | {row.get('layout')} | "
                         f"{row.get('style_preset') or '-'} | "
                         f"{row.get('post_time_wib')} | "
                         f"{fmt(row['_retention'], '%')} | "
                         f"{fmt(row['_completion'], '%')} | "
                         f"{row['_score']:.1f} |")
    lines.append("")
    lines.append("## Recurring patterns among winners")
    lines.append("")
    if winners:
        for field, label in (("hook", "Hook"), ("layout", "Layout"),
                             ("style_preset", "Style"),
                             ("post_time_wib", "Posting hour"),
                             ("hook_variant", "Hook variant")):
            values = defaultdict(int)
            for row in winners:
                values[row.get(field) or "-"] += 1
            common = ", ".join(f"`{v}` (n={c})"
                               for v, c in sorted(values.items(),
                                                  key=lambda kv: -kv[1]))
            lines.append(f"- {label}: {common}")
    else:
        lines.append("No patterns yet — no winners yet.")
    lines.append("")
    lines.append("## Rubric-weight proposals (youtube-clipping calibration)")
    lines.append("")
    lines.append(f"Status: {calib['note']}")
    if calib["eligible"] and calib["proposals"]:
        for p in calib["proposals"]:
            lines.append(f"- {p['criterion']}: proposed weight {p['direction']} "
                         f"(top {p['mean_top']} vs bottom {p['mean_bottom']}) "
                         "— PROPOSAL, not applied")
    elif calib["eligible"]:
        lines.append("- No distinguishing criterion — no proposals.")
    else:
        lines.append("- No proposals yet: sample does not meet "
                     "calibration.md (>= 5 clips with full rubric scores + "
                     "7-day metrics + >= 2 platforms).")
    return "\n".join(lines) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Analyze metrics-log.csv (clip-performance-loop).")
    parser.add_argument("csv_path", help="path to metrics-log.csv")
    parser.add_argument("--min-n", type=int, default=3,
                        help="minimum sample per group (default 3)")
    parser.add_argument("--compare", nargs=2, metavar=("A", "B"),
                        help="compare two variant values, e.g. --compare A B")
    parser.add_argument("--by", default="hook",
                        choices=["hook", "layout", "platform",
                                 "caption_preset", "style_preset",
                                 "hook_variant", "post_time_wib",
                                 "duration"],
                        help="variable compared by --compare "
                             "(default hook)")
    parser.add_argument("--weekly-report",
                        help="write weekly Markdown report to this file")
    parser.add_argument("--period",
                        help="review period, e.g. '2026-12-01 s.d. 2026-12-07'")
    parser.add_argument("--winners",
                        help="write winners file (winners.md) to this path")
    parser.add_argument("--json", action="store_true",
                        help="print result summary as JSON (alongside "
                             "text output)")
    args = parser.parse_args(argv)

    try:
        rows, qa_failures, perf_rows = load_metrics(args.csv_path)
    except FileNotFoundError:
        print(f"ERROR: file not found: {args.csv_path}")
        return 1
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}")
        return 1

    print(f"=== Metrics analysis: {args.csv_path} ===")
    print(f"Total baris: {len(rows)} | published clips (with metrics): "
          f"{len(perf_rows)} | QA failures (unpublished): {len(qa_failures)}")

    if qa_failures:
        print("\n-- QA failures (recorded as data, not discarded) --")
        reasons = defaultdict(int)
        for row in qa_failures:
            reasons[(row.get("qa_result") or "").strip()] += 1
            print(f"  {row.get('clip_id')}: {row.get('qa_result')}"
                  f" — {row.get('notes') or ''}")
        for reason, count in sorted(reasons.items()):
            if count >= 2:
                print(f"  PATTERN: '{reason}' appears {count}x this week — "
                      f"fix the production step, not just the clip.")

    if not perf_rows:
        print("\nNo published clips with metrics — nothing to "
              "analyze.")
        return 0

    scores = [r["_score"] for r in perf_rows]
    overall_mean = sum(scores) / len(scores)
    overall_median = median(scores)
    _, _, _, iqr_all = median_iqr(scores)
    print(f"\nMean combined score (retention+completion)/2: "
          f"{overall_mean:.1f} | median: {overall_median:.1f} "
          f"(IQR {fmt(iqr_all)})")

    ranked = sorted(perf_rows, key=lambda r: r["_score"], reverse=True)
    print("\n-- Best clips (highest combined score) --")
    for row in ranked[:3]:
        print(f"  {row.get('clip_id')} [{row.get('platform')} "
              f"{row.get('post_time_wib')} WIB, hook={row.get('hook')}, "
              f"{row.get('duration_s')} dtk, {row.get('layout')}] "
              f"retention {fmt(row['_retention'], '%')}, "
              f"completion {fmt(row['_completion'], '%')}, "
              f"views {fmt(row['_views'])}")
    print("\n-- Worst clips (lowest combined score) --")
    for row in ranked[-3:][::-1]:
        print(f"  {row.get('clip_id')} [{row.get('platform')} "
              f"{row.get('post_time_wib')} WIB, hook={row.get('hook')}, "
              f"{row.get('duration_s')} dtk, {row.get('layout')}] "
              f"retention {fmt(row['_retention'], '%')}, "
              f"completion {fmt(row['_completion'], '%')}, "
              f"views {fmt(row['_views'])}")

    # Combined-score outliers (1,5x IQR fence) — only if n >= 5.
    outliers = detect_outliers(perf_rows)
    if len(perf_rows) >= 5:
        print("\n-- Outliers (1,5x IQR fence on combined score) --")
        if outliers:
            for clip_id, score, direction in outliers:
                print(f"  {clip_id}: score {score:.1f} ({direction} of "
                      "fence) — first check for a technical/data cause "
                      "before using it as pattern evidence.")
        else:
            print("  No outliers.")

    print_group("Pattern by hook",
                group_stats(perf_rows, lambda r: r.get("hook") or "?"),
                args.min_n, overall_median)
    print_group("Pattern by posting hour (WIB)",
                group_stats(perf_rows, lambda r: r.get("post_time_wib") or "?"),
                args.min_n, overall_median)
    print_group("Pattern by duration",
                group_stats(perf_rows, lambda r: duration_bucket(r["_duration"])),
                args.min_n, overall_median)
    print_group("Pattern by layout",
                group_stats(perf_rows, lambda r: r.get("layout") or "?"),
                args.min_n, overall_median)
    print_group("Pattern by platform",
                group_stats(perf_rows, lambda r: r.get("platform") or "?"),
                args.min_n, overall_median)
    print_group("Pattern by caption preset",
                group_stats(perf_rows, lambda r: r.get("caption_preset") or "?"),
                args.min_n, overall_median)
    # New §5.7 groups — only if the column is filled in some rows.
    if any((r.get("style_preset") or "").strip() for r in perf_rows):
        print_group("Pattern by style/preset",
                    group_stats(perf_rows, lambda r: r.get("style_preset") or "?"),
                    args.min_n, overall_median)
    if any((r.get("hook_variant") or "").strip() for r in perf_rows):
        print_group("Pattern by hook variant",
                    group_stats(perf_rows, lambda r: r.get("hook_variant") or "?"),
                    args.min_n, overall_median)
    if any(r["_cuts"] is not None for r in perf_rows):
        print_group("Pattern by cut count",
                    group_stats(perf_rows, lambda r: cut_bucket(r["_cuts"])),
                    args.min_n, overall_median)
    if any(r["_qa_score"] is not None for r in perf_rows):
        print_group("Pattern by QA score",
                    group_stats(perf_rows, lambda r: qa_bucket(r["_qa_score"])),
                    args.min_n, overall_median)

    # Two-variant comparison (simple Mann-Whitney U test).
    if args.compare:
        key_fns = {
            "hook": lambda r: r.get("hook") or "?",
            "layout": lambda r: r.get("layout") or "?",
            "platform": lambda r: r.get("platform") or "?",
            "caption_preset": lambda r: r.get("caption_preset") or "?",
            "style_preset": lambda r: r.get("style_preset") or "?",
            "hook_variant": lambda r: r.get("hook_variant") or "?",
            "post_time_wib": lambda r: r.get("post_time_wib") or "?",
            "duration": lambda r: duration_bucket(r["_duration"]),
        }
        comp = compare_groups(perf_rows, key_fns[args.by],
                              args.compare[0], args.compare[1])
        print(f"\n-- Variant comparison ({args.by}: {comp['a']} vs "
              f"{comp['b']}) --")
        print(f"  n: {comp['n_a']} vs {comp['n_b']} | "
              f"median score: {fmt(comp.get('median_a'))} vs "
              f"{fmt(comp.get('median_b'))} | median difference: "
              f"{fmt(comp.get('diff'))}")
        if comp.get("test"):
            t = comp["test"]
            print(f"  Mann-Whitney U: U={t['u']}, z={t['z']}, p={t['p']}")
            if t["warning"]:
                print(f"  WARNING: {t['warning']}")
        print(f"  Verdict: {comp['verdict']} — {comp.get('reason', '')}")

    # Whop payout: actual vs estimate, only if both columns filled.
    payout_rows = [r for r in rows
                   if to_float(r.get("payout_estimate_usd")) is not None
                   and to_float(r.get("payout_actual_usd")) is not None]
    if payout_rows:
        print("\n-- Whop payout: actual vs estimate --")
        by_campaign = defaultdict(list)
        for row in payout_rows:
            by_campaign[row.get("campaign") or "?"].append(row)
        for campaign, members in sorted(by_campaign.items()):
            est = sum(to_float(m["payout_estimate_usd"]) for m in members)
            act = sum(to_float(m["payout_actual_usd"]) for m in members)
            print(f"  {campaign}: n={len(members)}, total estimate "
                  f"US${est:.2f}, total actual US${act:.2f}, "
                  f"difference US${act - est:+.2f}")
    else:
        print("\n-- Whop payout: no clips with estimate + actual "
              "filled yet --")

    # Rubric-weight calibration — status + proposals only if eligible.
    calib = calibration_status(perf_rows)
    print("\n-- Rubric-weight calibration (youtube-clipping) --")
    print(f"  Status: {calib['note']}")
    for p in calib["proposals"]:
        print(f"  PROPOSAL: {p['criterion']} — weight {p['direction']} "
              f"(top {p['mean_top']} vs bottom {p['mean_bottom']})")

    # This week's winners (brief in console; full in winners.md).
    winners, winners_note = find_winners(perf_rows, min_n=args.min_n)
    print("\n-- This week's winners --")
    print(f"  {winners_note}")
    for row in winners:
        print(f"  {row.get('clip_id')} [{row.get('platform')}, "
              f"hook={row.get('hook')}, {row.get('duration_s')} dtk, "
              f"layout={row.get('layout')}] score {row['_score']:.1f}")

    if args.weekly_report:
        report = render_weekly_report(args.csv_path, rows, qa_failures,
                                      perf_rows, args.period, args.min_n)
        with open(args.weekly_report, "w", encoding="utf-8") as f:
            f.write(report)
        print(f"\nWeekly report written to {args.weekly_report}")
    if args.winners:
        text = render_winners_md(args.csv_path, perf_rows, args.min_n)
        with open(args.winners, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"Winners file written to {args.winners}")

    print("\nNote: advice above uses median score + rough threshold "
          "(+/-5 points from median) and n >= %d. Final decisions stay in "
          "the weekly review (SKILL.md §5) — read each clip's context before "
          "deciding." % args.min_n)

    if args.json:
        print("\n-- JSON --")
        print(json.dumps({
            "csv": args.csv_path, "n_rows": len(rows),
            "n_perf": len(perf_rows), "n_qa_fail": len(qa_failures),
            "overall_median_score": overall_median,
            "overall_mean_score": round(overall_mean, 1),
            "outliers": [[c, round(s, 1), d] for c, s, d in outliers],
            "winners": [w.get("clip_id") for w in winners],
            "calibration": calib,
        }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
