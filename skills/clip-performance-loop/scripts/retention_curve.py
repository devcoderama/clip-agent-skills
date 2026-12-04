#!/usr/bin/env python3
"""Impor + analisis kurva retensi — clip-performance-loop.

Membaca kurva retensi dari file CSV LOKAL lalu menandai titik drop-off dan
memetakannya ke detik klip + saran edit. Stdlib saja (csv, argparse, json).

DUA BENTUK INPUT (keduanya file lokal; tanpa API, tanpa kredensial):
  A. Per-detik generik: kolom `second` (+ `retention_pct` atau
     `audience_pct`). Satu baris per detik (atau per bucket detik).
  B. YouTube Analytics API: kolom `elapsedVideoTimeRatio` (0,01–1,0) +
     `audienceWatchRatio` (0–1, bisa >1 bila penonton memutar ulang) +
     opsional `relativeRetentionPerformance` (0–1; 0,5 = median video
     sejenis). WAJIB `--duration` (detik) untuk mengubah rasio -> detik.
     Nama dimensi/metrik ini resmi API YouTube (lihat
     references/retention-curve.md); file CSV-nya dibuat pengguna dari
     hasil query API-nya sendiri — skrip tidak memanggil API.

  TikTok / Instagram TIDAK menyediakan kurva retensi per-detik di ekspor
  CSV-nya [perlu-verifikasi]: TikTok hanya memberi rata-rata durasi tonton
  + "watched full video rate"; IG hanya rata-rata durasi tonton (API).
  Untuk kedua platform itu, kurva TIDAK BISA diimpor — pakai metrik
  agregat di metrics-log.csv saja, jangan mengarang kurva.

KEJUJURAN:
  - Kurva menjelaskan KAPAN penonton pergi, bukan MENGAPA. Saran edit di
    sini adalah hipotesis yang dicek manual di detik itu ("cek apakah ada
    dead air / pergantian topik / caption hilang di detik X"), bukan
    diagnosis.
  - Drop-off dihitung dari SELISIH antar titik berurutan (poin persentase).
    Ambang default `--min-drop 5` poin = ambang kerja repo, BUKAN ambang
    resmi platform (platform tidak mempublikasikan ambang apa pun).
  - Kurva dari video dengan views sangat sedikit tidak stabil — skrip
    menulis n titik + rentang, dan menolak menyimpulkan bila titik < 5.

Penggunaan:
    python3 scripts/retention_curve.py kurva.csv --duration 45
    python3 scripts/retention_curve.py kurva-api.csv --duration 45 \\
        --clip-id CONTOH-001 --out retention-report.md
    python3 scripts/retention_curve.py kurva.csv --duration 45 --json
"""

import argparse
import csv
import json
import sys

# Kolom yang dikenali (tidak sensitif huruf; spasi dinormalisasi).
SECOND_COLS = ("second", "elapsed_seconds", "elapsed second",
               "time_s", "timestamp_s", "second_s")
RETENTION_COLS = ("retention_pct", "retention", "audience_pct",
                  "audience_percentage", "retention_percent")
RATIO_TIME_COLS = ("elapsedvideotimeratio", "elapsed_video_time_ratio")
RATIO_RET_COLS = ("audiencewatchratio", "audience_watch_ratio")
RELATIVE_COLS = ("relativeretentionperformance",
                 "relative_retention_performance")


def _norm(name):
    return (name or "").strip().lower().replace(" ", "_")


def _to_float(value):
    if value is None:
        return None
    text = str(value).strip().rstrip("%")
    if not text:
        return None
    try:
        return float(text.replace(",", "."))
    except ValueError:
        return None


