#!/usr/bin/env python3
"""hook_reorder.py — move the strongest moment (hook) to seconds 0-3.

Problem (UPGRADE-PLAN G2, PARTIALLY-CLOSED): cold open / hook reorder
was text instructions in SKILL.md only; no execution. This script:

  1. Determines the hook window: explicit (--hook-start/--hook-end) or
     automatic from words.json (the 3 s window with the highest word
     density — an energy/intonation proxy; the real hook score belongs to
     score_hook.py in fyp-strategy).
  2. Decides whether to reorder: a hook starting >3 s in whose
     score (from moments.json, if present) beats the opening score
     -> reorder; if the hook is already at 0-3 s -> copy as-is.
  3. Re-renders: [hook][start-to-hook][rest] via trim + concat
     (video+audio cut with the SAME ranges -> A/V sync
     preserved). No crossfade between segments (hard cut = repo default).
  4. Optional --ass-out: writes an ASS file with the hook-text event
     0-3 s (Hook style, top position in the safe zone) via make_ass.py
     — used by render_clip.sh after reordering.

Status: [teruji] 4 Dec 2026 — synthetic 12 s clip (hook 8-11 s):
  output 12.0 s, segment order correct (hook frame at t=0-3),
  video vs audio duration difference <=1 frame. Real-clip test (B1 Speed
  GTA 6, 52 s): see references/hook-pacing-reframe.md §1.

Usage:
  python3 hook_reorder.py --input clip.mp4 --moments moments.json \\
      --moment-index 0 --words words.json --out clip_hook.mp4 \\
      --plan-out plan.json [--ass-out hook.ass] [--hook-text "TEKS"]
  python3 hook_reorder.py --input clip.mp4 --hook-start 8 --hook-end 11 \\
      --out clip_hook.mp4 --plan-out plan.json
"""
import argparse
import json
import os
import subprocess
import sys

HOOK_LEN = 3.0  # seconds — hook must appear at 0-3 s (RESEARCH §3.1)



def intermediate_opts(codec):
    """Stage A intermediate encode options (delivery = legacy fast+AAC)."""
    if codec == "utvideo":
        return ["-c:v", "utvideo", "-pix_fmt", "yuv420p",
                "-c:a", "pcm_s16le", "-ar", "48000"]
    if codec == "ultrafast":
        return ["-c:v", "libx264", "-preset", "ultrafast", "-crf", "12",
                "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", "-ar", "48000"]
    if codec == "ffv1":
        return ["-c:v", "ffv1", "-level", "3", "-pix_fmt", "yuv420p",
                "-c:a", "pcm_s16le", "-ar", "48000"]
    return ["-c:v", "libx264", "-preset", "fast", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-ar", "48000"]

def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def words_from_file(wdata):
    """Words from a transcribe_words.py words.json."""
    return [w for s in wdata.get("segments", []) for w in s.get("words", [])]


def auto_hook_window(words, hook_len=HOOK_LEN):
    """Automatic hook window: the `hook_len` s window with the most words.

    Returns (start, end) relative to the clip start, or None if
    there are no words. A simple proxy — the semantic hook score belongs to
    score_hook.py (fyp-strategy).
    """
    if not words:
        return None
    starts = [w["start"] for w in words]
    best_start, best_n = None, -1
    for w in words:
        s = w["start"]
        n = sum(1 for t in starts if s <= t < s + hook_len)
        if n > best_n:
            best_start, best_n = s, n
    if best_start is None:
        return None
    return (round(best_start, 3), round(best_start + hook_len, 3))


def decide_reorder(moment, hook_start, hook_end):
    """Reorder needed? Yes if the hook starts after 3 s.

    If moments.json carries per-moment scores, compare the hook score
    (optional "hook_score" field) with the opening score ("score"): reorder
    only if hook_score > score. No scores -> decide from position.
    """
    if hook_start is None:
        return False, "no hook window"
    if hook_start <= HOOK_LEN:
        return False, f"hook already at 0-3 s (starts {hook_start} s)"
    hook_score = moment.get("hook_score") if moment else None
    opening_score = moment.get("score") if moment else None
    if hook_score is not None and opening_score is not None:
        if hook_score <= opening_score:
            return False, (f"hook_score {hook_score} <= opening score "
                           f"{opening_score} — no reorder")
    return True, f"hook {hook_start}-{hook_end} s moved to 0-3 s"


def plan_segments(duration, hook_start, hook_end):
    """Reordered segment list (start, end): [hook][front][rest].

    Empty / out-of-duration segments are dropped; touching segments
    are merged. If hook_start <= 0 -> no reorder (one segment).
    """
    if hook_start is None or hook_start <= 0:
        return [(0.0, duration)]
    hook_end = min(hook_end, duration)
    raw = [(hook_start, hook_end), (0.0, hook_start), (hook_end, duration)]
    segs, merged = [], []
    for s, e in raw:
        if e - s > 0.05:  # drop segments <50 ms (boundary artifacts)
            segs.append((round(s, 3), round(e, 3)))
    for s, e in segs:
        if merged and abs(merged[-1][1] - s) < 0.001:
            merged[-1] = (merged[-1][0], e)
        else:
            merged.append((s, e))
    return merged


def ffprobe_duration(path):
    # Video-stream duration (format can include AAC padding past video).
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=duration", "-show_entries",
         "format=duration", "-of", "csv=p=0", path],
        capture_output=True, text=True, check=True)
    # MKV stream duration is N/A; format duration is the fallback.
    for line in out.stdout.splitlines():
        try:
            return float(line.strip())
        except ValueError:
            continue
    raise ValueError(f"no duration in ffprobe output for {path}")


