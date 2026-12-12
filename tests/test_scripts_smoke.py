"""Lightweight smoke tests for each repo Python script.

Rules: no network, no model downloads, no video rendering.
Tested: --help (where argparse exists), imports, and pure functions with
synthetic data. Scripts needing models/heavy fixtures are SKIPPED with a clear
reason — never faked.
"""

import csv
import wave
from datetime import datetime, timezone

import numpy as np
import pytest

from conftest import REPO_ROOT, load_script, run_script, write_json

# ---------------------------------------------------------------------------
# Shared synthetic data
# ---------------------------------------------------------------------------

WORDS = [
    {"word": "Halo ", "start": 0.0, "end": 0.4},
    {"word": "semua ", "start": 0.4, "end": 0.9},
    {"word": "ini ", "start": 0.9, "end": 1.2},
    {"word": "momen ", "start": 1.2, "end": 1.7},
    {"word": "terbaik.", "start": 1.7, "end": 2.3},
]
MOMENT = {"start": 0.0, "end": 5.0, "score": 8, "alasan": "uji", "hook": "uji",
          "layout": "v3", "risiko_hak_cipta": "rendah"}
MOMENTS = {"video_id": "uji123", "video_title": "Video Uji",
           "generated_at": "2026-12-04", "moments": [MOMENT]}

VALID_MUMFORD_CLIP = {
    "campaign": "mumford",
    "footage_from_official_folder": True,
    "audio_live_kept": True,
    "on_screen_text": True,
    "hook_word_count": 6,
    "hashtags": ["#mumfordandsons", "#chrisstapleton", "#cmas", "#performance"],
    "title": "Momen terbaik live Mumford",
    "title_unique": True,
    "duration_sec": 36,
    "watermark": "none",
    "overlay_format_used": True,
    "platforms": ["youtube", "instagram", "tiktok"],
    "campaign_budget_verified_at": datetime.now(timezone.utc).isoformat(),
    "campaign_slots_verified_at": datetime.now(timezone.utc).isoformat(),
    "campaign_rules_verified_at": datetime.now(timezone.utc).isoformat(),
}


def _ffprobe_1080x1920():
    return {
        "format": {"duration": "36.0"},
        "streams": [
            {"codec_type": "video", "codec_name": "h264", "width": 1080,
             "height": 1920, "pix_fmt": "yuv420p", "avg_frame_rate": "30/1"},
            {"codec_type": "audio", "codec_name": "aac"},
        ],
    }


# ---------------------------------------------------------------------------
# make_ass.py — ASS karaoke subtitle generator
# ---------------------------------------------------------------------------

def test_make_ass_help():
    result = run_script("skills/clip-production/scripts/make_ass.py", ["--help"])
    assert result.returncode == 0
    assert "--words" in result.stdout and "--out" in result.stdout


def test_make_ass_pure_functions():
    mod = load_script("skills/clip-production/scripts/make_ass.py")
    assert mod.fmt_time(65.5) == "0:01:05.50"
    assert mod.fmt_time(0) == "0:00:00.00"
    chunks = mod.chunk_words(WORDS)
    assert len(chunks) == 2  # 5 words, max chunk 4
    assert "".join(w["word"] for w in chunks[0]).strip().startswith("Halo")
    text = mod.build_ass(MOMENT, WORDS, "shorts-only", hook_text="HOOK UJI")
    assert "PlayResX: 1080" in text and "PlayResY: 1920" in text
    assert "MarginV, 360" in text or "40,40,360" in text
    assert "HOOK UJI" in text
    assert "{\\k" in text  # per-word karaoke tag
    cross = mod.build_ass(MOMENT, WORDS, "cross-post")
    assert "40,40,672" in cross


def _chunk_text(chunk):
    return " ".join(w["word"].strip() for w in chunk)


def _timed_words(text):
    """Timestamped words (0,4 s/word) from one string."""
    words, t = [], 0.0
    for w in text.split(" "):
        words.append({"word": " " + w, "start": t, "end": t + 0.4})
        t += 0.4
    return words


