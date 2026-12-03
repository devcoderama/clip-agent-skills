#!/usr/bin/env python3
"""Analisis metrik klip short-form — clip-performance-loop.

Membaca templates/metrics-log.csv lalu mencetak:
  1. Klip terbaik / terburuk berdasar retention + completion.
  2. Pola per hook / durasi / jam posting / layout / platform /
     preset caption / gaya / varian hook / jumlah cut / skor QA —
     rata-rata + MEDIAN + IQR (median lebih tahan terhadap satu klip
     ekstrem daripada rata-rata).
  3. Uji sederhana antar dua varian (Mann-Whitney U, aproksimasi normal)
     + deteksi outlier (pagar IQR 1,5x).
  4. Saran awal "lakukan lagi / hentikan / uji" per kelompok, lengkap
     dengan alasan (n, median, IQR) — bukan sekadar angka.
  5. Laporan mingguan Markdown (--weekly-report) dan file pemenang
     (--winners) untuk skills/fyp-strategy/references/winners.md.

Stdlib saja (csv, argparse, statistics, math, re, json). Tanpa dependensi.

Kejujuran sampel [teruji pada CSV sintetis — lihat docs/TESTING.md bila
sudah dicatat]:
  - Kelompok dengan n < --min-n (default 3) ditandai "data tipis" dan TIDAK
    diberi saran "lakukan lagi / hentikan" — hanya "uji".
  - Baris FAIL QA (qa_result diawali "FAIL") TIDAK masuk statistik performa
    (klip tidak tayang = tidak ada metrik); dihitung terpisah sebagai pola
    kegagalan QA.
  - Uji Mann-Whitney di sini adalah UJI SEDERHANA, bukan bukti kausal:
    butuh n >= 5 per varian untuk p yang agak stabil; di bawah itu p
    dilaporkan apa adanya dengan peringatan. Ambang keputusan (+/-5 poin
    dari median, p < 0,05) adalah AMBANG KERJA REPO — bukan ambang resmi
    platform (platform tidak mempublikasikan ambang apa pun; lihat
    docs/RESEARCH-2026-12.md §2.4).
  - Script ini TIDAK memisahkan variabel yang bercampur (mis. hook bagus
    + jam bagus dalam satu klip) dan TIDAK melihat efek distribusi
    platform. Saran di sini adalah titik awal review mingguan (SKILL.md
    §5), bukan keputusan final.
  - Kalibrasi bobot rubrik (usulan ke youtube-clipping) HANYA valid bila
    sampel memenuhi syarat calibration.md: >= 5 klip berskor rubrik
    lengkap + metrik 7 hari + >= 2 platform. Sebelum itu script menulis
    "belum memenuhi syarat, n = ..." — bukan usulan palsu.

Penggunaan:
    python3 scripts/analyze_metrics.py templates/metrics-log.csv
    python3 scripts/analyze_metrics.py --min-n 5 path/ke/metrics-log.csv
    python3 scripts/analyze_metrics.py metrics-log.csv --compare A B --by hook
    python3 scripts/analyze_metrics.py metrics-log.csv \\
        --weekly-report review-2026-12-07.md --period "2026-12-01 s.d. 2026-12-07"
    python3 scripts/analyze_metrics.py metrics-log.csv \\
        --winners ../fyp-strategy/references/winners.md
"""

import argparse
import csv
import json
import math
import re
import sys
from collections import defaultdict
from statistics import median, quantiles

REQUIRED_COLUMNS = {
    "clip_id", "platform", "posted_at", "post_time_wib", "hook",
    "duration_s", "layout", "caption_preset", "views", "avg_watch_s",
    "retention_pct", "completion_pct", "shares", "saves",
    "follower_gain", "qa_result",
}

# Kolom opsional (boleh kosong di CSV lama). Kolom baru §5.7: style_preset,
# hook_variant, cut_count, qa_score + metric_age (umur snapshot metrik).
OPTIONAL_COLUMNS = {
    "notes", "campaign", "submission_id", "payout_estimate_usd",
    "payout_actual_usd", "style_preset", "hook_variant", "cut_count",
    "qa_score", "metric_age",
}

# Header metrics-log.csv — HARUS SAMA dengan templates/metrics-log.csv dan
# METRICS_COLUMNS di import_metrics.py (diuji di tests/test_analyze_metrics.py).
METRICS_COLUMNS = [
    "clip_id", "title", "platform", "posted_at", "post_time_wib", "hook",
    "duration_s", "layout", "caption_preset", "views", "avg_watch_s",
    "retention_pct", "completion_pct", "shares", "saves", "follower_gain",
    "qa_result", "notes", "campaign", "submission_id",
    "payout_estimate_usd", "payout_actual_usd",
    "style_preset", "hook_variant", "cut_count", "qa_score", "metric_age",
]

