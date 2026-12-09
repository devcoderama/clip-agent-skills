"""Unit test preflight.py + campaign_calc.py (ROI) — skill whop-clip-ship §5.8.

Mencakup regression bug watermark per-campaign (UPGRADE-PLAN §1.1.1 /
D11: Ella mengizinkan watermark "clip-ship", Mumford tetap "none"),
preflight lengkap v2.1.0 (probe file nyata via ffprobe, akun terhubung,
duplikasi submit via tracker, batas harian), skor ROI tiga skenario,
dan isi nyata submission-tracker.csv.

Aturan: tanpa jaringan, tanpa unduh model. File video uji dibuat lokal
dengan ffmpeg (testsrc + sine) bila tersedia — bila ffmpeg/ffprobe
tidak ada, test probe di-SKIP dengan alasan jelas.
"""

import csv
import shutil
import subprocess

import pytest

from conftest import REPO_ROOT, load_script, run_script, write_json

PREFLIGHT = load_script("skills/whop-clip-ship/scripts/preflight.py")
CALC = load_script("skills/whop-clip-ship/scripts/campaign_calc.py")

TRACKER = (REPO_ROOT / "skills/whop-clip-ship" / "references"
           / "submission-tracker.csv")

REAL_SUBMISSION_IDS = {
    "36265daf-243e-4a48-ba25-510431af3877",  # Mumford "Here" — YouTube
    "a33c81fa-524f-4b4b-99be-7900847ff07f",  # Mumford "Here" — Instagram
    "0a3175ae-6a9f-4e66-910f-c861a409b60b",  # Mumford "Here" — TikTok
    "a6d48313-16e4-40b4-9dd8-c889ebfe9311",  # Ella — TikTok
    "fa1644c7-7859-4dd6-b231-72725464394b",  # Ella — YouTube
    "dbac1156-ea5e-481f-95a1-4882bc364138",  # Ella — Instagram
}

FFMPEG = shutil.which("ffmpeg")
FFPROBE = shutil.which("ffprobe")
needs_ffmpeg = pytest.mark.skipif(
    not FFMPEG or not FFPROBE,
    reason="butuh ffmpeg + ffprobe untuk membuat/memeriksa file video uji")


def ella_clip(**over):
    """Klip Ella yang valid — watermark clip-ship (diizinkan), 1 platform."""
    clip = {
        "campaign": "ella",
        "footage_from_official_folder": True,
        "audio_live_kept": True,
        "on_screen_text": True,
        "hook_word_count": 6,
        "hashtags": ["#kameronmarlowe", "#country", "#ellalangley"],
        "title": "Strangers live duet Ella Langley",
        "caption": "Strangers live",
        "title_unique": True,
        "duration_sec": 36,
        "watermark": "clip-ship",
        "overlay_format_used": False,
        "platforms": ["tiktok"],
        "accounts_connected": {"whop": True, "content_rewards": True},
        "submission_id": "test-ella-0001",
        "posts_today": 1,
    }
    clip.update(over)
    return clip


def mumford_clip(**over):
    """Klip Mumford yang valid — watermark none, lintas platform boleh."""
    clip = {
        "campaign": "mumford",
        "footage_from_official_folder": True,
        "audio_live_kept": True,
        "on_screen_text": True,
        "hook_word_count": 6,
        "hashtags": ["#mumfordandsons", "#chrisstapleton", "#cmas",
                     "#performance"],
        "title": "Momen terbaik live Mumford",
        "title_unique": True,
        "duration_sec": 36,
        "watermark": "none",
        "overlay_format_used": True,
        "platforms": ["youtube", "instagram", "tiktok"],
        "accounts_connected": {"whop": True, "content_rewards": True},
        "submission_id": "test-mumford-0001",
        "posts_today": 1,
    }
    clip.update(over)
    return clip


def _write_tracker(tmp_path, rows, name="tracker.csv"):
    path = tmp_path / name
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(
            f, fieldnames=["campaign", "submission_id", "platform",
                           "clip_title", "account", "url", "posted_at",
                           "submitted_at", "status", "review_status",
                           "views_24h", "views_48h", "views_7d",
                           "payout_estimate_usd", "payout_actual_usd",
                           "rejection_reason"])
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in w.fieldnames})
    return path


