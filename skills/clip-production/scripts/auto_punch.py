#!/usr/bin/env python3
"""auto_punch.py — automatic zoom punch-in / pattern interrupt.

Problem (UPGRADE-PLAN G3, PARTIALLY-CLOSED): pacing rules were text
only; there was no auto-zoom execution. This script:

  1. Measures per-word voice energy (RMS from 16 kHz mono WAV) +
     matches emphasis keywords (Indonesian: "banget", "gila",
     "paling", "jangan", "wajib", ...).
  2. Picks punch points at least 5 s apart
     (max 1 transition style per +-5 s — transitions.md) — greedy
     from highest energy.
  3. Applies punches ONLY with the tested recipe: STATIC zoom
     (crop 90% + scale back — main recommendation of transitions.md
     §2; zoompan d=1 is still [perlu-verifikasi] on real footage)
     + optional 0.15 s `drawbox` flash (tested recipe §4).
     Shake is NOT used here (only via segmentation, §5 —
     and only for very short impact moments).

Status: [teruji] 4 Dec 2026 — synthetic 12 s video: 1 punch at 4.3 s
  (words "GILA"/"banget", high energy + keyword), output duration same
  (12.00 s), punch-window frame zoomed (MAD vs source 28.47),
  outside the window identical to source (MAD 0.10) — 276x ratio.

Usage:
  python3 auto_punch.py --input clip.mp4 --words words.json \\
      --out clip_punch.mp4 --report-out punch.json [--flash]
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

# Step 0 (2026-12-12): temp files on disk, never a small tmpfs /tmp.
_tmp = Path(os.environ.get("TMPDIR") or "~/tmp-clip").expanduser()
_tmp.mkdir(parents=True, exist_ok=True)
tempfile.tempdir = str(_tmp)

import numpy as np

KEYWORDS = {"banget", "gila", "parah", "luar", "paling",
            "terbaik", "jangan", "wajib", "gratis", "rahasia", "pecah",
            "gokil", "sumpah", "wow", "hebat", "menang", "gol",
            "pertama", "terakhir"}
PUNCH_DUR = 0.5   # seconds — zoom window per punch
MIN_GAP = 5.0     # seconds — max 1 transition style per +-5 s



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

def wav_to_numpy(path):
    with wave.open(path, "rb") as w:
        if w.getnchannels() != 1 or w.getframerate() != 16000:
            raise ValueError(f"{path}: must be mono 16 kHz")
        if w.getsampwidth() != 2:
            raise ValueError(f"{path}: must be 16-bit PCM")
        raw = w.readframes(w.getnframes())
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


def extract_wav16k(src, tmpdir):
    out = f"{tmpdir}/audio16k.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src,
                    "-ac", "1", "-ar", "16000", out], check=True)
    return out


def word_energy(audio, words, sr=16000):
    """RMS per word (0.0 if the word is outside the audio / silent)."""
    energies = []
    for w in words:
        s = max(0, int(w["start"] * sr))
        e = min(len(audio), int(w["end"] * sr))
        seg = audio[s:e] if e > s else np.array([], dtype=np.float32)
        energies.append(float(np.sqrt(np.mean(seg ** 2))) if len(seg) else 0.0)
    return energies


def find_emphasis(words, energies, keywords=KEYWORDS):
    """Emphasis words: energy >= mean+0.5*std OR a keyword.

    Returns [(mid_time, reason, energy)].
    """
    if not words:
        return []
    arr = np.array(energies, dtype=np.float64)
    thresh = float(arr.mean() + 0.5 * arr.std()) if len(arr) > 1 else 0.0
    out = []
    for w, e in zip(words, energies):
        txt = w["word"].strip().lower().strip(".,!?…")
        if txt in keywords:
            out.append(((w["start"] + w["end"]) / 2, f"keyword:{txt}", e))
        elif e >= thresh and e > 0.01:
            out.append(((w["start"] + w["end"]) / 2, "high-energy", e))
    return out


def select_punches(candidates, min_gap=MIN_GAP, max_punches=None):
    """Greedy: sort by highest energy, take if >= min_gap from
    already-chosen punches. Returns sorted punch times."""
    ordered = sorted(candidates, key=lambda c: c[2], reverse=True)
    chosen = []
    for t, why, e in ordered:
        if all(abs(t - c) >= min_gap for c in chosen):
            chosen.append(t)
            if max_punches and len(chosen) >= max_punches:
                break
    return sorted(round(t, 3) for t in chosen)


def ffprobe_video(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height,duration", "-show_entries",
         "format=duration", "-of", "json", path],
        capture_output=True, text=True, check=True)
    info = json.loads(out.stdout)
    s = info["streams"][0]
    dur = s.get("duration")
    return (int(s["width"]), int(s["height"]),
            float(dur) if dur and dur != "N/A"
            else float(info["format"]["duration"]))


def apply_punches(input_path, punches, out_path, punch_dur=PUNCH_DUR,
                  flash=False, codec="delivery"):
    """Apply punches via segmentation + concat (tested recipe).

    Each punch window [t, t+punch_dur] is center-cropped 90% + scaled
    back to original size (static 1.11x zoom); optional flash
    drawbox 0.15 s at the window start. Each segment's audio is cut
    with the same range (atrim) -> total duration unchanged.
    """
    width, height, duration = ffprobe_video(input_path)
    bounds, cur = [], 0.0
    for t in punches:
        s = max(cur, t)
        e = min(duration, t + punch_dur)
        if s > cur:
            bounds.append((round(cur, 3), round(s, 3), False))
        if e > s:
            bounds.append((round(s, 3), round(e, 3), True))
        cur = max(cur, e)
    if duration - cur > 0.001:
        bounds.append((round(cur, 3), round(duration, 3), False))
    if not any(p for _, _, p in bounds):
        if codec == "delivery":
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", input_path,
                            "-c", "copy", out_path], check=True)
        else:
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", input_path,
                            *intermediate_opts(codec), out_path],
                           check=True)
        return out_path
    # One filter_complex pass (trim + concat filter, encode once):
    # avoids per-segment AAC priming accumulation (see hook_reorder).
    n = len(bounds)
    parts = [f"[0:v]split={n}" + "".join(f"[sv{i}]" for i in range(n)),
             f"[0:a]asplit={n}" + "".join(f"[sa{i}]" for i in range(n))]
    for i, (s, e, is_punch) in enumerate(bounds):
        if is_punch:
            vf = (f"trim=start={s}:end={e},setpts=PTS-STARTPTS,"
                  f"crop=iw*0.9:ih*0.9:(iw-iw*0.9)/2:(ih-ih*0.9)/2,"
                  f"scale={width}:{height}")
            if flash:
                vf += (f",drawbox=x=0:y=0:w=iw:h=ih:color=white:t=fill"
                       f":enable='between(t,0,0.15)'")
        else:
            vf = f"trim=start={s}:end={e},setpts=PTS-STARTPTS"
        parts.append(
            f"[sv{i}]{vf}[v{i}];"
            f"[sa{i}]atrim=start={s}:end={e},asetpts=PTS-STARTPTS[a{i}]")
    joins = "".join(f"[v{i}][a{i}]" for i in range(n))
    filt = (";".join(parts)
            + f";{joins}concat=n={n}:v=1:a=1[v][ac]"
            + f";[ac]aresample=48000,apad,atrim=end_sample={int(duration * 48000)},asetpts=N/SR/TB[a]")
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", input_path,
         "-filter_complex", filt, "-map", "[v]", "-map", "[a]",
         *intermediate_opts(codec), out_path], check=True)
    return out_path


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", required=True)
    ap.add_argument("--words", required=True, help="words.json")
    ap.add_argument("--audio", default=None,
                    help="16 kHz mono WAV (if empty, extracted from input)")
    ap.add_argument("--keywords", default=None,
                    help="Extra keywords, comma-separated")
    ap.add_argument("--min-gap", type=float, default=MIN_GAP)
    ap.add_argument("--max-punches", type=int, default=None)
    ap.add_argument("--punch-dur", type=float, default=PUNCH_DUR)
    ap.add_argument("--flash", action="store_true",
                    help="White 0.15 s flash at the start of each punch")
    ap.add_argument("--out", required=True)
    ap.add_argument("--report-out", default=None)
    ap.add_argument("--intermediate-codec", default="delivery",
                    choices=["delivery", "utvideo", "ultrafast", "ffv1"],
                    help="Stage A intermediate codec (default delivery)")
    args = ap.parse_args()

    with open(args.words, encoding="utf-8") as f:
        wdata = json.load(f)
    words = [w for s in wdata.get("segments", []) for w in s.get("words", [])]
    keywords = set(KEYWORDS)
    if args.keywords:
        keywords |= {k.strip().lower() for k in args.keywords.split(",") if k.strip()}

    with tempfile.TemporaryDirectory() as tmp:
        wav = args.audio or extract_wav16k(args.input, tmp)
        audio = wav_to_numpy(wav)
    energies = word_energy(audio, words)
    emphasis = find_emphasis(words, energies, keywords)
    punches = select_punches(emphasis, args.min_gap, args.max_punches)
    apply_punches(args.input, punches, args.out, args.punch_dur, args.flash,
                  args.intermediate_codec)
    _, _, dur_out = ffprobe_video(args.out)
    _, _, dur_in = ffprobe_video(args.input)
    report = {"input": args.input, "duration_in": round(dur_in, 3),
              "duration_out": round(dur_out, 3),
              "emphasis": [(round(t, 2), why, round(e, 4))
                           for t, why, e in emphasis],
              "punches": punches, "min_gap": args.min_gap,
              "flash": args.flash}
    if args.report_out:
        with open(args.report_out, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
    print(f"OK: {args.out} — {len(emphasis)} emphasis words, "
          f"{len(punches)} punches at {punches}; duration {dur_in:.2f} -> "
          f"{dur_out:.2f} s", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
