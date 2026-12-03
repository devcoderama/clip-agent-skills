#!/usr/bin/env python3
"""Ducking music bed di bawah narasi — volume envelope deterministis.

Menggantikan `sidechaincompress` untuk musik latar Remotion Shorts.
Alasan (lihat skills/clip-production/transitions.md): deteksi RMS
`sidechaincompress` bereaksi LAMBAT — sidechain 1 dtk yang di-delay
hanya menurunkan dialog ~1,5 dB, jadi ducking untuk SFX/musik pendek
nyaris tidak terasa [teruji]. Resep ini deterministis: segmen bicara
dideteksi dulu (silencedetect), lalu musik diturunkan dengan faktor
tetap HANYA selama segmen itu — hasilnya bisa diukur ulang per jendela.

Alur:
  1. `silencedetect` pada narasi -> interval bicara (kebalikan jeda).
  2. Musik: gain dasar (`--music-gain-db`, default -12 dB) lalu
     dikali faktor duck (`--duck-db`, default -12 dB lagi) selama
     segmen bicara — total musik ~-24 dB di bawah narasi saat bicara.
  3. Campur narasi (utuh) + musik ducked via `amix`, durasi = narasi.
  4. Verifikasi: ukur RMS musik di jendela bicara vs jeda pada output
     (decode PCM, hitung RMS per jendela) — laporkan rasionya.

Penggunaan:
  python3 scripts/duck_music.py --narration narasi.wav --music music.wav \\
      --output mix.wav [--music-gain-db -12] [--duck-db -12]
  # [teruji] — lihat tests/test_remotion.py::test_duck_music_synthetic

Perangkap (lihat transitions.md): `volumedetect` + `-ss`/`-to` memberi
angka menyesatkan untuk verifikasi ducking — skrip ini mengukur RMS
dari PCM hasil decode, per jendela, bukan via volumedetect.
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
        raise fail(f"ffprobe gagal membaca {path}: {r.stderr.strip()}")
    return float(r.stdout.strip())


def speech_intervals(narration: str, duration: float) -> list[tuple[float, float]]:
    """Interval bicara = komplemen jeda sunyi (silencedetect)."""
    r = run(["ffmpeg", "-v", "info", "-i", narration,
             "-af", f"silencedetect=noise={SILENCE_DB}dB:d={SILENCE_MIN_S}",
             "-f", "null", "-"])
    silences = re.findall(
        r"silence_start: ([\d.]+)\s*\n.*?silence_end: ([\d.]+)",
        r.stderr, re.DOTALL)
    silences = [(float(a), float(b)) for a, b in silences]
    # Jeda yang terpotong di akhir file (tanpa silence_end) -> sampai akhir.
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
    # Gabung segmen bicara yang dipisah jeda <0,2 dtk (napas, bukan jeda).
    merged: list[tuple[float, float]] = []
    for a, b in speech:
        if merged and a - merged[-1][1] < 0.2:
            merged[-1] = (merged[-1][0], b)
        else:
            merged.append((a, b))
    return merged


def duck_expression(speech: list[tuple[float, float]], duck_factor: float) -> str:
    """volume='if(between(t,a,b)+...,duck,1)':eval=frame — 1 ekspresi."""
    if not speech:
        return "1"  # Tidak ada bicara terdeteksi -> musik tetap gain dasar.
    cond = "+".join(f"between(t,{a:.3f},{b:.3f})" for a, b in speech)
    return f"if({cond},{duck_factor:.4f},1)"


def rms_per_window(pcm: bytes, sr: int, ch: int,
                   windows: list[tuple[float, float]]) -> list[float]:
    """RMS per jendela dari PCM s16le (campuran stereo -> rata-rata ch)."""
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
        raise fail(f"ffmpeg decode gagal: {r.stderr.decode(errors='replace')}")
    return r.stdout, sr, 2


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--narration", required=True, help="Audio narasi (WAV)")
    ap.add_argument("--music", required=True, help="Audio musik latar (WAV)")
    ap.add_argument("--output", required=True, help="File campuran output (WAV)")
    ap.add_argument("--music-gain-db", type=float, default=-12.0,
                    help="Gain dasar musik di bawah narasi (default: -12 dB)")
    ap.add_argument("--duck-db", type=float, default=-12.0,
                    help="Penurunan tambahan musik saat narasi bicara (default: -12 dB)")
    args = ap.parse_args()

    dur = probe_duration(args.narration)
    speech = speech_intervals(args.narration, dur)
    # Pad ±0,05 dtk: menutup tepi frame audio `volume` (eval=frame) yang
    # masih full-gain ~20 ms di batas segmen — tanpa pad, rasio terukur
    # meleset ~2 dB dari target (teruji di audio sintetis, 4 Des 2026).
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
        raise fail(f"ffmpeg mix gagal: {r.stderr.strip()}")

    # Verifikasi: RMS musik tidak bisa dipisah dari campuran — ukur RMS
    # TOTAL campuran di jendela bicara vs jeda. Dengan narasi jauh lebih
    # keras dari musik, rasio bicara/jeda pada campuran didominasi narasi;
    # karena itu ukur juga musik-ducked SAJA (render jalur musik terpisah).
    import os
    import tempfile
    probe_path = os.path.join(tempfile.mkdtemp(prefix="duck_music_"),
                              "music-ducked.wav")
    r2 = run(["ffmpeg", "-y", "-v", "error", "-i", args.music,
              "-af", f"volume={base_gain:.4f},volume='{expr}':eval=frame",
              "-t", str(dur), probe_path])
    if r2.returncode != 0:
        raise fail(f"ffmpeg probe musik gagal: {r2.stderr.strip()}")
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
    print(f"OK: {args.output} ({dur:.1f} dtk, {len(speech)} segmen bicara)")
    print(f"musik RMS bicara={ms:.4f} jeda={mg:.4f} "
          f"rasio={ratio_db:.1f} dB (target {args.duck_db:.0f} dB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