def _make_clip(tmp_path, name, duration=20, width=540, height=960,
               audio=True):
    """Buat file mp4 sintetis (testsrc + sine) untuk uji probe ffprobe.

    Durasi default 20 dtk: di dalam rentang tabel posting Ella
    (15 dtk–2 mnt) DAN di atas minimum umum 8 dtk, supaya klip uji
    lolos cek durasi dan hanya aspek probe yang diuji. Resolusi 540x960
    (bukan 1080x1920) supaya encode tetap cepat saat full suite jalan
    berbarengan dengan agen lain — cek vertikal/audio/durasi tidak
    bergantung pada resolusi penuh.
    """
    out = tmp_path / name
    cmd = [FFMPEG, "-y", "-f", "lavfi",
           "-i", f"testsrc=duration={duration}:size={width}x{height}:rate=30"]
    if audio:
        cmd += ["-f", "lavfi", "-i", f"sine=frequency=440:duration={duration}"]
        cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
                "-shortest"]
    else:
        cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-an"]
    cmd += [str(out)]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    if proc.returncode != 0:
        pytest.skip(f"ffmpeg gagal membuat fixture {name}: "
                    f"{proc.stderr[-200:]}")
    return out


# ---------------------------------------------------------------------------
# Regression watermark per-campaign (bug UPGRADE-PLAN §1.1.1 / D11)
# ---------------------------------------------------------------------------

def test_ella_clipship_watermark_allowed():
    """Ella MENGIZINKAN watermark The Clip Ship — harus LOLOS."""
    result = PREFLIGHT.run_preflight(ella_clip())
    assert result["passed"] is True, result["failed_items"]


def test_mumford_clipship_watermark_rejected():
    """Mumford TIDAK mengizinkan watermark apa pun — clip-ship harus FAIL."""
    result = PREFLIGHT.run_preflight(mumford_clip(watermark="clip-ship"))
    assert result["passed"] is False
    assert "watermark diizinkan campaign" in result["failed_items"]


def test_ella_other_watermark_rejected():
    result = PREFLIGHT.run_preflight(ella_clip(watermark="other"))
    assert result["passed"] is False
    assert "watermark diizinkan campaign" in result["failed_items"]


def test_mumford_none_watermark_passes():
    result = PREFLIGHT.run_preflight(mumford_clip())
    assert result["passed"] is True, result["failed_items"]


def test_mumford_hook_word_count_no_longer_gated():
    """KOREKSI 9 Des 2026: brief live TIDAK mensyaratkan jumlah kata
    hook — hook 2 kata harus LOLOS M2 (dulu FAIL)."""
    result = PREFLIGHT.run_preflight(mumford_clip(hook_word_count=2))
    assert result["passed"] is True, result["failed_items"]


# ---------------------------------------------------------------------------
# Jendela submit 15 jam (aturan universal 15 jam, v2.3.0)
# ---------------------------------------------------------------------------

def test_submit_window_missing_data_warns_not_fails():
    """Tanpa views_now / hours_since_post -> WARN, preflight tetap LOLOS."""
    result = PREFLIGHT.run_preflight(mumford_clip())
    assert result["passed"] is True, result["failed_items"]
    assert "jendela submit 15 jam" in result["warnings"]


def test_submit_window_below_threshold_before_15h_fails():
    """Di bawah 1.500 views sebelum 15 jam -> FAIL (jangan submit dulu)."""
    result = PREFLIGHT.run_preflight(
        mumford_clip(views_now=100, hours_since_post=5))
    assert result["passed"] is False
    assert "jendela submit 15 jam" in result["failed_items"]


def test_submit_window_below_threshold_after_15h_fails():
    """15 jam lewat tanpa nyentuh 1.500 views -> FAIL (jangan submit
    otomatis — laporkan ke pemilik repo)."""
    result = PREFLIGHT.run_preflight(
        mumford_clip(views_now=16, hours_since_post=20))
    assert result["passed"] is False
    assert "jendela submit 15 jam" in result["failed_items"]


def test_submit_window_reached_passes():
    """1.783 views dalam 12 jam -> PASS (boleh submit)."""
    result = PREFLIGHT.run_preflight(
        mumford_clip(views_now=1783, hours_since_post=12))
    assert result["passed"] is True, result["failed_items"]