# 7 kriteria rubrik youtube-clipping: (token di notes, label, skor maks).
# Token dicatat di notes metrics-log, mis. "skor-hook:16, skor-emosi:14".
RUBRIC_CRITERIA = [
    ("skor-hook", "Hook kuat", 20),
    ("skor-emosi", "Puncak emosi", 20),
    ("skor-mandiri", "Berdiri sendiri tanpa konteks", 15),
    ("skor-payoff", "Payoff jelas", 15),
    ("skor-kutip", "Bisa dikutip", 10),
    ("skor-visual", "Dinamika visual", 10),
    ("skor-risiko", "Risiko hak cipta (tinggi = skor tinggi)", 10),
]
# Nama kunci panjang (dari find_moments.py) juga diterima sebagai token.
RUBRIC_ALIASES = {
    "skor-hook_kuat": "skor-hook", "skor-puncak_emosi": "skor-emosi",
    "skor-berdiri_sendiri": "skor-mandiri", "skor-payoff_jelas": "skor-payoff",
    "skor-bisa_dikutip": "skor-kutip", "skor-dinamika_visual": "skor-visual",
    "skor-risiko_hak_cipta": "skor-risiko",
}

SCORE_TOKEN_RE = re.compile(r"skor-([a-z_]+)\s*:\s*(\d+(?:[.,]\d+)?)")


def to_float(value):
    """Kembalikan float atau None bila kosong / bukan angka."""
    if value is None:
        return None
    value = str(value).strip()
    if not value:
        return None
    # Skor QA boleh tertulis "27/30" -> ambil pembilangnya.
    if "/" in value:
        value = value.split("/", 1)[0].strip()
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


def cut_bucket(cuts):
    """Kelompokkan jumlah cut."""
    if cuts is None:
        return "tidak diketahui"
    if cuts <= 5:
        return "0-5 cut"
    if cuts <= 10:
        return "6-10 cut"
    if cuts <= 20:
        return "11-20 cut"
    return ">20 cut"


def qa_bucket(score):
    """Kelompokkan skor QA (0-30; ambang lolos >= 18, SKILL.md clip-qa-gate)."""
    if score is None:
        return "tidak diketahui"
    if score >= 24:
        return "skor QA >=24"
    if score >= 18:
        return "skor QA 18-23"
    return "skor QA <18"


def median_iqr(values):
    """(median, Q1, Q3, IQR) atau (None, None, None, None) bila n < 2.

    Kuartil memakai metode inklusif (statistics.quantiles, n=4) —
    interpolasi di DALAM rentang data, tanpa ekstrapolasi (metode
    eksklusif menggelembungkan IQR melewati rentang data pada n=2).
    Untuk n = 2, Q1/Q3 = titik seperempat / tiga-perempat rentang.
    """
    vals = sorted(v for v in values if v is not None)
    if not vals:
        return None, None, None, None
    med = median(vals)
    if len(vals) < 2:
        return med, None, None, None
    q1, _, q3 = quantiles(vals, n=4, method="inclusive")
    return med, q1, q3, q3 - q1


def group_stats(rows, key_fn):
    """Statistik per kelompok. Kembalikan dict per kunci.

    Kunci lama dipertahankan (n, retention, completion, views = rata-rata);
    ditambah median_* + iqr_* agar pembaca melihat sebaran, bukan hanya
    rata-rata yang bisa ditarik satu klip ekstrem.
    """
    groups = defaultdict(list)
    for row in rows:
        groups[key_fn(row)].append(row)
    out = {}
    for key, members in groups.items():
        rets = [m["_retention"] for m in members if m["_retention"] is not None]
        comps = [m["_completion"] for m in members if m["_completion"] is not None]
        views = [m["_views"] for m in members if m["_views"] is not None]
        # _score boleh tidak ada (pemakaian lama / uji unit) — median/IQR
        # skor jadi None, statistik lain tetap dihitung.
        scores = [m["_score"] for m in members
                  if m.get("_score") is not None]
        med_ret, _, _, iqr_ret = median_iqr(rets)
        med_comp, _, _, iqr_comp = median_iqr(comps)
        med_score, _, _, iqr_score = median_iqr(scores)
        out[key] = {
            "n": len(members),
            "retention": sum(rets) / len(rets) if rets else None,
            "completion": sum(comps) / len(comps) if comps else None,
            "views": sum(views) / len(views) if views else None,
            "median_retention": med_ret,
            "iqr_retention": iqr_ret,
            "median_completion": med_comp,
            "iqr_completion": iqr_comp,
            "median_score": med_score,
            "iqr_score": iqr_score,
        }
    return out


