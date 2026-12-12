#!/usr/bin/env python3
"""transcribe_words.py — word-level transcription (faster-whisper).

Repo rules (see skills/clip-production/SKILL.md Step 3):
  - Input MUST be decoded via Python's `wave` module -> numpy array.
    Do NOT give faster-whisper a file path (the PyAV path is `av`-version
    sensitive and proven to fail: `av.open() ... metadata_errors`).
  - Resample to 16 kHz mono BEFORE Whisper (timing stretches 1.378x
    at 22.05 kHz — [dari-repo]).
  - Model "small" = subtitle timing reference; "base" only for finding moments
    (base timing can be off by ~4.5 s — [dari-repo]).

Status: [teruji] 4 Dec 2026 (faster-whisper 1.2.1, tiny model, 19 s
  speech sample: first word 1.04 s, complete word timestamps).

Usage:
  python3 transcribe_words.py --input clip16k.wav --model small \\
      --language en --out words.json
  python3 transcribe_words.py --input clip.mp4 --model small --out words.json
      (non-WAV files are first converted via ffmpeg to 16 kHz mono WAV)
"""
import argparse
import json
import subprocess
import sys
import tempfile
import wave

import numpy as np


def wav_to_numpy(path: str) -> np.ndarray:
    """Decode WAV (16 kHz mono, 16-bit) via the wave module -> float32 [-1, 1]."""
    with wave.open(path, "rb") as w:
        if w.getnchannels() != 1 or w.getframerate() != 16000:
            raise ValueError(
                f"{path}: must be mono 16 kHz "
                f"(got {w.getnchannels()} ch, {w.getframerate()} Hz) — "
                "convert first: ffmpeg -i in -ac 1 -ar 16000 out.wav"
            )
        if w.getsampwidth() != 2:
            raise ValueError(f"{path}: must be 16-bit PCM")
        raw = w.readframes(w.getnframes())
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


def to_wav16k(src: str, tmpdir: str) -> str:
    """Convert any audio -> 16 kHz mono WAV via ffmpeg (decode)."""
    out = f"{tmpdir}/audio16k.wav"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", src,
         "-ac", "1", "-ar", "16000", out],
        check=True,
    )
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", required=True, help="Source audio/video")
    ap.add_argument("--model", default="small",
                    help="Whisper model (small=timing reference, base=find moments)")
    ap.add_argument("--language", default=None,
                    help="Language code (en/id/etc) — empty = auto-detect")
    ap.add_argument("--out", required=True, help="Output JSON file")
    args = ap.parse_args()

    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print("faster-whisper not installed: pip install faster-whisper",
              file=sys.stderr)
        return 2

    with tempfile.TemporaryDirectory() as tmp:
        src = args.input
        if not src.lower().endswith(".wav"):
            src = to_wav16k(src, tmp)
        audio = wav_to_numpy(src)

    print(f"audio: {len(audio) / 16000:.2f} s @16 kHz, model={args.model}",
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
    print(f"OK: {args.out} — {len(out['segments'])} segments, "
          f"{n_words} words, language={info.language}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
