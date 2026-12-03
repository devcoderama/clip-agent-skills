#!/usr/bin/env python3
"""Impor ekspor analytics platform ke metrics-log.csv — clip-performance-loop.

Membaca file ekspor CSV LOKAL (YouTube Studio, YouTube Analytics API,
TikTok Studio, Meta Business Suite) lalu menormalisasi barisnya ke format
`templates/metrics-log.csv`. Stdlib saja (csv, argparse, re, datetime).

KEAMANAN / KEJUJURAN:
  - Skrip ini TIDAK memanggil API apa pun dan TIDAK PERNAH membaca/menyimpan
    kredensial (API key/token). Impor HANYA dari file ekspor lokal yang
    pemilik akun sendiri unduh dari dashboard platformnya.
  - Format ekspor platform BERUBAH tanpa pemberitahuan (terbukti TikTok:
    `Video title` vs `Video name` antar ekspor). Skrip memakai alias kolom
    + deteksi format otomatis, dan GAGAL dengan pesan jelas bila header
    tidak dikenali — jangan tebak pemetaan, perbaiki aliasnya dulu.
  - Kolom yang TIDAK ADA di ekspor (hook, layout, preset, varian, cut,
    skor QA, campaign) dibiarkan KOSONG — isi manual dari catatan produksi.
    Jangan isi 0 dan jangan tebak.
  - Angka dari ekspor adalah SATU snapshot umur metrik (`--age` 24h/48h/7d,
    default 48h) — dicatat di kolom `metric_age` + `notes`. Jangan campur
    umur metrik dalam satu perbandingan (SKILL.md §4.1).

Status verifikasi format (4 Des 2026, lihat references/import-formats.md):
  - youtube-studio: kolom didukung 3 sumber publik independen (bukan dari
    ekspor akun sendiri) — cek header file nyata pertama kali sebelum
    percaya penuh pada pemetaan ini.
  - youtube-analytics-api: nama dimensi/metrik resmi API
    (elapsedVideoTimeRatio / audienceWatchRatio / averageViewDuration /
    averagePercentageViewed) — file CSV-nya dibuat pengguna dari hasil
    query API-nya sendiri; skrip tidak memanggil API.
  - tiktok-studio: jalur ekspor terverifikasi dari 3 sumber publik; NAMA
    HEADER pasti [perlu-verifikasi] (bervariasi per wilayah) — alias
    ditoleransi, kolom tak dikenal dilaporkan.
  - instagram-business-suite: jalur + kolom didukung 2 sumber publik;
    encoding file bisa UTF-16 — skrip mencoba utf-8-sig lalu utf-16.
    Nama header pasti [perlu-verifikasi].

Penggunaan:
    python3 scripts/import_metrics.py ekspor.csv --format auto --age 48h
    python3 scripts/import_metrics.py ekspor.csv --format youtube-studio \\
        --age 7d --out metrics-log.csv
    python3 scripts/import_metrics.py ekspor.csv --format tiktok-studio \\
        --append templates/metrics-log.csv
    # --out / --append tidak dipakai -> CSV ternormalisasi dicetak ke stdout.
"""

import argparse
import csv
import re
import sys
from datetime import datetime

# Header metrics-log.csv — HARUS SAMA dengan templates/metrics-log.csv dan
# dengan METRICS_COLUMNS di analyze_metrics.py (diuji di
# tests/test_analyze_metrics.py::test_metrics_header_consistent).
METRICS_COLUMNS = [
    "clip_id", "title", "platform", "posted_at", "post_time_wib", "hook",
    "duration_s", "layout", "caption_preset", "views", "avg_watch_s",
    "retention_pct", "completion_pct", "shares", "saves", "follower_gain",
    "qa_result", "notes", "campaign", "submission_id",
    "payout_estimate_usd", "payout_actual_usd",
    "style_preset", "hook_variant", "cut_count", "qa_score", "metric_age",
]

AGE_CHOICES = ("24h", "48h", "7d")
PLATFORM_CHOICES = ("shorts", "tiktok", "reels")

# ---------------------------------------------------------------------------
# Parser nilai (angka / durasi / tanggal) — toleran terhadap variasi ekspor.
# ---------------------------------------------------------------------------

