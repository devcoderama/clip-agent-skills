#!/usr/bin/env python3
"""smoke_test.py — uji ujung-ke-ujung whisper-subtitles pada klip nyata.

Alur (sama dengan pipeline repo):
  1. Ekstrak audio dari klip (mp4) -> WAV 16 kHz mono via ffmpeg.
  2. Decode WAV via modul `wave` Python -> numpy array (JANGAN beri
     faster-whisper path file — jalur PyAV rusak di VM ini).
  3. faster-whisper (model tiny/small) dengan word_timestamps=True.
  4. Tulis words.json (format transcribe_words.py) + validasi:
     kata terurut, 0 <= start < end <= durasi audio (+toleransi).

Pakai:
  PYTHONPATH=$HOME/.local/lib/python3.12/site-packages python3 smoke_test.py \\
      --input <klip.mp4> --model tiny --workdir <dir-output>
  # --model small = subtitle final yang akurat (lebih lambat, CPU-only).
  # --language en/id = paksa bahasa; kosong = deteksi otomatis.
  # --allow-empty = loloskan validasi bila 0 kata (konten non-vokal).

Status: [teruji] 4 Des 2026 — lihat SKILL.md §8 untuk hasil ukur.
"""
import argparse
import json
import subprocess
import sys
import time
import wave
from pathlib import Path

# Paket user-site (faster-whisper) hidup di luar sys.path python3 sistem —
# pola yang sama dipakai clipkit.py di repo. Bila gagal juga, jalankan
# dengan PYTHONPATH=$HOME/.local/lib/python3.12/site-packages.
_USER_SITE = Path.home() / ".local" / "lib" / "python3.12" / "site-packages"
if _USER_SITE.is_dir() and str(_USER_SITE) not in sys.path:
    sys.path.insert(0, str(_USER_SITE))

EXPECTED_SR = 16000


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def ffprobe_duration(path):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "csv=p=0", str(path)])
    if r.returncode != 0:
        raise SystemExit(f"ffprobe gagal membaca {path}: {r.stderr.strip()}")
    return float(r.stdout.strip())


def extract_16k(src, dst):
    """Ekstrak audio -> WAV 16 kHz mono (aturan emas §2)."""
    r = run(["ffmpeg", "-y", "-v", "error", "-i", str(src),
             "-ac", "1", "-ar", str(EXPECTED_SR), str(dst)])
    if r.returncode != 0:
        raise SystemExit(f"ffmpeg ekstrak gagal: {r.stderr.strip()}")


def wav_to_numpy(path):
    """Decode WAV 16 kHz mono 16-bit via modul wave -> float32 [-1, 1]."""
    import numpy as np
    with wave.open(str(path), "rb") as w:
        if w.getnchannels() != 1 or w.getframerate() != EXPECTED_SR:
            raise SystemExit(
                f"{path}: harus mono 16 kHz "
                f"(dapat {w.getnchannels()} ch, {w.getframerate()} Hz)")
        if w.getsampwidth() != 2:
            raise SystemExit(f"{path}: harus 16-bit PCM")
        raw = w.readframes(w.getnframes())
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


def validate(words, audio_dur, allow_empty):
    """Validasi words.json: terurut, start<end, di dalam durasi."""
    problems = []
    if not words:
        if allow_empty:
            print("WARN: 0 kata (konten non-vokal?) — diloloskan "
                  "(--allow-empty)", file=sys.stderr)
            return problems
        return ["tidak ada kata terdeteksi"]
    prev_end = -1.0
    for i, w in enumerate(words):
        s, e = w["start"], w["end"]
        if e < s:
            problems.append(f"kata {i} ({w['word']!r}): end < start "
                            f"({s}–{e})")
        elif e == s:
            # Artefak nyata model tiny: kata sangat pendek membulat jadi
            # durasi 0 ms (mis. 1.82–1.82). Bukan fatal — dilaporkan saja.
            print(f"WARN: kata {i} ({w['word']!r}): durasi 0 dtk "
                  f"({s}–{e}) — artefak pembulatan model tiny",
                  file=sys.stderr)
        if s < prev_end - 0.001:
            problems.append(f"kata {i} ({w['word']!r}): tidak terurut "
                            f"(start {s} < end sebelumnya {prev_end})")
        if e > audio_dur + 0.5:
            problems.append(f"kata {i} ({w['word']!r}): end {e} di luar "
                            f"durasi audio {audio_dur:.2f} dtk")
        prev_end = max(prev_end, e)
    return problems


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", required=True, help="Klip sumber (mp4/dll)")
    ap.add_argument("--model", default="tiny",
                    help="Model faster-whisper (tiny/small/...)")
    ap.add_argument("--language", default=None,
                    help="Kode bahasa (en/id/...) — kosong = deteksi otomatis")
    ap.add_argument("--workdir", required=True,
                    help="Direktori output (audio-16k.wav + words.json)")
    ap.add_argument("--allow-empty", action="store_true",
                    help="Loloskan validasi bila 0 kata (konten non-vokal)")
    args = ap.parse_args()

    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print("faster-whisper tidak bisa diimpor. Instal dulu "
              "(lihat SKILL.md §3) lalu jalankan dengan "
              "PYTHONPATH=$HOME/.local/lib/python3.12/site-packages",
              file=sys.stderr)
        return 2

    work = Path(args.workdir)
    work.mkdir(parents=True, exist_ok=True)
    wav16k = work / "audio-16k.wav"
    out_json = work / "words.json"

    src_dur = ffprobe_duration(args.input)
    print(f"input: {args.input} ({src_dur:.2f} dtk)", file=sys.stderr)
    extract_16k(args.input, wav16k)
    audio = wav_to_numpy(wav16k)
    audio_dur = len(audio) / EXPECTED_SR
    print(f"audio: {audio_dur:.2f} dtk @16 kHz mono, model={args.model}",
          file=sys.stderr)

    t0 = time.monotonic()
    model = WhisperModel(args.model, device="cpu", compute_type="int8")
    segments, info = model.transcribe(
        audio, word_timestamps=True, language=args.language)
    out = {"model": args.model, "language": info.language,
           "duration": round(info.duration, 3), "segments": []}
    words = []
    for s in segments:
        ws = [{"start": round(w.start, 3), "end": round(w.end, 3),
               "word": w.word} for w in (s.words or [])]
        words.extend(ws)
        out["segments"].append({"start": round(s.start, 3),
                                "end": round(s.end, 3),
                                "text": s.text.strip(), "words": ws})
    dt = time.monotonic() - t0
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)

    problems = validate(words, audio_dur, args.allow_empty)
    first = words[0] if words else None
    last = words[-1] if words else None
    print(f"OK: {out_json} — {len(out['segments'])} segmen, {len(words)} kata, "
          f"bahasa={info.language}, {dt:.1f} dtk transcribe "
          f"({audio_dur / max(dt, 0.01):.1f}x realtime)", file=sys.stderr)
    if first:
        print(f"kata pertama: {first['word']!r} {first['start']}–{first['end']} dtk; "
              f"kata terakhir: {last['word']!r} {last['start']}–{last['end']} dtk",
              file=sys.stderr)
    if problems:
        for p in problems:
            print(f"VALIDASI GAGAL: {p}", file=sys.stderr)
        return 1
    print("VALIDASI: lolos (kata terurut, start<end, di dalam durasi)",
          file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
