#!/usr/bin/env python3
"""Import + analyze retention curves — clip-performance-loop.

Reads a retention curve from a LOCAL CSV file, marks drop-off points and
maps them to clip seconds + edit suggestions. Stdlib only (csv, argparse, json).

TWO INPUT SHAPES (both local files; no API, no credentials):
  A. Generic per-second: `second` column (+ `retention_pct` or
     `audience_pct`). One row per second (or per second bucket).
  B. YouTube Analytics API: `elapsedVideoTimeRatio` column (0,01–1,0) +
     `audienceWatchRatio` (0–1, can exceed 1 if viewers replay) +
     optional `relativeRetentionPerformance` (0–1; 0,5 = median of similar
     videos). `--duration` (seconds) REQUIRED to convert ratio -> seconds.
     These are official YouTube API dimension/metric names (see
     references/retention-curve.md); the CSV is made by the user from their
     own API query results — the script does not call the API.

  TikTok / Instagram do NOT provide per-second retention curves in their
  CSV exports [perlu-verifikasi]: TikTok only gives average watch duration
  + "watched full video rate"; IG only average watch duration (API).
  For those platforms curves CANNOT be imported — use aggregate metrics
  in metrics-log.csv only, do not invent curves.

HONESTY:
  - A curve explains WHEN viewers leave, not WHY. Edit suggestions here
    are hypotheses to check manually at that second ("check for dead
    air / topic change / missing caption at second X"), not diagnoses.
  - Drop-off is the DIFFERENCE between consecutive points (percentage
    points). Default threshold `--min-drop 5` points = repo working
    threshold, NOT an official platform threshold (platforms publish none).
  - Curves from videos with very few views are unstable — the script
    writes n points + range, and refuses to conclude if points < 5.

Usage:
    python3 scripts/retention_curve.py kurva.csv --duration 45
    python3 scripts/retention_curve.py kurva-api.csv --duration 45 \\
        --clip-id CONTOH-001 --out retention-report.md
    python3 scripts/retention_curve.py kurva.csv --duration 45 --json
"""

import argparse
import csv
import json
import sys

# Recognized columns (case-insensitive; spaces normalized).
SECOND_COLS = ("second", "elapsed_seconds", "elapsed second",
               "time_s", "timestamp_s", "second_s")
RETENTION_COLS = ("retention_pct", "retention", "audience_pct",
                  "audience_percentage", "retention_percent")
RATIO_TIME_COLS = ("elapsedvideotimeratio", "elapsed_video_time_ratio")
RATIO_RET_COLS = ("audiencewatchratio", "audience_watch_ratio")
RELATIVE_COLS = ("relativeretentionperformance",
                 "relative_retention_performance")


def _norm(name):
    return (name or "").strip().lower().replace(" ", "_")


def _to_float(value):
    if value is None:
        return None
    text = str(value).strip().rstrip("%")
    if not text:
        return None
    try:
        return float(text.replace(",", "."))
    except ValueError:
        return None


