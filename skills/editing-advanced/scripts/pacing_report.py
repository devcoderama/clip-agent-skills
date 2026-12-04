#!/usr/bin/env python3
"""pacing_report.py — ukur pacing klip short-form dari daftar shot/cut.

Menghitung jumlah cut/menit, durasi shot terpanjang, interval terpanjang
tanpa perubahan visual, dan kepadatan transisi; memberi peringatan bila
ada shot diam >3 detik atau >1 transisi per 5 detik (aturan SKILL.md §2
editing-advanced: potong tiap 1-2 detik, perubahan visual tiap 1-3 detik,
maks 1 transisi per ~5 detik).

Masukan (salah satu):
  --shots FILE.json   daftar shot: [{"start": 0.0, "end": 2.5}, ...]
                      atau {"shots": [...], "duration": 30.0}
  --cuts FILE.json    daftar waktu cut: {"cuts": [2.5, 5.0], "duration": 30.0}
                      atau sekadar [2.5, 5.0] (durasi via --duration)
  --video FILE.mp4    deteksi cut otomatis: ffprobe (durasi) + ffmpeg
                      scene detection (select='gt(scene,TH)').

Keluaran: JSON (--json FILE, atau stdout bila tanpa --json) + ringkasan
manusiawi ke stdout. Exit 0 bila tanpa peringatan; dengan
--fail-on-warning, exit 1 bila ada peringatan (dipakai qa-gate).

Kejujuran pengukuran [teruji — data sintetis + video sintetis, 4 Des 2026]:
- Dari --shots/--cuts, "perubahan visual" = CUT (batas shot). Shot yang
  panjang tapi berisi gerakan kamera/zoom di dalamnya TIDAK terdeteksi
  sebagai perubahan — laporan menyebutnya "shot tanpa cut", bukan "frame
  diam". Bila butuh perubahan visual di DALAM shot, pakai --video (scene
  detection mengukur perubahan konten frame, bukan hanya cut edit).
- Dari --video, ambang scene default 0.4 (scenedetect memakai ambang
  berbeda; angka ini hanya untuk filter ffmpeg `select`). Nilai ini
  [perlu-verifikasi] di footage nyata — kalibrasi di Fase 3.

Pemakaian:
  python3 pacing_report.py --shots shots.json
  python3 pacing_report.py --cuts cuts.json --duration 36
  python3 pacing_report.py --video clip.mp4 --json pacing.json
  python3 pacing_report.py --video clip.mp4 --fail-on-warning
"""

import argparse
import json
import math
import re
import subprocess
import sys

# Ambang dari SKILL.md §2 (bukan angka universal platform — aturan kerja repo).
MAX_STATIC_SEC = 3.0        # shot tanpa perubahan visual >3 dtk = peringatan
MAX_TRANSITIONS_PER_5S = 1  # >1 transisi dalam jendela 5 dtk = peringatan
TARGET_CHANGE_EVERY_SEC = 4.0  # perubahan visual minimal tiap ~4 dtk


def shots_from_cuts(cuts, duration):
    """Bangun daftar shot dari daftar waktu cut + durasi total."""
    cuts = sorted(float(c) for c in cuts)
    cuts = [c for c in cuts if 0 < c < duration]
    bounds = [0.0] + cuts + [float(duration)]
    return [
        {"start": bounds[i], "end": bounds[i + 1]}
        for i in range(len(bounds) - 1)
        if bounds[i + 1] > bounds[i]
    ]


def load_shots(path, duration_arg=None):
    """Baca --shots/--cuts JSON; kembalikan (shots, duration)."""
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, dict) and "shots" in data:
        shots = data["shots"]
        duration = float(data.get("duration", duration_arg or 0) or 0)
    elif isinstance(data, dict) and "cuts" in data:
        duration = float(data.get("duration", duration_arg or 0) or 0)
        if not duration:
            raise ValueError("durasi wajib: isi 'duration' di JSON atau --duration")
        return shots_from_cuts(data["cuts"], duration), duration
    elif isinstance(data, list) and data and isinstance(data[0], dict):
        shots = data
        duration = float(duration_arg or max(s["end"] for s in shots))
    elif isinstance(data, list):
        if not duration_arg:
            raise ValueError("durasi wajib: --duration untuk daftar cut polos")
        return shots_from_cuts(data, float(duration_arg)), float(duration_arg)
    else:
        raise ValueError("format JSON tidak dikenal: pakai {shots:[...]} atau {cuts:[...]}")
    shots = [
        {"start": float(s["start"]), "end": float(s["end"]),
         **({"transition": s["transition"]} if "transition" in s else {})}
        for s in shots
    ]
    shots.sort(key=lambda s: s["start"])
    if not duration:
        duration = max(s["end"] for s in shots)
    return shots, float(duration)


