"""Tests for clip-performance-loop §5.7: analyze_metrics.py (median/IQR,
variant tests, outliers, weekly report, winners, calibration),
import_metrics.py (platform-export import) and retention_curve.py
(retention curve -> edit suggestions).

All test data is SYNTHETIC and labeled CONTOH/SINTETIS — not real data.
The repo's example export files are used here as fixtures
(skills/clip-performance-loop/templates/examples/*-contoh.csv).
"""

import csv
import json

import pytest

from conftest import REPO_ROOT, load_script, run_script

analyze = load_script("skills/clip-performance-loop/scripts/analyze_metrics.py")
importer = load_script("skills/clip-performance-loop/scripts/import_metrics.py")
retention = load_script("skills/clip-performance-loop/scripts/retention_curve.py")

EXAMPLES = REPO_ROOT / "skills/clip-performance-loop/templates/examples"
TEMPLATE_CSV = (REPO_ROOT / "skills/clip-performance-loop/templates"
                / "metrics-log.csv")

RUBRIC_TOP = ("skor-hook:18, skor-emosi:16, skor-mandiri:12, "
              "skor-payoff:12, skor-kutip:9, skor-visual:8, skor-risiko:10")
RUBRIC_BOTTOM = ("skor-hook:8, skor-emosi:8, skor-mandiri:6, "
                 "skor-payoff:6, skor-kutip:4, skor-visual:4, skor-risiko:5")


def _perf_row(clip_id, score, retention, completion, **extra):
    row = {"clip_id": clip_id, "_score": float(score),
           "_retention": float(retention), "_completion": float(completion),
           "platform": "shorts", "hook": "?", "notes": "",
           "metric_age": "7d", "post_time_wib": "19:00",
           "duration_s": "45", "layout": "v3-split",
           "style_preset": "", "hook_variant": ""}
    row.update(extra)
    return row


def _write_metrics_csv(path, rows):
    """Write a synthetic metrics-log CSV from a list of dicts (full columns)."""
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=analyze.METRICS_COLUMNS)
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in analyze.METRICS_COLUMNS})
    return path


def _metric_row(clip_id, platform="shorts", hook="tanya", ret=60, comp=60,
               posted_at="2026-12-01", post_time="19:00", duration="45",
               layout="v3-split", variant="", style="standar", cuts="",
               qa="", age="48h", notes="", views="1000"):
    return {"clip_id": clip_id, "title": f"SINTETIS {clip_id}",
            "platform": platform, "posted_at": posted_at,
            "post_time_wib": post_time, "hook": hook, "duration_s": duration,
            "layout": layout, "caption_preset": "cross-post", "views": views,
            "avg_watch_s": "25", "retention_pct": str(ret),
            "completion_pct": str(comp), "shares": "10", "saves": "5",
            "follower_gain": "2", "qa_result": "PASS", "notes": notes,
            "campaign": "", "submission_id": "", "payout_estimate_usd": "",
            "payout_actual_usd": "", "style_preset": style,
            "hook_variant": variant, "cut_count": cuts, "qa_score": qa,
            "metric_age": age}


# ---------------------------------------------------------------------------
# Consistent header across scripts + template
# ---------------------------------------------------------------------------

def test_metrics_header_consistent():
    with open(TEMPLATE_CSV, newline="", encoding="utf-8-sig") as f:
        header = next(csv.reader(f))
    assert header == analyze.METRICS_COLUMNS
    assert header == importer.METRICS_COLUMNS
    assert set(analyze.REQUIRED_COLUMNS) <= set(header)
    assert "style_preset" in header and "hook_variant" in header
    assert "cut_count" in header and "qa_score" in header
    assert "metric_age" in header


# ---------------------------------------------------------------------------
# analyze_metrics pure functions: parsing + buckets
# ---------------------------------------------------------------------------

def test_to_float_and_buckets():
    assert analyze.to_float("12,5") == 12.5
    assert analyze.to_float("") is None
    assert analyze.to_float("bukan-angka") is None
    assert analyze.to_float("27/30") == 27.0  # QA score "27/30"
    assert analyze.duration_bucket(20) == "<=30 dtk"
    assert analyze.duration_bucket(45) == "31-47 dtk"
    assert analyze.duration_bucket(70) == ">60 dtk"
    assert analyze.duration_bucket(None) == "tidak diketahui"
    assert analyze.cut_bucket(3) == "0-5 cut"
    assert analyze.cut_bucket(8) == "6-10 cut"
    assert analyze.cut_bucket(15) == "11-20 cut"
    assert analyze.cut_bucket(30) == ">20 cut"
    assert analyze.cut_bucket(None) == "tidak diketahui"
    assert analyze.qa_bucket(27) == "skor QA >=24"
    assert analyze.qa_bucket(20) == "skor QA 18-23"
    assert analyze.qa_bucket(12) == "skor QA <18"
    assert analyze.qa_bucket(None) == "tidak diketahui"


