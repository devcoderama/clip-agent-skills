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
  Flags --beam-size/--vad-filter/--no-condition-prev added 2026-12-12;
  defaults keep the previous effective behavior (beam 5, VAD off,
  condition_on_previous_text on) until benchmarks prove a new default
  (see docs/PERF.md).

Usage:
  python3 transcribe_words.py --input clip16k.wav --model small \\
      --language en --out words.json
  python3 transcribe_words.py --input clip.mp4 --model small --out words.json
      (non-WAV files are first converted via ffmpeg to 16 kHz mono WAV)

clipkit imports load_model()/transcribe_file() to reuse one WhisperModel
per batch; this CLI stays the subprocess fallback.
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
import wave
from pathlib import Path

import numpy as np


def ensure_disk_tmpdir() -> str:
    """Temp files on disk, never a small tmpfs /tmp (Step 0, 2026-12-12)."""
    raw = os.environ.get("TMPDIR") or "~/tmp-clip"
    path = Path(raw).expanduser()
    path.mkdir(parents=True, exist_ok=True)
    os.environ["TMPDIR"] = str(path)
    tempfile.tempdir = str(path)
    return str(path)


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


def load_model(name: str):
    """Load WhisperModel once. Returns (model, load_seconds)."""
    from faster_whisper import WhisperModel
    t0 = time.monotonic()
    model = WhisperModel(name, device="cpu", compute_type="int8")
    return model, time.monotonic() - t0


def transcribe_audio(model, audio, model_name, language=None, beam_size=5,
                     vad_filter=False, condition_on_previous_text=True):
    """Transcribe a 16 kHz float32 array. Returns (out_dict, n_words, secs)."""
    t0 = time.monotonic()
    segments, info = model.transcribe(
        audio, word_timestamps=True, language=language,
        beam_size=beam_size, vad_filter=vad_filter,
        condition_on_previous_text=condition_on_previous_text)
    out = {"model": model_name, "language": info.language,
           "duration": round(info.duration, 3), "segments": []}
    n_words = 0
    for s in segments:
        words = [{"start": round(w.start, 3), "end": round(w.end, 3),
                  "word": w.word} for w in (s.words or [])]
        n_words += len(words)
        out["segments"].append({"start": round(s.start, 3),
                                "end": round(s.end, 3),
                                "text": s.text.strip(), "words": words})
    return out, n_words, time.monotonic() - t0


def transcribe_file(model, src, model_name, language=None, beam_size=5,
                    vad_filter=False, condition_on_previous_text=True):
    """Transcribe any audio/video file. Returns (out_dict, n_words, secs)."""
    ensure_disk_tmpdir()
    with tempfile.TemporaryDirectory() as tmp:
        wav = src
        if not str(src).lower().endswith(".wav"):
            wav = to_wav16k(str(src), tmp)
        audio = wav_to_numpy(wav)
    return transcribe_audio(model, audio, model_name, language,
                            beam_size, vad_filter,
                            condition_on_previous_text)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", required=True, help="Source audio/video")
    ap.add_argument("--model", default="small",
                    help="Whisper model (small=timing reference, base=find moments)")
    ap.add_argument("--language", default=None,
                    help="Language code (en/id/etc) — empty = auto-detect")
    ap.add_argument("--beam-size", type=int, default=5,
                    help="Beam size (default 5 = previous behavior; "
                         "1 is faster, see docs/PERF.md before adopting)")
    ap.add_argument("--vad-filter", action="store_true",
                    help="Enable Silero VAD filter (default off)")
    ap.add_argument("--no-condition-prev", action="store_true",
                    help="Disable condition_on_previous_text (default on)")
    ap.add_argument("--out", required=True, help="Output JSON file")
    args = ap.parse_args()

    ensure_disk_tmpdir()
    try:
        os.nice(10)  # heavy step: do not starve other jobs (Step 0)
    except (AttributeError, OSError):
        pass
    try:
        model, load_s = load_model(args.model)
    except ImportError:
        print("faster-whisper not installed: pip install faster-whisper",
              file=sys.stderr)
        return 2

    out, n_words, tr_s = transcribe_file(
        model, args.input, args.model, args.language, args.beam_size,
        args.vad_filter, not args.no_condition_prev)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"OK: {args.out} — {len(out['segments'])} segments, "
          f"{n_words} words, language={out['language']}, "
          f"model_load={load_s:.2f}s transcribe={tr_s:.2f}s",
          file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