def probe_duration(video):
    """Durasi video (detik) via ffprobe; None bila gagal."""
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "json", video],
        capture_output=True, text=True, timeout=120,
    )
    if r.returncode != 0:
        return None
    try:
        return float(json.loads(r.stdout)["format"]["duration"])
    except (KeyError, ValueError, TypeError):
        return None


def detect_scene_changes(video, threshold=0.4):
    """Waktu perubahan scene (detik) via ffmpeg select/showinfo.

    Mengembalikan daftar pts_time saat skor scene > threshold. Frame
    pertama (t=0) tidak dihitung sebagai perubahan.
    """
    vf = f"select='gt(scene,{threshold})',showinfo"
    r = subprocess.run(
        ["ffmpeg", "-v", "info", "-i", video, "-vf", vf,
         "-f", "null", "-"],
        capture_output=True, text=True, timeout=600,
    )
    times = []
    for line in r.stderr.splitlines():
        m = re.search(r"showinfo.*pts_time:([0-9.]+)", line)
        if m:
            t = float(m.group(1))
            if t > 0.05:
                times.append(t)
    return sorted(times)


def max_transitions_in_window(cuts, window_sec=5.0):
    """Jumlah cut terbanyak di dalam jendela geser `window_sec` detik."""
    best = 0
    for i, t in enumerate(cuts):
        j = i
        while j < len(cuts) and cuts[j] - t < window_sec:
            j += 1
        best = max(best, j - i)
    return best


# Nilai `transition` pada batas shot yang DIANGGAP efek transisi (bukan
# hard cut): "whip", "zoom", "slide", "fade", "dip", "xfade", ...
# Hard cut ("cut"/"hard"/kosong) TIDAK dihitung — aturan "maks 1 transisi
# per ~5 detik" berlaku untuk transisi berefek, sementara potongan rapat
# tiap 1-2 detik memakai hard cut (SKILL.md §2 prinsip 1).
def is_effect_transition(shot):
    t = str(shot.get("transition") or "").strip().lower()
    return t not in ("", "cut", "hard", "hardcut", "hard-cut", "none")


def analyze_shots(shots, duration):
    """Hitung metrik pacing dari daftar shot + durasi. Fungsi murni."""
    if duration <= 0:
        raise ValueError("durasi harus > 0")
    if not shots:
        raise ValueError("daftar shot kosong")
    durations = [s["end"] - s["start"] for s in shots]
    cuts = sorted(s["start"] for s in shots[1:])
    n_cuts = len(cuts)
    cuts_per_minute = n_cuts / duration * 60.0
    longest_shot = max(durations)
    mean_shot = sum(durations) / len(durations)
    # Interval tanpa perubahan visual = jarak antar cut (termasuk dari
    # 0 ke cut pertama dan cut terakhir ke akhir video).
    bounds = [0.0] + cuts + [float(duration)]
    gaps = [bounds[i + 1] - bounds[i] for i in range(len(bounds) - 1)]
    longest_gap = max(gaps)
    max_cuts_5s = max_transitions_in_window(cuts, 5.0)
    # Transisi berefek saja (bukan hard cut) yang dihitung untuk aturan
    # "maks 1 transisi per 5 detik". Bila shot tak membawa info jenis
    # transisi, metrik ini None dan TIDAK ada peringatan jenis ini.
    fx_cuts = sorted(s["start"] for s in shots[1:] if is_effect_transition(s))
    has_fx_info = any("transition" in s for s in shots[1:])
    max_in_5s = max_transitions_in_window(fx_cuts, 5.0) if has_fx_info else None

    warnings = []
    static_shots = [s for s in shots if s["end"] - s["start"] > MAX_STATIC_SEC]
    for s in static_shots:
        warnings.append({
            "code": "LONG_STATIC_SHOT",
            "message": (
                f"shot diam {s['start']:.2f}-{s['end']:.2f} dtk "
                f"({s['end'] - s['start']:.2f} dtk tanpa cut, ambang {MAX_STATIC_SEC} dtk)"
            ),
            "start": s["start"],
            "end": s["end"],
        })
    if has_fx_info and max_in_5s is not None and max_in_5s > MAX_TRANSITIONS_PER_5S:
        warnings.append({
            "code": "TOO_MANY_TRANSITIONS",
            "message": (
                f"{max_in_5s} transisi berefek dalam satu jendela 5 detik "
                f"(maks {MAX_TRANSITIONS_PER_5S}) — potongan rapat boleh, "
                "tapi efek transisinya dikurangi (pakai hard cut)"
            ),
        })
    if longest_gap > TARGET_CHANGE_EVERY_SEC:
        warnings.append({
            "code": "SPARSE_VISUAL_CHANGE",
            "message": (
                f"interval tanpa perubahan visual terpanjang {longest_gap:.2f} dtk "
                f"(target tiap <= {TARGET_CHANGE_EVERY_SEC} dtk) — tambah "
                "potongan/teks/zoom atau buang detik itu"
            ),
        })

    return {
        "duration_sec": round(float(duration), 3),
        "num_shots": len(shots),
        "num_cuts": n_cuts,
        "cuts_per_minute": round(cuts_per_minute, 2),
        "mean_shot_sec": round(mean_shot, 3),
        "longest_shot_sec": round(longest_shot, 3),
        "longest_gap_no_visual_change_sec": round(longest_gap, 3),
        "max_cuts_per_5s": max_cuts_5s,
        "max_transitions_per_5s": max_in_5s,
        "transition_info_present": has_fx_info,
        "warnings": warnings,
        "passed": not warnings,
    }