def test_median_iqr():
    assert analyze.median_iqr([1, 2, 3, 4]) == (2.5, 1.75, 3.25, 1.5)
    assert analyze.median_iqr([10, 20, 30]) == (20.0, 15.0, 25.0, 10.0)
    assert analyze.median_iqr([7]) == (7, None, None, None)
    assert analyze.median_iqr([]) == (None, None, None, None)
    assert analyze.median_iqr([5, None, 15]) == (10.0, 7.5, 12.5, 5.0)


def test_group_stats_has_median_and_iqr():
    rows = [{"_retention": 40.0, "_completion": 60.0, "_views": 1000,
             "_score": 50.0},
            {"_retention": 60.0, "_completion": 80.0, "_views": 3000,
             "_score": 70.0}]
    stats = analyze.group_stats(rows, lambda r: "semua")
    s = stats["semua"]
    assert s["n"] == 2
    assert s["retention"] == 50.0  # old mean still present
    assert s["median_retention"] == 50.0
    assert s["median_score"] == 60.0
    assert s["iqr_score"] == 10.0  # inclusive quartiles: Q1=55, Q3=65


def test_group_stats_without_score_key():
    # Regression 4 Dec 2026: old group_stats called with rows without
    # _score (old smoke test) — must not KeyError; median score = None.
    rows = [{"_retention": 40.0, "_completion": 60.0, "_views": 1000},
            {"_retention": 60.0, "_completion": 80.0, "_views": 3000}]
    stats = analyze.group_stats(rows, lambda r: "semua")
    assert stats["semua"]["n"] == 2
    assert stats["semua"]["retention"] == 50.0
    assert stats["semua"]["median_score"] is None
    assert stats["semua"]["iqr_score"] is None


# ---------------------------------------------------------------------------
# Mann-Whitney U + variant comparison
# ---------------------------------------------------------------------------

def test_mann_whitney_identical_samples_p_one():
    result = analyze.mann_whitney_u([5, 5, 5, 5, 5], [5, 5, 5, 5, 5])
    assert result["p"] == 1.0
    assert result["warning"] is None


def test_mann_whitney_separated_samples_small_p():
    result = analyze.mann_whitney_u([1, 2, 3, 4, 5], [10, 11, 12, 13, 14])
    assert result["p"] < 0.01
    assert result["u"] == 0
    assert result["warning"] is None


def test_mann_whitney_small_n_warns_and_empty_none():
    result = analyze.mann_whitney_u([1, 2, 3], [4, 5, 6])
    assert result["warning"] is not None
    assert "small n" in result["warning"]
    assert analyze.mann_whitney_u([], [1, 2, 3]) is None


def test_compare_groups_verdicts():
    rows_a = [_perf_row(f"A{i}", s, s, s, hook="A")
              for i, s in enumerate([70, 72, 71, 73, 74])]
    rows_b = [_perf_row(f"B{i}", s, s, s, hook="B")
              for i, s in enumerate([40, 42, 41, 43, 44])]
    comp = analyze.compare_groups(rows_a + rows_b,
                                  lambda r: r["hook"], "A", "B")
    assert comp["verdict"] == "beda konsisten"
    assert comp["diff"] == 30.0
    assert comp["test"]["p"] < 0.05

    thin = analyze.compare_groups(rows_a[:2] + rows_b,
                                  lambda r: r["hook"], "A", "B")
    assert thin["verdict"] == "belum cukup data"

    close_a = [_perf_row(f"C{i}", s, s, s, hook="C")
               for i, s in enumerate([50, 51, 52, 53, 54])]
    close_b = [_perf_row(f"D{i}", s, s, s, hook="D")
               for i, s in enumerate([49, 50, 51, 52, 53])]
    comp2 = analyze.compare_groups(close_a + close_b,
                                   lambda r: r["hook"], "C", "D")
    assert comp2["verdict"] == "tidak ada beda yang jelas"


