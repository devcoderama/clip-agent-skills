#!/usr/bin/env python3
"""Analisis metrik klip short-form — clip-performance-loop.

Membaca templates/metrics-log.csv lalu mencetak:
  1. Klip terbaik / terburuk berdasar retention + completion.
  2. Pola rata-rata per hook / durasi / jam posting / layout / platform /
     preset caption.
  3. Saran awal "lakukan lagi / hentikan / uji" per kelompok.

Stdlib saja (csv, argparse, statistics). Tidak ada dependensi.

Kejujuran sampel [teruji pada CSV sintetis — lihat docs/TESTING.md bila
sudah dicatat]:
  - Kelompok dengan n < --min-n (default 3) ditandai "data tipis" dan TIDAK
    diberi saran "lakukan lagi / hentikan" — hanya "uji".
  - Baris FAIL QA (qa_result diawali "FAIL") TIDAK masuk statistik performa
    (klip tidak tayang = tidak ada metrik); dihitung terpisah sebagai pola
    kegagalan QA.
  - Script ini TIDAK menghitung signifikansi statistik (uji-t / interval
    kepercayaan) dan TIDAK memisahkan variabel yang bercampur. Saran di sini
    adalah titik awal review mingguan (SKILL.md §5), bukan keputusan final.

Penggunaan:
    python3 scripts/analyze_metrics.py templates/metrics-log.csv
    python3 scripts/analyze_metrics.py --min-n 5 path/ke/metrics-log.csv
"""

import argparse
import csv
import sys
from collections import defaultdict

REQUIRED_COLUMNS = {
    "clip_id", "platform", "posted_at", "post_time_wib", "hook",
    "duration_s", "layout", "caption_preset", "views", "avg_watch_s",
    "retention_pct", "completion_pct", "shares", "saves",
    "follower_gain", "qa_result",
}


def to_float(value):
    """Kembalikan float atau None bila kosong / bukan angka."""
    if value is None:
        return None
    value = str(value).strip()
    if not value:
        return None
    try:
        return float(value.replace(",", "."))
    except ValueError:
        return None


def duration_bucket(seconds):
    """Kelompokkan durasi ke rentang yang gampang dibaca."""
    if seconds is None:
        return "tidak diketahui"
    if seconds <= 30:
        return "<=30 dtk"
    if seconds <= 47:
        return "31-47 dtk"
    if seconds <= 60:
        return "48-60 dtk"
    return ">60 dtk"


def group_stats(rows, key_fn):
    """Rata-rata retention/completion/views per kelompok. Kembalikan dict."""
    groups = defaultdict(list)
    for row in rows:
        groups[key_fn(row)].append(row)
    out = {}
    for key, members in groups.items():
        rets = [m["_retention"] for m in members if m["_retention"] is not None]
        comps = [m["_completion"] for m in members if m["_completion"] is not None]
        views = [m["_views"] for m in members if m["_views"] is not None]
        out[key] = {
            "n": len(members),
            "retention": sum(rets) / len(rets) if rets else None,
            "completion": sum(comps) / len(comps) if comps else None,
            "views": sum(views) / len(views) if views else None,
        }
    return out


def fmt(value, suffix=""):
    return f"{value:.1f}{suffix}" if value is not None else "-"


def print_group(title, stats, min_n, overall_score):
    print(f"\n-- {title} --")
    for key in sorted(stats, key=lambda k: str(k)):
        s = stats[key]
        score = None
        if s["retention"] is not None and s["completion"] is not None:
            score = (s["retention"] + s["completion"]) / 2
        thin = "  [data tipis: n<%d — jangan putuskan dari sini]" % min_n \
            if s["n"] < min_n else ""
        print(f"  {key}: n={s['n']}, retention {fmt(s['retention'], '%')}, "
              f"completion {fmt(s['completion'], '%')}, "
              f"rata-rata views {fmt(s['views'])}{thin}")
        if score is not None and overall_score is not None and s["n"] >= min_n:
            if score >= overall_score + 5:
                print(f"    -> saran: LAKUKAN LAGI "
                      f"(skor {score:.1f} vs rata-rata {overall_score:.1f})")
            elif score <= overall_score - 5:
                print(f"    -> saran: HENTIKAN / perbaiki "
                      f"(skor {score:.1f} vs rata-rata {overall_score:.1f})")