def test_make_ass_chunk_width_pixel_limit():
    """DEFECT-1: chunking by rendered pixel width, not word count.

    4 long words ('whiskers because Harry Potter') MUST split —
    their render width is > 760 px (xmax > 940, TikTok rail) — while 4
    ordinary words stay one chunk. Every resulting chunk MUST be <= 760 px
    rendered (text centered at x=540 -> xmax <= 920 < rail x940).
    """
    mod = load_script("skills/clip-production/scripts/make_ass.py")
    assert mod._text_render_width("study the evolution of") is not None, \
        "font metrics unavailable on this VM — re-check the font install"
    wide = mod.chunk_words(_timed_words("whiskers because Harry Potter"))
    assert len(wide) == 2, [_chunk_text(c) for c in wide]
    for c in wide:
        assert mod._text_render_width(_chunk_text(c)) <= mod.MAX_CHUNK_RENDER_PX
    biasa = mod.chunk_words(_timed_words("Halo semua ini momen"))
    assert len(biasa) == 1
    assert mod._text_render_width(_chunk_text(biasa[0])) <= mod.MAX_CHUNK_RENDER_PX


def test_make_ass_chunk_a3_study_evolution():
    """DEFECT-1 regression: A3 window 60-70 words (real whisper tiny
    transcript, baseline 4 Dec 2026) — 'study the evolution of'
    stays one chunk and ALL chunks MUST be <= 760 px rendered
    (xmax <= 920 < rail TikTok x940)."""
    mod = load_script("skills/clip-production/scripts/make_ass.py")
    words = _timed_words(
        "It's very difficult to study the evolution of whiskers because Harry")
    chunks = mod.chunk_words(words)
    texts = [_chunk_text(c) for c in chunks]
    assert "study the evolution of" in texts, texts
    assert "whiskers because Harry" in texts, texts
    for txt in texts:
        assert mod._text_render_width(txt) <= mod.MAX_CHUNK_RENDER_PX, txt


def test_make_ass_chunk_fallback_no_font_metrics():
    """DEFECT-1 fallback: without font metrics (no PIL/font),
    chunking uses the emergency FALLBACK_MAX_CHARS character limit —
    each chunk (except a lone single word) <= 20 characters."""
    mod = load_script("skills/clip-production/scripts/make_ass.py")
    saved = dict(mod._MEASURER_CACHE)
    mod._MEASURER_CACHE.update({"done": True, "fn": None})
    try:
        assert mod._text_render_width("uji") is None
        chunks = mod.chunk_words(
            _timed_words("whiskers because Harry Potter"))
        assert len(chunks) == 2, [_chunk_text(c) for c in chunks]
        for c in chunks:
            assert len(_chunk_text(c)) <= mod.FALLBACK_MAX_CHARS, \
                _chunk_text(c)
    finally:
        mod._MEASURER_CACHE.update(saved)


def test_make_ass_cli_writes_file(tmp_path):
    # words.json uses the transcribe_words.py format: {"segments": [{"words": [...]}]}
    words_p = write_json(tmp_path, "words.json", {"segments": [{"words": WORDS}]})
    moments_p = write_json(tmp_path, "moments.json", MOMENTS)
    out = tmp_path / "out.ass"
    result = run_script("skills/clip-production/scripts/make_ass.py",
                        ["--words", str(words_p), "--moments", str(moments_p),
                         "--moment-index", "0", "--preset", "cross-post",
                         "--out", str(out)])
    assert result.returncode == 0, result.stderr
    assert out.exists()
    assert "PlayResX: 1080" in out.read_text(encoding="utf-8")


# ---------------------------------------------------------------------------
# campaign_calc.py — campaign eligibility calculator
# ---------------------------------------------------------------------------