# ---------------------------------------------------------------------------
# Outliers (1,5x IQR fence)
# ---------------------------------------------------------------------------

def test_detect_outliers_high_low_and_none():
    high = [_perf_row(f"K{i}", s, s, s) for i, s in
            enumerate([50, 51, 52, 53, 54, 55, 90])]
    out = analyze.detect_outliers(high)
    assert len(out) == 1
    assert out[0][0] == "K6" and out[0][2] == "tinggi"

    low = [_perf_row(f"K{i}", s, s, s) for i, s in
           enumerate([10, 50, 51, 52, 53, 54, 55])]
    out = analyze.detect_outliers(low)
    assert len(out) == 1
    assert out[0][0] == "K0" and out[0][2] == "rendah"

    flat = [_perf_row(f"K{i}", s, s, s) for i, s in
            enumerate([50, 51, 52, 53, 54, 55])]
    assert analyze.detect_outliers(flat) == []
    # n < 5: no detection (not proof there are no outliers).
    assert analyze.detect_outliers(flat[:4]) == []


# ---------------------------------------------------------------------------
# Rubric scores + calibration
# ---------------------------------------------------------------------------

def test_parse_rubric_scores_full_partial_alias():
    scores = analyze.parse_rubric_scores(RUBRIC_TOP)
    assert len(scores) == 7
    assert scores["skor-hook"] == 18
    assert scores["skor-risiko"] == 10
    assert analyze.parse_rubric_scores("skor-hook:16, skor-emosi:14") == {
        "skor-hook": 16.0, "skor-emosi": 14.0}
    assert analyze.parse_rubric_scores(
        "skor-hook_kuat:16, skor-puncak_emosi:14") == {
        "skor-hook": 16.0, "skor-emosi": 14.0}
    assert analyze.parse_rubric_scores("") == {}
    assert analyze.parse_rubric_scores("tidak ada skor di sini") == {}


def test_calibration_not_eligible_below_five():
    rows = [_perf_row(f"K{i}", 60 + i, 60 + i, 60 + i, notes=RUBRIC_TOP)
            for i in range(4)]
    status = analyze.calibration_status(rows)
    assert status["eligible"] is False
    assert status["n"] == 4
    assert status["note"].startswith("not yet eligible, n = 4")


def test_calibration_not_eligible_without_7d():
    rows = [_perf_row(f"K{i}", 60 + i, 60 + i, 60 + i, notes=RUBRIC_TOP,
                      metric_age="48h") for i in range(6)]
    status = analyze.calibration_status(rows)
    assert status["eligible"] is False
    assert status["n"] == 0


def test_calibration_eligible_proposes_up():
    rows = []
    for i, s in enumerate([71, 69, 73]):
        rows.append(_perf_row(f"TOP{i}", s, s, s, notes=RUBRIC_TOP,
                              platform="shorts"))
    for i, s in enumerate([37, 39, 35]):
        rows.append(_perf_row(f"BOT{i}", s, s, s, notes=RUBRIC_BOTTOM,
                              platform="tiktok"))
    status = analyze.calibration_status(rows)
    assert status["eligible"] is True
    assert status["n"] == 6
    assert status["platforms"] == ["shorts", "tiktok"]
    by_label = {p["criterion"]: p for p in status["proposals"]}
    assert by_label["Bisa dikutip"]["direction"] == "naik"
    assert by_label["Hook kuat"]["direction"] == "naik"


def test_calibration_never_proposes_lowering_risk():
    rows = []
    for i, s in enumerate([71, 69, 73]):
        rows.append(_perf_row(f"TOP{i}", s, s, s, notes=(
            "skor-hook:18, skor-emosi:16, skor-mandiri:12, skor-payoff:12, "
            "skor-kutip:9, skor-visual:8, skor-risiko:5"), platform="shorts"))
    for i, s in enumerate([37, 39, 35]):
        rows.append(_perf_row(f"BOT{i}", s, s, s, notes=(
            "skor-hook:8, skor-emosi:8, skor-mandiri:6, skor-payoff:6, "
            "skor-kutip:4, skor-visual:4, skor-risiko:10"), platform="tiktok"))
    status = analyze.calibration_status(rows)
    assert status["eligible"] is True
    risk = [p for p in status["proposals"]
            if "Risiko" in p["criterion"]]
    assert risk and risk[0]["direction"] == "TIDAK DIUSULKAN"


# ---------------------------------------------------------------------------
# Winners
# ---------------------------------------------------------------------------

