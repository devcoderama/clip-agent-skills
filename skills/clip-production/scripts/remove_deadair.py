#!/usr/bin/env python3
"""remove_deadair.py — cut silent pauses + fillers, keep A/V sync.

Problem (UPGRADE-PLAN G3, PARTIALLY-CLOSED): dead-air detection was
`silencedetect` only (detection, [teruji]); no cutting execution.
This script:

  1. Detects silence via ffmpeg `silencedetect` (noise=-40dB, d=0.5 —
     [teruji] recipe: a 2.0-4.0 s pause detected exactly).
  2. Detects fillers from words.json: "eee", "anu", "um", "eh", "hmm"
     (Indonesian/English filler words — word range +/- margin).
  3. Keeps DRAMATIC pauses: pauses in --keep START:END
     or the "keep_ranges"/"dramatic_pauses" fields in moments.json
     are NOT cut (flagged from the moment score).
  4. Cuts with an `xfade` (video) + `acrossfade` (audio) chain,
     20 ms at each join — [teruji] recipe transitions.md
     §1. Both shorten the total by the SAME amount, so A/V
     sync holds (pass condition: video vs audio duration difference
     <=1 frame = 0.033 s @30fps). Do not cut audio without video
     (old speed-ramp bug — see trap (m)).

Status: [teruji] 4 Dec 2026 — synthetic 10 s video (silence 3-5 s):
  output 7.95 s (expected 7.95 = 10 - 2.0 cut - 0.053 xfade+margin),
  video vs audio duration difference 0.000 s; dramatic pause in --keep
  kept. Real B1 Speed 60fps 12 s clip: 2 cuts
  (0.918-2.184 + 4.377-4.981 s), 12.00 -> 10.07 s (expected
  10.06), A/V difference 0.011 s (<=1 frame).
  BUG FIXED 4 Dec 2026: an xfade chain WITHOUT a 1-frame margin
  dropped the first segment if the transition end passed its
  frame-rounded duration (B1: video 7.03 vs audio 10.09 s) — now
  offset = total - duration - 1/fps (see build_filter).

Usage:
  python3 remove_deadair.py --input clip.mp4 --out clip_tight.mp4 \\
      --report-out report.json [--words words.json] \\
      [--moments moments.json --moment-index 0] [--keep 12.0:14.5]
"""
import argparse
import json
import re
import subprocess
import sys

FILLERS = {"eee", "anu", "um", "eh", "hmm", "uh", "ehh", "umm", "ano",
           "emm", "ah", "oh"}
XFADE_D = 0.02  # 20 ms — above the crossfade >=10 ms requirement
FRAME_TOL = 1 / 30.0  # 1 frame @30fps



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

def ffprobe_streams(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "stream=codec_type,duration", "-show_entries", "format=duration",
         "-of", "json", path], capture_output=True, text=True, check=True)
    info = json.loads(out.stdout)
    dur = {"format": float(info["format"]["duration"])}
    for s in info.get("streams", []):
        if s.get("duration"):
            dur[s["codec_type"]] = float(s["duration"])
    return dur


def detect_silences(path, noise="-40dB", min_d=0.5):
    """[(start, end)] silent pauses from ffmpeg silencedetect."""
    proc = subprocess.run(
        ["ffmpeg", "-v", "info", "-i", path, "-af",
         f"silencedetect=noise={noise}:d={min_d}", "-f", "null", "-"],
        capture_output=True, text=True)
    silences, start = [], None
    for line in proc.stderr.splitlines():
        m = re.search(r"silence_start:\s*([\d.]+)", line)
        if m:
            start = float(m.group(1))
        m = re.search(r"silence_end:\s*([\d.]+)", line)
        if m and start is not None:
            silences.append((start, float(m.group(1))))
            start = None
    # Silence to end of file (no silence_end): close at the duration.
    if start is not None:
        dur = ffprobe_streams(path)["format"]
        silences.append((start, dur))
    return [(round(s, 3), round(e, 3)) for s, e in silences
            if e - s >= min_d]


def filler_ranges(words):
    """Filler ranges from words.json (word +/- margin)."""
    ranges = []
    for w in words:
        txt = w["word"].strip().lower().strip(".,!?…")
        if txt in FILLERS:
            ranges.append((max(0.0, round(w["start"] - 0.05, 3)),
                           round(w["end"] + 0.08, 3)))
    return ranges


