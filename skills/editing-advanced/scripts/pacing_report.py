#!/usr/bin/env python3
"""pacing_report.py — measure short-form clip pacing from a shot/cut list.

Computes cuts/minute, longest shot duration, longest interval without a
visual change, and transition density; warns on a static shot >3 seconds
or >1 transition per 5 seconds (editing-advanced SKILL.md §2 rules: cut
every 1-2 seconds, visual change every 1-3 seconds, max 1 transition
per ~5 seconds).

Input (one of):
  --shots FILE.json   shot list: [{"start": 0.0, "end": 2.5}, ...]
                      or {"shots": [...], "duration": 30.0}
  --cuts FILE.json    cut-time list: {"cuts": [2.5, 5.0], "duration": 30.0}
                      or just [2.5, 5.0] (duration via --duration)
  --video FILE.mp4    automatic cut detection: ffprobe (duration) + ffmpeg
                      scene detection (select='gt(scene,TH)').

Output: JSON (--json FILE, or stdout without --json) + a human summary
to stdout. Exit 0 with no warnings; with --fail-on-warning, exit 1 if
there are warnings (used by the QA gate).

Measurement honesty [teruji — synthetic data + synthetic video, 4 Dec 2026]:
- From --shots/--cuts, "visual change" = CUT (shot boundary). A long shot
  containing camera movement/zoom inside it is NOT detected as a change —
  the report calls it a "shot without a cut", not a "static frame". For
  visual change INSIDE a shot, use --video (scene detection measures
  frame-content change, not just edit cuts).
- From --video, the default scene threshold is 0.4 (scenedetect uses a
  different threshold; this number is only for the ffmpeg `select`
  filter). This value is [perlu-verifikasi] on real footage — calibrate
  in Phase 3.

Usage:
  python3 pacing_report.py --shots shots.json
  python3 pacing_report.py --cuts cuts.json --duration 36
  python3 pacing_report.py --video clip.mp4 --json pacing.json
  python3 pacing_report.py --video clip.mp4 --fail-on-warning
"""

import argparse
import json
import math
import re
import subprocess
import sys

# Thresholds from SKILL.md §2 (not universal platform numbers — repo rules).
MAX_STATIC_SEC = 3.0        # shot without visual change >3s = warning
MAX_TRANSITIONS_PER_5S = 1  # >1 transition in a 5s window = warning
TARGET_CHANGE_EVERY_SEC = 4.0  # visual change at least every ~4s


def shots_from_cuts(cuts, duration):
    """Build a shot list from cut times + total duration."""
    cuts = sorted(float(c) for c in cuts)
    cuts = [c for c in cuts if 0 < c < duration]
    bounds = [0.0] + cuts + [float(duration)]
    return [
        {"start": bounds[i], "end": bounds[i + 1]}
        for i in range(len(bounds) - 1)
        if bounds[i + 1] > bounds[i]
    ]


def load_shots(path, duration_arg=None):
    """Read --shots/--cuts JSON; return (shots, duration)."""
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, dict) and "shots" in data:
        shots = data["shots"]
        duration = float(data.get("duration", duration_arg or 0) or 0)
    elif isinstance(data, dict) and "cuts" in data:
        duration = float(data.get("duration", duration_arg or 0) or 0)
        if not duration:
            raise ValueError("duration required: set 'duration' in the JSON or --duration")
        return shots_from_cuts(data["cuts"], duration), duration
    elif isinstance(data, list) and data and isinstance(data[0], dict):
        shots = data
        duration = float(duration_arg or max(s["end"] for s in shots))
    elif isinstance(data, list):
        if not duration_arg:
            raise ValueError("duration required: --duration for a plain cut list")
        return shots_from_cuts(data, float(duration_arg)), float(duration_arg)
    else:
        raise ValueError("unknown JSON format: use {shots:[...]} or {cuts:[...]}")
    shots = [
        {"start": float(s["start"]), "end": float(s["end"]),
         **({"transition": s["transition"]} if "transition" in s else {})}
        for s in shots
    ]
    shots.sort(key=lambda s: s["start"])
    if not duration:
        duration = max(s["end"] for s in shots)
    return shots, float(duration)