def format_summary(report, source):
    """Ringkasan manusiawi satu layar."""
    lines = [
        f"Pacing: {source}",
        f"  durasi {report['duration_sec']} dtk, {report['num_shots']} shot, "
        f"{report['num_cuts']} cut ({report['cuts_per_minute']} cut/menit)",
        f"  shot rata-rata {report['mean_shot_sec']} dtk, "
        f"terpanjang {report['longest_shot_sec']} dtk",
        f"  interval tanpa perubahan visual terpanjang: "
        f"{report['longest_gap_no_visual_change_sec']} dtk",
        f"  cut terbanyak per 5 dtk: {report['max_cuts_per_5s']} "
        f"(hard cut rapat tiap 1-2 dtk boleh; yang dibatasi efek transisi)",
    ]
    fx = report["max_transitions_per_5s"]
    lines.append(
        f"  transisi berefek terbanyak per 5 dtk: "
        f"{fx if fx is not None else 'tidak diketahui (shot tanpa info jenis transisi)'}"
    )
    if report["passed"]:
        lines.append("  LULUS — tidak ada peringatan pacing.")
    else:
        lines.append(f"  {len(report['warnings'])} peringatan:")
        for w in report["warnings"]:
            lines.append(f"    [{w['code']}] {w['message']}")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Laporan pacing klip short-form (cut/menit, shot "
                    "terpanjang, interval tanpa perubahan visual).")
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--shots", help="JSON daftar shot {shots:[{start,end}]}")
    src.add_argument("--cuts", help="JSON daftar waktu cut {cuts:[...]}")
    src.add_argument("--video", help="video: deteksi cut otomatis (ffprobe+ffmpeg)")
    ap.add_argument("--duration", type=float, help="durasi total (dtk) bila JSON tak menyediakannya")
    ap.add_argument("--scene-threshold", type=float, default=0.4,
                    help="ambang scene ffmpeg untuk --video (default 0.4)")
    ap.add_argument("--json", help="tulis laporan JSON ke file ini")
    ap.add_argument("--fail-on-warning", action="store_true",
                    help="exit 1 bila ada peringatan (untuk qa-gate)")
    args = ap.parse_args(argv)

    if args.video:
        duration = probe_duration(args.video)
        if duration is None:
            print(f"error: ffprobe gagal membaca {args.video}", file=sys.stderr)
            return 2
        cuts = detect_scene_changes(args.video, args.scene_threshold)
        shots = shots_from_cuts(cuts, duration)
        source = f"{args.video} (scene-detection, ambang {args.scene_threshold})"
    else:
        try:
            shots, duration = load_shots(args.shots or args.cuts, args.duration)
        except ValueError as e:
            print(f"error: {e}", file=sys.stderr)
            return 2
        source = args.shots or args.cuts

    try:
        report = analyze_shots(shots, duration)
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    report["source"] = source
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
    print(format_summary(report, source))
    if args.json:
        print(f"  JSON: {args.json}")
    if args.fail_on_warning and not report["passed"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
