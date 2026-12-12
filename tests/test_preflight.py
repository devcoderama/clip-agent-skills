"""Unit tests for preflight.py + campaign_calc.py (ROI) — whop-clip-ship skill §5.8.

Covers the per-campaign watermark regression bug (UPGRADE-PLAN §1.1.1 /
D11: Ella allows "clip-ship" watermark, Mumford stays "none"),
full v2.1.0 preflight (real-file ffprobe probe, connected accounts,
duplicate submission via tracker, daily limit), three-scenario ROI
score, and the real contents of submission-tracker.csv.

Rule: no network, no model downloads. Test video files are made locally
with ffmpeg (testsrc + sine) when available — if ffmpeg/ffprobe are
missing, probe tests SKIP with a clear reason.
"""

import csv
import shutil
import subprocess
from datetime import datetime, timezone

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
    reason="needs ffmpeg + ffprobe to make/check test video files")


def fresh_facts():
    """Live-check timestamps generated at test time (inside all TTLs)."""
    now = datetime.now(timezone.utc).isoformat()
    return {
        "campaign_budget_verified_at": now,
        "campaign_slots_verified_at": now,
        "campaign_rules_verified_at": now,
    }


def ella_clip(**over):
    """Valid Ella clip — clip-ship watermark (allowed), 1 platform."""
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
        **fresh_facts(),
    }
    clip.update(over)
    return clip