def test_allowed_watermarks_table():
    assert PREFLIGHT.ALLOWED_WATERMARKS["ella"] == {"none", "clip-ship"}
    assert PREFLIGHT.ALLOWED_WATERMARKS["mumford"] == {"none"}
    assert PREFLIGHT.ALLOWED_WATERMARKS["slash"] == {"none"}


# ---------------------------------------------------------------------------
# Akun terhubung (Whop DAN Content Rewards — daftar terpisah)
# ---------------------------------------------------------------------------

def test_accounts_both_connected_pass():
    result = PREFLIGHT.run_preflight(ella_clip())
    assert result["passed"] is True
    assert "akun terhubung (Whop + Content Rewards)" not in result["warnings"]


def test_accounts_missing_is_warning_not_failure():
    clip = ella_clip()
    del clip["accounts_connected"]
    result = PREFLIGHT.run_preflight(clip)
    assert result["passed"] is True  # WARN saja — periksa manual
    assert "akun terhubung (Whop + Content Rewards)" in result["warnings"]


def test_accounts_one_missing_fails():
    clip = ella_clip(accounts_connected={"whop": True,
                                         "content_rewards": False})
    result = PREFLIGHT.run_preflight(clip)
    assert result["passed"] is False
    assert "akun terhubung (Whop + Content Rewards)" in result["failed_items"]


def test_accounts_list_form_passes():
    clip = ella_clip(accounts_connected=["whop", "content_rewards"])
    assert PREFLIGHT.run_preflight(clip)["passed"] is True


# ---------------------------------------------------------------------------
# Duplikasi submit (baca tracker)
# ---------------------------------------------------------------------------

def test_duplicate_submission_id_fails(tmp_path):
    tracker = _write_tracker(tmp_path, [{
        "submission_id": "test-ella-0001", "platform": "tiktok",
        "status": "MENUNGGU REVIEW",
        "review_status": "menunggu review 24–48 jam"}])
    result = PREFLIGHT.run_preflight(ella_clip(), tracker_path=tracker)
    assert result["passed"] is False
    assert "duplikasi submit (tracker)" in result["failed_items"]


def test_duplicate_url_fails(tmp_path):
    tracker = _write_tracker(tmp_path, [{
        "submission_id": "id-lain", "platform": "tiktok",
        "url": "https://www.youtube.com/shorts/ABC123"}])
    clip = ella_clip(submission_id="test-ella-0002",
                     url="https://www.youtube.com/shorts/ABC123")
    result = PREFLIGHT.run_preflight(clip, tracker_path=tracker)
    assert result["passed"] is False
    assert "duplikasi submit (tracker)" in result["failed_items"]


def test_no_duplicate_passes(tmp_path):
    tracker = _write_tracker(tmp_path, [{
        "submission_id": "id-lain", "platform": "tiktok", "url": ""}])
    result = PREFLIGHT.run_preflight(ella_clip(), tracker_path=tracker)
    assert result["passed"] is True, result["failed_items"]


def test_tracker_missing_is_warning(tmp_path):
    result = PREFLIGHT.run_preflight(
        ella_clip(), tracker_path=tmp_path / "tidak-ada.csv")
    assert result["passed"] is True
    assert "duplikasi submit (tracker)" in result["warnings"]


def test_duplicate_against_real_tracker():
    """Submission nyata 3 Des 2026 tidak boleh di-submit ulang."""
    for uid in sorted(REAL_SUBMISSION_IDS):
        clip = ella_clip(submission_id=uid)
        result = PREFLIGHT.run_preflight(clip)
        assert result["passed"] is False, uid
        assert "duplikasi submit (tracker)" in result["failed_items"]


# ---------------------------------------------------------------------------
# Batas posting harian
# ---------------------------------------------------------------------------

def test_daily_limit_pass_below_max():
    assert PREFLIGHT.run_preflight(ella_clip(posts_today=2))["passed"] is True


def test_daily_limit_fail_at_max():
    result = PREFLIGHT.run_preflight(ella_clip(posts_today=3))
    assert result["passed"] is False
    assert "batas posting harian" in result["failed_items"]