def mann_whitney_u(sample_a, sample_b):
    """Uji Mann-Whitney U dua sisi (aproksimasi normal, koreksi ties).

    Kembalikan dict {u, z, p, n1, n2, warning} atau None bila salah satu
    sampel kosong. p memakai aproksimasi normal — untuk n1, n2 >= 5 cukup
    stabil sebagai UJI SEDERHANA; di bawah itu warning ditulis eksplisit.
    """
    a = sorted(sample_a)
    b = sorted(sample_b)
    n1, n2 = len(a), len(b)
    if n1 == 0 or n2 == 0:
        return None
    combined = sorted([(v, 0) for v in a] + [(v, 1) for v in b])
    ranks = {}
    i = 0
    rank_sum_a = 0.0
    while i < len(combined):
        j = i
        while j < len(combined) and combined[j][0] == combined[i][0]:
            j += 1
        avg_rank = (i + j + 1) / 2.0  # rank 1-based
        for k in range(i, j):
            if combined[k][1] == 0:
                rank_sum_a += avg_rank
        i = j
    u1 = rank_sum_a - n1 * (n1 + 1) / 2.0
    u = min(u1, n1 * n2 - u1)
    mean_u = n1 * n2 / 2.0
    # Koreksi ties untuk simpangan baku.
    tie_sum = 0.0
    i = 0
    while i < len(combined):
        j = i
        while j < len(combined) and combined[j][0] == combined[i][0]:
            j += 1
        t = j - i
        if t > 1:
            tie_sum += t ** 3 - t
        i = j
    n = n1 + n2
    var_u = n1 * n2 / 12.0 * ((n + 1) - tie_sum / (n * (n - 1)) if n > 1
                              else (n + 1))
    sd_u = math.sqrt(max(var_u, 0.0))
    if sd_u == 0:
        z, p = 0.0, 1.0
    else:
        z = (u - mean_u) / sd_u
        p = math.erfc(abs(z) / math.sqrt(2.0))  # dua sisi
    warning = None
    if min(n1, n2) < 5:
        warning = (f"n kecil (n1={n1}, n2={n2} < 5) — p tidak stabil, "
                   "anggap sebagai sinyal awal saja")
    return {"u": u, "z": round(z, 2), "p": round(p, 4), "n1": n1, "n2": n2,
            "warning": warning}


def compare_groups(rows, key_fn, group_a, group_b):
    """Bandingkan dua nilai kelompok (mis. hook A vs B) pada skor gabungan.

    Kembalikan dict dengan median tiap kelompok, selisih, hasil
    Mann-Whitney, dan verdict repo:
      - "belum cukup data" bila salah satu n < 3
      - "beda konsisten" bila |selisih median| >= 5 DAN p < 0,05 DAN n >= 5
      - selain itu "beda terlihat tapi belum meyakinkan" / "tidak ada beda"
    """
    groups = defaultdict(list)
    for row in rows:
        groups[key_fn(row)].append(row["_score"])
    a = groups.get(group_a, [])
    b = groups.get(group_b, [])
    if len(a) < 3 or len(b) < 3:
        return {"a": group_a, "b": group_b, "n_a": len(a), "n_b": len(b),
                "verdict": "belum cukup data",
                "reason": f"n({group_a})={len(a)}, n({group_b})={len(b)} — "
                          "butuh n >= 3 per varian"}
    med_a, _, _, iqr_a = median_iqr(a)
    med_b, _, _, iqr_b = median_iqr(b)
    diff = med_a - med_b
    test = mann_whitney_u(a, b)
    if abs(diff) >= 5 and test["p"] < 0.05 and min(len(a), len(b)) >= 5:
        verdict = "beda konsisten"
    elif abs(diff) >= 5:
        verdict = "beda terlihat tapi belum meyakinkan"
    else:
        verdict = "tidak ada beda yang jelas"
    return {"a": group_a, "b": group_b, "n_a": len(a), "n_b": len(b),
            "median_a": med_a, "median_b": med_b,
            "iqr_a": iqr_a, "iqr_b": iqr_b, "diff": round(diff, 1),
            "test": test, "verdict": verdict}


def detect_outliers(rows):
    """Outlier skor gabungan via pagar IQR 1,5x. Hanya bila n >= 5.

    Kembalikan list (clip_id, skor, arah) — arah 'tinggi'/'rendah'.
    """
    if len(rows) < 5:
        return []
    scores = sorted(r["_score"] for r in rows)
    _, q1, q3, iqr = median_iqr(scores)
    if iqr is None or iqr == 0:
        return []
    lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    out = []
    for row in rows:
        if row["_score"] < lo:
            out.append((row.get("clip_id"), row["_score"], "rendah"))
        elif row["_score"] > hi:
            out.append((row.get("clip_id"), row["_score"], "tinggi"))
    return out


def parse_rubric_scores(notes):
    """Skor rubrik dari notes: `skor-hook:16, skor-emosi:14, ...`.

    Kembalikan dict token->float (hanya 7 kriteria yang dikenal); token
    alias (skor-hook_kuat dsb.) dipetakan ke token pendek. Bila notes
    kosong / tidak ada token, kembalikan {}.
    """
    scores = {}
    for token, value in SCORE_TOKEN_RE.findall(notes or ""):
        key = f"skor-{token}"
        key = RUBRIC_ALIASES.get(key, key)
        if key in {c[0] for c in RUBRIC_CRITERIA}:
            try:
                scores[key] = float(value.replace(",", "."))
            except ValueError:
                pass
    return scores


