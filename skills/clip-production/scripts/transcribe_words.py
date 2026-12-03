#!/usr/bin/env python3
"""transcribe_words.py — transkripsi word-level (faster-whisper).

Aturan repo (lihat skills/clip-production/SKILL.md Langkah 3):
  - Input HARUS didecode via modul `wave` Python -> numpy array.
    JANGAN beri faster-whisper path file (jalur PyAV sensitif versi `av`
    dan terbukti gagal: `av.open() ... metadata_errors`).
  - Resample ke 16 kHz mono SEBELUM masuk Whisper (timing melar 1,378x
    bila 22,05 kHz — [dari-repo]).
  - Model "small" = acuan timing subtitle; "base" hanya untuk cari momen
    (timing base bisa meleset ~4,5 dtk — [dari-repo]).

Status: [teruji] 4 Des 2026 (faster-whisper 1.2.1, model tiny, sampel
  ucapan 19 dtk: kata pertama 1,04 dtk, word timestamp lengkap).

Pakai:
  python3 transcribe_words.py --input clip16k.wav --model small \\
      --language en --out words.json
  python3 transcribe_words.py --input clip.mp4 --model small --out words.json
      (file non-WAV dikonversi dulu via ffmpeg ke WAV 16 kHz mono)
"""
import argparse
import json
import subprocess
import sys
import tempfile
import wave

import numpy as np


def wav_to_numpy(path: str) -> np.ndarray:
    """Decode WAV (16 kHz mono, 16-bit) via modul wave -> float32 [-1, 1]."""
    with wave.open(path, "rb") as w:
        if w.getnchannels() != 1 or w.getframerate() != 16000:
            raise ValueError(
                f"{path}: harus mono 16 kHz "
                f"(dapat {w.getnchannels()} ch, {w.getframerate()} Hz) — "
                "konversi dulu: ffmpeg -i in -ac 1 -ar 16000 out.wav"
            )
        if w.getsampwidth() != 2:
            raise ValueError(f"{path}: harus 16-bit PCM")
        raw = w.readframes(w.getnframes())
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


def to_wav16k(src: str, tmpdir: str) -> str:
    """Konversi audio apa pun -> WAV 16 kHz mono via ffmpeg (decode)."""
    out = f"{tmpdir}/audio16k.wav"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", src,
         "-ac", "1", "-ar", "16000", out],
        check=True,
    )
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", required=True, help="Audio/video sumber")
    ap.add_argument("--model", default="small",
                    help="Model Whisper (small=acuan timing, base=cari momen)")
    ap.add_argument("--language", default=None,
                    help="Kode bahasa (en/id/dll) — kosongkan = deteksi otomatis")
    ap.add_argument("--out", required=True, help="File JSON output")
    args = ap.parse_args()

    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print("faster-whisper belum terpasang: pip install faster-whisper",
              file=sys.stderr)
        return 2

    with tempfile.TemporaryDirectory() as tmp:
        src = args.input
        if not src.lower().endswith(".wav"):
            src = to_wav16k(src, tmp)
        audio = wav_to_numpy(src)

    print(f"audio: {len(audio) / 16000:.2f} dtk @16 kHz, model={args.model}",
          file=sys.stderr)
    model = WhisperModel(args.model, device="cpu", compute_type="int8")
    segments, info = model.transcribe(
        audio, word_timestamps=True, language=args.language)
    out = {"model": args.model, "language": info.language,
           "duration": round(info.duration, 3), "segments": []}
    n_words = 0
    for s in segments:
        words = [{"start": round(w.start, 3), "end": round(w.end, 3),
                  "word": w.word} for w in (s.words or [])]
        n_words += len(words)
        out["segments"].append({"start": round(s.start, 3),
                                "end": round(s.end, 3),
                                "text": s.text.strip(), "words": words})
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"OK: {args.out} — {len(out['segments'])} segmen, "
          f"{n_words} kata, bahasa={info.language}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
