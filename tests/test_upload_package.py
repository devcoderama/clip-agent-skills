"""Test upload_package.py + loop_ending.py.

Rules: no network, no model downloads. The package is tested on
synthetic video; loop ending tested for duration + last-vs-first
frame pixel distance (MAD) + no black frame at the join.
"""

import io
import json
import subprocess

import numpy as np
import pytest
from PIL import Image

from conftest import REPO_ROOT, load_script, run_script, write_json

UPLOAD = "skills/clip-production/scripts/upload_package.py"
LOOP = "skills/clip-production/scripts/loop_ending.py"

MOMENT = {"start": 0.0, "end": 12.0, "score": 8, "alasan": "uji",
          "hook": "HOOK UJI", "layout": "v3", "risiko_hak_cipta": "rendah"}
MOMENTS = {"video_id": "uji123", "video_title": "Video Uji",
           "generated_at": "2026-12-04", "moments": [MOMENT]}


def _ff(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def _dur(path):
    out = _ff(["ffprobe", "-v", "error", "-show_entries",
               "format=duration", "-of", "csv=p=0", str(path)], check=True)
    return float(out.stdout.strip())


def _frame_gray(path, t):
    proc = subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", str(path),
         "-vframes", "1", "-f", "image2pipe", "-vcodec", "png", "-"],
        capture_output=True, check=True)
    return np.asarray(Image.open(io.BytesIO(proc.stdout)).convert("L"),
                      dtype=np.float64)


def make_video(path, dur=12.0, size="640x360"):
    _ff(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
         f"testsrc=size={size}:rate=30:duration={dur}",
         "-f", "lavfi", "-i", f"sine=frequency=440:duration={dur}",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
         "-shortest", str(path)], check=True)
    return path


# ---------------------------------------------------------------------------
# upload_package.py — pure functions
# ---------------------------------------------------------------------------

def test_build_metadata_schema():
    mod = load_script(UPLOAD)
    meta = mod.build_metadata("klip-01", MOMENT, 36.7,
                              ["youtube", "tiktok", "instagram"],
                              hashtags=["#a", "#b"])
    assert meta["clip_id"] == "klip-01"
    assert meta["duration_sec"] == 36.7
    assert len(meta["platforms"]["youtube"]["title"]) <= 100
    assert meta["platforms"]["instagram"]["share_to_facebook"] is False
    assert meta["platforms"]["tiktok"]["hashtags"] == ["#a", "#b"]
    assert meta["platforms"]["youtube"]["schedule_wib"] == "19:00"


def test_build_checklist_items():
    mod = load_script(UPLOAD)
    text = mod.build_checklist()
    assert "qa_check.py" in text
    assert "Share to Facebook" in text
    assert text.count("- [ ]") == len(mod.CHECKLIST_ITEMS)


def test_candidate_times_include_emphasis():
    mod = load_script(UPLOAD)
    times = mod.candidate_times(12.0, [4.3])
    assert 4.3 in times and 3.0 in times and 6.0 in times and 9.0 in times


def test_frame_is_flat():
    mod = load_script(UPLOAD)
    assert mod.frame_is_flat(np.zeros((10, 10), dtype=np.uint8)) is True
    assert mod.frame_is_flat(np.full((10, 10), 128, dtype=np.uint8)) is True
    rng = np.random.default_rng(0)
    noisy = rng.integers(0, 255, size=(100, 100)).astype(np.uint8)
    assert mod.frame_is_flat(noisy) is False


def test_upload_package_help():
    result = run_script(UPLOAD, ["--help"])
    assert result.returncode == 0
    assert "--video" in result.stdout and "--out-dir" in result.stdout


# ---------------------------------------------------------------------------
# upload_package.py — complete package on synthetic video
# ---------------------------------------------------------------------------

