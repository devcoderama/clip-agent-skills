#!/usr/bin/env python3
"""remove_deadair.py — potong jeda diam + filler, jaga A/V sync.

Masalah (UPGRADE-PLAN G3, TERTUTUP-SEBAGIAN): deteksi dead air hanya
`silencedetect` (deteksi saja, [teruji]); tidak ada eksekusi potong.
Skrip ini:

  1. Deteksi diam via ffmpeg `silencedetect` (noise=-40dB, d=0.5 —
     resep [teruji]: jeda 2,0-4,0 dtk terdeteksi tepat).
  2. Deteksi filler dari words.json: "eee", "anu", "um", "eh", "hmm"
     (kata pengisi Indonesia/Inggris — rentang kata +/- margin).
  3. Pertahankan jeda DRAMATIS: jeda yang masuk --keep START:END
     atau field "keep_ranges"/"dramatic_pauses" di moments.json
     TIDAK dipotong (flag dari skor momen).
  4. Potong dengan rantai `xfade` (video) + `acrossfade` (audio)
     durasi 20 ms di tiap sambungan — resep [teruji] transitions.md
     §1. Keduanya memendekkan total dengan jumlah SAMA, jadi A/V
     sync terjaga (syarat lulus: selisih durasi video vs audio
     <=1 frame = 0,033 dtk @30fps). Jangan potong audio tanpa video
     (bug lama speed ramp — lihat perangkap (m)).

Status: [teruji] 4 Des 2026 — video sintetis 10 dtk (diam 3-5 dtk):
  output 7,95 dtk (harapan 7,95 = 10 - 2,0 cut - 0,053 xfade+margin),
  selisih durasi video vs audio 0,000 dtk; jeda dramatis di --keep
  dipertahankan. Klip nyata B1 Speed 60fps 12 dtk: 2 potongan
  (0,918-2,184 + 4,377-4,981 dtk), 12,00 -> 10,07 dtk (harapan
  10,06), A/V selisih 0,011 dtk (<=1 frame).
  BUG YANG DIPERBAIKI 4 Des 2026: rantai xfade TANPA margin 1 frame
  membuang segmen pertama bila akhir transisi melewati durasi
  frame-rounded-nya (B1: video 7,03 vs audio 10,09 dtk) — kini
  offset = total - durasi - 1/fps (lihat build_filter).

Pakai:
  python3 remove_deadair.py --input clip.mp4 --out clip_tight.mp4 \\
      --report-out report.json [--words words.json] \\
      [--moments moments.json --moment-index 0] [--keep 12.0:14.5]
"""
import argparse
import json
import re
import subprocess
import sys

FILLERS = {"eee", "anu", "um", "eh", "hmm", "uh", "ehh", "umm", "ano",
           "emm", "ah", "oh"}
XFADE_D = 0.02  # 20 ms — di atas syarat crossfade >=10 ms
FRAME_TOL = 1 / 30.0  # 1 frame @30fps


def ffprobe_streams(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "stream=codec_type,duration", "-show_entries", "format=duration",
         "-of", "json", path], capture_output=True, text=True, check=True)
    info = json.loads(out.stdout)
    dur = {"format": float(info["format"]["duration"])}
    for s in info.get("streams", []):
        if s.get("duration"):
            dur[s["codec_type"]] = float(s["duration"])
    return dur


def detect_silences(path, noise="-40dB", min_d=0.5):
    """[(start, end)] jeda diam dari ffmpeg silencedetect."""
    proc = subprocess.run(
        ["ffmpeg", "-v", "info", "-i", path, "-af",
         f"silencedetect=noise={noise}:d={min_d}", "-f", "null", "-"],
        capture_output=True, text=True)
    silences, start = [], None
    for line in proc.stderr.splitlines():
        m = re.search(r"silence_start:\s*([\d.]+)", line)
        if m:
            start = float(m.group(1))
        m = re.search(r"silence_end:\s*([\d.]+)", line)
        if m and start is not None:
            silences.append((start, float(m.group(1))))
            start = None
    # Diam sampai akhir file (tanpa silence_end): tutup di durasi.
    if start is not None:
        dur = ffprobe_streams(path)["format"]
        silences.append((start, dur))
    return [(round(s, 3), round(e, 3)) for s, e in silences
            if e - s >= min_d]


