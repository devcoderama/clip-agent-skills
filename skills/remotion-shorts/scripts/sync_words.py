#!/usr/bin/env python3
"""Sync word timing from TTS audio for Remotion karaoke.

Flow (REQUIRED — see skills/remotion-shorts/SKILL.md §5.5):
  1. Resample audio to 16 kHz mono (ffmpeg). faster-whisper assumes
     16 kHz audio; 22,05 kHz TTS audio stretches word timing ~1,378x
     if not resampled [from-repo].
  2. faster-whisper with word_timestamps=True -> timing for each word.
  3. DISPLAY text comes from the original script (not Whisper output),
     so spelling is correct (e.g. "TARDIGRADA", "SEPULUH"). Whisper only
     provides timing; its words are mapped to script words via sequence
     matching (difflib). Script words not found in the transcript get
     timing interpolated from their neighbors.

Usage:
  python3 scripts/sync_words.py --audio narasi-16k.wav \
      --script naskah-<topik>.md --output words.json [--model small]
  python3 scripts/sync_words.py --audio narasi.wav \
      --script naskah-<topik>.md --output words.json --resample

  --resample : resample to 16 kHz mono via ffmpeg first (needs ffmpeg on
      PATH). Without this flag, audio is assumed ALREADY 16 kHz mono — the script
      still checks its sample rate and stops if it is not 16 kHz.

Output JSON:
  {"model": ..., "sample_rate_hz": 16000, "source_audio": ...,
   "words": [{"word": ..., "start": ..., "end": ..., "fact": ...}, ...],
   "chunks": [[...5 words...], ...], "warnings": [...]}

  "fact" is filled from fact markers in the script: a "FAKTA <n>" line (or
  "## Fakta <n>") starts fact n (0-based). Without markers, all words
  go into fact 0. "chunks" = groups of ≤5 words for karaoke (skill rule).

Install (if faster-whisper is missing) [needs-verification on your machine]:
  python3 -m venv .venv && .venv/bin/pip install faster-whisper
  # also needs ffmpeg on PATH. The "tiny" model (~75 MB) downloads automatically
  # on first use; "small" is more accurate for final timing.

Test status: see docs/TESTING.md (if present) — this script is [needs-verification]
until tested on real TTS audio on your machine.
"""

import argparse
import difflib
import json
import os
import re
import subprocess
import sys
import tempfile

EXPECTED_SR = 16000


def fail(msg: str) -> "SystemExit":
    print(f"ERROR: {msg}", file=sys.stderr)
    return SystemExit(2)


def run(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True)


def probe_sample_rate(path: str) -> int:
    """Audio sample rate via ffprobe. [from-repo] — standard ffprobe."""
    r = run(["ffprobe", "-v", "error", "-select_streams", "a:0",
             "-show_entries", "stream=sample_rate,channels",
             "-of", "csv=p=0", path])
    if r.returncode != 0:
        raise fail(f"ffprobe failed to read {path}: {r.stderr.strip()}")
    parts = r.stdout.strip().split(",")
    try:
        return int(parts[0])
    except (IndexError, ValueError):
        raise fail(f"cannot read sample rate from {path}")


def resample_16k(src: str, dst: str) -> None:
    """Resample to 16 kHz mono — fixes the 1,378x timing pitfall."""
    r = run(["ffmpeg", "-y", "-v", "error", "-i", src,
             "-ar", str(EXPECTED_SR), "-ac", "1", dst])
    if r.returncode != 0:
        raise fail(f"ffmpeg resample failed: {r.stderr.strip()}")


def read_script(path: str) -> list[tuple[str, int]]:
    """Read script -> list of (word, fact_number). Punctuation is kept
    on words (karaoke display) but normalized when matching."""
    with open(path, encoding="utf-8") as f:
        text = f.read()
    words: list[tuple[str, int]] = []
    fact = 0
    for line in text.splitlines():
        m = re.search(r"(?i)\bfakta\s+(\d+)\b", line)
        if m:
            fact = int(m.group(1)) - 1  # "FAKTA 1" -> fact 0
        # Skip pure heading/markdown lines & the fact-marker line itself.
        if line.strip().startswith("#") or re.search(r"(?i)^\s*fakta\s+\d+\b", line.strip()):
            continue
        for w in line.split():
            words.append((w, fact))
    return words


def norm(word: str) -> str:
    return re.sub(r"[^\w]", "", word.lower())


def transcribe(audio_16k: str, model: str, language: str) -> list[dict]:
    """Word-level transcription. Audio is decoded to numpy via ffmpeg
    (not via PyAV) — avoids PyAV vs faster-whisper version
    mismatches (e.g. av 19 rejects the `metadata_errors` kwarg)."""
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        raise fail(
            "faster-whisper is not installed. Install it first: "
            "python3 -m venv .venv && .venv/bin/pip install faster-whisper"
        )
    import numpy as np

    r = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", audio_16k,
         "-ar", str(EXPECTED_SR), "-ac", "1",
         "-f", "s16le", "-acodec", "pcm_s16le", "-"],
        capture_output=True)
    if r.returncode != 0:
        raise fail(f"ffmpeg decode failed: {r.stderr.decode(errors='replace')}")
    pcm = np.frombuffer(r.stdout, dtype=np.int16).astype(np.float32) / 32768.0
    if pcm.size == 0:
        return []
    m = WhisperModel(model, device="auto", compute_type="int8")
    segments, _info = m.transcribe(
        pcm, language=language, word_timestamps=True
    )
    out: list[dict] = []
    for seg in segments:
        for w in (seg.words or []):
            out.append({"word": w.word.strip(), "start": w.start, "end": w.end})
    return out