def mumford_clip(**over):
    """Valid Mumford clip — none watermark, cross-platform allowed."""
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
        **fresh_facts(),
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
    """Make a synthetic mp4 file (testsrc + sine) for ffprobe probe tests.

    Default duration 20 dtk: inside Ella's posting-table range
    (15 dtk–2 min) AND above the general 8 dtk minimum, so the test clip
    passes duration checks and only probe aspects are tested. 540x960
    resolution (not 1080x1920) so encoding stays fast when the full suite
    runs alongside other agents — vertical/audio/duration checks do not
    depend on full resolution.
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
        pytest.skip(f"ffmpeg failed to make fixture {name}: "
                    f"{proc.stderr[-200:]}")
    return out


# ---------------------------------------------------------------------------
# Per-campaign watermark regression (bug UPGRADE-PLAN §1.1.1 / D11)
# ---------------------------------------------------------------------------

def test_ella_clipship_watermark_allowed():
    """Ella ALLOWS The Clip Ship watermark — must LOLOS."""
    result = PREFLIGHT.run_preflight(ella_clip())
    assert result["passed"] is True, result["failed_items"]


def test_mumford_clipship_watermark_rejected():
    """Mumford allows NO watermark at all — clip-ship must FAIL."""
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
    """CORRECTION 9 Dec 2026: live brief does NOT require a hook word
    count — a 2-word hook must LOLOS M2 (previously FAIL)."""
    result = PREFLIGHT.run_preflight(mumford_clip(hook_word_count=2))
    assert result["passed"] is True, result["failed_items"]


def test_preflight_refuses_stale_campaign_facts():
    """Budget/slots TTL 24h and rules TTL 7d are hard preflight gates."""
    clip = ella_clip(
        campaign_budget_verified_at="2026-12-04",
        campaign_slots_verified_at="2026-12-04",
        campaign_rules_verified_at="2026-12-04",
    )
    now = PREFLIGHT.parse_fact_time("2026-12-12T20:56:26+07:00")
    result = PREFLIGHT.run_preflight(clip, now=now)
    assert result["passed"] is False
    assert "campaign fact fresh: budget" in result["failed_items"]
    assert "campaign fact fresh: slots" in result["failed_items"]
    assert "campaign fact fresh: rules" in result["failed_items"]
    details = "\n".join(c["detail"] for c in result["checks"])
    assert "campaign=Ella Langley x Kameron Marlowe" in details
    assert "verified_at=2026-12-04" in details
    assert "age=8d 13h" in details
    assert "TTL=24h" in details
    assert "TTL=7d" in details


def test_campaign_calc_refuses_stale_preset_and_accepts_fresh_custom():
    now = CALC.parse_fact_time("2026-12-12T20:56:26+07:00")
    expired = CALC.stale_facts("Ella", CALC.PRESETS["ella"], now=now)
    assert len(expired) == 3
    assert all("verified_at=2026-12-04" in line for line in expired)
    fresh = {
        "budget_verified_at": "2026-12-12T20:56:26+07:00",
        "slots_verified_at": "2026-12-12T20:56:26+07:00",
        "rules_verified_at": "2026-12-12T20:56:26+07:00",
    }
    assert CALC.stale_facts("Ella", fresh, now=now) == []


# ---------------------------------------------------------------------------
# 15-hour submit window (universal 15-hour rule, v2.3.0)
# ---------------------------------------------------------------------------

def test_submit_window_missing_data_warns_not_fails():
    """Without views_now / hours_since_post -> WARN, preflight still LOLOS."""
    result = PREFLIGHT.run_preflight(mumford_clip())
    assert result["passed"] is True, result["failed_items"]
    assert "jendela submit 15 jam" in result["warnings"]


def test_submit_window_below_threshold_before_15h_fails():
    """Below 1.500 views before 15 hours -> FAIL (do not submit yet)."""
    result = PREFLIGHT.run_preflight(
        mumford_clip(views_now=100, hours_since_post=5))
    assert result["passed"] is False
    assert "jendela submit 15 jam" in result["failed_items"]


def test_submit_window_below_threshold_after_15h_fails():
    """15 hours passed without reaching 1.500 views -> FAIL (do not submit
    automatically — report to repo owner)."""
    result = PREFLIGHT.run_preflight(
        mumford_clip(views_now=16, hours_since_post=20))
    assert result["passed"] is False
    assert "jendela submit 15 jam" in result["failed_items"]


def test_submit_window_reached_passes():
    """1.783 views within 12 hours -> PASS (may submit)."""
    result = PREFLIGHT.run_preflight(
        mumford_clip(views_now=1783, hours_since_post=12))
    assert result["passed"] is True, result["failed_items"]


def test_allowed_watermarks_table():
    assert PREFLIGHT.ALLOWED_WATERMARKS["ella"] == {"none", "clip-ship"}
    assert PREFLIGHT.ALLOWED_WATERMARKS["mumford"] == {"none"}
    assert PREFLIGHT.ALLOWED_WATERMARKS["slash"] == {"none"}


# ---------------------------------------------------------------------------
# Connected accounts (Whop AND Content Rewards — separate lists)
# ---------------------------------------------------------------------------

def test_accounts_both_connected_pass():
    result = PREFLIGHT.run_preflight(ella_clip())
    assert result["passed"] is True
    assert "akun terhubung (Whop + Content Rewards)" not in result["warnings"]


def test_accounts_missing_is_warning_not_failure():
    clip = ella_clip()
    del clip["accounts_connected"]
    result = PREFLIGHT.run_preflight(clip)
    assert result["passed"] is True  # WARN only — check manually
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
# Duplicate submission (read tracker)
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
    """Real 3 Dec 2026 submissions must not be resubmitted."""
    for uid in sorted(REAL_SUBMISSION_IDS):
        clip = ella_clip(submission_id=uid)
        result = PREFLIGHT.run_preflight(clip)
        assert result["passed"] is False, uid
        assert "duplikasi submit (tracker)" in result["failed_items"]


# ---------------------------------------------------------------------------
# Daily posting limit
# ---------------------------------------------------------------------------

def test_daily_limit_pass_below_max():
    assert PREFLIGHT.run_preflight(ella_clip(posts_today=2))["passed"] is True


def test_daily_limit_fail_at_max():
    result = PREFLIGHT.run_preflight(ella_clip(posts_today=3))
    assert result["passed"] is False
    assert "batas posting harian" in result["failed_items"]


# ---------------------------------------------------------------------------
# Real-file probe (ffprobe) — duration / audio / vertical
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
# Full preflight end-to-end (CLI)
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
# campaign_calc.py ROI — 3-scenario range, 10% fee, $/hour
# ---------------------------------------------------------------------------

def test_roi_range_three_scenarios():
    roi = CALC.roi_range(3.0, 4.5, 400.0, 1000, 5000, 20000, 1.0)
    pes = roi["scenarios"]["pesimis"]
    assert pes["views"] == 1000
    assert pes["payout_gross_usd"] == 0.0  # below 1.500-view threshold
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
    assert "$13.50 net" in text
    assert "NOT a prediction" in text


# ---------------------------------------------------------------------------
# submission-tracker.csv — new columns + real 3 Dec 2026 rows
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
    # 6 Dec 2026 rejections (official Content Rewards email): two Clip 1
    # submissions DITOLAK — their status is no longer MENUNGGU REVIEW.
    REJECTED = {
        "36265daf-243e-4a48-ba25-510431af3877":
            "on-screen text doesn't fit the requirement",
        "fa1644c7-7859-4dd6-b231-72725464394b":
            "no on-screen text lyrics doesn't count as on-screen text",
    }
    for uid in REAL_SUBMISSION_IDS:
        assert uid in by_id, f"submission {uid} missing from tracker"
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
            assert row["payout_actual_usd"] in ("", "0", "0.00")  # none yet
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