# ---------------------------------------------------------------------------
# Probe file nyata (ffprobe) — durasi / audio / vertikal
# ---------------------------------------------------------------------------

@needs_ffmpeg
def test_probe_file_matches_declared(tmp_path):
    clip_file = _make_clip(tmp_path, "vertikal.mp4", duration=20)
    info = PREFLIGHT.probe_file(str(clip_file))
    assert info["error"] is None
    assert info["duration_sec"] == pytest.approx(20.0, abs=0.2)
    assert info["has_audio"] is True
    assert info["vertical"] is True
    clip = ella_clip(duration_sec=20, file_path=str(clip_file))
    result = PREFLIGHT.run_preflight(clip)
    assert result["passed"] is True, result["failed_items"]


@needs_ffmpeg
def test_probe_duration_mismatch_fails(tmp_path):
    clip_file = _make_clip(tmp_path, "pendek.mp4", duration=20)
    clip = ella_clip(duration_sec=36, file_path=str(clip_file))
    result = PREFLIGHT.run_preflight(clip)
    assert result["passed"] is False
    assert "durasi file nyata = deklarasi" in result["failed_items"]


@needs_ffmpeg
def test_probe_video_only_no_audio_fails(tmp_path):
    clip_file = _make_clip(tmp_path, "tanpa-audio.mp4", duration=20,
                           audio=False)
    clip = ella_clip(duration_sec=20, file_path=str(clip_file))
    result = PREFLIGHT.run_preflight(clip)
    assert result["passed"] is False
    assert "audio stream ada di file" in result["failed_items"]


@needs_ffmpeg
def test_probe_landscape_fails(tmp_path):
    clip_file = _make_clip(tmp_path, "landscape.mp4", duration=20,
                           width=960, height=540)
    clip = ella_clip(duration_sec=20, file_path=str(clip_file))
    result = PREFLIGHT.run_preflight(clip)
    assert result["passed"] is False
    assert "format vertikal 9:16" in result["failed_items"]


def test_probe_missing_file_fails():
    clip = ella_clip(file_path="/tmp/tidak-ada-klip.mp4")
    result = PREFLIGHT.run_preflight(clip)
    assert result["passed"] is False
    assert "probe file nyata (ffprobe)" in result["failed_items"]


def test_probe_no_file_is_warning(tmp_path):
    tracker = _write_tracker(tmp_path, [])
    result = PREFLIGHT.run_preflight(ella_clip(), tracker_path=tracker)
    assert result["passed"] is True
    assert "probe file nyata (ffprobe)" in result["warnings"]


# ---------------------------------------------------------------------------
# Preflight lengkap end-to-end (CLI)
# ---------------------------------------------------------------------------

def test_preflight_cli_tracker_flag(tmp_path):
    tracker = _write_tracker(tmp_path, [])
    ok_p = write_json(tmp_path, "ok.json", ella_clip())
    result = run_script("skills/whop-clip-ship/scripts/preflight.py",
                        [str(ok_p), "--tracker", str(tracker)])
    assert result.returncode == 0, result.stderr
    assert "LOLOS" in result.stdout
    dup_tracker = _write_tracker(tmp_path, [{
        "submission_id": "test-ella-0001", "platform": "tiktok"}],
        name="dup.csv")
    result = run_script("skills/whop-clip-ship/scripts/preflight.py",
                        [str(ok_p), "--tracker", str(dup_tracker)])
    assert result.returncode == 1
    assert "DITOLAK" in result.stdout


# ---------------------------------------------------------------------------
# ROI campaign_calc.py — rentang 3 skenario, fee 10%, $/jam
# ---------------------------------------------------------------------------

def test_roi_range_three_scenarios():
    roi = CALC.roi_range(3.0, 4.5, 400.0, 1000, 5000, 20000, 1.0)
    pes = roi["scenarios"]["pesimis"]
    assert pes["views"] == 1000
    assert pes["payout_gross_usd"] == 0.0  # di bawah ambang 1.500 views
    assert pes["payout_net_usd"] == 0.0
    assert pes["net_usd_per_hour"] == 0.0
    rea = roi["scenarios"]["realistis"]
    assert rea["payout_gross_usd"] == 15.0
    assert rea["payout_net_usd"] == 13.5  # fee 10%
    assert rea["net_usd_per_hour"] == 13.5
    opt = roi["scenarios"]["optimis"]
    assert opt["payout_gross_usd"] == 60.0
    assert opt["payout_net_usd"] == 54.0
    assert opt["net_usd_per_hour"] == 54.0