def render_reordered(input_path, segments, out_path, codec="delivery"):
    """Render segments in order in ONE filter_complex pass.

    Each segment's video+audio is cut with the same range
    (trim + atrim + setpts/asetpts) then joined with the `concat` filter
    and encoded once. One pass = no AAC priming accumulation
    per segment (a 3-segment concat-demuxer trial gave a video vs
    audio duration difference of 0.046 s — over 1 frame; one pass
    gives <=0.02 s). A/V sync holds because each segment's video and
    audio durations are identical.
    """
    n = len(segments)
    parts = [f"[0:v]split={n}" + "".join(f"[sv{i}]" for i in range(n)),
             f"[0:a]asplit={n}" + "".join(f"[sa{i}]" for i in range(n))]
    for i, (s, e) in enumerate(segments):
        parts.append(
            f"[sv{i}]trim=start={s}:end={e},setpts=PTS-STARTPTS[v{i}];"
            f"[sa{i}]atrim=start={s}:end={e},asetpts=PTS-STARTPTS[a{i}]")
    joins = "".join(f"[v{i}][a{i}]" for i in range(n))
    total = sum(e - s for s, e in segments)
    filt = (";".join(parts)
            + f";{joins}concat=n={n}:v=1:a=1[v][ac]"
            + f";[ac]aresample=48000,apad,atrim=end_sample={int(total * 48000)},asetpts=N/SR/TB[a]")
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", input_path,
         "-filter_complex", filt, "-map", "[v]", "-map", "[a]",
         *intermediate_opts(codec), out_path], check=True)
    return out_path


def write_hook_ass(hook_text, out_path, preset="cross-post"):
    """Write an ASS with ONLY the 0-3 s hook-text event (Hook style).

    Uses make_ass.py build_ass (single source of truth for the Hook style:
    Montserrat ExtraBold 100, Alignment 8 / top position, MarginV 300
    — tested on the real B1 clip: text y~313-383, inside the safe zone).
    empty words -> only the hook event is written.
    """
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, here)
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "make_ass_mod", os.path.join(here, "make_ass.py"))
    make_ass = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(make_ass)
    moment = {"start": 0.0, "end": HOOK_LEN, "score": 0}
    ass = make_ass.build_ass(moment, [], preset, hook_text=hook_text)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(ass)
    return out_path


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", required=True, help="Source clip video")
    ap.add_argument("--moments", default=None, help="moments.json (optional)")
    ap.add_argument("--moment-index", type=int, default=0)
    ap.add_argument("--words", default=None,
                    help="words.json (for automatic hook detection)")
    ap.add_argument("--hook-start", type=float, default=None,
                    help="Hook window start, s (explicit, wins over auto)")
    ap.add_argument("--hook-end", type=float, default=None,
                    help="Hook window end, s")
    ap.add_argument("--out", required=True, help="Output video (reordered)")
    ap.add_argument("--plan-out", default=None, help="Reorder plan JSON")
    ap.add_argument("--hook-text", default=None, help="Hook text (ASS 0-3 s)")
    ap.add_argument("--ass-out", default=None,
                    help="Hook-text ASS file (needs --hook-text)")
    ap.add_argument("--preset", default="cross-post",
                    choices=["shorts-only", "cross-post"],
                    help="Hook ASS caption preset (default cross-post)")
    ap.add_argument("--intermediate-codec", default="delivery",
                    choices=["delivery", "utvideo", "ultrafast", "ffv1"],
                    help="Stage A intermediate codec (default delivery)")
    args = ap.parse_args()

    duration = ffprobe_duration(args.input)
    moment = None
    if args.moments:
        moment = load_json(args.moments)["moments"][args.moment_index]

    if args.hook_start is not None:
        hs = args.hook_start
        he = args.hook_end if args.hook_end is not None else hs + HOOK_LEN
    elif args.words:
        words = words_from_file(load_json(args.words))
        win = auto_hook_window(words)
        if win is None:
            print("FAILED: no words in words.json for hook detection",
                  file=sys.stderr)
            return 2
        hs, he = win
    elif moment and moment.get("hook_start") is not None:
        hs = float(moment["hook_start"])
        he = float(moment.get("hook_end", hs + HOOK_LEN))
    else:
        print("FAILED: give --hook-start/--hook-end, --words, or "
              "moments.json with hook_start", file=sys.stderr)
        return 2
    if not (0 <= hs < he <= duration + 0.05):
        print(f"FAILED: hook window {hs}-{he} outside duration {duration:.2f} s",
              file=sys.stderr)
        return 2

    need, reason = decide_reorder(moment, hs, he)
    segments = plan_segments(duration, hs, he) if need else [(0.0, duration)]
    plan = {"input": args.input, "duration": round(duration, 3),
            "hook": [hs, he], "reorder": need, "reason": reason,
            "segments": [[s, e] for s, e in segments]}
    if args.plan_out:
        with open(args.plan_out, "w", encoding="utf-8") as f:
            json.dump(plan, f, ensure_ascii=False, indent=2)

    render_reordered(args.input, segments, args.out,
                     args.intermediate_codec)
    out_dur = ffprobe_duration(args.out)
    print(f"OK: {args.out} — reorder={need} ({reason}); duration "
          f"{duration:.2f} -> {out_dur:.2f} s, {len(segments)} segments",
          file=sys.stderr)
    if abs(out_dur - duration) > 0.15:
        print(f"WARNING: duration changed {duration:.2f} -> {out_dur:.2f} "
              "(limit 0.15 s)", file=sys.stderr)

    if args.ass_out:
        if not args.hook_text:
            print("FAILED: --ass-out needs --hook-text", file=sys.stderr)
            return 2
        write_hook_ass(args.hook_text, args.ass_out, preset=args.preset)
        print(f"OK: {args.ass_out} — hook text 0-3 s", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