def probe_duration(video):
    """Video duration (seconds) via ffprobe; None on failure."""
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "json", video],
        capture_output=True, text=True, timeout=120,
    )
    if r.returncode != 0:
        return None
    try:
        return float(json.loads(r.stdout)["format"]["duration"])
    except (KeyError, ValueError, TypeError):
        return None


def detect_scene_changes(video, threshold=0.4):
    """Scene-change times (seconds) via ffmpeg select/showinfo.

    Returns the list of pts_time where the scene score > threshold. The
    first frame (t=0) does not count as a change.
    """
    vf = f"select='gt(scene,{threshold})',showinfo"
    r = subprocess.run(
        ["ffmpeg", "-v", "info", "-i", video, "-vf", vf,
         "-f", "null", "-"],
        capture_output=True, text=True, timeout=600,
    )
    times = []
    for line in r.stderr.splitlines():
        m = re.search(r"showinfo.*pts_time:([0-9.]+)", line)
        if m:
            t = float(m.group(1))
            if t > 0.05:
                times.append(t)
    return sorted(times)


def max_transitions_in_window(cuts, window_sec=5.0):
    """Most cuts inside a sliding `window_sec`-second window."""
    best = 0
    for i, t in enumerate(cuts):
        j = i
        while j < len(cuts) and cuts[j] - t < window_sec:
            j += 1
        best = max(best, j - i)
    return best


# `transition` values on a shot boundary that COUNT as effect transitions
# (not hard cuts): "whip", "zoom", "slide", "fade", "dip", "xfade", ...
# Hard cuts ("cut"/"hard"/empty) do NOT count — the "max 1 transition per
# ~5 seconds" rule applies to effect transitions, while tight cuts every
# 1-2 seconds use hard cuts (SKILL.md §2 principle 1).
def is_effect_transition(shot):
    t = str(shot.get("transition") or "").strip().lower()
    return t not in ("", "cut", "hard", "hardcut", "hard-cut", "none")


def analyze_shots(shots, duration):
    """Compute pacing metrics from a shot list + duration. Pure function."""
    if duration <= 0:
        raise ValueError("duration must be > 0")
    if not shots:
        raise ValueError("empty shot list")
    durations = [s["end"] - s["start"] for s in shots]
    cuts = sorted(s["start"] for s in shots[1:])
    n_cuts = len(cuts)
    cuts_per_minute = n_cuts / duration * 60.0
    longest_shot = max(durations)
    mean_shot = sum(durations) / len(durations)
    # Interval without visual change = distance between cuts (including
    # 0 to the first cut and the last cut to the end of the video).
    bounds = [0.0] + cuts + [float(duration)]
    gaps = [bounds[i + 1] - bounds[i] for i in range(len(bounds) - 1)]
    longest_gap = max(gaps)
    max_cuts_5s = max_transitions_in_window(cuts, 5.0)
    # Only effect transitions (not hard cuts) count for the "max 1
    # transition per 5 seconds" rule. If shots carry no transition-type
    # info, this metric is None and there is NO warning of this kind.
    fx_cuts = sorted(s["start"] for s in shots[1:] if is_effect_transition(s))
    has_fx_info = any("transition" in s for s in shots[1:])
    max_in_5s = max_transitions_in_window(fx_cuts, 5.0) if has_fx_info else None

    warnings = []
    static_shots = [s for s in shots if s["end"] - s["start"] > MAX_STATIC_SEC]
    for s in static_shots:
        warnings.append({
            "code": "LONG_STATIC_SHOT",
            "message": (
                f"static shot {s['start']:.2f}-{s['end']:.2f}s "
                f"({s['end'] - s['start']:.2f}s without a cut, threshold {MAX_STATIC_SEC}s)"
            ),
            "start": s["start"],
            "end": s["end"],
        })
    if has_fx_info and max_in_5s is not None and max_in_5s > MAX_TRANSITIONS_PER_5S:
        warnings.append({
            "code": "TOO_MANY_TRANSITIONS",
            "message": (
                f"{max_in_5s} effect transitions in one 5-second window "
                f"(max {MAX_TRANSITIONS_PER_5S}) — tight cuts are fine, "
                "but reduce the transition effects (use hard cuts)"
            ),
        })
    if longest_gap > TARGET_CHANGE_EVERY_SEC:
        warnings.append({
            "code": "SPARSE_VISUAL_CHANGE",
            "message": (
                f"longest interval without visual change {longest_gap:.2f}s "
                f"(target every <= {TARGET_CHANGE_EVERY_SEC}s) — add a "
                "cut/text/zoom or drop those seconds"
            ),
        })

    return {
        "duration_sec": round(float(duration), 3),
        "num_shots": len(shots),
        "num_cuts": n_cuts,
        "cuts_per_minute": round(cuts_per_minute, 2),
        "mean_shot_sec": round(mean_shot, 3),
        "longest_shot_sec": round(longest_shot, 3),
        "longest_gap_no_visual_change_sec": round(longest_gap, 3),
        "max_cuts_per_5s": max_cuts_5s,
        "max_transitions_per_5s": max_in_5s,
        "transition_info_present": has_fx_info,
        "warnings": warnings,
        "passed": not warnings,
    }


