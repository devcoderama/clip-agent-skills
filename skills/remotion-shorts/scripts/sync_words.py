#!/usr/bin/env python3
"""Sinkronisasi timing kata dari audio TTS untuk karaoke Remotion.

Alur (WAJIB — lihat skills/remotion-shorts/SKILL.md §5.5):
  1. Resample audio ke 16 kHz mono (ffmpeg). faster-whisper mengasumsikan
     audio 16 kHz; audio TTS 22,05 kHz membuat timing kata melar ~1,378x
     bila tidak di-resample [dari-repo].
  2. faster-whisper dengan word_timestamps=True -> timing tiap kata.
  3. Teks TAMPILAN diambil dari naskah asli (bukan dari hasil Whisper),
     agar ejaan benar (mis. "TARDIGRADA", "SEPULUH"). Whisper hanya
     memberi timing; kata-katanya dipetakan ke kata naskah via pencocokan
     urutan (difflib). Kata naskah yang tidak ketemu di transkrip diberi
     timing interpolasi dari tetangganya.

Penggunaan:
  python3 scripts/sync_words.py --audio narasi-16k.wav \
      --script naskah-<topik>.md --output words.json [--model small]
  python3 scripts/sync_words.py --audio narasi.wav \
      --script naskah-<topik>.md --output words.json --resample

  --resample : resample dulu ke 16 kHz mono via ffmpeg (butuh ffmpeg di
      PATH). Tanpa flag ini, audio dianggap SUDAH 16 kHz mono — script
      tetap memeriksa sample rate-nya dan berhenti bila bukan 16 kHz.

Output JSON:
  {"model": ..., "sample_rate_hz": 16000, "source_audio": ...,
   "words": [{"word": ..., "start": ..., "end": ..., "fact": ...}, ...],
   "chunks": [[...5 kata...], ...], "warnings": [...]}

  "fact" diisi dari penanda fakta di naskah: baris "FAKTA <n>" (atau
  "## Fakta <n>") memulai fakta ke-n (0-based). Tanpa penanda, semua kata
  masuk fact 0. "chunks" = kelompok ≤5 kata untuk karaoke (aturan skill).

Instalasi (bila faster-whisper belum ada) [perlu-verifikasi di mesinmu]:
  python3 -m venv .venv && .venv/bin/pip install faster-whisper
  # butuh juga ffmpeg di PATH. Model "tiny" (~75 MB) diunduh otomatis
  # saat pertama dipakai; "small" lebih akurat untuk timing final.

Status uji: lihat docs/TESTING.md (bila ada) — script ini [perlu-verifikasi]
sampai diuji pada audio TTS nyata di mesinmu.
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
    """Sample rate audio via ffprobe. [dari-repo] — ffprobe standar."""
    r = run(["ffprobe", "-v", "error", "-select_streams", "a:0",
             "-show_entries", "stream=sample_rate,channels",
             "-of", "csv=p=0", path])
    if r.returncode != 0:
        raise fail(f"ffprobe gagal membaca {path}: {r.stderr.strip()}")
    parts = r.stdout.strip().split(",")
    try:
        return int(parts[0])
    except (IndexError, ValueError):
        raise fail(f"tidak bisa membaca sample rate dari {path}")


def resample_16k(src: str, dst: str) -> None:
    """Resample ke 16 kHz mono — perbaikan perangkap timing 1,378x."""
    r = run(["ffmpeg", "-y", "-v", "error", "-i", src,
             "-ar", str(EXPECTED_SR), "-ac", "1", dst])
    if r.returncode != 0:
        raise fail(f"ffmpeg resample gagal: {r.stderr.strip()}")


def read_script(path: str) -> list[tuple[str, int]]:
    """Baca naskah -> list (kata, nomor_fakta). Tanda baca dipertahankan
    pada kata (tampilan karaoke), tapi dinormalisasi saat pencocokan."""
    with open(path, encoding="utf-8") as f:
        text = f.read()
    words: list[tuple[str, int]] = []
    fact = 0
    for line in text.splitlines():
        m = re.search(r"(?i)\bfakta\s+(\d+)\b", line)
        if m:
            fact = int(m.group(1)) - 1  # "FAKTA 1" -> fact 0
        # Lewati heading/markdown murni & baris penanda fakta itu sendiri.
        if line.strip().startswith("#") or re.search(r"(?i)^\s*fakta\s+\d+\b", line.strip()):
            continue
        for w in line.split():
            words.append((w, fact))
    return words


def norm(word: str) -> str:
    return re.sub(r"[^\w]", "", word.lower())


def transcribe(audio_16k: str, model: str, language: str) -> list[dict]:
    """Transkripsi word-level. Audio di-decode ke numpy via ffmpeg
    (bukan via PyAV) — menghindari ketidakcocokan versi PyAV vs
    faster-whisper (mis. av 19 menolak kwarg `metadata_errors`)."""
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        raise fail(
            "faster-whisper belum terinstal. Instal dulu: "
            "python3 -m venv .venv && .venv/bin/pip install faster-whisper"
        )
    import numpy as np

    r = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", audio_16k,
         "-ar", str(EXPECTED_SR), "-ac", "1",
         "-f", "s16le", "-acodec", "pcm_s16le", "-"],
        capture_output=True)
    if r.returncode != 0:
        raise fail(f"ffmpeg decode gagal: {r.stderr.decode(errors='replace')}")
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
    """Petakan timing Whisper ke kata naskah. Teks tampilan SELALU dari
    naskah; Whisper hanya menyumbang start/end."""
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
    # Interpolasi kata yang tidak ketemu: bagi rata selisih tetangga.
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
    ap.add_argument("--audio", required=True, help="File audio TTS")
    ap.add_argument("--script", required=True, help="Naskah asli (.md/.txt)")
    ap.add_argument("--output", required=True, help="File JSON output")
    ap.add_argument("--model", default="tiny",
                    help="Model faster-whisper (default: tiny; "
                         "'small' lebih akurat untuk timing final)")
    ap.add_argument("--language", default="id", help="Kode bahasa (default: id)")
    ap.add_argument("--resample", action="store_true",
                    help="Resample dulu ke 16 kHz mono via ffmpeg")
    args = ap.parse_args()

    if not os.path.exists(args.audio):
        raise fail(f"audio tidak ditemukan: {args.audio}")
    if not os.path.exists(args.script):
        raise fail(f"naskah tidak ditemukan: {args.script}")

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
                f"audio {sr} Hz, bukan 16 kHz. Jalankan dengan --resample "
                f"atau: ffmpeg -i {args.audio} -ar 16000 -ac 1 <out-16k.wav>"
            )

    script_words = read_script(args.script)
    if not script_words:
        raise fail(f"tidak ada kata di naskah: {args.script}")
    heard = transcribe(audio, args.model, args.language)
    if not heard:
        warnings.append("Whisper tidak mendeteksi kata apa pun di audio "
                        "(audio diam / bukan ucapan / model gagal). "
                        "Output berisi timing interpolasi dari durasi audio.")
        # Fallback: bagi rata durasi audio ke semua kata naskah.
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
                f"Whisper hanya mendeteksi {len(heard)} kata dari "
                f"{len(script_words)} kata naskah — periksa audio/naskah, "
                f"timing sisanya hasil interpolasi.")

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
    print(f"OK: {len(words)} kata -> {args.output} "
          f"({len(chunks)} chunk karaoke)")
    if tmpdir:
        try:
            os.remove(audio)
            os.rmdir(tmpdir)
        except OSError:
            pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