_NUM_RE = re.compile(r"^[+-]?[\d.,\s]+%?$")
_CLOCK_RE = re.compile(r"^(?:(\d+):)?([0-5]?\d):([0-5]\d(?:\.\d+)?)$")
_DATE_FORMATS = (
    "%Y-%m-%d", "%Y/%m/%d", "%d-%m-%Y", "%d/%m/%Y",
    "%b %d, %Y", "%d %b %Y", "%B %d, %Y", "%d %B %Y",
    "%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S",
    "%b %d, %Y %H:%M", "%d %b %Y %H:%M",
    "%m/%d/%Y", "%m/%d/%Y %H:%M",
)


def parse_number(value):
    """Angka dari sel ekspor -> float atau None.

    Menangani: ribuan `12,500`, desimal koma `12,5`, persen `63%`,
    spasi. Aturan: pola ribuan `1,234,567` -> koma dihapus; satu koma
    diikuti 1-2 digit -> desimal koma; selain itu koma dihapus.
    """
    if value is None:
        return None
    text = str(value).strip()
    if not text:
        return None
    text = text.rstrip("%").strip()
    if not _NUM_RE.match(text):
        return None
    text = text.replace(" ", "").replace("\u00a0", "")
    if re.match(r"^-?\d{1,3}(,\d{3})+(\.\d+)?$", text):
        text = text.replace(",", "")
    elif text.count(",") == 1 and re.search(r",\d{1,2}$", text):
        text = text.replace(",", ".")
    else:
        text = text.replace(",", "")
    try:
        return float(text)
    except ValueError:
        return None


def parse_duration(value):
    """Durasi -> detik (float) atau None. Terima angka detik atau jam M:SS
    / H:MM:SS (format `Average view duration` YouTube Studio)."""
    if value is None:
        return None
    text = str(value).strip()
    if not text:
        return None
    m = _CLOCK_RE.match(text)
    if m:
        hours = int(m.group(1)) if m.group(1) else 0
        return hours * 3600 + int(m.group(2)) * 60 + float(m.group(3))
    return parse_number(text)


def parse_datetime(value):
    """Tanggal/waktu ekspor -> (YYYY-MM-DD, HH:MM atau '') atau (None, '').

    Format yang dicoba tercantum di _DATE_FORMATS. Bila gagal, kembalikan
    (None, '') dan pemanggil mencatat baris sebagai dilewati.
    """
    if value is None:
        return None, ""
    text = str(value).strip()
    if not text:
        return None, ""
    for fmt in _DATE_FORMATS:
        try:
            dt = datetime.strptime(text, fmt)
            time_part = dt.strftime("%H:%M") if "%H" in fmt else ""
            return dt.strftime("%Y-%m-%d"), time_part
        except ValueError:
            continue
    # ISO dengan 'T' (2026-12-01T19:00:00) — coba dariisoformat.
    try:
        dt = datetime.fromisoformat(text.replace("Z", "+00:00"))
        return dt.strftime("%Y-%m-%d"), dt.strftime("%H:%M")
    except ValueError:
        return None, ""


# ---------------------------------------------------------------------------
# Adapter per platform: (kolom metrics-log, [alias header ekspor], transform)
# transform: "number" | "duration" | "datetime" | "text" | "id-or-generated"
# ---------------------------------------------------------------------------

def _t(value):
    return (value or "").strip()


# Kolom YouTube Studio Advanced Mode -> Table data.csv. Kolom didukung
# 3 sumber publik independen (lihat references/import-formats.md §1);
# nama persisnya tetap dicek pada ekspor nyata pertama.
YOUTUBE_STUDIO = [
    ("title", ["Video title"], "text"),
    ("posted_at", ["Video publish time"], "datetime"),
    ("duration_s", ["Duration"], "duration"),
    ("views", ["Views"], "number"),
    ("avg_watch_s", ["Average view duration"], "duration"),
    ("retention_pct", ["Average percentage viewed (%)",
                       "Average percentage viewed"], "number"),
    ("shares", ["Shares"], "number"),
    ("follower_gain", ["Subscribers"], "number"),
    ("clip_id", ["Content"], "text"),
]