def calibration_status(rows):
    """Status kalibrasi bobot rubrik (calibration.md §2).

    Syarat: >= 5 klip dengan ketujuh skor rubrik + metric_age 7d +
    retention/completion; >= 2 platform (bila 1 platform, usulan hanya
    berlaku untuk platform itu).
    Kembalikan dict: eligible, n, platforms, note, proposals[].
    Proposal: kriteria yang rata-ratanya di kelompok atas (skor >= median)
    berbeda >= 20% dari rentang skornya vs kelompok bawah. Risiko hak
    cipta TIDAK PERNAH diusulkan turun.
    """
    eligible_rows = []
    for row in rows:
        if (row.get("metric_age") or "").strip() != "7d":
            continue
        if row["_retention"] is None or row["_completion"] is None:
            continue
        scores = parse_rubric_scores(row.get("notes"))
        if len(scores) == len(RUBRIC_CRITERIA):
            eligible_rows.append((row, scores))
    n = len(eligible_rows)
    platforms = sorted({r.get("platform") for r, _ in eligible_rows})
    if n < 5:
        return {"eligible": False, "n": n, "platforms": platforms,
                "note": f"belum memenuhi syarat, n = {n} klip (butuh >= 5 "
                        "klip berskor rubrik lengkap + metrik 7 hari)",
                "proposals": []}
    scores_all = sorted(r["_score"] for r, _ in eligible_rows)
    med = median(scores_all)
    top = [s for (r, s) in eligible_rows if r["_score"] >= med]
    bottom = [s for (r, s) in eligible_rows if r["_score"] < med]
    if not bottom:
        return {"eligible": False, "n": n, "platforms": platforms,
                "note": f"belum memenuhi syarat, n = {n} — semua klip "
                        "skornya sama, tidak ada kelompok atas/bawah",
                "proposals": []}
    proposals = []
    for token, label, max_score in RUBRIC_CRITERIA:
        mean_top = sum(s[token] for s in top) / len(top)
        mean_bottom = sum(s[token] for s in bottom) / len(bottom)
        diff = mean_top - mean_bottom
        if abs(diff) < 0.2 * max_score:
            continue
        direction = "naik" if diff > 0 else "turun"
        if token == "skor-risiko" and direction == "turun":
            proposals.append({
                "criterion": label, "direction": "TIDAK DIUSULKAN",
                "reason": "kriteria risiko hak cipta tidak pernah "
                          "diturunkan bobotnya demi performa"})
            continue
        proposals.append({
            "criterion": label, "direction": direction,
            "mean_top": round(mean_top, 1), "mean_bottom": round(mean_bottom, 1),
            "diff": round(diff, 1), "n_top": len(top),
            "n_bottom": len(bottom)})
    scope = ("semua platform" if len(platforms) >= 2
             else f"hanya platform {platforms[0]}")
    return {"eligible": True, "n": n, "platforms": platforms,
            "note": f"memenuhi syarat, n = {n} klip ({scope})",
            "proposals": proposals}


def find_winners(rows, min_n=3):
    """Pemenang = klip dengan skor gabungan >= median + 5 DAN retention
    >= median retention (di antara klip tayang). Butuh total n >= min_n;
    bila kurang, kembalikan [] + alasan. Urut skor tertinggi dulu."""
    if len(rows) < min_n:
        return [], (f"belum ada pemenang — total klip tayang n = {len(rows)} "
                    f"(butuh >= {min_n})")
    scores = [r["_score"] for r in rows]
    med_score = median(scores)
    rets = [r["_retention"] for r in rows if r["_retention"] is not None]
    med_ret = median(rets) if rets else None
    winners = []
    for row in rows:
        if row["_score"] < med_score + 5:
            continue
        if med_ret is not None and (row["_retention"] or 0) < med_ret:
            continue
        winners.append(row)
    winners.sort(key=lambda r: r["_score"], reverse=True)
    ages = sorted({(r.get("metric_age") or "-") for r in rows})
    note = (f"median skor {med_score:.1f} (n={len(rows)}); pemenang = skor "
            f">= median+5. Umur metrik dalam data: {', '.join(ages)}"
            + (" — umur campur, pemenang bersifat awal; verifikasi ulang "
               "saat semua mencapai 7 hari." if len(ages) > 1 else "."))
    return winners, note


def fmt(value, suffix=""):
    return f"{value:.1f}{suffix}" if value is not None else "-"


def print_group(title, stats, min_n, overall_median):
    print(f"\n-- {title} --")
    for key in sorted(stats, key=lambda k: str(k)):
        s = stats[key]
        score = s["median_score"]
        thin = "  [data tipis: n<%d — jangan putuskan dari sini]" % min_n \
            if s["n"] < min_n else ""
        print(f"  {key}: n={s['n']}, retention {fmt(s['retention'], '%')} "
              f"(median {fmt(s['median_retention'], '%')}, "
              f"IQR {fmt(s['iqr_retention'])}), completion "
              f"{fmt(s['completion'], '%')} (median "
              f"{fmt(s['median_completion'], '%')}, IQR "
              f"{fmt(s['iqr_completion'])}), rata-rata views "
              f"{fmt(s['views'])}{thin}")
        if score is not None and overall_median is not None and s["n"] >= min_n:
            if score >= overall_median + 5:
                print(f"    -> saran: LAKUKAN LAGI (median skor {score:.1f} "
                      f"vs median keseluruhan {overall_median:.1f}; "
                      f"IQR {fmt(s['iqr_score'])})")
            elif score <= overall_median - 5:
                print(f"    -> saran: HENTIKAN / perbaiki (median skor "
                      f"{score:.1f} vs median keseluruhan "
                      f"{overall_median:.1f}; IQR {fmt(s['iqr_score'])})")
            else:
                print(f"    -> saran: UJI (median skor {score:.1f} dalam "
                      f"5 poin dari median {overall_median:.1f} — belum "
                      f"jelas lebih baik/buruk)")