def format_summary(report, source):
    """One-screen human summary."""
    lines = [
        f"Pacing: {source}",
        f"  duration {report['duration_sec']}s, {report['num_shots']} shots, "
        f"{report['num_cuts']} cuts ({report['cuts_per_minute']} cuts/minute)",
        f"  mean shot {report['mean_shot_sec']}s, "
        f"longest {report['longest_shot_sec']}s",
        f"  longest interval without visual change: "
        f"{report['longest_gap_no_visual_change_sec']}s",
        f"  most cuts per 5s: {report['max_cuts_per_5s']} "
        f"(tight hard cuts every 1-2s are fine; effect transitions are limited)",
    ]
    fx = report["max_transitions_per_5s"]
    lines.append(
        f"  most effect transitions per 5s: "
        f"{fx if fx is not None else 'unknown (shots carry no transition-type info)'}"
    )
    if report["passed"]:
        lines.append("  PASS — no pacing warnings.")
    else:
        lines.append(f"  {len(report['warnings'])} warnings:")
        for w in report["warnings"]:
            lines.append(f"    [{w['code']}] {w['message']}")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Short-form clip pacing report (cuts/minute, longest "
                    "shot, interval without visual change).")
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--shots", help="JSON shot list {shots:[{start,end}]}")
    src.add_argument("--cuts", help="JSON cut-time list {cuts:[...]}")
    src.add_argument("--video", help="video: automatic cut detection (ffprobe+ffmpeg)")
    ap.add_argument("--duration", type=float, help="total duration (s) if the JSON does not provide it")
    ap.add_argument("--scene-threshold", type=float, default=0.4,
                    help="ffmpeg scene threshold for --video (default 0.4)")
    ap.add_argument("--json", help="write the JSON report to this file")
    ap.add_argument("--fail-on-warning", action="store_true",
                    help="exit 1 if there are warnings (for the QA gate)")
    args = ap.parse_args(argv)

    if args.video:
        duration = probe_duration(args.video)
        if duration is None:
            print(f"error: ffprobe failed to read {args.video}", file=sys.stderr)
            return 2
        cuts = detect_scene_changes(args.video, args.scene_threshold)
        shots = shots_from_cuts(cuts, duration)
        source = f"{args.video} (scene detection, threshold {args.scene_threshold})"
    else:
        try:
            shots, duration = load_shots(args.shots or args.cuts, args.duration)
        except ValueError as e:
            print(f"error: {e}", file=sys.stderr)
            return 2
        source = args.shots or args.cuts

    try:
        report = analyze_shots(shots, duration)
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    report["source"] = source
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
    print(format_summary(report, source))
    if args.json:
        print(f"  JSON: {args.json}")
    if args.fail_on_warning and not report["passed"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