def test_campaign_calc_help_and_demo():
    result = run_script("skills/whop-clip-ship/scripts/campaign_calc.py", ["--help"])
    assert result.returncode == 0
    # Built-in presets verified 2026-12-04 are stale under 24h/7d TTLs.
    result = run_script(
        "skills/whop-clip-ship/scripts/campaign_calc.py",
        ["--demo", "--now", "2026-12-12T20:56:26+07:00"])
    assert result.returncode == 3
    assert "STALE: campaign=Ella Langley x Kameron Marlowe" in result.stderr
    assert "TTL=24h" in result.stderr
    assert "TTL=7d" in result.stderr
    # Fresh custom live numbers still calculate normally.
    now = datetime.now(timezone.utc).isoformat()
    result = run_script(
        "skills/whop-clip-ship/scripts/campaign_calc.py",
        ["--campaign", "custom", "--name", "Ella", "--rate", "3",
         "--min-payout", "4.50", "--max-payout", "400",
         "--budget-total", "4144", "--budget-used", "1673",
         "--creators", "31", "--expected-views", "5000",
         "--budget-verified-at", now, "--slots-verified-at", now,
         "--rules-verified-at", now])
    assert result.returncode == 0, result.stderr
    assert "REKOMENDASI" in result.stdout


def test_campaign_calc_pure_functions():
    mod = load_script("skills/whop-clip-ship/scripts/campaign_calc.py")
    assert mod.views_for_payout(100, 2.0) == 50_000.0
    # Below the min payout threshold -> 0.
    assert mod.estimate_payout(1_000, 2.0, 10.0, 600.0) == 0.0
    # Above the threshold, below the cap.
    assert mod.estimate_payout(100_000, 2.0, 10.0, 600.0) == 200.0
    # Cap max payout.
    assert mod.estimate_payout(1_000_000, 2.0, 10.0, 600.0) == 600.0
    risk = mod.budget_risk(10_000, 9_900, 600.0, 50)
    assert risk["level"] == "TINGGI"
    assert risk["remaining_usd"] == 100.0
    safe = mod.budget_risk(10_000, 1_000, 600.0, 5)
    assert safe["level"] == "RENDAH"


# ---------------------------------------------------------------------------
# preflight.py — campaign compliance gate
# ---------------------------------------------------------------------------

def test_preflight_valid_mumford_passes():
    mod = load_script("skills/whop-clip-ship/scripts/preflight.py")
    result = mod.run_preflight(dict(VALID_MUMFORD_CLIP))
    assert result["passed"] is True, result["failed_items"]


def test_preflight_missing_hashtag_fails():
    mod = load_script("skills/whop-clip-ship/scripts/preflight.py")
    clip = dict(VALID_MUMFORD_CLIP, hashtags=["#mumfordandsons"])
    result = mod.run_preflight(clip)
    assert result["passed"] is False
    assert any("hashtag" in item for item in result["failed_items"])


def test_preflight_other_watermark_fails():
    mod = load_script("skills/whop-clip-ship/scripts/preflight.py")
    clip = dict(VALID_MUMFORD_CLIP, watermark="other")
    assert mod.run_preflight(clip)["passed"] is False


def test_preflight_ella_clipship_watermark_allowed():
    # Regression test for UPGRADE-PLAN §1.1.1 bug (fixed in v2.1.0):
    # Ella allows the "clip-ship" watermark (campaign-rules.md §4.2, §6).
    # Formerly xfail — check_common rejected any watermark other than "none".
    mod = load_script("skills/whop-clip-ship/scripts/preflight.py")
    clip = dict(VALID_MUMFORD_CLIP, campaign="ella",
                hashtags=["#kameronmarlowe", "#country", "#ellalangley"],
                title="Strangers live duet Ella Langley",
                watermark="clip-ship",
                platforms=["tiktok"])  # Ella: 1 clip = 1 platform only
    result = mod.run_preflight(clip)
    assert result["passed"] is True, result["failed_items"]


def test_preflight_cli_exit_codes(tmp_path):
    ok_p = write_json(tmp_path, "ok.json", VALID_MUMFORD_CLIP)
    result = run_script("skills/whop-clip-ship/scripts/preflight.py", [str(ok_p)])
    assert result.returncode == 0
    assert "LOLOS" in result.stdout
    bad_p = write_json(tmp_path, "bad.json",
                       dict(VALID_MUMFORD_CLIP, watermark="other"))
    result = run_script("skills/whop-clip-ship/scripts/preflight.py", [str(bad_p)])
    assert result.returncode == 1
    assert "DITOLAK" in result.stdout
    # preflight.py has NO argparse --help: any single argument is
    # treated as a clip.json path. "--help" -> file missing,
    # exit 2 + ERROR (not a crash, not usage). This behavior is locked in
    # here; if argparse is added later, change this test.
    result = run_script("skills/whop-clip-ship/scripts/preflight.py", ["--help"])
    assert result.returncode == 2
    assert "ERROR" in result.stderr