def parse_retention_csv(path, duration_s=None):
    """Read curve CSV -> list [(second, retention_%)] sorted ascending.

    Return (points, meta) with meta holding input shape, n points,
    and warnings. Fails (ValueError) if columns unrecognized or
    points < 2.
    """
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            raise ValueError("empty file / no header")
        headers = {_norm(h): h for h in reader.fieldnames if h}
        rows = list(reader)

    def find(candidates):
        for c in candidates:
            if c in headers:
                return headers[c]
        return None

    second_col = find(SECOND_COLS)
    ret_col = find(RETENTION_COLS)
    ratio_time_col = find(RATIO_TIME_COLS)
    ratio_ret_col = find(RATIO_RET_COLS)
    relative_col = find(RELATIVE_COLS)

    points, relative = [], []
    warnings = []
    if second_col and ret_col:
        shape = "per-second"
        for i, row in enumerate(rows, start=2):
            sec = _to_float(row.get(second_col))
            ret = _to_float(row.get(ret_col))
            if sec is None or ret is None:
                warnings.append(f"row {i}: second/retention not readable — "
                                "skipped")
                continue
            points.append((sec, ret))
    elif ratio_time_col and ratio_ret_col:
        shape = "youtube-analytics-api"
        if duration_s is None:
            raise ValueError(
                "YouTube Analytics API format (elapsedVideoTimeRatio) needs "
                "--duration SECONDS to convert ratio to seconds")
        for i, row in enumerate(rows, start=2):
            ratio = _to_float(row.get(ratio_time_col))
            ret = _to_float(row.get(ratio_ret_col))
            if ratio is None or ret is None:
                warnings.append(f"row {i}: ratio not readable — skipped")
                continue
            points.append((ratio * duration_s, ret * 100.0))
            if relative_col:
                rel = _to_float(row.get(relative_col))
                relative.append(rel)
    else:
        raise ValueError(
            "curve columns not recognized. Need (second + retention_pct) "
            "or (elapsedVideoTimeRatio + audienceWatchRatio). Headers "
            f"found: {', '.join(reader.fieldnames)}")

    points.sort()
    # Dedup identical seconds (keep first value).
    deduped = []
    for sec, ret in points:
        if deduped and abs(sec - deduped[-1][0]) < 1e-9:
            continue
        deduped.append((sec, ret))
    if len(deduped) < 2:
        raise ValueError(f"only {len(deduped)} curve points readable — "
                         "need at least 2 points")
    meta = {"shape": shape, "n_points": len(deduped),
            "warnings": warnings,
            "has_relative": bool(relative),
            "relative_median": (sorted(relative)[len(relative) // 2]
                                if relative else None)}
    return deduped, meta


def find_dropoffs(points, min_drop=5.0):
    """Drop-off analysis. Return result dict.

    - drops: consecutive-point differences <= -min_drop, largest first.
    - hook_drop: initial retention (first point) vs point at/nearest <=3 dtk.
    - crossings: first second retention < 50% and < 30% of starting point.
    - bumps: rises between points >= +3 points (possibly rewatched).
    """
    start_sec, start_ret = points[0]
    end_sec, end_ret = points[-1]
    drops = []
    bumps = []
    for (s0, r0), (s1, r1) in zip(points, points[1:]):
        delta = r1 - r0
        if delta <= -min_drop:
            drops.append({"from_s": s0, "to_s": s1, "drop_pp": round(-delta, 1),
                          "ret_before": r0, "ret_after": r1})
        elif delta >= 3.0:
            bumps.append({"from_s": s0, "to_s": s1, "rise_pp": round(delta, 1),
                          "ret_before": r0, "ret_after": r1})
    drops.sort(key=lambda d: d["drop_pp"], reverse=True)

    hook_end = None
    for sec, ret in points:
        if sec <= 3.0:
            hook_end = (sec, ret)
    hook_drop = None
    if hook_end is not None and hook_end[0] > start_sec:
        hook_drop = {"at_s": hook_end[0],
                     "drop_pp": round(start_ret - hook_end[1], 1),
                     "ret_start": start_ret, "ret_at": hook_end[1]}

    crossings = {}
    for label, frac in (("50%", 0.5), ("30%", 0.3)):
        for sec, ret in points:
            if ret < start_ret * frac:
                crossings[label] = sec
                break
    return {
        "start_s": start_sec, "start_ret": start_ret,
        "end_s": end_sec, "end_ret": end_ret,
        "total_drop_pp": round(start_ret - end_ret, 1),
        "drops": drops, "bumps": bumps,
        "hook_drop": hook_drop, "crossings": crossings,
    }


def suggest_edits(analysis, duration_s=None):
    """Drop-off -> edit suggestions. Each suggestion is a HYPOTHESIS to check
    manually at that second — not a diagnosis ("check whether ...")."""
    suggestions = []
    hook = analysis["hook_drop"]
    if hook and hook["drop_pp"] >= 5:
        suggestions.append(
            f"Weak hook at seconds 0–{hook['at_s']:g}: retention fell "
            f"{hook['drop_pp']} points before second {hook['at_s']+1:g}. "
            "Check whether the first 3 seconds already carry the strongest "
            "visual/claim — not a greeting, not throat-clearing. Test another "
            "hook variant (see score_hook.py) before blaming clip content.")
    elif hook:
        suggestions.append(
            f"Hook holds: retention fell only {hook['drop_pp']} points "
            f"in the first 3 seconds. Keep this hook pattern.")
    for d in analysis["drops"][:3]:
        when = f"seconds {d['from_s']:g}–{d['to_s']:g}"
        suggestions.append(
            f"Drop-off of {d['drop_pp']} points at {when} (retention "
            f"{d['ret_before']}% -> {d['ret_after']}%). Check what happens "
            "at that second: pause/dead air? Abrupt topic change? Missing "
            "caption / static visual? If dead air: cut it (remove_deadair.py). "
            "If topic changes: trim the transition or move payoff earlier.")
    for b in analysis["bumps"][:2]:
        suggestions.append(
            f"Rise of {b['rise_pp']} points at seconds {b['from_s']:g}–"
            f"{b['to_s']:g} — this part may be rewatched. "
            "Note what happens at that second as a 'winner' candidate "
            "(hook / moment / style worth repeating).")
    if analysis["crossings"].get("50%") is not None:
        suggestions.append(
            f"Retention crosses 50% of start at second "
            f"{analysis['crossings']['50%']:g} — after this point most "
            "initial viewers have left. If an important payoff sits after that "
            "second, move it earlier or remake it as its own clip.")
    if not analysis["drops"] and not analysis["bumps"]:
        suggestions.append(
            "No drop-off >= threshold in this curve — curve is relatively "
            "flat. If views stay low, the problem may be distribution/"
            "title, not clip content (check published metrics, not the curve).")
    return suggestions


def render_markdown(clip_id, duration_s, points, meta, analysis,
                    suggestions):
    """Retention-curve Markdown report (can paste into weekly-review)."""
    lines = [f"# Retention Curve — {clip_id or 'no ID'}",
             "",
             f"- Clip duration: {duration_s} dtk" if duration_s else
             "- Clip duration: not recorded",
             f"- Input shape: {meta['shape']} (n={meta['n_points']} points)",
             f"- Initial retention: {analysis['start_ret']}% "
             f"(second {analysis['start_s']:g})",
             f"- Final retention: {analysis['end_ret']}% "
             f"(second {analysis['end_s']:g})",
             f"- Total drop: {analysis['total_drop_pp']} points",
             ]
    if meta.get("relative_median") is not None:
        lines.append(
            f"- Relative retention (median vs similar videos): "
            f"{meta['relative_median']:.2f} (0,5 = median; >0,5 = above "
            f"median)")
    lines.append("")
    lines.append("## Largest drop-offs")
    lines.append("")
    if analysis["drops"]:
        lines.append("| From (dtk) | To (dtk) | Drop (points) | Retention |")
        lines.append("|---|---|---|---|")
        for d in analysis["drops"][:5]:
            lines.append(f"| {d['from_s']:g} | {d['to_s']:g} | "
                         f"{d['drop_pp']} | {d['ret_before']}% -> "
                         f"{d['ret_after']}% |")
    else:
        lines.append("No drop-off >= threshold.")
    lines.append("")
    lines.append("## Edit suggestions (hypotheses — check manually at that second)")
    lines.append("")
    for s in suggestions:
        lines.append(f"- {s}")
    lines.append("")
    lines.append("> A curve explains WHEN viewers leave, not WHY. "
                 "Do not change strategy from one curve.")
    for w in meta.get("warnings", []):
        lines.append("")
        lines.append(f"> WARNING: {w}")
    return "\n".join(lines) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Analyze a retention curve from a local CSV "
                    "(per-second or YouTube Analytics API).")
    parser.add_argument("csv_path", help="path to retention-curve CSV")
    parser.add_argument("--duration", type=float, default=None,
                        help="clip duration (seconds) — required for API format "
                             "(elapsedVideoTimeRatio)")
    parser.add_argument("--clip-id", default="",
                        help="clip ID for the report")
    parser.add_argument("--min-drop", type=float, default=5.0,
                        help="drop-off threshold between points, percentage points "
                             "(default 5 — repo working threshold)")
    parser.add_argument("--out",
                        help="write Markdown report to this file")
    parser.add_argument("--json", action="store_true",
                        help="print result as JSON (not text)")
    args = parser.parse_args(argv)

    try:
        points, meta = parse_retention_csv(args.csv_path, args.duration)
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    analysis = find_dropoffs(points, min_drop=args.min_drop)
    suggestions = suggest_edits(analysis, args.duration)

    if args.json:
        print(json.dumps({"clip_id": args.clip_id,
                          "duration_s": args.duration,
                          "meta": meta, "analysis": analysis,
                          "suggestions": suggestions},
                         ensure_ascii=False, indent=2))
        return 0

    report = render_markdown(args.clip_id, args.duration, points, meta,
                             analysis, suggestions)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(report)
        print(f"Retention report written to {args.out}")
    print(report, end="")
    if len(points) < 5:
        print("WARNING: curve has only %d points — do not conclude from "
              "a curve this thin." % len(points), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