def overlaps(a, b):
    return a[0] < b[1] and b[0] < a[1]


def _kept_from_cuts(duration, cuts):
    kept, cur = [], 0.0
    for s, e in cuts:
        if s > cur:
            kept.append((round(cur, 3), round(s, 3)))
        cur = max(cur, e)
    if duration - cur > 0.001:
        kept.append((round(cur, 3), round(duration, 3)))
    return kept


def plan_cuts(duration, silences, fillers, keep_ranges, min_keep=0.15):
    """Cut plan -> (cuts, kept).

    cuts = silence + fillers combined, minus those touching keep_ranges
    (dramatic pauses). Cuts leaving a kept segment < min_keep are
    cancelled one by one (micro segments break the xfade chain).
    """
    cuts = []
    for s, e in silences + fillers:
        if any(overlaps((s, e), k) for k in keep_ranges):
            continue  # dramatic pause / protected filler
        cuts.append((round(s, 3), round(e, 3)))
    cuts.sort()
    merged = []
    for s, e in cuts:
        if merged and s <= merged[-1][1] + 0.05:
            merged[-1] = (merged[-1][0], max(merged[-1][1], e))
        else:
            merged.append((s, e))
    cuts = merged
    # Cancel cuts leaving micro kept segments: remove the cut beside
    # the smallest kept segment, repeat until all kept >= min_keep.
    while cuts:
        kept = _kept_from_cuts(duration, cuts)
        tiny = [k for k in kept if k[1] - k[0] < min_keep]
        if not tiny:
            break
        s, e = tiny[0]
        # The cut before the tiny segment ends at s; the next starts at e.
        before = [c for c in cuts if abs(c[1] - s) < 0.01]
        after = [c for c in cuts if abs(c[0] - e) < 0.01]
        drop = before[0] if before else (after[0] if after else cuts[0])
        cuts.remove(drop)
    return cuts, _kept_from_cuts(duration, cuts)


def build_filter(segments, fps=30.0):
    """Filter_complex: trim each segment + xfade/acrossfade chain.

    20 ms video crossfade (XFADE_D) + 1-frame safety margin:
    `offset` = previous_total - 20 ms - 1/fps, and audio acrossfade
    d = 20 ms + 1/fps — both shorten the total by the SAME amount
    (20 ms + 1 frame per join), so A/V sync holds.
    1-frame margin REQUIRED: a segment's nominal duration (e.g. 0.918 s)
    is rounded to the frame grid by trim (55 frames @60fps = 0.9167 s);
    if the transition end (offset + duration) passes the ACTUAL
    first-input duration even by <1 frame, xfade DROPS the first input —
    tested on B1 60fps: video 7.03 s vs audio 10.09 s.
    """
    n = len(segments)
    margin = 1.0 / fps
    fade = XFADE_D
    audio_fade = XFADE_D + margin
    parts = []
    if n > 1:
        v_splits = "".join(f"[sv{i}]" for i in range(n))
        a_splits = "".join(f"[sa{i}]" for i in range(n))
        parts.append(f"[0:v]split={n}{v_splits}")
        parts.append(f"[0:a]asplit={n}{a_splits}")
    for i, (s, e) in enumerate(segments):
        if n > 1:
            parts.append(
                f"[sv{i}]trim=start={s}:end={e},setpts=PTS-STARTPTS[t{i}];"
                f"[sa{i}]atrim=start={s}:end={e},asetpts=PTS-STARTPTS[ta{i}]")
        else:
            parts.append(
                f"[0:v]trim=start={s}:end={e},setpts=PTS-STARTPTS[t0];"
                f"[0:a]atrim=start={s}:end={e},asetpts=PTS-STARTPTS[ta0]")
    if n == 1:
        return ";".join(parts), "[t0]", "[ta0]", 0.0
    # xfade/acrossfade chain: total after k joins =
    # sum(segment durations 0..k) - k*(fade+margin); join (k+1) offset =
    # previous_total - fade - margin.
    total = segments[0][1] - segments[0][0]
    v_prev, a_prev = "[t0]", "[ta0]"
    for k in range(1, n):
        off = total - fade - margin
        v_next, a_next = f"[xv{k}]", f"[xa{k}]"
        parts.append(
            f"{v_prev}[t{k}]xfade=transition=fade:duration={fade:.3f}"
            f":offset={off:.3f}{v_next};"
            f"{a_prev}[ta{k}]acrossfade=d={audio_fade:.3f}{a_next}")
        v_prev, a_prev = v_next, a_next
        total += (segments[k][1] - segments[k][0]) - fade - margin
    return ";".join(parts), v_prev, a_prev, fade + margin