def test_roi_range_capped_at_max_payout():
    roi = CALC.roi_range(3.0, 4.5, 400.0, 1000, 5000, 500000, 1.0)
    opt = roi["scenarios"]["optimis"]
    assert opt["payout_gross_usd"] == 400.0
    assert opt["payout_net_usd"] == 360.0


def test_roi_range_hours_per_clip_scales_per_hour():
    roi = CALC.roi_range(3.0, 4.5, 400.0, 1000, 5000, 20000, 0.5)
    assert roi["scenarios"]["realistis"]["net_usd_per_hour"] == 27.0
    roi2 = CALC.roi_range(2.0, 3.0, 600.0, 1000, 5000, 20000, 2.0)
    assert roi2["scenarios"]["realistis"]["payout_net_usd"] == 9.0
    assert roi2["scenarios"]["realistis"]["net_usd_per_hour"] == 4.5


def test_assess_includes_roi_and_net_rate():
    result = CALC.assess(
        label="Ella Langley x Kameron Marlowe", rate=3.0, min_payout=4.5,
        max_payout=400.0, budget_total=4144.0, budget_used=1673.0,
        creators=31, days_left=None, expected_views=5000,
        platforms_owned=["youtube", "instagram", "tiktok"],
        platforms_required=["youtube", "instagram", "tiktok"],
        cross_platform=False)
    assert result["net_rate_per_1k_usd"] == 2.7
    assert result["roi"]["scenarios"]["realistis"]["payout_net_usd"] == 13.5
    assert result["roi"]["scenarios"]["pesimis"]["payout_gross_usd"] == 0.0
    text = CALC.render(result)
    assert "pesimis" in text and "realistis" in text and "optimis" in text
    assert "$13.50 bersih" in text
    assert "BUKAN prediksi" in text


# ---------------------------------------------------------------------------
# submission-tracker.csv — kolom baru + baris nyata 3 Des 2026
# ---------------------------------------------------------------------------

def test_tracker_csv_has_new_columns_and_real_rows():
    assert TRACKER.exists()
    with open(TRACKER, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        assert {"account", "submitted_at", "review_status",
                "payout_actual_usd", "rejection_reason",
                "clip_title"} <= set(reader.fieldnames or [])
        rows = list(reader)
    by_id = {r["submission_id"]: r for r in rows}
    # Penolakan 6 Des 2026 (email resmi Content Rewards): dua submission
    # Clip 1 DITOLAK — statusnya bukan lagi MENUNGGU REVIEW.
    REJECTED = {
        "36265daf-243e-4a48-ba25-510431af3877":
            "on-screen text doesn't fit the requirement",
        "fa1644c7-7859-4dd6-b231-72725464394b":
            "no on-screen text lyrics doesn't count as on-screen text",
    }
    for uid in REAL_SUBMISSION_IDS:
        assert uid in by_id, f"submission {uid} hilang dari tracker"
        row = by_id[uid]
        assert row["submitted_at"] == "2026-12-03"
        if uid in REJECTED:
            assert row["status"] == "Ditolak"
            assert row["review_status"] == "Rejected"
            assert row["payout_actual_usd"] in ("0", "0.00")
            assert row["rejection_reason"] == REJECTED[uid]
        else:
            assert row["status"] == "MENUNGGU REVIEW"
            assert row["review_status"] == "menunggu review 24–48 jam"
            assert row["payout_actual_usd"] in ("", "0", "0.00")  # belum ada
            assert row["rejection_reason"] == ""
    mumford = [r for r in rows
               if r["campaign"] == "mumford-sons-chris-stapleton"]
    assert {r["platform"] for r in mumford} == {"youtube", "instagram",
                                                "tiktok"}
    assert all("Here" in r["clip_title"] or "Just A Woman" in r["clip_title"]
               for r in mumford)
    ella = [r for r in rows
            if r["campaign"] == "ella-langley-kameron-marlowe"]
    assert {r["platform"] for r in ella} == {"youtube", "instagram",
                                             "tiktok"}