def test_build_package_synthetic(tmp_path):
    mod = load_script(UPLOAD)
    video = make_video(tmp_path / "clip.mp4")
    out_dir = tmp_path / "upload_package" / "klip-01"
    summary = mod.build_package(str(video), str(out_dir), "klip-01",
                                MOMENT, 12.0,
                                emphasis_times=[4.3],
                                hashtags=["#a", "#b"])
    assert summary["files"] == ["video.mp4", "cover.jpg", "metadata.json",
                                "checklist.md"]
    assert (out_dir / "video.mp4").exists()
    assert (out_dir / "cover.jpg").exists()
    cover = np.asarray(Image.open(out_dir / "cover.jpg").convert("L"))
    assert float(cover.std()) > 10  # cover is not a flat frame
    meta = json.loads((out_dir / "metadata.json").read_text(encoding="utf-8"))
    assert meta["clip_id"] == "klip-01"
    assert meta["platforms"]["youtube"]["hashtags"] == ["#a", "#b"]
    checklist = (out_dir / "checklist.md").read_text(encoding="utf-8")
    assert "qa_check.py" in checklist
    assert summary["cover"]["time"] in (3.0, 4.3, 6.0, 9.0)


def test_upload_package_cli(tmp_path):
    video = make_video(tmp_path / "clip.mp4")
    moments_p = write_json(tmp_path, "moments.json", MOMENTS)
    out_dir = tmp_path / "pkg"
    result = run_script(UPLOAD, ["--video", str(video), "--moments",
                                 str(moments_p), "--clip-id", "klip-01",
                                 "--emphasis", "4.3", "--hashtags", "#a,#b",
                                 "--out-dir", str(out_dir)])
    assert result.returncode == 0, result.stderr
    assert (out_dir / "metadata.json").exists()
    assert (out_dir / "cover.jpg").exists()


# ---------------------------------------------------------------------------
# loop_ending.py — duration + artifacts
# ---------------------------------------------------------------------------

def test_loop_ending_help():
    result = run_script(LOOP, ["--help"])
    assert result.returncode == 0
    assert "--mode" in result.stdout and "--out" in result.stdout


def test_loop_crossfade_keeps_duration_and_closes_gap(tmp_path):
    src = make_video(tmp_path / "src.mp4", dur=10.0)
    looped = tmp_path / "loop.mp4"
    result = run_script(LOOP, ["--input", str(src), "--mode", "crossfade",
                               "--out", str(looped)])
    assert result.returncode == 0, result.stderr
    assert _dur(looped) == pytest.approx(10.0, abs=0.1)
    assert _dur(src) == pytest.approx(10.0, abs=0.1)

    def mad_first_last(path):
        first = _frame_gray(path, 0.1)
        last = _frame_gray(path, _dur(path) - 0.1)
        return float(np.mean(np.abs(first - last)))

    # Last-vs-first frame distance shrinks after the loop (end = end+start
    # blend); without the loop, testsrc 0 vs 10 s differ greatly.
    assert mad_first_last(looped) < mad_first_last(src)
    # No black frame at the join (normal join luma).
    mid = _frame_gray(looped, 9.6)
    assert float(mid.mean()) > 20


def test_loop_closing_line_adds_card(tmp_path):
    src = make_video(tmp_path / "src.mp4", dur=10.0)
    out = tmp_path / "card.mp4"
    result = run_script(LOOP, ["--input", str(src), "--mode",
                               "closing-line", "--text", "TONTON LAGI",
                               "--out", str(out)])
    assert result.returncode == 0, result.stderr
    assert _dur(out) == pytest.approx(11.5, abs=0.15)
    # Closing-card frame: black background (low luma) + white text.
    card = _frame_gray(out, 11.0)
    assert float(card.mean()) < 60
    assert float(card.max()) > 200  # white text present


def test_loop_too_short_fails(tmp_path):
    src = make_video(tmp_path / "src.mp4", dur=0.8)
    result = run_script(LOOP, ["--input", str(src), "--mode", "crossfade",
                               "--out", str(tmp_path / "loop.mp4")])
    assert result.returncode != 0