def main():
    parser = argparse.ArgumentParser(
        description="Analisis metrics-log.csv (clip-performance-loop).")
    parser.add_argument("csv_path", help="path ke metrics-log.csv")
    parser.add_argument("--min-n", type=int, default=3,
                        help="sampel minimum per kelompok (default 3)")
    args = parser.parse_args()

    try:
        with open(args.csv_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            if reader.fieldnames is None:
                print(f"ERROR: {args.csv_path} kosong / tanpa header.")
                return 1
            missing = REQUIRED_COLUMNS - set(reader.fieldnames)
            if missing:
                print(f"ERROR: kolom wajib hilang: {', '.join(sorted(missing))}")
                return 1
            rows = list(reader)
    except FileNotFoundError:
        print(f"ERROR: file tidak ditemukan: {args.csv_path}")
        return 1
    except OSError as exc:
        print(f"ERROR: tidak bisa membaca {args.csv_path}: {exc}")
        return 1

    qa_failures = []
    perf_rows = []
    for row in rows:
        qa = (row.get("qa_result") or "").strip()
        if qa.upper().startswith("FAIL"):
            qa_failures.append(row)
            continue
        row["_retention"] = to_float(row.get("retention_pct"))
        row["_completion"] = to_float(row.get("completion_pct"))
        row["_views"] = to_float(row.get("views"))
        row["_duration"] = to_float(row.get("duration_s"))
        if row["_retention"] is None and row["_completion"] is None:
            print(f"PERINGATAN: {row.get('clip_id')} tanpa retention & "
                  f"completion — dilewati dari peringkat.")
            continue
        row["_score"] = (
            (row["_retention"] or 0) + (row["_completion"] or 0)
        ) / 2
        perf_rows.append(row)

    print(f"=== Analisis metrik: {args.csv_path} ===")
    print(f"Total baris: {len(rows)} | klip tayang (ada metrik): "
          f"{len(perf_rows)} | gagal QA (tidak tayang): {len(qa_failures)}")

    if qa_failures:
        print("\n-- Kegagalan QA (dicatat sebagai data, bukan dibuang) --")
        reasons = defaultdict(int)
        for row in qa_failures:
            reasons[(row.get("qa_result") or "").strip()] += 1
            print(f"  {row.get('clip_id')}: {row.get('qa_result')}"
                  f" — {row.get('notes') or ''}")
        for reason, count in sorted(reasons.items()):
            if count >= 2:
                print(f"  POLA: '{reason}' muncul {count}x minggu ini — "
                      f"perbaiki langkah produksinya, bukan klipnya saja.")

    if not perf_rows:
        print("\nTidak ada klip tayang dengan metrik — tidak ada yang bisa "
              "dianalisis.")
        return 0

    scores = [r["_score"] for r in perf_rows]
    overall = sum(scores) / len(scores)
    print(f"\nSkor gabungan rata-rata (retention+completion)/2: {overall:.1f}")

    ranked = sorted(perf_rows, key=lambda r: r["_score"], reverse=True)
    print("\n-- Klip terbaik (skor gabungan tertinggi) --")
    for row in ranked[:3]:
        print(f"  {row.get('clip_id')} [{row.get('platform')} "
              f"{row.get('post_time_wib')} WIB, hook={row.get('hook')}, "
              f"{row.get('duration_s')} dtk, {row.get('layout')}] "
              f"retention {fmt(row['_retention'], '%')}, "
              f"completion {fmt(row['_completion'], '%')}, "
              f"views {fmt(row['_views'])}")
    print("\n-- Klip terburuk (skor gabungan terendah) --")
    for row in ranked[-3:][::-1]:
        print(f"  {row.get('clip_id')} [{row.get('platform')} "
              f"{row.get('post_time_wib')} WIB, hook={row.get('hook')}, "
              f"{row.get('duration_s')} dtk, {row.get('layout')}] "
              f"retention {fmt(row['_retention'], '%')}, "
              f"completion {fmt(row['_completion'], '%')}, "
              f"views {fmt(row['_views'])}")

    print_group("Pola per hook",
                group_stats(perf_rows, lambda r: r.get("hook") or "?"),
                args.min_n, overall)
    print_group("Pola per jam posting (WIB)",
                group_stats(perf_rows, lambda r: r.get("post_time_wib") or "?"),
                args.min_n, overall)
    print_group("Pola per durasi",
                group_stats(perf_rows, lambda r: duration_bucket(r["_duration"])),
                args.min_n, overall)
    print_group("Pola per layout",
                group_stats(perf_rows, lambda r: r.get("layout") or "?"),
                args.min_n, overall)
    print_group("Pola per platform",
                group_stats(perf_rows, lambda r: r.get("platform") or "?"),
                args.min_n, overall)
    print_group("Pola per preset caption",
                group_stats(perf_rows, lambda r: r.get("caption_preset") or "?"),
                args.min_n, overall)

    # Payout Whop: aktual vs estimasi, hanya bila kedua kolom terisi.
    payout_rows = [r for r in rows
                   if to_float(r.get("payout_estimate_usd")) is not None
                   and to_float(r.get("payout_actual_usd")) is not None]
    if payout_rows:
        print("\n-- Payout Whop: aktual vs estimasi --")
        by_campaign = defaultdict(list)
        for row in payout_rows:
            by_campaign[row.get("campaign") or "?"].append(row)
        for campaign, members in sorted(by_campaign.items()):
            est = sum(to_float(m["payout_estimate_usd"]) for m in members)
            act = sum(to_float(m["payout_actual_usd"]) for m in members)
            print(f"  {campaign}: n={len(members)}, estimasi total "
                  f"US${est:.2f}, aktual total US${act:.2f}, "
                  f"selisih US${act - est:+.2f}")
    else:
        print("\n-- Payout Whop: belum ada klip dengan estimasi + aktual "
              "terisi --")

    print("\nCatatan: saran di atas memakai ambang kasar (+/-5 poin dari "
          "rata-rata) dan n >= %d. Keputusan final tetap di review mingguan "
          "(SKILL.md §5) — baca konteks tiap klip sebelum memutuskan."
          % args.min_n)
    return 0


if __name__ == "__main__":
    sys.exit(main())