# Hasil query YouTube Analytics API yang disimpan pengguna sebagai CSV.
# Nama kolom = nama dimensi/metrik resmi API (views, averageViewDuration,
# averagePercentageViewed). Skrip TIDAK memanggil API.
YOUTUBE_ANALYTICS_API = [
    ("title", ["Video title", "videoTitle", "title"], "text"),
    ("posted_at", ["Video publish time", "publishTime"], "datetime"),
    ("duration_s", ["Duration", "duration"], "duration"),
    ("views", ["views", "Views"], "number"),
    ("avg_watch_s", ["averageViewDuration", "Average view duration"],
     "duration"),
    ("retention_pct", ["averagePercentageViewed",
                       "Average percentage viewed (%)"], "number"),
    ("shares", ["shares", "Shares"], "number"),
    ("follower_gain", ["subscribersGained", "Subscribers"], "number"),
    ("clip_id", ["video", "videoId", "Content"], "text"),
]

# TikTok Studio (desktop) -> Analytics -> Export Data -> CSV konten.
# Nama header BERVARIASI per wilayah dan berubah tanpa pemberitahuan
# [perlu-verifikasi] — alias di bawah ditoleransi; kolom tak dikenal
# dilaporkan di stderr, bukan ditebak.
TIKTOK_STUDIO = [
    ("title", ["Video title", "Video name", "Video caption", "Caption"],
     "text"),
    ("posted_at", ["Video post time", "Posted date", "Date",
                   "Publish time"], "datetime"),
    ("duration_s", ["Video duration", "Duration"], "duration"),
    ("views", ["Views", "Video views"], "number"),
    ("avg_watch_s", ["Average watch duration", "Average time watched"],
     "duration"),
    ("completion_pct", ["Watched full video rate",
                        "Watched full video (%)"], "number"),
    ("shares", ["Shares", "Share count"], "number"),
    ("saves", ["Favorites", "Favorites count", "Saves"], "number"),
    ("follower_gain", ["New followers"], "number"),
    ("clip_id", ["Video ID", "Video id"], "text"),
]

# Meta Business Suite -> Insights -> Content -> Export CSV.
# Nama header [perlu-verifikasi]; encoding bisa UTF-16 (dicoba otomatis).
INSTAGRAM_BUSINESS_SUITE = [
    ("title", ["Description", "Caption"], "text"),
    ("posted_at", ["Publication time", "Publish time", "Posted"], "datetime"),
    ("duration_s", ["Duration"], "duration"),
    ("views", ["Views"], "number"),
    ("shares", ["Shares"], "number"),
    ("saves", ["Saves", "Saved"], "number"),
    ("follower_gain", ["Followers gained", "New followers", "Followers"],
     "number"),
    ("clip_id", ["Post ID", "Post id", "Permalink"], "text"),
]

FORMATS = {
    "youtube-studio": (YOUTUBE_STUDIO, "shorts"),
    "youtube-analytics-api": (YOUTUBE_ANALYTICS_API, "shorts"),
    "tiktok-studio": (TIKTOK_STUDIO, "tiktok"),
    "instagram-business-suite": (INSTAGRAM_BUSINESS_SUITE, "reels"),
}

# Generic: CSV yang sudah berformat metrics-log (subset kolom boleh).
GENERIC_FORMAT = "generic"


def _norm_header(name):
    return re.sub(r"\s+", " ", (name or "").strip().lower())


def detect_format(fieldnames):
    """Deteksi format dari header (auto). Urutan penting: penanda YouTube
    Studio dicek dulu karena TikTok juga memakai `Video title`."""
    have = {_norm_header(h) for h in fieldnames if h}
    if "clip_id" in have and "retention_pct" in have:
        return GENERIC_FORMAT
    if ({"video title", "video publish time", "average view duration"}
            <= have):
        return "youtube-studio"
    if ({"views", "averageviewduration"} <= have
            or {"views", "averagepercentageviewed"} <= have):
        return "youtube-analytics-api"
    if "average watch duration" in have or "average time watched" in have:
        return "tiktok-studio"
    if ({"description", "publication time"} <= have
            or {"description", "reach", "views"} <= have):
        return "instagram-business-suite"
    if "video title" in have or "video name" in have:
        return "tiktok-studio"
    return None