def test_find_winners_needs_min_n():
    rows = [_perf_row("K1", 70, 70, 70), _perf_row("K2", 40, 40, 40)]
    winners, note = analyze.find_winners(rows, min_n=3)
    assert winners == []
    assert "n = 2" in note


def test_find_winners_picks_above_median():
    rows = [_perf_row(f"K{i}", s, s, s) for i, s in
            enumerate([40, 45, 50, 70, 72])]
    winners, _note = analyze.find_winners(rows, min_n=3)
    assert [w["clip_id"] for w in winners] == ["K4", "K3"]
    assert winners[0]["_score"] == 72.0


def test_find_winners_warns_mixed_ages():
    rows = [_perf_row(f"K{i}", s, s, s,
                      metric_age="48h" if i < 3 else "7d")
            for i, s in enumerate([40, 45, 50, 70, 72])]
    _winners, note = analyze.find_winners(rows, min_n=3)
    assert "mixed metric ages" in note


# ---------------------------------------------------------------------------
# load_metrics: FAIL QA separated, required columns enforced
# ---------------------------------------------------------------------------

def test_load_metrics_splits_qa_failures(tmp_path):
    path = _write_metrics_csv(tmp_path / "m.csv", [
        _metric_row("OK-1", ret=60, comp=60),
        _metric_row("OK-2", ret=70, comp=70),
        dict(_metric_row("FAIL-1"), qa_result="FAIL:caption-keluar-safe-zone",
             retention_pct="", completion_pct=""),
    ])
    rows, fails, perf = analyze.load_metrics(str(path))
    assert len(rows) == 3 and len(fails) == 1 and len(perf) == 2
    assert fails[0]["clip_id"] == "FAIL-1"
    assert all(r["_score"] for r in perf)


def test_load_metrics_missing_required_column(tmp_path):
    path = tmp_path / "bad.csv"
    path.write_text("clip_id,platform\nX,shorts\n", encoding="utf-8")
    with pytest.raises(ValueError, match="missing required columns"):
        analyze.load_metrics(str(path))


# ---------------------------------------------------------------------------
# analyze_metrics CLI: CONTOH template + synthetic CSV + report + winners
# ---------------------------------------------------------------------------

def test_cli_template_contoh_is_honest():
    result = run_script(
        "skills/clip-performance-loop/scripts/analyze_metrics.py",
        [str(TEMPLATE_CSV)])
    assert result.returncode == 0, result.stderr
    assert "Total baris: 3" in result.stdout
    assert "not yet eligible, n = 0" in result.stdout
    assert "no winners yet" in result.stdout


def _synthetic_ab_csv(tmp_path):
    rows = []
    for i, s in enumerate([70, 72, 71, 73, 74]):
        rows.append(_metric_row(f"A-{i}", hook="tanya", ret=s, comp=s,
                                variant="A", cuts="12", qa="27"))
    for i, s in enumerate([40, 42, 41, 43, 44]):
        rows.append(_metric_row(f"B-{i}", hook="angka", ret=s, comp=s,
                                variant="B", cuts="6", qa="25"))
    return _write_metrics_csv(tmp_path / "ab.csv", rows)


def test_cli_synthetic_ab_compare_and_json(tmp_path):
    csv_path = _synthetic_ab_csv(tmp_path)
    result = run_script(
        "skills/clip-performance-loop/scripts/analyze_metrics.py",
        [str(csv_path), "--compare", "A", "B", "--by", "hook_variant",
         "--json"])
    assert result.returncode == 0, result.stderr
    assert "beda konsisten" in result.stdout
    assert "Pattern by hook variant" in result.stdout
    assert "Pattern by cut count" in result.stdout
    assert "Pattern by QA score" in result.stdout
    data = json.loads(result.stdout.split("-- JSON --", 1)[1])
    assert data["n_perf"] == 10
    assert data["winners"] == ["A-4", "A-3", "A-1", "A-2", "A-0"]
    assert data["calibration"]["eligible"] is False


def test_cli_weekly_report_and_winners(tmp_path):
    csv_path = _synthetic_ab_csv(tmp_path)
    report = tmp_path / "review.md"
    winners = tmp_path / "winners.md"
    result = run_script(
        "skills/clip-performance-loop/scripts/analyze_metrics.py",
        [str(csv_path), "--weekly-report", str(report),
         "--period", "2026-12-01 s.d. 2026-12-07",
         "--winners", str(winners)])
    assert result.returncode == 0, result.stderr
    text = report.read_text(encoding="utf-8")
    assert "## 2. Decision table" in text
    assert "## 4. This week's winners" in text
    assert "## 5. Rubric-weight proposals" in text
    assert "Lakukan lagi" in text
    assert "2026-12-01 s.d. 2026-12-07" in text
    wtext = winners.read_text(encoding="utf-8")
    assert "A-4" in wtext
    assert "not yet eligible, n = 0" in wtext