def filler_ranges(words):
    """Rentang filler dari words.json (kata +/- margin)."""
    ranges = []
    for w in words:
        txt = w["word"].strip().lower().strip(".,!?…")
        if txt in FILLERS:
            ranges.append((max(0.0, round(w["start"] - 0.05, 3)),
                           round(w["end"] + 0.08, 3)))
    return ranges


def overlaps(a, b):
    return a[0] < b[1] and b[0] < a[1]


def _kept_from_cuts(duration, cuts):
    kept, cur = [], 0.0
    for s, e in cuts:
        if s > cur:
            kept.append((round(cur, 3), round(s, 3)))
        cur = max(cur, e)
    if duration - cur > 0.001:
        kept.append((round(cur, 3), round(duration, 3)))
    return kept


def plan_cuts(duration, silences, fillers, keep_ranges, min_keep=0.15):
    """Rencana potong -> (cuts, kept).

    cuts = gabungan diam + filler, minus yang bersentuhan keep_ranges
    (jeda dramatis). Potongan yang menyisakan segmen kept < min_keep
    dibatalkan satu per satu (segmen mikro merusak rantai xfade).
    """
    cuts = []
    for s, e in silences + fillers:
        if any(overlaps((s, e), k) for k in keep_ranges):
            continue  # jeda dramatis / filler yang dijaga
        cuts.append((round(s, 3), round(e, 3)))
    cuts.sort()
    merged = []
    for s, e in cuts:
        if merged and s <= merged[-1][1] + 0.05:
            merged[-1] = (merged[-1][0], max(merged[-1][1], e))
        else:
            merged.append((s, e))
    cuts = merged
    # Batalkan cut yang menyisakan kept mikro: hapus cut di sebelah
    # segmen kept terkecil, ulangi sampai semua kept >= min_keep.
    while cuts:
        kept = _kept_from_cuts(duration, cuts)
        tiny = [k for k in kept if k[1] - k[0] < min_keep]
        if not tiny:
            break
        s, e = tiny[0]
        # Cut sebelum segmen mungil berakhir di s; cut sesudah mulai di e.
        before = [c for c in cuts if abs(c[1] - s) < 0.01]
        after = [c for c in cuts if abs(c[0] - e) < 0.01]
        drop = before[0] if before else (after[0] if after else cuts[0])
        cuts.remove(drop)
    return cuts, _kept_from_cuts(duration, cuts)


def build_filter(segments, fps=30.0):
    """Filter_complex: trim tiap segmen + rantai xfade/acrossfade.

    Crossfade video 20 ms (XFADE_D) + margin keamanan 1 frame:
    `offset` = total_sebelumnya - 20 ms - 1/fps, dan acrossfade audio
    d = 20 ms + 1/fps — keduanya memendekkan total dengan jumlah SAMA
    (20 ms + 1 frame per sambungan), jadi A/V sync terjaga.
    Margin 1 frame WAJIB: durasi nominal segmen (mis. 0,918 dtk)
    dibulatkan ke grid frame oleh trim (55 frame @60fps = 0,9167 dtk);
    bila akhir transisi (offset + durasi) melewati durasi AKTUAL
    input pertama walau <1 frame, xfade MEMBUANG input pertama —
    teruji di B1 60fps: video 7,03 dtk vs audio 10,09 dtk.
    """
    n = len(segments)
    margin = 1.0 / fps
    fade = XFADE_D
    audio_fade = XFADE_D + margin
    parts = []
    if n > 1:
        v_splits = "".join(f"[sv{i}]" for i in range(n))
        a_splits = "".join(f"[sa{i}]" for i in range(n))
        parts.append(f"[0:v]split={n}{v_splits}")
        parts.append(f"[0:a]asplit={n}{a_splits}")
    for i, (s, e) in enumerate(segments):
        if n > 1:
            parts.append(
                f"[sv{i}]trim=start={s}:end={e},setpts=PTS-STARTPTS[t{i}];"
                f"[sa{i}]atrim=start={s}:end={e},asetpts=PTS-STARTPTS[ta{i}]")
        else:
            parts.append(
                f"[0:v]trim=start={s}:end={e},setpts=PTS-STARTPTS[t0];"
                f"[0:a]atrim=start={s}:end={e},asetpts=PTS-STARTPTS[ta0]")
    if n == 1:
        return ";".join(parts), "[t0]", "[ta0]", 0.0
    # Rantai xfade/acrossfade: total setelah k sambungan =
    # sum(dur segmen 0..k) - k*(fade+margin); offset sambungan ke-(k+1) =
    # total_sebelumnya - fade - margin.
    total = segments[0][1] - segments[0][0]
    v_prev, a_prev = "[t0]", "[ta0]"
    for k in range(1, n):
        off = total - fade - margin
        v_next, a_next = f"[xv{k}]", f"[xa{k}]"
        parts.append(
            f"{v_prev}[t{k}]xfade=transition=fade:duration={fade:.3f}"
            f":offset={off:.3f}{v_next};"
            f"{a_prev}[ta{k}]acrossfade=d={audio_fade:.3f}{a_next}")
        v_prev, a_prev = v_next, a_next
        total += (segments[k][1] - segments[k][0]) - fade - margin
    return ";".join(parts), v_prev, a_prev, fade + margin