def read_export_csv(path):
    """Baca CSV ekspor; coba utf-8-sig, utf-16, lalu utf-8.

    Kembalikan (fieldnames, rows). Gagal bila file tidak ada / bukan CSV.
    """
    last_exc = None
    for encoding in ("utf-8-sig", "utf-16", "utf-8"):
        try:
            with open(path, newline="", encoding=encoding) as f:
                reader = csv.DictReader(f)
                if reader.fieldnames is None:
                    raise ValueError("file kosong / tanpa header")
                rows = list(reader)
            return reader.fieldnames, rows
        except (UnicodeDecodeError, UnicodeError) as exc:
            last_exc = exc
            continue
    raise ValueError(f"tidak bisa membaca {path} (encoding?): {last_exc}")


def normalize_row(raw, adapter, platform, age, row_no, warnings):
    """Satu baris ekspor -> baris metrics-log (dict) atau None (dilewati).

    `raw` memakai kunci header ASLI; pencocokan alias tidak sensitif huruf.
    """
    by_norm = {_norm_header(k): v for k, v in raw.items() if k}
    out = {c: "" for c in METRICS_COLUMNS}
    out["platform"] = platform
    out["metric_age"] = age
    out["qa_result"] = "PASS"

    def lookup(aliases):
        for alias in aliases:
            if _norm_header(alias) in by_norm:
                return by_norm[_norm_header(alias)]
        return None

    posted_date, posted_time = None, ""
    for target, aliases, kind in adapter:
        value = lookup(aliases)
        if value is None or str(value).strip() == "":
            continue
        if kind == "text":
            out[target] = _t(value)
        elif kind == "number":
            num = parse_number(value)
            if num is None:
                warnings.append(f"baris {row_no}: kolom {target} "
                                f"bukan angka ({value!r}) — dikosongkan")
            else:
                out[target] = _fmt_num(num)
        elif kind == "duration":
            num = parse_duration(value)
            if num is None:
                warnings.append(f"baris {row_no}: durasi {target} tidak "
                                f"terbaca ({value!r}) — dikosongkan")
            else:
                out[target] = _fmt_num(num)
        elif kind == "datetime":
            posted_date, posted_time = parse_datetime(value)
            if posted_date is None:
                warnings.append(f"baris {row_no}: tanggal tidak terbaca "
                                f"({value!r}) — baris dilewati")
                return None
    out["posted_at"] = posted_date or ""
    out["post_time_wib"] = posted_time

    # Baris "Total" YouTube Studio (Content kosong / judul "Total") dilewati.
    if not out["title"] and not out["clip_id"]:
        return None
    if _t(out["title"]).lower() == "total":
        return None
    if not out["clip_id"]:
        out["clip_id"] = f"{platform[:2].upper()}-{row_no:03d}"
        warnings.append(f"baris {row_no}: tanpa ID di ekspor — clip_id "
                        f"sementara {out['clip_id']} (isi ID asli manual)")
    if not out["posted_at"]:
        warnings.append(f"baris {row_no}: tanpa tanggal posting — baris "
                        "dilewati (posted_at wajib)")
        return None
    # Catat umur snapshot di notes agar tidak tercampur dengan umur lain.
    note = f"impor {platform} {age}"
    out["notes"] = f"{out['notes']}; {note}" if out["notes"] else note
    return out


def _fmt_num(num):
    if float(num).is_integer():
        return str(int(num))
    return f"{num:.2f}".rstrip("0").rstrip(".")


def normalize_generic(rows, platform, age, warnings):
    """CSV yang sudah berformat metrics-log: validasi + isi metric_age
    bila kosong. Baris tanpa clip_id/posted_at dilewati."""
    out_rows = []
    for i, raw in enumerate(rows, start=2):
        clip_id = _t(raw.get("clip_id"))
        posted = _t(raw.get("posted_at"))
        if not clip_id or not posted:
            warnings.append(f"baris {i}: tanpa clip_id/posted_at — dilewati")
            continue
        out = {c: _t(raw.get(c)) for c in METRICS_COLUMNS}
        if platform:
            out["platform"] = platform
        if not out["metric_age"]:
            out["metric_age"] = age
        if not out["qa_result"]:
            out["qa_result"] = "PASS"
        out_rows.append(out)
    return out_rows