def test_cli_compare_unknown_variant(tmp_path):
    csv_path = _synthetic_ab_csv(tmp_path)
    result = run_script(
        "skills/clip-performance-loop/scripts/analyze_metrics.py",
        [str(csv_path), "--compare", "A", "Z", "--by", "hook_variant"])
    assert result.returncode == 0, result.stderr
    assert "belum cukup data" in result.stdout


# ---------------------------------------------------------------------------
# import_metrics: parsers + three example formats + generic + append dedup
# ---------------------------------------------------------------------------

def test_parse_number_duration_datetime():
    assert importer.parse_number("12,500") == 12500.0
    assert importer.parse_number("12,5") == 12.5
    assert importer.parse_number("63%") == 63.0
    assert importer.parse_number("bukan-angka") is None
    assert importer.parse_duration("0:28") == 28.0
    assert importer.parse_duration("1:04:12") == 3852.0
    assert importer.parse_duration("45") == 45.0
    date, time = importer.parse_datetime("Dec 1, 2026")
    assert (date, time) == ("2026-12-01", "")
    date, time = importer.parse_datetime("2026-12-01 19:00")
    assert (date, time) == ("2026-12-01", "19:00")
    assert importer.parse_datetime("tanggal aneh") == (None, "")


def test_import_youtube_studio_example(tmp_path):
    out = tmp_path / "out.csv"
    result = run_script(
        "skills/clip-performance-loop/scripts/import_metrics.py",
        [str(EXAMPLES / "youtube-studio-table-data-contoh.csv"),
         "--format", "youtube-studio", "--age", "48h", "--out", str(out)])
    assert result.returncode == 0, result.stderr
    assert "normalized: 2" in result.stderr  # Total row skipped
    with open(out, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 2
    assert rows[0]["clip_id"] == "dQw4w9WgXcQ"
    assert rows[0]["views"] == "12500"
    assert rows[0]["avg_watch_s"] == "28"  # "0:28" parsed to seconds
    assert rows[0]["retention_pct"] == "63.3"
    assert rows[0]["completion_pct"] == ""  # not in export
    assert rows[0]["metric_age"] == "48h"
    assert rows[0]["hook"] == ""  # filled manually, not guessed


def test_import_tiktok_auto_detect_and_completion(tmp_path):
    out = tmp_path / "out.csv"
    result = run_script(
        "skills/clip-performance-loop/scripts/import_metrics.py",
        [str(EXAMPLES / "tiktok-studio-content-contoh.csv"),
         "--age", "7d", "--out", str(out)])
    assert result.returncode == 0, result.stderr
    assert "tiktok-studio" in result.stderr  # auto-detection
    with open(out, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 2
    assert rows[0]["platform"] == "tiktok"
    assert rows[0]["completion_pct"] == "58"  # Watched full video rate
    assert rows[0]["saves"] == "320"  # Favorites
    assert rows[0]["metric_age"] == "7d"


def test_import_instagram_example(tmp_path):
    out = tmp_path / "out.csv"
    result = run_script(
        "skills/clip-performance-loop/scripts/import_metrics.py",
        [str(EXAMPLES / "instagram-business-suite-contoh.csv"),
         "--age", "24h", "--out", str(out)])
    assert result.returncode == 0, result.stderr
    with open(out, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 2
    assert rows[0]["clip_id"] == "POST-CONTOH-001"
    assert rows[0]["platform"] == "reels"
    assert rows[0]["views"] == "7400"
    assert rows[0]["avg_watch_s"] == ""  # not in export
    assert rows[0]["retention_pct"] == ""


def test_import_unknown_format_fails(tmp_path):
    bad = tmp_path / "bad.csv"
    bad.write_text("kolom,aneh\n1,2\n", encoding="utf-8")
    result = run_script(
        "skills/clip-performance-loop/scripts/import_metrics.py",
        [str(bad)])
    assert result.returncode == 1
    assert "not recognized" in result.stderr


def test_import_append_dedup(tmp_path):
    target = tmp_path / "log.csv"
    src = str(EXAMPLES / "youtube-studio-table-data-contoh.csv")
    args = [src, "--format", "youtube-studio", "--append", str(target)]
    first = run_script(
        "skills/clip-performance-loop/scripts/import_metrics.py", args)
    assert first.returncode == 0, first.stderr
    assert "Added" in first.stdout and ": 2 rows" in first.stdout
    second = run_script(
        "skills/clip-performance-loop/scripts/import_metrics.py", args)
    assert second.returncode == 0, second.stderr
    assert "duplicates skipped: 2" in second.stdout
    with open(target, newline="", encoding="utf-8") as f:
        assert len(list(csv.DictReader(f))) == 2


def test_import_generic_roundtrip(tmp_path):
    src = _synthetic_ab_csv(tmp_path)
    out = tmp_path / "generic-out.csv"
    result = run_script(
        "skills/clip-performance-loop/scripts/import_metrics.py",
        [str(src), "--format", "generic", "--out", str(out)])
    assert result.returncode == 0, result.stderr
    with open(out, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 10
    assert rows[0]["clip_id"] == "A-0"


# ---------------------------------------------------------------------------
# retention_curve: per-second + API shape + honest failures
# ---------------------------------------------------------------------------

def test_retention_seconds_example_drops():
    points, meta = retention.parse_retention_csv(
        str(EXAMPLES / "retention-seconds-contoh.csv"))
    assert meta["shape"] == "per-second"
    assert meta["n_points"] == 46
    analysis = retention.find_dropoffs(points, min_drop=5.0)
    assert analysis["start_ret"] == 100.0
    assert analysis["end_ret"] == 31.0
    drops = {(d["from_s"], d["to_s"]): d["drop_pp"] for d in analysis["drops"]}
    assert drops[(0.0, 1.0)] == 8.0
    assert drops[(13.0, 14.0)] == 8.0
    assert analysis["hook_drop"]["drop_pp"] == 19.0
    assert analysis["crossings"]["50%"] == 27.0
    suggestions = retention.suggest_edits(analysis)
    assert any("Weak hook at seconds 0" in s for s in suggestions)
    assert any("seconds 13" in s and "14" in s for s in suggestions)


def test_retention_api_shape_needs_duration():
    path = str(EXAMPLES / "youtube-analytics-retention-contoh.csv")
    with pytest.raises(ValueError, match="--duration"):
        retention.parse_retention_csv(path)
    points, meta = retention.parse_retention_csv(path, duration_s=45)
    assert meta["shape"] == "youtube-analytics-api"
    assert meta["has_relative"] is True
    assert points[0][0] == pytest.approx(0.45)
    assert points[-1][0] == pytest.approx(45.0)
    assert points[0][1] == pytest.approx(100.0)
    assert meta["relative_median"] == pytest.approx(0.47)


def test_retention_bad_columns_raise():
    with pytest.raises(ValueError, match="not recognized"):
        retention.parse_retention_csv(
            str(EXAMPLES / "tiktok-studio-content-contoh.csv"))


def test_retention_cli_json_and_out(tmp_path):
    out = tmp_path / "retention-report.md"
    result = run_script(
        "skills/clip-performance-loop/scripts/retention_curve.py",
        [str(EXAMPLES / "retention-seconds-contoh.csv"),
         "--duration", "45", "--clip-id", "CONTOH-001",
         "--out", str(out)])
    assert result.returncode == 0, result.stderr
    assert "Largest drop-offs" in result.stdout
    assert "Weak hook" in result.stdout
    text = out.read_text(encoding="utf-8")
    assert text.startswith("# Retention Curve — CONTOH-001")
    assert "WHEN viewers leave, not WHY" in text

    result = run_script(
        "skills/clip-performance-loop/scripts/retention_curve.py",
        [str(EXAMPLES / "youtube-analytics-retention-contoh.csv"),
         "--duration", "45", "--json"])
    assert result.returncode == 0, result.stderr
    data = json.loads(result.stdout)
    assert data["meta"]["shape"] == "youtube-analytics-api"
    assert data["analysis"]["drops"][0]["drop_pp"] == 12.0


def test_retention_cli_api_without_duration_fails():
    result = run_script(
        "skills/clip-performance-loop/scripts/retention_curve.py",
        [str(EXAMPLES / "youtube-analytics-retention-contoh.csv")])
    assert result.returncode == 1
    assert "--duration" in result.stderr
