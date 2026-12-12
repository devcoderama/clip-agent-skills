#!/usr/bin/env python3
"""Duck a music bed under narration — deterministic volume envelope.

Replaces `sidechaincompress` for Remotion Shorts background music.
Reason (see skills/clip-production/transitions.md): RMS detection in
`sidechaincompress` reacts SLOWLY — a 1 s delayed sidechain only
lowers dialog by ~1,5 dB, so ducking for short SFX/music is barely
noticeable [tested]. This recipe is deterministic: speech segments are
detected first (silencedetect), then music is lowered by a fixed
factor ONLY during those segments — the result can be re-measured per window.

Flow:
  1. `silencedetect` on the narration -> speech intervals (inverse of pauses).
  2. Music: base gain (`--music-gain-db`, default -12 dB), then
     multiplied by the duck factor (`--duck-db`, default another -12 dB) during
     speech segments — music totals ~-24 dB below narration while speaking.
  3. Mix narration (intact) + ducked music via `amix`, duration = narration.
  4. Verify: measure music RMS in speech vs pause windows on the output
     (decode PCM, compute RMS per window) — report the ratio.

Usage:
  python3 scripts/duck_music.py --narration narasi.wav --music music.wav \\
      --output mix.wav [--music-gain-db -12] [--duck-db -12]
  # [tested] — see tests/test_remotion.py::test_duck_music_synthetic

Pitfall (see transitions.md): `volumedetect` + `-ss`/`-to` gives
misleading numbers for ducking verification — this script measures RMS
from decoded PCM, per window, not via volumedetect.
"""

import argparse
import math
import re
import struct
import subprocess
import sys

SILENCE_DB = -40.0
SILENCE_MIN_S = 0.3


def run(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True)


def fail(msg: str) -> "SystemExit":
    print(f"ERROR: {msg}", file=sys.stderr)
    return SystemExit(2)


def probe_duration(path: str) -> float:
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "csv=p=0", path])
    if r.returncode != 0:
        raise fail(f"ffprobe failed to read {path}: {r.stderr.strip()}")
    return float(r.stdout.strip())


def speech_intervals(narration: str, duration: float) -> list[tuple[float, float]]:
    """Speech intervals = complement of silent pauses (silencedetect)."""
    r = run(["ffmpeg", "-v", "info", "-i", narration,
             "-af", f"silencedetect=noise={SILENCE_DB}dB:d={SILENCE_MIN_S}",
             "-f", "null", "-"])
    silences = re.findall(
        r"silence_start: ([\d.]+)\s*\n.*?silence_end: ([\d.]+)",
        r.stderr, re.DOTALL)
    silences = [(float(a), float(b)) for a, b in silences]
    # Pause cut off at end of file (no silence_end) -> extends to the end.
    starts = re.findall(r"silence_start: ([\d.]+)", r.stderr)
    if len(starts) > len(silences):
        silences.append((float(starts[-1]), duration))
    speech: list[tuple[float, float]] = []
    cursor = 0.0
    for s0, s1 in sorted(silences):
        if s0 - cursor > 0.05:
            speech.append((cursor, s0))
        cursor = max(cursor, s1)
    if duration - cursor > 0.05:
        speech.append((cursor, duration))
    # Merge speech segments separated by pauses <0,2 s (breaths, not pauses).
    merged: list[tuple[float, float]] = []
    for a, b in speech:
        if merged and a - merged[-1][1] < 0.2:
            merged[-1] = (merged[-1][0], b)
        else:
            merged.append((a, b))
    return merged


def duck_expression(speech: list[tuple[float, float]], duck_factor: float) -> str:
    """volume='if(between(t,a,b)+...,duck,1)':eval=frame — 1 expression."""
    if not speech:
        return "1"  # No speech detected -> music stays at base gain.
    cond = "+".join(f"between(t,{a:.3f},{b:.3f})" for a, b in speech)
    return f"if({cond},{duck_factor:.4f},1)"


