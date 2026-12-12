#!/usr/bin/env python3
"""Import platform analytics exports into metrics-log.csv — clip-performance-loop.

Reads a LOCAL export CSV file (YouTube Studio, YouTube Analytics API,
TikTok Studio, Meta Business Suite) and normalizes its rows to the
`templates/metrics-log.csv` format. Stdlib only (csv, argparse, re, datetime).

SAFETY / HONESTY:
  - This script calls NO API and NEVER reads/stores credentials
    (API key/token). Import ONLY from a local export file the account
    owner downloaded from their own platform dashboard.
  - Platform export formats CHANGE without notice (proven on TikTok:
    `Video title` vs `Video name` between exports). The script uses column
    aliases + automatic format detection, and FAILS with a clear message
    if headers are unrecognized — do not guess mappings, fix aliases first.
  - Columns NOT in the export (hook, layout, preset, variant, cut,
    QA score, campaign) are left EMPTY — fill manually from production
    notes. Do not fill 0 and do not guess.
  - Export numbers are ONE metric-age snapshot (`--age` 24h/48h/7d,
    default 48h) — recorded in `metric_age` + `notes`. Do not mix metric
    ages in one comparison (SKILL.md §4.1).

Format verification status (4 Dec 2026, see references/import-formats.md):
  - youtube-studio: columns backed by 3 independent public sources (not
    from own-account exports) — check the first real file's headers
    before fully trusting this mapping.
  - youtube-analytics-api: official API dimension/metric names
    (elapsedVideoTimeRatio / audienceWatchRatio / averageViewDuration /
    averagePercentageViewed) — the CSV is made by the user from their own
    API query results; the script does not call the API.
  - tiktok-studio: export path verified from 3 public sources; exact
    HEADER NAMES [perlu-verifikasi] (vary by region) — aliases tolerated,
    unknown columns reported.
  - instagram-business-suite: path + columns backed by 2 public sources;
    file encoding may be UTF-16 — script tries utf-8-sig then utf-16.
    Exact header names [perlu-verifikasi].

Usage:
    python3 scripts/import_metrics.py ekspor.csv --format auto --age 48h
    python3 scripts/import_metrics.py ekspor.csv --format youtube-studio \
        --age 7d --out metrics-log.csv
    python3 scripts/import_metrics.py ekspor.csv --format tiktok-studio \
        --append templates/metrics-log.csv
    # no --out / --append -> normalized CSV printed to stdout.
"""

import argparse
import csv
import re
import sys
from datetime import datetime

# metrics-log.csv header — MUST MATCH templates/metrics-log.csv and
# METRICS_COLUMNS in analyze_metrics.py (tested in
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
# Value parsers (number / duration / date) — tolerant of export variation.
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
    """Number from an export cell -> float or None.

    Handles: thousands `12,500`, decimal comma `12,5`, percent `63%`,
    spaces. Rule: thousands pattern `1,234,567` -> commas removed; one
    comma followed by 1-2 digits -> decimal comma; otherwise commas removed.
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
    """Duration -> seconds (float) or None. Accepts seconds number or clock M:SS
    / H:MM:SS (YouTube Studio `Average view duration` format)."""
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
    """Export date/time -> (YYYY-MM-DD, HH:MM or '') or (None, '').

    Formats tried are listed in _DATE_FORMATS. On failure return
    (None, '') and the caller records the row as skipped.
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
    # ISO with 'T' (2026-12-01T19:00:00) — try fromisoformat.
    try:
        dt = datetime.fromisoformat(text.replace("Z", "+00:00"))
        return dt.strftime("%Y-%m-%d"), dt.strftime("%H:%M")
    except ValueError:
        return None, ""


# ---------------------------------------------------------------------------
# Per-platform adapters: (metrics-log column, [export header aliases], transform)
# transform: "number" | "duration" | "datetime" | "text" | "id-or-generated"
# ---------------------------------------------------------------------------

def _t(value):
    return (value or "").strip()


# YouTube Studio Advanced Mode columns -> Table data.csv. Columns backed by
# 3 independent public sources (see references/import-formats.md §1);
# exact names still to check on the first real export.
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

# YouTube Analytics API query results saved by the user as CSV.
# Column names = official API dimension/metric names (views, averageViewDuration,
# averagePercentageViewed). The script does NOT call the API.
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

# TikTok Studio (desktop) -> Analytics -> Export Data -> content CSV.
# Header names VARY by region and change without notice
# [perlu-verifikasi] — aliases below tolerated; unknown columns
# reported on stderr, not guessed.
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
# Header names [perlu-verifikasi]; encoding may be UTF-16 (tried automatically).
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

# Generic: CSV already in metrics-log format (column subset allowed).
GENERIC_FORMAT = "generic"


def _norm_header(name):
    return re.sub(r"\s+", " ", (name or "").strip().lower())


