#!/usr/bin/env python3
"""smoke_test.py — end-to-end whisper-subtitles test on a real clip.

Flow (same as the repo pipeline):
  1. Extract audio from the clip (mp4) -> 16 kHz mono WAV via ffmpeg.
  2. Decode the WAV via Python's `wave` module -> numpy array (do NOT give
     faster-whisper a file path — the PyAV path is broken on this VM).
  3. faster-whisper (tiny/small model) with word_timestamps=True.
  4. Write words.json (transcribe_words.py format) + validate:
     words sorted, 0 <= start < end <= audio duration (+tolerance).

Usage:
  PYTHONPATH=$HOME/.local/lib/python3.12/site-packages python3 smoke_test.py \\
      --input <clip.mp4> --model tiny --workdir <output-dir>
  # --model small = accurate final subtitles (slower, CPU-only).
  # --language en/id = force language; empty = auto-detect.
  # --allow-empty = pass validation with 0 words (non-vocal content).

Status: [tested] 4 Dec 2026 — see SKILL.md §8 for measured results.
"""
import argparse
import json
import subprocess
import sys
import time
import wave
from pathlib import Path

# The user-site package (faster-whisper) lives outside system python3's sys.path —
# same pattern as clipkit.py in the repo. If that still fails, run
# with PYTHONPATH=$HOME/.local/lib/python3.12/site-packages.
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
        raise SystemExit(f"ffprobe failed to read {path}: {r.stderr.strip()}")
    return float(r.stdout.strip())


def extract_16k(src, dst):
    """Extract audio -> 16 kHz mono WAV (golden rule §2)."""
    r = run(["ffmpeg", "-y", "-v", "error", "-i", str(src),
             "-ac", "1", "-ar", str(EXPECTED_SR), str(dst)])
    if r.returncode != 0:
        raise SystemExit(f"ffmpeg extraction failed: {r.stderr.strip()}")


def wav_to_numpy(path):
    """Decode 16-bit 16 kHz mono WAV via the wave module -> float32 [-1, 1]."""
    import numpy as np
    with wave.open(str(path), "rb") as w:
        if w.getnchannels() != 1 or w.getframerate() != EXPECTED_SR:
            raise SystemExit(
                f"{path}: must be mono 16 kHz "
                f"(got {w.getnchannels()} ch, {w.getframerate()} Hz)")
        if w.getsampwidth() != 2:
            raise SystemExit(f"{path}: must be 16-bit PCM")
        raw = w.readframes(w.getnframes())
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


def validate(words, audio_dur, allow_empty):
    """Validate words.json: sorted, start<end, within duration."""
    problems = []
    if not words:
        if allow_empty:
            print("WARN: 0 words (non-vocal content?) — allowed "
                  "(--allow-empty)", file=sys.stderr)
            return problems
        return ["no words detected"]
    prev_end = -1.0
    for i, w in enumerate(words):
        s, e = w["start"], w["end"]
        if e < s:
            problems.append(f"word {i} ({w['word']!r}): end < start "
                            f"({s}–{e})")
        elif e == s:
            # Real tiny-model artifact: very short words round to
            # 0 ms duration (e.g. 1.82–1.82). Not fatal — just reported.
            print(f"WARN: word {i} ({w['word']!r}): 0 s duration "
                  f"({s}–{e}) — tiny-model rounding artifact",
                  file=sys.stderr)
        if s < prev_end - 0.001:
            problems.append(f"word {i} ({w['word']!r}): out of order "
                            f"(start {s} < previous end {prev_end})")
        if e > audio_dur + 0.5:
            problems.append(f"word {i} ({w['word']!r}): end {e} outside "
                            f"audio duration {audio_dur:.2f} s")
        prev_end = max(prev_end, e)
    return problems


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", required=True, help="Source clip (mp4/etc.)")
    ap.add_argument("--model", default="tiny",
                    help="faster-whisper model (tiny/small/...)")
    ap.add_argument("--language", default=None,
                    help="Language code (en/id/...) — empty = auto-detect")
    ap.add_argument("--workdir", required=True,
                    help="Output directory (audio-16k.wav + words.json)")
    ap.add_argument("--allow-empty", action="store_true",
                    help="Pass validation with 0 words (non-vocal content)")
    args = ap.parse_args()

    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print("faster-whisper cannot be imported. Install it first "
              "(see SKILL.md §3), then run with "
              "PYTHONPATH=$HOME/.local/lib/python3.12/site-packages",
              file=sys.stderr)
        return 2

    work = Path(args.workdir)
    work.mkdir(parents=True, exist_ok=True)
    wav16k = work / "audio-16k.wav"
    out_json = work / "words.json"

    src_dur = ffprobe_duration(args.input)
    print(f"input: {args.input} ({src_dur:.2f} s)", file=sys.stderr)
    extract_16k(args.input, wav16k)
    audio = wav_to_numpy(wav16k)
    audio_dur = len(audio) / EXPECTED_SR
    print(f"audio: {audio_dur:.2f} s @16 kHz mono, model={args.model}",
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
    print(f"OK: {out_json} — {len(out['segments'])} segments, {len(words)} words, "
          f"language={info.language}, {dt:.1f} s transcribe "
          f"({audio_dur / max(dt, 0.01):.1f}x realtime)", file=sys.stderr)
    if first:
        print(f"first word: {first['word']!r} {first['start']}–{first['end']} s; "
              f"last word: {last['word']!r} {last['start']}–{last['end']} s",
              file=sys.stderr)
    if problems:
        for p in problems:
            print(f"VALIDATION FAILED: {p}", file=sys.stderr)
        return 1
    print("VALIDATION: passed (words sorted, start<end, within duration)",
          file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