def load_metrics(csv_path):
    """Baca metrics-log.csv -> (rows, qa_failures, perf_rows).

    rows = semua baris; qa_failures = baris FAIL QA; perf_rows = klip
    tayang dengan retention/completion (siap statistik, punya _score).
    Gagal (ValueError/FileNotFoundError) bila file hilang / header kurang.
    """
    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            raise ValueError(f"{csv_path} kosong / tanpa header.")
        missing = REQUIRED_COLUMNS - set(reader.fieldnames)
        if missing:
            raise ValueError("kolom wajib hilang: "
                             + ", ".join(sorted(missing)))
        rows = list(reader)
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
        row["_cuts"] = to_float(row.get("cut_count"))
        row["_qa_score"] = to_float(row.get("qa_score"))
        if row["_retention"] is None and row["_completion"] is None:
            print(f"PERINGATAN: {row.get('clip_id')} tanpa retention & "
                  f"completion — dilewati dari peringkat.")
            continue
        row["_score"] = (
            (row["_retention"] or 0) + (row["_completion"] or 0)
        ) / 2
        perf_rows.append(row)
    return rows, qa_failures, perf_rows


def decision_for_group(stat, overall_median, min_n):
    """Keputusan otomatis per kelompok + alasan (untuk laporan mingguan)."""
    if stat["n"] < min_n:
        return ("Uji", f"n={stat['n']} < minimum {min_n} — tambah klip lagi")
    score = stat["median_score"]
    if score is None or overall_median is None:
        return ("Uji", "median skor tidak bisa dihitung (metrik kosong)")
    if score >= overall_median + 5:
        return ("Lakukan lagi",
                f"median skor {score:.1f} vs median {overall_median:.1f} "
                f"(IQR {fmt(stat['iqr_score'])})")
    if score <= overall_median - 5:
        return ("Hentikan / perbaiki",
                f"median skor {score:.1f} vs median {overall_median:.1f} "
                f"(IQR {fmt(stat['iqr_score'])})")
    return ("Uji", f"median skor {score:.1f} dalam 5 poin dari median "
                   f"{overall_median:.1f} — belum jelas")


