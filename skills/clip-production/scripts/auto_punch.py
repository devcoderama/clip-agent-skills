#!/usr/bin/env python3
"""auto_punch.py — zoom punch-in / pattern interrupt otomatis.

Masalah (UPGRADE-PLAN G3, TERTUTUP-SEBAGIAN): aturan pacing hanya
teks; tidak ada eksekusi auto-zoom. Skrip ini:

  1. Mengukur energi suara per kata (RMS dari WAV 16 kHz mono) +
     mencocokkan kata kunci penekanan (Indonesia: "banget", "gila",
     "paling", "jangan", "wajib", ...).
  2. Memilih titik punch dengan jarak MINIMAL 5 dtk antar punch
     (maks 1 gaya transisi per +-5 dtk — transitions.md) — greedy
     dari energi tertinggi.
  3. Menerapkan punch HANYA dengan resep teruji: zoom STATIS
     (crop 90% + scale kembali — rekomendasi utama transitions.md
     §2; zoompan d=1 masih [perlu-verifikasi] di footage nyata)
     + opsional flash `drawbox` 0,15 dtk (resep teruji §4).
     Shake TIDAK dipakai di sini (hanya via segmentasi, §5 —
     dan hanya untuk momen impact sangat pendek).

Status: [teruji] 4 Des 2026 — video sintetis 12 dtk: 1 punch di 4,3 dtk
  (kata "GILA"/"banget", energi tinggi + keyword), durasi output sama
  (12,00 dtk), frame di jendela punch ter-zoom (MAD vs sumber 28,47),
  di luar jendela identik dengan sumber (MAD 0,10) — rasio 276x.

Pakai:
  python3 auto_punch.py --input clip.mp4 --words words.json \\
      --out clip_punch.mp4 --report-out punch.json [--flash]
"""
import argparse
import json
import subprocess
import sys
import tempfile
import wave

import numpy as np

KEYWORDS = {"banget", "gila", "parah", "luar", "paling",
            "terbaik", "jangan", "wajib", "gratis", "rahasia", "pecah",
            "gokil", "sumpah", "wow", "hebat", "menang", "gol",
            "pertama", "terakhir"}
PUNCH_DUR = 0.5   # detik — jendela zoom per punch
MIN_GAP = 5.0     # detik — maks 1 gaya transisi per +-5 dtk


def wav_to_numpy(path):
    with wave.open(path, "rb") as w:
        if w.getnchannels() != 1 or w.getframerate() != 16000:
            raise ValueError(f"{path}: harus mono 16 kHz")
        if w.getsampwidth() != 2:
            raise ValueError(f"{path}: harus 16-bit PCM")
        raw = w.readframes(w.getnframes())
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


def extract_wav16k(src, tmpdir):
    out = f"{tmpdir}/audio16k.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src,
                    "-ac", "1", "-ar", "16000", out], check=True)
    return out


def word_energy(audio, words, sr=16000):
    """RMS per kata (0,0 bila kata di luar audio / tanpa suara)."""
    energies = []
    for w in words:
        s = max(0, int(w["start"] * sr))
        e = min(len(audio), int(w["end"] * sr))
        seg = audio[s:e] if e > s else np.array([], dtype=np.float32)
        energies.append(float(np.sqrt(np.mean(seg ** 2))) if len(seg) else 0.0)
    return energies


def find_emphasis(words, energies, keywords=KEYWORDS):
    """Kata penekanan: energi >= mean+0,5*std ATAU kata kunci.

    Mengembalikan [(waktu_tengah, alasan, energi)].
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
            out.append(((w["start"] + w["end"]) / 2, "energi-tinggi", e))
    return out


def select_punches(candidates, min_gap=MIN_GAP, max_punches=None):
    """Greedy: urutkan energi tertinggi, ambil bila >= min_gap dari
    punch yang sudah terpilih. Mengembalikan waktu punch terurut."""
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
         "-show_entries", "stream=width,height", "-show_entries",
         "format=duration", "-of", "json", path],
        capture_output=True, text=True, check=True)
    info = json.loads(out.stdout)
    s = info["streams"][0]
    return int(s["width"]), int(s["height"]), float(info["format"]["duration"])


def apply_punches(input_path, punches, out_path, punch_dur=PUNCH_DUR,
                  flash=False):
    """Terapkan punch via segmentasi + concat (resep teruji).

    Tiap jendela punch [t, t+punch_dur] di-crop 90% tengah + scale
    kembali ke ukuran asli (zoom statis 1,11x); opsional flash
    drawbox 0,15 dtk di awal jendela. Audio tiap segmen dipotong
    dengan rentang yang sama (atrim) -> durasi total tidak berubah.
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
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", input_path,
                        "-c", "copy", out_path], check=True)
        return out_path
    # Satu pass filter_complex (trim + concat filter, encode sekali):
    # menghindari akumulasi priming AAC per segmen (lihat hook_reorder).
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
    filt = ";".join(parts) + f";{joins}concat=n={n}:v=1:a=1[v][a]"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", input_path,
         "-filter_complex", filt, "-map", "[v]", "-map", "[a]",
         "-c:v", "libx264", "-preset", "fast", "-pix_fmt", "yuv420p",
         "-c:a", "aac", out_path], check=True)
    return out_path


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", required=True)
    ap.add_argument("--words", required=True, help="words.json")
    ap.add_argument("--audio", default=None,
                    help="WAV 16 kHz mono (bila kosong, diekstrak dari input)")
    ap.add_argument("--keywords", default=None,
                    help="Kata kunci tambahan, dipisah koma")
    ap.add_argument("--min-gap", type=float, default=MIN_GAP)
    ap.add_argument("--max-punches", type=int, default=None)
    ap.add_argument("--punch-dur", type=float, default=PUNCH_DUR)
    ap.add_argument("--flash", action="store_true",
                    help="Flash putih 0,15 dtk di awal tiap punch")
    ap.add_argument("--out", required=True)
    ap.add_argument("--report-out", default=None)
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
    apply_punches(args.input, punches, args.out, args.punch_dur, args.flash)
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
    print(f"OK: {args.out} — {len(emphasis)} kata penekanan, "
          f"{len(punches)} punch di {punches}; durasi {dur_in:.2f} -> "
          f"{dur_out:.2f} dtk", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