def write_csv(path, rows, append=False):
    """Tulis (atau tambahkan) baris ke CSV metrics-log. Mode append:
    lewati duplikat (clip_id + platform sudah ada), buat header bila
    file belum ada. Kembalikan (ditulis, dilewati-duplikat)."""
    existing = set()
    if append:
        try:
            with open(path, newline="", encoding="utf-8") as f:
                for r in csv.DictReader(f):
                    existing.add((r.get("clip_id"), r.get("platform")))
        except FileNotFoundError:
            pass
    mode = "a" if append else "w"
    need_header = True
    if append:
        try:
            with open(path, encoding="utf-8") as f:
                need_header = f.read(1) == ""
        except FileNotFoundError:
            need_header = True
    written, skipped = 0, 0
    with open(path, mode, newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=METRICS_COLUMNS)
        if need_header:
            writer.writeheader()
        for row in rows:
            if append and (row["clip_id"], row["platform"]) in existing:
                skipped += 1
                continue
            writer.writerow({c: row.get(c, "") for c in METRICS_COLUMNS})
            existing.add((row["clip_id"], row["platform"]))
            written += 1
    return written, skipped


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Impor ekspor analytics platform ke metrics-log.csv "
                    "(hanya file lokal; tanpa API, tanpa kredensial).")
    parser.add_argument("csv_path", help="path file CSV ekspor platform")
    parser.add_argument("--format", default="auto",
                        choices=["auto"] + sorted(FORMATS) + [GENERIC_FORMAT],
                        help="format ekspor (default: deteksi otomatis)")
    parser.add_argument("--platform", choices=PLATFORM_CHOICES,
                        help="timpa platform hasil impor")
    parser.add_argument("--age", default="48h", choices=AGE_CHOICES,
                        help="umur snapshot metrik di file ini (default 48h)")
    parser.add_argument("--out",
                        help="tulis CSV ternormalisasi ke file ini "
                             "(tanpa --out/--append: cetak ke stdout)")
    parser.add_argument("--append",
                        help="tambahkan baris ke metrics-log.csv ini "
                             "(duplikat clip_id+platform dilewati)")
    args = parser.parse_args(argv)

    try:
        fieldnames, rows = read_export_csv(args.csv_path)
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    fmt = args.format
    if fmt == "auto":
        fmt = detect_format(fieldnames)
        if fmt is None:
            print("ERROR: format tidak dikenali dari header. Header yang "
                  f"ditemukan: {', '.join(fieldnames)}", file=sys.stderr)
            print("Coba --format {youtube-studio,youtube-analytics-api,"
                  "tiktok-studio,instagram-business-suite,generic} "
                  "atau periksa references/import-formats.md.",
                  file=sys.stderr)
            return 1
        print(f"Format terdeteksi: {fmt}", file=sys.stderr)

    warnings = []
    if fmt == GENERIC_FORMAT:
        normalized = normalize_generic(rows, args.platform, args.age,
                                       warnings)
    else:
        adapter, default_platform = FORMATS[fmt]
        platform = args.platform or default_platform
        normalized = []
        for i, raw in enumerate(rows, start=2):
            row = normalize_row(raw, adapter, platform, args.age, i,
                                warnings)
            if row is not None:
                normalized.append(row)

    for w in warnings:
        print(f"PERINGATAN: {w}", file=sys.stderr)
    print(f"Baris ekspor: {len(rows)} | ternormalisasi: {len(normalized)} "
          f"| dilewati: {len(rows) - len(normalized)}", file=sys.stderr)
    if not normalized:
        print("ERROR: tidak ada baris yang bisa diimpor — periksa format "
              "dan header file.", file=sys.stderr)
        return 1

    if args.append:
        written, skipped = write_csv(args.append, normalized, append=True)
        print(f"Ditambahkan ke {args.append}: {written} baris "
              f"(duplikat dilewati: {skipped})")
    elif args.out:
        written, _ = write_csv(args.out, normalized, append=False)
        print(f"Ditulis ke {args.out}: {written} baris")
    else:
        writer = csv.DictWriter(sys.stdout, fieldnames=METRICS_COLUMNS)
        writer.writeheader()
        for row in normalized:
            writer.writerow(row)
    return 0


if __name__ == "__main__":
    sys.exit(main())