# ---------------------------------------------------------------------------
# analyze_metrics.py — metrics-log.csv analysis
# ---------------------------------------------------------------------------

def test_analyze_metrics_help():
    result = run_script("skills/clip-performance-loop/scripts/analyze_metrics.py",
                        ["--help"])
    assert result.returncode == 0
    assert "csv_path" in result.stdout


def test_analyze_metrics_pure_functions():
    mod = load_script("skills/clip-performance-loop/scripts/analyze_metrics.py")
    assert mod.to_float("12,5") == 12.5
    assert mod.to_float("") is None
    assert mod.to_float("bukan-angka") is None
    assert mod.duration_bucket(20) == "<=30 dtk"
    assert mod.duration_bucket(45) == "31-47 dtk"
    assert mod.duration_bucket(70) == ">60 dtk"
    rows = [{"_retention": 40.0, "_completion": 60.0, "_views": 1000},
            {"_retention": 60.0, "_completion": 80.0, "_views": 3000}]
    stats = mod.group_stats(rows, lambda r: "semua")
    assert stats["semua"]["n"] == 2
    assert stats["semua"]["retention"] == 50.0
    assert stats["semua"]["views"] == 2000.0


def test_analyze_metrics_cli_synthetic_csv(tmp_path):
    mod = load_script("skills/clip-performance-loop/scripts/analyze_metrics.py")
    csv_path = tmp_path / "metrics-log.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=sorted(mod.REQUIRED_COLUMNS))
        w.writeheader()
        for i, (ret, comp) in enumerate([(40.0, 55.0), (60.0, 70.0), (50.0, 65.0)]):
            row = {c: "" for c in mod.REQUIRED_COLUMNS}
            row.update(clip_id=f"klip-{i}", platform="youtube",
                       posted_at="2026-12-04", post_time_wib="19:00",
                       hook="tanya", duration_s="36", layout="v3",
                       caption_preset="cross-post", views="1000",
                       avg_watch_s="20", retention_pct=str(ret),
                       completion_pct=str(comp), shares="5", saves="3",
                       follower_gain="2", qa_result="PASS")
            w.writerow(row)
    result = run_script("skills/clip-performance-loop/scripts/analyze_metrics.py",
                        [str(csv_path)])
    assert result.returncode == 0, result.stderr
    assert "Total baris: 3" in result.stdout


# ---------------------------------------------------------------------------
# qa_check.py — QA gate (pure checks only, no ffmpeg/video)
# ---------------------------------------------------------------------------

def test_qa_check_help():
    result = run_script("skills/clip-qa-gate/scripts/qa_check.py", ["--help"])
    assert result.returncode == 0
    assert "--ass" in result.stdout


def test_qa_check_container_synthetic_probe():
    mod = load_script("skills/clip-qa-gate/scripts/qa_check.py")
    checks, dur = mod.check_container(_ffprobe_1080x1920())
    by_name = {c.name: c.status for c in checks}
    assert dur == 36.0
    assert by_name["durasi"] == "PASS"
    assert by_name["resolusi"] == "PASS"
    assert by_name["codec_pixfmt"] == "PASS"
    assert by_name["audio_codec"] == "PASS"
    assert by_name["fps"] == "PASS"
    assert not any(s == "FAIL" for s in by_name.values())


def test_qa_check_container_wrong_resolution_fails():
    mod = load_script("skills/clip-qa-gate/scripts/qa_check.py")
    info = _ffprobe_1080x1920()
    info["streams"][0]["width"] = 1920
    info["streams"][0]["height"] = 1080
    checks, _dur = mod.check_container(info)
    by_name = {c.name: c.status for c in checks}
    assert by_name["resolusi"] == "FAIL"