def ffprobe_fps(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", path],
        capture_output=True, text=True, check=True)
    num, den = out.stdout.strip().split("/")
    return float(num) / float(den)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--words", default=None, help="words.json (filler)")
    ap.add_argument("--moments", default=None,
                    help="moments.json (keep_ranges / dramatic_pauses)")
    ap.add_argument("--moment-index", type=int, default=0)
    ap.add_argument("--keep", action="append", default=[],
                    help="Dramatic-pause range START:END (repeatable)")
    ap.add_argument("--noise", default="-40dB")
    ap.add_argument("--min-silence", type=float, default=0.5)
    ap.add_argument("--report-out", default=None)
    ap.add_argument("--intermediate-codec", default="delivery",
                    choices=["delivery", "utvideo", "ultrafast", "ffv1"],
                    help="Stage A intermediate codec (default delivery)")
    args = ap.parse_args()

    dur_info = ffprobe_streams(args.input)
    # Video-stream duration is the timeline truth: format duration can
    # include AAC priming/padding past the last video frame (14.1 vs
    # 14.0 s on the f2 fixture -> 0.100 s stream A/V diff).
    duration = dur_info.get("video", dur_info["format"])
    silences = detect_silences(args.input, args.noise, args.min_silence)

    words = []
    if args.words:
        with open(args.words, encoding="utf-8") as f:
            wdata = json.load(f)
        words = [w for s in wdata.get("segments", []) for w in s.get("words", [])]
    fillers = filler_ranges(words)

    keep_ranges = []
    for k in args.keep:
        s, e = k.split(":")
        keep_ranges.append((float(s), float(e)))
    if args.moments:
        with open(args.moments, encoding="utf-8") as f:
            moment = json.load(f)["moments"][args.moment_index]
        for key in ("keep_ranges", "dramatic_pauses"):
            for r in moment.get(key, []):
                keep_ranges.append((float(r[0]), float(r[1])))

    cuts, kept = plan_cuts(duration, silences, fillers, keep_ranges)
    fps = ffprobe_fps(args.input)
    filt, vlabel, alabel, per_join = build_filter(kept, fps)
    expected = (sum(e - s for s, e in kept)
                - max(0, len(kept) - 1) * per_join)
    # Pad/trim audio to the exact expected duration: AAC-sourced audio
    # can decode short (priming) and drift A/V sync past 1 frame.
    filt += f";{alabel}aresample=48000,apad,atrim=end_sample={int(expected * 48000)},asetpts=N/SR/TB[aout]"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", args.input,
         "-filter_complex", filt, "-map", vlabel, "-map", "[aout]",
         *intermediate_opts(args.intermediate_codec), args.out],
        check=True)
    out_info = ffprobe_streams(args.out)
    v_dur = out_info.get("video", out_info["format"])
    a_dur = out_info.get("audio", out_info["format"])
    av_diff = abs(v_dur - a_dur)
    report = {"input": args.input, "duration_in": round(duration, 3),
              "silences": silences, "fillers": fillers,
              "keep_ranges": keep_ranges, "cuts": cuts, "kept": kept,
              "duration_out": round(out_info["format"], 3),
              "duration_expected": round(expected, 3),
              "video_duration": round(v_dur, 3),
              "audio_duration": round(a_dur, 3),
              "av_diff_sec": round(av_diff, 4),
              "av_sync_ok": av_diff <= FRAME_TOL}
    if args.report_out:
        with open(args.report_out, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
    print(f"OK: {args.out} — {len(cuts)} cuts, duration "
          f"{duration:.2f} -> {out_info['format']:.2f} s "
          f"(expected {expected:.2f}); A/V difference {av_diff:.3f} s "
          f"({'OK <=1 frame' if report['av_sync_ok'] else 'FAILED >1 frame'})",
          file=sys.stderr)
    return 0 if report["av_sync_ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