def parse_retention_csv(path, duration_s=None):
    """Baca CSV kurva -> list [(detik, retensi_%)] terurut naik.

    Kembalikan (points, meta) dengan meta berisi bentuk input, n titik,
    dan peringatan. Gagal (ValueError) bila kolom tidak dikenali atau
    titik < 2.
    """
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            raise ValueError("file kosong / tanpa header")
        headers = {_norm(h): h for h in reader.fieldnames if h}
        rows = list(reader)

    def find(candidates):
        for c in candidates:
            if c in headers:
                return headers[c]
        return None

    second_col = find(SECOND_COLS)
    ret_col = find(RETENTION_COLS)
    ratio_time_col = find(RATIO_TIME_COLS)
    ratio_ret_col = find(RATIO_RET_COLS)
    relative_col = find(RELATIVE_COLS)

    points, relative = [], []
    warnings = []
    if second_col and ret_col:
        shape = "per-detik"
        for i, row in enumerate(rows, start=2):
            sec = _to_float(row.get(second_col))
            ret = _to_float(row.get(ret_col))
            if sec is None or ret is None:
                warnings.append(f"baris {i}: detik/retensi tidak terbaca — "
                                "dilewati")
                continue
            points.append((sec, ret))
    elif ratio_time_col and ratio_ret_col:
        shape = "youtube-analytics-api"
        if duration_s is None:
            raise ValueError(
                "format YouTube Analytics API (elapsedVideoTimeRatio) butuh "
                "--duration DETIK untuk mengubah rasio menjadi detik")
        for i, row in enumerate(rows, start=2):
            ratio = _to_float(row.get(ratio_time_col))
            ret = _to_float(row.get(ratio_ret_col))
            if ratio is None or ret is None:
                warnings.append(f"baris {i}: rasio tidak terbaca — dilewati")
                continue
            points.append((ratio * duration_s, ret * 100.0))
            if relative_col:
                rel = _to_float(row.get(relative_col))
                relative.append(rel)
    else:
        raise ValueError(
            "kolom kurva tidak dikenali. Butuh (second + retention_pct) "
            "atau (elapsedVideoTimeRatio + audienceWatchRatio). Header yang "
            f"ditemukan: {', '.join(reader.fieldnames)}")

    points.sort()
    # Dedup detik yang sama (ambil nilai pertama).
    deduped = []
    for sec, ret in points:
        if deduped and abs(sec - deduped[-1][0]) < 1e-9:
            continue
        deduped.append((sec, ret))
    if len(deduped) < 2:
        raise ValueError(f"hanya {len(deduped)} titik kurva terbaca — "
                         "butuh minimal 2 titik")
    meta = {"shape": shape, "n_points": len(deduped),
            "warnings": warnings,
            "has_relative": bool(relative),
            "relative_median": (sorted(relative)[len(relative) // 2]
                                if relative else None)}
    return deduped, meta


def find_dropoffs(points, min_drop=5.0):
    """Analisis drop-off. Kembalikan dict hasil.

    - drops: selisih antar titik berurutan <= -min_drop, urut terbesar.
    - hook_drop: retensi awal (titik pertama) vs titik di/terdekat <=3 dtk.
    - crossings: detik pertama retensi < 50% dan < 30% dari titik awal.
    - bumps: kenaikan antar titik >= +3 poin (kemungkinan ditonton ulang).
    """
    start_sec, start_ret = points[0]
    end_sec, end_ret = points[-1]
    drops = []
    bumps = []
    for (s0, r0), (s1, r1) in zip(points, points[1:]):
        delta = r1 - r0
        if delta <= -min_drop:
            drops.append({"from_s": s0, "to_s": s1, "drop_pp": round(-delta, 1),
                          "ret_before": r0, "ret_after": r1})
        elif delta >= 3.0:
            bumps.append({"from_s": s0, "to_s": s1, "rise_pp": round(delta, 1),
                          "ret_before": r0, "ret_after": r1})
    drops.sort(key=lambda d: d["drop_pp"], reverse=True)

    hook_end = None
    for sec, ret in points:
        if sec <= 3.0:
            hook_end = (sec, ret)
    hook_drop = None
    if hook_end is not None and hook_end[0] > start_sec:
        hook_drop = {"at_s": hook_end[0],
                     "drop_pp": round(start_ret - hook_end[1], 1),
                     "ret_start": start_ret, "ret_at": hook_end[1]}

    crossings = {}
    for label, frac in (("50%", 0.5), ("30%", 0.3)):
        for sec, ret in points:
            if ret < start_ret * frac:
                crossings[label] = sec
                break
    return {
        "start_s": start_sec, "start_ret": start_ret,
        "end_s": end_sec, "end_ret": end_ret,
        "total_drop_pp": round(start_ret - end_ret, 1),
        "drops": drops, "bumps": bumps,
        "hook_drop": hook_drop, "crossings": crossings,
    }


def suggest_edits(analysis, duration_s=None):
    """Drop-off -> saran edit. Setiap saran adalah HIPOTESIS untuk dicek
    manual di detik itu — bukan diagnosis ("cek apakah ...")."""
    suggestions = []
    hook = analysis["hook_drop"]
    if hook and hook["drop_pp"] >= 5:
        suggestions.append(
            f"Hook lemah di detik 0–{hook['at_s']:g}: retensi turun "
            f"{hook['drop_pp']} poin sebelum detik {hook['at_s']+1:g}. "
            "Cek apakah 3 detik pertama sudah berisi visual/ klaim terkuat — "
            "bukan salam, bukan throat-clearing. Uji varian hook lain "
            "(lihat score_hook.py) sebelum menyalahkan isi klip.")
    elif hook:
        suggestions.append(
            f"Hook bertahan: retensi hanya turun {hook['drop_pp']} poin "
            f"dalam 3 detik pertama. Pertahankan pola hook ini.")
    for d in analysis["drops"][:3]:
        when = f"detik {d['from_s']:g}–{d['to_s']:g}"
        suggestions.append(
            f"Drop-off {d['drop_pp']} poin di {when} (retensi "
            f"{d['ret_before']}% -> {d['ret_after']}%). Cek apa yang terjadi "
            "di detik itu: jeda/dead air? Pergantian topik mendadak? Caption "
            "hilang / visual diam? Bila dead air: potong (remove_deadair.py). "
            "Bila topik berganti: pangkas transisi atau pindah payoff lebih awal.")
    for b in analysis["bumps"][:2]:
        suggestions.append(
            f"Kenaikan {b['rise_pp']} poin di detik {b['from_s']:g}–"
            f"{b['to_s']:g} — kemungkinan bagian ini ditonton ulang. "
            "Catat apa yang terjadi di detik itu sebagai kandidat 'pemenang' "
            "(hook / momen / gaya yang layak diulang).")
    if analysis["crossings"].get("50%") is not None:
        suggestions.append(
            f"Retensi menembus 50% dari awal di detik "
            f"{analysis['crossings']['50%']:g} — setelah titik ini mayoritas "
            "penonton awal sudah pergi. Bila payoff penting ada sesudah detik "
            "itu, pindahkan lebih awal atau buat ulang sebagai klip sendiri.")
    if not analysis["drops"] and not analysis["bumps"]:
        suggestions.append(
            "Tidak ada drop-off >= ambang dalam kurva ini — kurva relatif "
            "datar. Bila views tetap rendah, masalahnya mungkin di distribusi/"
            "judul, bukan di isi klip (cek metrik tayang, bukan kurva).")
    return suggestions


def render_markdown(clip_id, duration_s, points, meta, analysis,
                    suggestions):
    """Laporan Markdown kurva retensi (bisa ditempel ke weekly-review)."""
    lines = [f"# Kurva Retensi — {clip_id or 'tanpa ID'}",
             "",
             f"- Durasi klip: {duration_s} dtk" if duration_s else
             "- Durasi klip: tidak dicatat",
             f"- Bentuk input: {meta['shape']} (n={meta['n_points']} titik)",
             f"- Retensi awal: {analysis['start_ret']}% "
             f"(detik {analysis['start_s']:g})",
             f"- Retensi akhir: {analysis['end_ret']}% "
             f"(detik {analysis['end_s']:g})",
             f"- Total penurunan: {analysis['total_drop_pp']} poin",
             ]
    if meta.get("relative_median") is not None:
        lines.append(
            f"- Relative retention (median vs video sejenis): "
            f"{meta['relative_median']:.2f} (0,5 = median; >0,5 = di atas "
            f"median)")
    lines.append("")
    lines.append("## Drop-off terbesar")
    lines.append("")
    if analysis["drops"]:
        lines.append("| Dari (dtk) | Ke (dtk) | Turun (poin) | Retensi |")
        lines.append("|---|---|---|---|")
        for d in analysis["drops"][:5]:
            lines.append(f"| {d['from_s']:g} | {d['to_s']:g} | "
                         f"{d['drop_pp']} | {d['ret_before']}% -> "
                         f"{d['ret_after']}% |")
    else:
        lines.append("Tidak ada drop-off >= ambang.")
    lines.append("")
    lines.append("## Saran edit (hipotesis — cek manual di detik itu)")
    lines.append("")
    for s in suggestions:
        lines.append(f"- {s}")
    lines.append("")
    lines.append("> Kurva menjelaskan KAPAN penonton pergi, bukan MENGAPA. "
                 "Jangan ubah strategi dari satu kurva.")
    for w in meta.get("warnings", []):
        lines.append("")
        lines.append(f"> PERINGATAN: {w}")
    return "\n".join(lines) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Analisis kurva retensi dari CSV lokal "
                    "(per-detik atau YouTube Analytics API).")
    parser.add_argument("csv_path", help="path CSV kurva retensi")
    parser.add_argument("--duration", type=float, default=None,
                        help="durasi klip (detik) — wajib untuk format API "
                             "(elapsedVideoTimeRatio)")
    parser.add_argument("--clip-id", default="",
                        help="ID klip untuk laporan")
    parser.add_argument("--min-drop", type=float, default=5.0,
                        help="ambang drop-off antar titik, poin persentase "
                             "(default 5 — ambang kerja repo)")
    parser.add_argument("--out",
                        help="tulis laporan Markdown ke file ini")
    parser.add_argument("--json", action="store_true",
                        help="cetak hasil sebagai JSON (bukan teks)")
    args = parser.parse_args(argv)

    try:
        points, meta = parse_retention_csv(args.csv_path, args.duration)
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    analysis = find_dropoffs(points, min_drop=args.min_drop)
    suggestions = suggest_edits(analysis, args.duration)

    if args.json:
        print(json.dumps({"clip_id": args.clip_id,
                          "duration_s": args.duration,
                          "meta": meta, "analysis": analysis,
                          "suggestions": suggestions},
                         ensure_ascii=False, indent=2))
        return 0

    report = render_markdown(args.clip_id, args.duration, points, meta,
                             analysis, suggestions)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(report)
        print(f"Laporan retensi ditulis ke {args.out}")
    print(report, end="")
    if len(points) < 5:
        print("PERINGATAN: kurva hanya %d titik — jangan simpulkan dari "
              "kurva setipis ini." % len(points), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