def test_qa_check_ass_from_make_ass_output(tmp_path):
    """make_ass.py ASS output must pass qa_check safe-zone estimation."""
    make_ass = load_script("skills/clip-production/scripts/make_ass.py")
    qa = load_script("skills/clip-qa-gate/scripts/qa_check.py")
    ass_path = tmp_path / "clip.ass"
    ass_path.write_text(
        make_ass.build_ass(MOMENT, WORDS, "cross-post"), encoding="utf-8")
    check = qa.check_ass(str(ass_path), "cross-post")
    assert check.status != "FAIL", f"{check.name}: {check.detail}"


# ---------------------------------------------------------------------------
# transcribe_words.py — WAV decoding (no Whisper model)
# ---------------------------------------------------------------------------

def test_transcribe_words_help():
    result = run_script("skills/clip-production/scripts/transcribe_words.py",
                        ["--help"])
    assert result.returncode == 0
    assert "--input" in result.stdout


def test_transcribe_words_wav_to_numpy(tmp_path):
    mod = load_script("skills/clip-production/scripts/transcribe_words.py")
    wav_path = tmp_path / "nada.wav"
    samples = (np.sin(np.linspace(0, 40 * np.pi, 16000)) * 16000).astype(np.int16)
    with wave.open(str(wav_path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(16000)
        w.writeframes(samples.tobytes())
    arr = mod.wav_to_numpy(str(wav_path))
    assert arr.dtype == np.float32
    assert len(arr) == 16000
    assert float(np.max(np.abs(arr))) <= 1.0
    # Missing file -> FileNotFoundError from the wave module.
    with pytest.raises(FileNotFoundError):
        mod.wav_to_numpy(str(tmp_path / "tidak-ada.wav"))
    # Wrong format (stereo) -> explicit ValueError from the script.
    stereo = tmp_path / "stereo.wav"
    with wave.open(str(stereo), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(16000)
        w.writeframes(samples.tobytes())
    with pytest.raises(ValueError):
        mod.wav_to_numpy(str(stereo))


@pytest.mark.skip(reason="Needs the faster-whisper model (~500 MB download, network) "
                         "and real audio — e2e transcription testing belongs to Phase 3, "
                         "not this test framework.")
def test_transcribe_words_end_to_end():
    pass


# ---------------------------------------------------------------------------
# sync_words.py — word timing sync (no model/TTS)
# ---------------------------------------------------------------------------

def test_sync_words_help():
    result = run_script("skills/remotion-shorts/scripts/sync_words.py", ["--help"])
    assert result.returncode == 0
    assert "--audio" in result.stdout


def test_sync_words_pure_functions(tmp_path):
    mod = load_script("skills/remotion-shorts/scripts/sync_words.py")
    assert mod.norm("Halo!") == "halo"
    assert mod.norm("Fakta-1") == "fakta1"
    script = tmp_path / "naskah.txt"
    script.write_text("FAKTA 1\nHalo semua ini fakta pertama.\nFAKTA 2\nDan ini fakta kedua.\n",
                      encoding="utf-8")
    words = mod.read_script(str(script))
    assert words[0] == ("Halo", 0)
    assert words[-1][1] == 1  # last word belongs to fact 2
    # align: matched words get Whisper timing, missing ones are interpolated.
    script_words = [("halo", 0), ("semua", 0), ("dunia", 0)]
    heard = [{"word": "halo", "start": 0.1, "end": 0.4},
             {"word": "semua", "start": 0.4, "end": 0.9}]
    timed = mod.align(script_words, heard)
    assert timed[0]["start"] == 0.1 and timed[1]["end"] == 0.9
    assert timed[2]["start"] is not None and timed[2]["end"] is not None
    assert timed[2]["start"] >= timed[1]["end"]  # interpolated after neighbor


@pytest.mark.skip(reason="Needs the faster-whisper model + real TTS audio "
                         "(model download, network) — sync_words testing on real "
                         "audio belongs to Phase 3 (UPGRADE-PLAN G11).")
def test_sync_words_end_to_end():
    pass