def render_weekly_report(csv_path, rows, qa_failures, perf_rows, period,
                         min_n):
    """Laporan mingguan Markdown (siap ditempel/disimpan sebagai review)."""
    scores = [r["_score"] for r in perf_rows]
    overall_med = median(scores) if scores else None
    _, _, _, iqr_all = median_iqr(scores)
    ranked = sorted(perf_rows, key=lambda r: r["_score"], reverse=True)
    winners, winners_note = find_winners(perf_rows, min_n=min_n)
    calib = calibration_status(perf_rows)
    lines = []
    lines.append("# Review Mingguan — Clip Performance Loop (otomatis)")
    lines.append("")
    lines.append(f"- Periode review: {period or '— (isi manual)'}")
    lines.append(f"- Sumber data: `{csv_path}`")
    lines.append(f"- Jumlah klip tayang: {len(perf_rows)} klip "
                 f"({len(rows)} baris total, {len(qa_failures)} gagal QA)")
    if overall_med is not None:
        lines.append(f"- Median skor gabungan (retention+completion)/2: "
                     f"{overall_med:.1f} (IQR {fmt(iqr_all)})")
    lines.append(f"- Sampel minimum per kelompok: n >= {min_n}")
    lines.append("")
    lines.append("## 1. Klip terbaik & terburuk")
    lines.append("")
    lines.append("| # | clip_id | Platform | Jam WIB | Hook | Durasi | "
                 "Retention | Completion | Skor |")
    lines.append("|---|---|---|---|---|---|---|---|---|")
    for i, row in enumerate(ranked[:3], 1):
        lines.append(f"| {i} | {row.get('clip_id')} | {row.get('platform')} | "
                     f"{row.get('post_time_wib')} | {row.get('hook')} | "
                     f"{row.get('duration_s')} dtk | "
                     f"{fmt(row['_retention'], '%')} | "
                     f"{fmt(row['_completion'], '%')} | "
                     f"{row['_score']:.1f} |")
    for i, row in enumerate(ranked[-3:][::-1], 1):
        lines.append(f"| T{i} | {row.get('clip_id')} | {row.get('platform')} | "
                     f"{row.get('post_time_wib')} | {row.get('hook')} | "
                     f"{row.get('duration_s')} dtk | "
                     f"{fmt(row['_retention'], '%')} | "
                     f"{fmt(row['_completion'], '%')} | "
                     f"{row['_score']:.1f} |")
    lines.append("")
    lines.append("## 2. Tabel keputusan (otomatis — baca konteks tiap klip "
                 "sebelum final, SKILL.md §5)")
    lines.append("")
    lines.append("| Variabel | Nilai | n | Median skor | Keputusan | Alasan |")
    lines.append("|---|---|---|---|---|---|")
    group_defs = [
        ("Hook", lambda r: r.get("hook") or "?"),
        ("Jam posting", lambda r: r.get("post_time_wib") or "?"),
        ("Durasi", lambda r: duration_bucket(r["_duration"])),
        ("Layout", lambda r: r.get("layout") or "?"),
        ("Platform", lambda r: r.get("platform") or "?"),
        ("Preset caption", lambda r: r.get("caption_preset") or "?"),
        ("Gaya/preset", lambda r: r.get("style_preset") or "?"),
        ("Varian hook", lambda r: r.get("hook_variant") or "?"),
        ("Jumlah cut", lambda r: cut_bucket(r["_cuts"])),
        ("Skor QA", lambda r: qa_bucket(r["_qa_score"])),
    ]
    for label, key_fn in group_defs:
        stats = group_stats(perf_rows, key_fn)
        for key in sorted(stats, key=lambda k: str(k)):
            s = stats[key]
            if key in ("?", "tidak diketahui") and s["n"] == len(perf_rows):
                continue  # kolom kosong di semua baris — tidak informatif
            decision, reason = decision_for_group(s, overall_med, min_n)
            lines.append(f"| {label} | `{key}` | {s['n']} | "
                         f"{fmt(s['median_score'])} | {decision} | {reason} |")
    lines.append("")
    lines.append("## 3. Kegagalan QA")
    lines.append("")
    if qa_failures:
        reasons = defaultdict(int)
        for row in qa_failures:
            reasons[(row.get("qa_result") or "").strip()] += 1
        for reason, count in sorted(reasons.items()):
            flag = " — POLA: perbaiki langkah produksinya" if count >= 2 else ""
            lines.append(f"- {reason}: {count}x{flag}")
    else:
        lines.append("Tidak ada klip gagal QA minggu ini.")
    lines.append("")
    lines.append("## 4. Pemenang minggu ini")
    lines.append("")
    lines.append(winners_note)
    if winners:
        for row in winners:
            lines.append(f"- {row.get('clip_id')} [{row.get('platform')}, "
                         f"hook={row.get('hook')}, "
                         f"varian={row.get('hook_variant') or '-'}, "
                         f"{row.get('duration_s')} dtk, "
                         f"layout={row.get('layout')}, "
                         f"gaya={row.get('style_preset') or '-'}, "
                         f"jam {row.get('post_time_wib')} WIB] skor "
                         f"{row['_score']:.1f}")
    lines.append("")
    lines.append("## 5. Usulan bobot rubrik (kalibrasi)")
    lines.append("")
    lines.append(f"Status: {calib['note']}")
    if calib["eligible"] and calib["proposals"]:
        for p in calib["proposals"]:
            lines.append(f"- {p['criterion']}: usulan bobot {p['direction']} "
                         f"(rata-rata kelompok atas {p['mean_top']} vs bawah "
                         f"{p['mean_bottom']}; n atas {p['n_top']}, bawah "
                         f"{p['n_bottom']}) — USULAN, belum diterapkan")
    elif calib["eligible"]:
        lines.append("- Tidak ada kriteria yang membedakan kelompok atas vs "
                     "bawah (>= 20% rentang skor) — tidak ada usulan.")
    lines.append("")
    lines.append("> Laporan ini dibuat otomatis oleh analyze_metrics.py. "
                 "Setiap keputusan di §2 wajib dibaca bersama konteks minggu "
                 "itu sebelum ditulis sebagai keputusan final di "
                 "templates/weekly-review.md.")
    return "\n".join(lines) + "\n"


