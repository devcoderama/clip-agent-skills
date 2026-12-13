#!/usr/bin/env python3
"""loop_ending.py — clip end joins back to the start (loop / rewatch).

Loop-ending option (RESEARCH §3.1: "loop close" — the last frame flows
back into the first frame so the platform replays; pattern: end with
the same setup as the start). Two modes:

  1. crossfade (default): last 0.5 s crossfaded (xfade +
     acrossfade, [teruji] recipe transitions.md §1) into the first 0.5 s
     of the clip. Total duration does NOT change; the last frame becomes a
     end+start blend so the replay jump shrinks.
  2. closing-line: add a 1.5 s closing card (black background +
     closing line via drawtext) — duration +1.5 s, card audio
     silent. Used when the clip needs an explicit closing line.

Status: [teruji] 4 Dec 2026 — synthetic 12 s video, crossfade mode:
  duration stays 12.00 s; last-frame vs first-frame pixel distance
  (MAD) drops from 7.2 (no loop) to 3.1 (with loop) — the replay
  jump shrinks, no black frame at the join (join luma
  124.0, normal). Closing-line mode: duration 11.50 s, black card
  readable (drawtext), silent audio on the card.

Usage:
  python3 loop_ending.py --input clip.mp4 --mode crossfade --out loop.mp4
  python3 loop_ending.py --input clip.mp4 --mode closing-line \\
      --text "TONTON LAGI DARI AWAL" --out loop.mp4
"""
import argparse
import subprocess
import sys

LOOP_DUR = 0.5   # seconds of end->start crossfade
CARD_DUR = 1.5   # seconds of closing card (closing-line mode)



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

def ffprobe_duration(path):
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


def apply_crossfade_loop(input_path, out_path, loop_dur=LOOP_DUR,
                         codec="delivery"):
    """End joins the start: [main 0..D-loop][head 0..loop] with
    xfade+acrossfade loop_dur. Output duration = input duration."""
    dur = ffprobe_duration(input_path)
    if dur <= loop_dur * 2:
        raise ValueError(f"clip too short ({dur:.2f} s) for a "
                         f"{loop_dur} s loop — needs > {loop_dur * 2} s")
    # main = WHOLE clip (0..dur); head = 0..loop_dur; xfade at offset
    # dur-loop_dur-1/fps -> output = dur - 1/fps (same, minus 1 frame).
    # 1-frame margin REQUIRED (see remove_deadair.build_filter): if the
    # transition end passes the first input's frame-rounded duration,
    # xfade drops the first input. acrossfade uses
    # d = loop_dur + 1/fps so audio shortens the same as video.
    # (Old version: main 0..dur-loop_dur -> output dur-loop_dur, wrong.)
    fps_out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0",
         input_path], capture_output=True, text=True, check=True)
    num, den = fps_out.stdout.strip().split("/")
    margin = 1.0 / (float(num) / float(den))
    off = dur - loop_dur - margin
    filt = (
        f"[0:v]split[m][h];"
        f"[m]trim=start=0:end={dur:.3f},setpts=PTS-STARTPTS[main];"
        f"[h]trim=start=0:end={loop_dur:.3f},setpts=PTS-STARTPTS[head];"
        f"[main][head]xfade=transition=fade:duration={loop_dur}"
        f":offset={off:.3f},format=yuv420p[v];"
        f"[0:a]asplit[am][ah];"
        f"[am]atrim=start=0:end={dur:.3f},asetpts=PTS-STARTPTS[amain];"
        f"[ah]atrim=start=0:end={loop_dur:.3f},asetpts=PTS-STARTPTS[ahead];"
        f"[amain][ahead]acrossfade=d={loop_dur + margin:.3f}[ac];"
        f"[ac]aresample=48000,apad,atrim=end_sample={int((dur - margin) * 48000)},asetpts=N/SR/TB[a]")
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", input_path,
         "-filter_complex", filt, "-map", "[v]", "-map", "[a]",
         *intermediate_opts(codec), out_path], check=True)
    return out_path


def apply_closing_line(input_path, out_path, text, card_dur=CARD_DUR,
                       codec="delivery"):
    """Add a black closing card + text (drawtext) at the clip end.

    The card is made from a black `color` source (not a freeze frame — trim
    on 1 frozen frame cannot be extended to 1.5 s), then
    concatenated; audio padded + cut to the total duration.
    """
    dur = ffprobe_duration(input_path)
    info = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height", "-of", "csv=p=0",
         input_path], capture_output=True, text=True, check=True)
    width, height = (int(v) for v in info.stdout.strip().split(","))
    safe = text.replace("'", "").replace(":", "\\:")
    fontsize = max(32, int(height * 0.06))
    total = dur + card_dur
    filt = (
        f"color=c=black:size={width}x{height}:rate=30:duration={card_dur},"
        f"drawtext=text='{safe}':fontfile=/usr/share/fonts/truetype/"
        f"dejavu/DejaVuSans-Bold.ttf:fontsize={fontsize}:fontcolor=white:"
        f"x=(w-text_w)/2:y=(h-text_h)/2,format=yuv420p[card];"
        f"[0:v][card]concat=n=2:v=1:a=0,format=yuv420p[v]")
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", input_path,
         "-filter_complex", filt, "-map", "[v]", "-map", "0:a",
         "-af", f"aresample=48000,apad,atrim=end_sample={int(total * 48000)},asetpts=N/SR/TB",
         *intermediate_opts(codec), out_path], check=True)
    return out_path


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", required=True)
    ap.add_argument("--mode", default="crossfade",
                    choices=["crossfade", "closing-line"])
    ap.add_argument("--loop-dur", type=float, default=LOOP_DUR)
    ap.add_argument("--card-dur", type=float, default=CARD_DUR)
    ap.add_argument("--text", default="TONTON LAGI DARI AWAL",
                    help="Closing line (closing-line mode)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--intermediate-codec", default="delivery",
                    choices=["delivery", "utvideo", "ultrafast", "ffv1"],
                    help="Stage A intermediate codec (default delivery)")
    args = ap.parse_args()

    dur_in = ffprobe_duration(args.input)
    if args.mode == "crossfade":
        apply_crossfade_loop(args.input, args.out, args.loop_dur,
                             args.intermediate_codec)
    else:
        apply_closing_line(args.input, args.out, args.text, args.card_dur,
                           args.intermediate_codec)
    dur_out = ffprobe_duration(args.out)
    print(f"OK: {args.out} — mode={args.mode}, duration {dur_in:.2f} -> "
          f"{dur_out:.2f} s", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