def detect_format(fieldnames):
    """Detect format from headers (auto). Order matters: YouTube Studio
    markers checked first because TikTok also uses `Video title`."""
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
    """Read export CSV; try utf-8-sig, utf-16, then utf-8.

    Return (fieldnames, rows). Fails if file missing / not CSV.
    """
    last_exc = None
    for encoding in ("utf-8-sig", "utf-16", "utf-8"):
        try:
            with open(path, newline="", encoding=encoding) as f:
                reader = csv.DictReader(f)
                if reader.fieldnames is None:
                    raise ValueError("empty file / no header")
                rows = list(reader)
            return reader.fieldnames, rows
        except (UnicodeDecodeError, UnicodeError) as exc:
            last_exc = exc
            continue
    raise ValueError(f"cannot read {path} (encoding?): {last_exc}")


def normalize_row(raw, adapter, platform, age, row_no, warnings):
    """One export row -> metrics-log row (dict) or None (skipped).

    `raw` uses ORIGINAL header keys; alias matching is case-insensitive.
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
                warnings.append(f"row {row_no}: column {target} "
                                f"not a number ({value!r}) — left empty")
            else:
                out[target] = _fmt_num(num)
        elif kind == "duration":
            num = parse_duration(value)
            if num is None:
                warnings.append(f"row {row_no}: duration {target} not "
                                f"readable ({value!r}) — left empty")
            else:
                out[target] = _fmt_num(num)
        elif kind == "datetime":
            posted_date, posted_time = parse_datetime(value)
            if posted_date is None:
                warnings.append(f"row {row_no}: date not readable "
                                f"({value!r}) — row skipped")
                return None
    out["posted_at"] = posted_date or ""
    out["post_time_wib"] = posted_time

    # YouTube Studio "Total" row (empty Content / title "Total") skipped.
    if not out["title"] and not out["clip_id"]:
        return None
    if _t(out["title"]).lower() == "total":
        return None
    if not out["clip_id"]:
        out["clip_id"] = f"{platform[:2].upper()}-{row_no:03d}"
        warnings.append(f"row {row_no}: no ID in export — temporary "
                        f"clip_id {out['clip_id']} (fill in real ID manually)")
    if not out["posted_at"]:
        warnings.append(f"row {row_no}: no posting date — row "
                        "skipped (posted_at required)")
        return None
    # Record snapshot age in notes so ages do not get mixed.
    note = f"import {platform} {age}"
    out["notes"] = f"{out['notes']}; {note}" if out["notes"] else note
    return out


def _fmt_num(num):
    if float(num).is_integer():
        return str(int(num))
    return f"{num:.2f}".rstrip("0").rstrip(".")


def normalize_generic(rows, platform, age, warnings):
    """CSV already in metrics-log format: validate + fill metric_age
    if empty. Rows without clip_id/posted_at skipped."""
    out_rows = []
    for i, raw in enumerate(rows, start=2):
        clip_id = _t(raw.get("clip_id"))
        posted = _t(raw.get("posted_at"))
        if not clip_id or not posted:
            warnings.append(f"row {i}: no clip_id/posted_at — skipped")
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
    """Write (or append) rows to metrics-log CSV. Append mode:
    skip duplicates (clip_id + platform already present), create header if
    file does not exist. Return (written, duplicates-skipped)."""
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
        description="Import platform analytics exports into metrics-log.csv "
                    "(local files only; no API, no credentials).")
    parser.add_argument("csv_path", help="path to platform export CSV file")
    parser.add_argument("--format", default="auto",
                        choices=["auto"] + sorted(FORMATS) + [GENERIC_FORMAT],
                        help="export format (default: auto-detect)")
    parser.add_argument("--platform", choices=PLATFORM_CHOICES,
                        help="override imported platform")
    parser.add_argument("--age", default="48h", choices=AGE_CHOICES,
                        help="metric snapshot age in this file (default 48h)")
    parser.add_argument("--out",
                        help="write normalized CSV to this file "
                             "(without --out/--append: print to stdout)")
    parser.add_argument("--append",
                        help="append rows to this metrics-log.csv "
                             "(duplicate clip_id+platform skipped)")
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
            print("ERROR: format not recognized from headers. Headers "
                  f"found: {', '.join(fieldnames)}", file=sys.stderr)
            print("Try --format {youtube-studio,youtube-analytics-api,"
                  "tiktok-studio,instagram-business-suite,generic} "
                  "or check references/import-formats.md.",
                  file=sys.stderr)
            return 1
        print(f"Detected format: {fmt}", file=sys.stderr)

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
        print(f"WARNING: {w}", file=sys.stderr)
    print(f"Export rows: {len(rows)} | normalized: {len(normalized)} "
          f"| skipped: {len(rows) - len(normalized)}", file=sys.stderr)
    if not normalized:
        print("ERROR: no rows can be imported — check the file "
              "format and headers.", file=sys.stderr)
        return 1

    if args.append:
        written, skipped = write_csv(args.append, normalized, append=True)
        print(f"Added to {args.append}: {written} rows "
              f"(duplicates skipped: {skipped})")
    elif args.out:
        written, _ = write_csv(args.out, normalized, append=False)
        print(f"Written to {args.out}: {written} rows")
    else:
        writer = csv.DictWriter(sys.stdout, fieldnames=METRICS_COLUMNS)
        writer.writeheader()
        for row in normalized:
            writer.writerow(row)
    return 0


if __name__ == "__main__":
    sys.exit(main())