def align(script_words: list[tuple[str, int]],
          heard: list[dict]) -> list[dict]:
    """Map Whisper timing onto script words. Display text ALWAYS comes from
    the script; Whisper only contributes start/end."""
    s_norm = [norm(w) for w, _ in script_words]
    h_norm = [norm(w["word"]) for w in heard]
    sm = difflib.SequenceMatcher(a=s_norm, b=h_norm, autojunk=False)
    timed: list[dict] = [
        {"word": w, "start": None, "end": None, "fact": f}
        for w, f in script_words
    ]
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                timed[i1 + k]["start"] = heard[j1 + k]["start"]
                timed[i1 + k]["end"] = heard[j1 + k]["end"]
    # Interpolate unmatched words: split the neighbor gap evenly.
    n = len(timed)
    i = 0
    while i < n:
        if timed[i]["start"] is not None:
            i += 1
            continue
        j = i
        while j < n and timed[j]["start"] is None:
            j += 1
        prev_end = timed[i - 1]["end"] if i > 0 else 0.0
        next_start = timed[j]["start"] if j < n else prev_end + 0.5 * (j - i)
        span = max(next_start - prev_end, 0.05 * (j - i))
        for k in range(i, j):
            frac0 = (k - i) / (j - i)
            frac1 = (k - i + 1) / (j - i)
            timed[k]["start"] = round(prev_end + span * frac0, 3)
            timed[k]["end"] = round(prev_end + span * frac1, 3)
        i = j
    return timed


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--audio", required=True, help="TTS audio file")
    ap.add_argument("--script", required=True, help="Original script (.md/.txt)")
    ap.add_argument("--output", required=True, help="Output JSON file")
    ap.add_argument("--model", default="tiny",
                    help="faster-whisper model (default: tiny; "
                         "'small' is more accurate for final timing)")
    ap.add_argument("--language", default="id", help="Language code (default: id)")
    ap.add_argument("--resample", action="store_true",
                    help="Resample to 16 kHz mono via ffmpeg first")
    args = ap.parse_args()

    if not os.path.exists(args.audio):
        raise fail(f"audio not found: {args.audio}")
    if not os.path.exists(args.script):
        raise fail(f"script not found: {args.script}")

    warnings: list[str] = []
    audio = args.audio
    tmpdir = None
    if args.resample:
        tmpdir = tempfile.mkdtemp(prefix="sync_words_")
        audio = os.path.join(tmpdir, "audio-16k.wav")
        resample_16k(args.audio, audio)
    else:
        sr = probe_sample_rate(audio)
        if sr != EXPECTED_SR:
            raise fail(
                f"audio is {sr} Hz, not 16 kHz. Run with --resample "
                f"or: ffmpeg -i {args.audio} -ar 16000 -ac 1 <out-16k.wav>"
            )

    script_words = read_script(args.script)
    if not script_words:
        raise fail(f"no words in script: {args.script}")
    heard = transcribe(audio, args.model, args.language)
    if not heard:
        warnings.append("Whisper detected no words at all in the audio "
                        "(silent audio / not speech / model failed). "
                        "Output contains timing interpolated from the audio duration.")
        # Fallback: split the audio duration evenly across all script words.
        r = run(["ffprobe", "-v", "error", "-show_entries",
                 "format=duration", "-of", "csv=p=0", audio])
        dur = float(r.stdout.strip() or 0) or 1.0
        per = dur / len(script_words)
        words = [{"word": w, "start": round(k * per, 3),
                  "end": round((k + 1) * per, 3), "fact": f}
                 for k, (w, f) in enumerate(script_words)]
    else:
        words = align(script_words, heard)
        if len(heard) < 0.5 * len(script_words):
            warnings.append(
                f"Whisper detected only {len(heard)} words out of "
                f"{len(script_words)} script words — check the audio/script, "
                f"the remaining timing is interpolated.")

    chunks = [words[i:i + 5] for i in range(0, len(words), 5)]
    out = {
        "model": args.model,
        "sample_rate_hz": EXPECTED_SR,
        "source_audio": os.path.basename(args.audio),
        "words": words,
        "chunks": [[w["word"] for w in c] for c in chunks],
        "warnings": warnings,
    }
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    for w in warnings:
        print(f"WARN: {w}", file=sys.stderr)
    print(f"OK: {len(words)} words -> {args.output} "
          f"({len(chunks)} karaoke chunks)")
    if tmpdir:
        try:
            os.remove(audio)
            os.rmdir(tmpdir)
        except OSError:
            pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