def ffprobe_fps(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", path],
        capture_output=True, text=True, check=True)
    num, den = out.stdout.strip().split("/")
    return float(num) / float(den)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--words", default=None, help="words.json (filler)")
    ap.add_argument("--moments", default=None,
                    help="moments.json (keep_ranges / dramatic_pauses)")
    ap.add_argument("--moment-index", type=int, default=0)
    ap.add_argument("--keep", action="append", default=[],
                    help="Rentang jeda dramatis START:END (boleh diulang)")
    ap.add_argument("--noise", default="-40dB")
    ap.add_argument("--min-silence", type=float, default=0.5)
    ap.add_argument("--report-out", default=None)
    args = ap.parse_args()

    dur_info = ffprobe_streams(args.input)
    duration = dur_info["format"]
    silences = detect_silences(args.input, args.noise, args.min_silence)

    words = []
    if args.words:
        with open(args.words, encoding="utf-8") as f:
            wdata = json.load(f)
        words = [w for s in wdata.get("segments", []) for w in s.get("words", [])]
    fillers = filler_ranges(words)

    keep_ranges = []
    for k in args.keep:
        s, e = k.split(":")
        keep_ranges.append((float(s), float(e)))
    if args.moments:
        with open(args.moments, encoding="utf-8") as f:
            moment = json.load(f)["moments"][args.moment_index]
        for key in ("keep_ranges", "dramatic_pauses"):
            for r in moment.get(key, []):
                keep_ranges.append((float(r[0]), float(r[1])))

    cuts, kept = plan_cuts(duration, silences, fillers, keep_ranges)
    fps = ffprobe_fps(args.input)
    filt, vlabel, alabel, per_join = build_filter(kept, fps)
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", args.input,
         "-filter_complex", filt, "-map", vlabel, "-map", alabel,
         "-c:v", "libx264", "-preset", "fast", "-pix_fmt", "yuv420p",
         "-c:a", "aac", args.out], check=True)
    out_info = ffprobe_streams(args.out)
    v_dur = out_info.get("video", out_info["format"])
    a_dur = out_info.get("audio", out_info["format"])
    av_diff = abs(v_dur - a_dur)
    expected = sum(e - s for s, e in kept) - max(0, len(kept) - 1) * per_join
    report = {"input": args.input, "duration_in": round(duration, 3),
              "silences": silences, "fillers": fillers,
              "keep_ranges": keep_ranges, "cuts": cuts, "kept": kept,
              "duration_out": round(out_info["format"], 3),
              "duration_expected": round(expected, 3),
              "video_duration": round(v_dur, 3),
              "audio_duration": round(a_dur, 3),
              "av_diff_sec": round(av_diff, 4),
              "av_sync_ok": av_diff <= FRAME_TOL}
    if args.report_out:
        with open(args.report_out, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
    print(f"OK: {args.out} — {len(cuts)} potongan, durasi "
          f"{duration:.2f} -> {out_info['format']:.2f} dtk "
          f"(harapan {expected:.2f}); A/V selisih {av_diff:.3f} dtk "
          f"({'OK <=1 frame' if report['av_sync_ok'] else 'GAGAL >1 frame'})",
          file=sys.stderr)
    return 0 if report["av_sync_ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