def render_winners_md(csv_path, perf_rows, min_n):
    """Isi skills/fyp-strategy/references/winners.md dari data nyata."""
    winners, note = find_winners(perf_rows, min_n=min_n)
    calib = calibration_status(perf_rows)
    lines = []
    lines.append("# Pemenang — Pola Klip yang Berkinerja Terbaik")
    lines.append("")
    lines.append("> File ini ditulis OTOMATIS oleh "
                 "`clip-performance-loop/scripts/analyze_metrics.py --winners` "
                 "dari `templates/metrics-log.csv`. Jangan edit manual — "
                 "jalankan ulang skripnya. Pemenang di sini adalah pola yang "
                 "TERUKUR lebih baik dari median kanal sendiri, BUKAN janji "
                 "FYP/viral (lihat references/policies.md §6).")
    lines.append("")
    lines.append(f"- Sumber data: `{csv_path}`")
    lines.append(f"- Klip tayang dihitung: {len(perf_rows)}")
    lines.append(f"- Status: {note}")
    lines.append("")
    lines.append("## Pemenang")
    lines.append("")
    if not winners:
        lines.append("Belum ada pemenang — belum ada data yang memenuhi syarat "
                     "(butuh >= 3 klip tayang; pemenang = skor gabungan "
                     ">= median + 5 dan retention >= median).")
    else:
        lines.append("| clip_id | Platform | Hook | Varian hook | Durasi | "
                     "Layout | Gaya | Jam WIB | Retention | Completion | Skor |")
        lines.append("|---|---|---|---|---|---|---|---|---|---|---|")
        for row in winners:
            lines.append(f"| {row.get('clip_id')} | {row.get('platform')} | "
                         f"{row.get('hook')} | {row.get('hook_variant') or '-'} | "
                         f"{row.get('duration_s')} dtk | {row.get('layout')} | "
                         f"{row.get('style_preset') or '-'} | "
                         f"{row.get('post_time_wib')} | "
                         f"{fmt(row['_retention'], '%')} | "
                         f"{fmt(row['_completion'], '%')} | "
                         f"{row['_score']:.1f} |")
    lines.append("")
    lines.append("## Pola yang berulang di antara pemenang")
    lines.append("")
    if winners:
        for field, label in (("hook", "Hook"), ("layout", "Layout"),
                             ("style_preset", "Gaya"),
                             ("post_time_wib", "Jam posting"),
                             ("hook_variant", "Varian hook")):
            values = defaultdict(int)
            for row in winners:
                values[row.get(field) or "-"] += 1
            common = ", ".join(f"`{v}` (n={c})"
                               for v, c in sorted(values.items(),
                                                  key=lambda kv: -kv[1]))
            lines.append(f"- {label}: {common}")
    else:
        lines.append("Belum ada pola — belum ada pemenang.")
    lines.append("")
    lines.append("## Usulan bobot rubrik (kalibrasi youtube-clipping)")
    lines.append("")
    lines.append(f"Status: {calib['note']}")
    if calib["eligible"] and calib["proposals"]:
        for p in calib["proposals"]:
            lines.append(f"- {p['criterion']}: usulan bobot {p['direction']} "
                         f"(atas {p['mean_top']} vs bawah {p['mean_bottom']}) "
                         "— USULAN, belum diterapkan")
    elif calib["eligible"]:
        lines.append("- Tidak ada kriteria yang membedakan — tidak ada usulan.")
    else:
        lines.append("- Belum ada usulan: sampel belum memenuhi syarat "
                     "calibration.md (>= 5 klip berskor rubrik lengkap + "
                     "metrik 7 hari + >= 2 platform).")
    return "\n".join(lines) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Analisis metrics-log.csv (clip-performance-loop).")
    parser.add_argument("csv_path", help="path ke metrics-log.csv")
    parser.add_argument("--min-n", type=int, default=3,
                        help="sampel minimum per kelompok (default 3)")
    parser.add_argument("--compare", nargs=2, metavar=("A", "B"),
                        help="bandingkan dua nilai varian, mis. --compare A B")
    parser.add_argument("--by", default="hook",
                        choices=["hook", "layout", "platform",
                                 "caption_preset", "style_preset",
                                 "hook_variant", "post_time_wib",
                                 "duration"],
                        help="variabel yang dibandingkan --compare "
                             "(default hook)")
    parser.add_argument("--weekly-report",
                        help="tulis laporan mingguan Markdown ke file ini")
    parser.add_argument("--period",
                        help="periode review, mis. '2026-12-01 s.d. 2026-12-07'")
    parser.add_argument("--winners",
                        help="tulis file pemenang (winners.md) ke path ini")
    parser.add_argument("--json", action="store_true",
                        help="cetak ringkasan hasil sebagai JSON (di samping "
                             "output teks)")
    args = parser.parse_args(argv)

    try:
        rows, qa_failures, perf_rows = load_metrics(args.csv_path)
    except FileNotFoundError:
        print(f"ERROR: file tidak ditemukan: {args.csv_path}")
        return 1
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}")
        return 1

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
    overall_mean = sum(scores) / len(scores)
    overall_median = median(scores)
    _, _, _, iqr_all = median_iqr(scores)
    print(f"\nSkor gabungan rata-rata (retention+completion)/2: "
          f"{overall_mean:.1f} | median: {overall_median:.1f} "
          f"(IQR {fmt(iqr_all)})")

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

    # Outlier skor gabungan (pagar IQR 1,5x) — hanya bila n >= 5.
    outliers = detect_outliers(perf_rows)
    if len(perf_rows) >= 5:
        print("\n-- Outlier (pagar IQR 1,5x pada skor gabungan) --")
        if outliers:
            for clip_id, score, direction in outliers:
                print(f"  {clip_id}: skor {score:.1f} ({direction} dari "
                      "pagar) — cek dulu apakah penyebabnya teknis/data "
                      "sebelum dipakai sebagai bukti pola.")
        else:
            print("  Tidak ada outlier.")

    print_group("Pola per hook",
                group_stats(perf_rows, lambda r: r.get("hook") or "?"),
                args.min_n, overall_median)
    print_group("Pola per jam posting (WIB)",
                group_stats(perf_rows, lambda r: r.get("post_time_wib") or "?"),
                args.min_n, overall_median)
    print_group("Pola per durasi",
                group_stats(perf_rows, lambda r: duration_bucket(r["_duration"])),
                args.min_n, overall_median)
    print_group("Pola per layout",
                group_stats(perf_rows, lambda r: r.get("layout") or "?"),
                args.min_n, overall_median)
    print_group("Pola per platform",
                group_stats(perf_rows, lambda r: r.get("platform") or "?"),
                args.min_n, overall_median)
    print_group("Pola per preset caption",
                group_stats(perf_rows, lambda r: r.get("caption_preset") or "?"),
                args.min_n, overall_median)
    # Kelompok baru §5.7 — hanya bila kolomnya terisi di sebagian baris.
    if any((r.get("style_preset") or "").strip() for r in perf_rows):
        print_group("Pola per gaya/preset",
                    group_stats(perf_rows, lambda r: r.get("style_preset") or "?"),
                    args.min_n, overall_median)
    if any((r.get("hook_variant") or "").strip() for r in perf_rows):
        print_group("Pola per varian hook",
                    group_stats(perf_rows, lambda r: r.get("hook_variant") or "?"),
                    args.min_n, overall_median)
    if any(r["_cuts"] is not None for r in perf_rows):
        print_group("Pola per jumlah cut",
                    group_stats(perf_rows, lambda r: cut_bucket(r["_cuts"])),
                    args.min_n, overall_median)
    if any(r["_qa_score"] is not None for r in perf_rows):
        print_group("Pola per skor QA",
                    group_stats(perf_rows, lambda r: qa_bucket(r["_qa_score"])),
                    args.min_n, overall_median)

    # Perbandingan dua varian (uji sederhana Mann-Whitney U).
    if args.compare:
        key_fns = {
            "hook": lambda r: r.get("hook") or "?",
            "layout": lambda r: r.get("layout") or "?",
            "platform": lambda r: r.get("platform") or "?",
            "caption_preset": lambda r: r.get("caption_preset") or "?",
            "style_preset": lambda r: r.get("style_preset") or "?",
            "hook_variant": lambda r: r.get("hook_variant") or "?",
            "post_time_wib": lambda r: r.get("post_time_wib") or "?",
            "duration": lambda r: duration_bucket(r["_duration"]),
        }
        comp = compare_groups(perf_rows, key_fns[args.by],
                              args.compare[0], args.compare[1])
        print(f"\n-- Perbandingan varian ({args.by}: {comp['a']} vs "
              f"{comp['b']}) --")
        print(f"  n: {comp['n_a']} vs {comp['n_b']} | "
              f"median skor: {fmt(comp.get('median_a'))} vs "
              f"{fmt(comp.get('median_b'))} | selisih median: "
              f"{fmt(comp.get('diff'))}")
        if comp.get("test"):
            t = comp["test"]
            print(f"  Mann-Whitney U: U={t['u']}, z={t['z']}, p={t['p']}")
            if t["warning"]:
                print(f"  PERINGATAN: {t['warning']}")
        print(f"  Verdict: {comp['verdict']} — {comp.get('reason', '')}")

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

    # Kalibrasi bobot rubrik — hanya status + usulan bila syarat terpenuhi.
    calib = calibration_status(perf_rows)
    print("\n-- Kalibrasi bobot rubrik (youtube-clipping) --")
    print(f"  Status: {calib['note']}")
    for p in calib["proposals"]:
        print(f"  USULAN: {p['criterion']} — bobot {p['direction']} "
              f"(atas {p['mean_top']} vs bawah {p['mean_bottom']})")

    # Pemenang minggu ini (ringkas di konsol; lengkap di winners.md).
    winners, winners_note = find_winners(perf_rows, min_n=args.min_n)
    print("\n-- Pemenang minggu ini --")
    print(f"  {winners_note}")
    for row in winners:
        print(f"  {row.get('clip_id')} [{row.get('platform')}, "
              f"hook={row.get('hook')}, {row.get('duration_s')} dtk, "
              f"layout={row.get('layout')}] skor {row['_score']:.1f}")

    if args.weekly_report:
        report = render_weekly_report(args.csv_path, rows, qa_failures,
                                      perf_rows, args.period, args.min_n)
        with open(args.weekly_report, "w", encoding="utf-8") as f:
            f.write(report)
        print(f"\nLaporan mingguan ditulis ke {args.weekly_report}")
    if args.winners:
        text = render_winners_md(args.csv_path, perf_rows, args.min_n)
        with open(args.winners, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"File pemenang ditulis ke {args.winners}")

    print("\nCatatan: saran di atas memakai median skor + ambang kasar "
          "(+/-5 poin dari median) dan n >= %d. Keputusan final tetap di "
          "review mingguan (SKILL.md §5) — baca konteks tiap klip sebelum "
          "memutuskan." % args.min_n)

    if args.json:
        print("\n-- JSON --")
        print(json.dumps({
            "csv": args.csv_path, "n_rows": len(rows),
            "n_perf": len(perf_rows), "n_qa_fail": len(qa_failures),
            "overall_median_score": overall_median,
            "overall_mean_score": round(overall_mean, 1),
            "outliers": [[c, round(s, 1), d] for c, s, d in outliers],
            "winners": [w.get("clip_id") for w in winners],
            "calibration": calib,
        }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