def rms_per_window(pcm: bytes, sr: int, ch: int,
                   windows: list[tuple[float, float]]) -> list[float]:
    """RMS per window from s16le PCM (stereo mix -> channel average)."""
    n = len(pcm) // 2
    samples = struct.unpack(f"<{n}h", pcm)
    out: list[float] = []
    for a, b in windows:
        i0 = int(a * sr) * ch
        i1 = min(int(b * sr) * ch, n)
        seg = samples[i0:i1]
        if not seg:
            out.append(0.0)
            continue
        mean_sq = sum((s / 32768.0) ** 2 for s in seg) / len(seg)
        out.append(math.sqrt(mean_sq))
    return out


def decode_pcm(path: str, sr: int = 16000) -> tuple[bytes, int, int]:
    r = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-ar", str(sr), "-ac", "2",
         "-f", "s16le", "-acodec", "pcm_s16le", "-"],
        capture_output=True)
    if r.returncode != 0:
        raise fail(f"ffmpeg decode failed: {r.stderr.decode(errors='replace')}")
    return r.stdout, sr, 2


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--narration", required=True, help="Narration audio (WAV)")
    ap.add_argument("--music", required=True, help="Background music audio (WAV)")
    ap.add_argument("--output", required=True, help="Output mix file (WAV)")
    ap.add_argument("--music-gain-db", type=float, default=-12.0,
                    help="Base music gain below narration (default: -12 dB)")
    ap.add_argument("--duck-db", type=float, default=-12.0,
                    help="Extra music reduction while narration speaks (default: -12 dB)")
    args = ap.parse_args()

    dur = probe_duration(args.narration)
    speech = speech_intervals(args.narration, dur)
    # Pad ±0,05 s: covers the `volume` audio-frame edge (eval=frame) that
    # is still full-gain for ~20 ms at segment boundaries — without the pad,
    # the measured ratio misses the target by ~2 dB (tested on synthetic audio, 4 Dec 2026).
    speech = [(max(0.0, a - 0.05), min(dur, b + 0.05)) for a, b in speech]
    base_gain = 10 ** (args.music_gain_db / 20.0)
    duck_factor = 10 ** (args.duck_db / 20.0)
    expr = duck_expression(speech, duck_factor)
    fc = (f"[1:a]volume={base_gain:.4f},"
          f"volume='{expr}':eval=frame[ducked];"
          f"[0:a][ducked]amix=inputs=2:duration=first:normalize=0[a]")
    r = run(["ffmpeg", "-y", "-v", "error", "-i", args.narration,
             "-i", args.music, "-filter_complex", fc,
             "-map", "[a]", args.output])
    if r.returncode != 0:
        raise fail(f"ffmpeg mix failed: {r.stderr.strip()}")

    # Verify: music RMS cannot be separated from the mix — measure the
    # TOTAL mix RMS in speech vs pause windows. With narration much
    # louder than the music, the mix speech/pause ratio is narration-dominated;
    # so also measure the ducked music ALONE (render the music path separately).
    import os
    import tempfile
    probe_path = os.path.join(tempfile.mkdtemp(prefix="duck_music_"),
                              "music-ducked.wav")
    r2 = run(["ffmpeg", "-y", "-v", "error", "-i", args.music,
              "-af", f"volume={base_gain:.4f},volume='{expr}':eval=frame",
              "-t", str(dur), probe_path])
    if r2.returncode != 0:
        raise fail(f"ffmpeg music probe failed: {r2.stderr.strip()}")
    pcm, sr, ch = decode_pcm(probe_path)
    gaps: list[tuple[float, float]] = []
    cursor = 0.0
    for a, b in speech:
        if a - cursor > 0.2:
            gaps.append((cursor, a))
        cursor = b
    if dur - cursor > 0.2:
        gaps.append((cursor, dur))
    rms_speech = rms_per_window(pcm, sr, ch, speech)
    rms_gaps = rms_per_window(pcm, sr, ch, gaps)
    mean = lambda xs: sum(xs) / len(xs) if xs else 0.0
    ms, mg = mean(rms_speech), mean(rms_gaps)
    ratio_db = 20 * math.log10(ms / mg) if ms > 0 and mg > 0 else float("nan")
    print(f"OK: {args.output} ({dur:.1f} s, {len(speech)} speech segments)")
    print(f"music RMS speech={ms:.4f} pause={mg:.4f} "
          f"ratio={ratio_db:.1f} dB (target {args.duck_db:.0f} dB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
