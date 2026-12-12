"""Test hook_reorder.py + make_ass.py default-preset contract (D6).

Rules: no network, no model downloads. Render tests use short
synthetic video (color/testsrc + sine). Real-clip test (B1 Speed GTA 6)
is SKIPPED if the local file is absent — not faked.
"""

import json
import subprocess

import numpy as np
import pytest
from PIL import Image

from conftest import REPO_ROOT, load_script, run_script, write_json

HOOK = "skills/clip-production/scripts/hook_reorder.py"
MAKE_ASS = "skills/clip-production/scripts/make_ass.py"
REPO = REPO_ROOT

WORDS = [
    {"word": "Halo ", "start": 0.0, "end": 0.4},
    {"word": "semua ", "start": 0.4, "end": 0.9},
    {"word": "ini ", "start": 0.9, "end": 1.2},
    {"word": "momen ", "start": 1.2, "end": 1.7},
    {"word": "terbaik.", "start": 1.7, "end": 2.3},
]
MOMENT = {"start": 0.0, "end": 5.0, "score": 8, "alasan": "uji",
          "hook": "HOOK UJI", "layout": "v3", "risiko_hak_cipta": "rendah"}
MOMENTS = {"video_id": "uji123", "video_title": "Video Uji",
           "generated_at": "2026-12-04", "moments": [MOMENT]}

B1 = REPO_ROOT.parent / "youtube" / "media-reactor" / "speed-clip-source.mp4"


def _ff(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def _dur(path):
    out = _ff(["ffprobe", "-v", "error", "-show_entries",
               "format=duration", "-of", "csv=p=0", str(path)], check=True)
    return float(out.stdout.strip())


def _av_durs(path):
    out = _ff(["ffprobe", "-v", "error", "-show_entries",
               "stream=codec_type,duration", "-of", "json", str(path)],
              check=True)
    info = json.loads(out.stdout)
    return {s["codec_type"]: float(s["duration"])
            for s in info["streams"] if s.get("duration")}


def _frame_rgb(path, t):
    proc = subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", str(path),
         "-vframes", "1", "-f", "image2pipe", "-vcodec", "png", "-"],
        capture_output=True, check=True)
    import io
    return np.asarray(Image.open(io.BytesIO(proc.stdout)).convert("RGB"),
                      dtype=np.float64)


def make_color_video(path, segments=((0, 4, "red"), (4, 8, "green"),
                                     (8, 12, "blue"))):
    """12 s video: each segment a solid color + 440 Hz sine (audio)."""
    import os
    import tempfile
    parts = []
    with tempfile.TemporaryDirectory() as tmp:
        for i, (s, e, color) in enumerate(segments):
            part = os.path.join(tmp, f"seg{i}.mp4")
            _ff(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
                 f"color=c={color}:size=640x360:rate=30:duration={e - s}",
                 "-f", "lavfi", "-i",
                 f"sine=frequency=440:duration={e - s}",
                 "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
                 part], check=True)
            parts.append(part)
        concat = os.path.join(tmp, "concat.txt")
        with open(concat, "w", encoding="utf-8") as f:
            for p in parts:
                f.write(f"file '{p}'\n")
        _ff(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
             "-i", concat, "-c", "copy", str(path)], check=True)
    return path


# ---------------------------------------------------------------------------
# Pure functions
# ---------------------------------------------------------------------------

def test_auto_hook_window_picks_densest():
    mod = load_script(HOOK)
    words = [{"word": "a ", "start": t, "end": t + 0.3}
             for t in [0.0, 0.5, 8.0, 8.4, 8.8, 9.2, 9.6]]
    win = mod.auto_hook_window(words)
    assert win is not None
    assert win[0] == pytest.approx(8.0)
    assert win[1] == pytest.approx(11.0)
    assert mod.auto_hook_window([]) is None


def test_decide_reorder_rules():
    mod = load_script(HOOK)
    need, _ = mod.decide_reorder(MOMENT, 8.0, 11.0)
    assert need is True  # hook in the middle -> reorder
    need, _ = mod.decide_reorder(MOMENT, 1.0, 4.0)
    assert need is False  # hook already at 0-3 s
    need, _ = mod.decide_reorder({"score": 9, "hook_score": 5}, 8.0, 11.0)
    assert need is False  # hook score < opening score -> no reorder
    need, _ = mod.decide_reorder({"score": 5, "hook_score": 9}, 8.0, 11.0)
    assert need is True


def test_plan_segments_order():
    mod = load_script(HOOK)
    segs = mod.plan_segments(12.0, 8.0, 11.0)
    assert segs == [(8.0, 11.0), (0.0, 8.0), (11.0, 12.0)]
    assert mod.plan_segments(12.0, 0.0, 3.0) == [(0.0, 12.0)]
    assert mod.plan_segments(5.0, 4.0, 5.0) == [(4.0, 5.0), (0.0, 4.0)]


def test_hook_reorder_help():
    result = run_script(HOOK, ["--help"])
    assert result.returncode == 0
    assert "--hook-start" in result.stdout and "--out" in result.stdout


# ---------------------------------------------------------------------------
# Synthetic render: segment order + duration + A/V sync
# ---------------------------------------------------------------------------

def test_hook_reorder_synthetic(tmp_path):
    mod = load_script(HOOK)
    src = make_color_video(tmp_path / "src.mp4")
    assert _dur(src) == pytest.approx(12.0, abs=0.1)
    out = tmp_path / "hook.mp4"
    plan = tmp_path / "plan.json"
    result = run_script(HOOK, ["--input", str(src), "--hook-start", "8",
                               "--hook-end", "11", "--out", str(out),
                               "--plan-out", str(plan)])
    assert result.returncode == 0, result.stderr
    assert _dur(out) == pytest.approx(12.0, abs=0.15)
    durs = _av_durs(out)
    assert abs(durs["video"] - durs["audio"]) <= 1 / 30.0 + 0.01
    data = json.loads(plan.read_text(encoding="utf-8"))
    assert data["reorder"] is True
    # Source duration from ffprobe = 12.023 (not exactly 12.0 — AAC
    # priming); compare segments with tolerance.
    got = data["segments"]
    assert len(got) == 3
    for (gs, ge), (es, ee) in zip(got, [(8.0, 11.0), (0.0, 8.0), (11.0, 12.0)]):
        assert gs == pytest.approx(es, abs=0.05)
        assert ge == pytest.approx(ee, abs=0.05)
    # Frame t=1 must be BLUE (hook segment 8-11 s now at the front).
    frame = _frame_rgb(out, 1.0)
    mean = frame.mean(axis=(0, 1))
    assert mean[2] > mean[0] and mean[2] > mean[1], f"mean RGB {mean}"
    # Frame t=5 must be RED (opening segment 0-4 s now at position 3-7).
    frame = _frame_rgb(out, 5.0)
    mean = frame.mean(axis=(0, 1))
    assert mean[0] > mean[1] and mean[0] > mean[2], f"mean RGB {mean}"


def test_hook_reorder_no_reorder_when_hook_first(tmp_path):
    src = make_color_video(tmp_path / "src.mp4")
    out = tmp_path / "hook.mp4"
    result = run_script(HOOK, ["--input", str(src), "--hook-start", "0.5",
                               "--hook-end", "3.5", "--out", str(out)])
    assert result.returncode == 0, result.stderr
    assert _dur(out) == pytest.approx(12.0, abs=0.15)


def test_hook_reorder_ass_out(tmp_path):
    src = make_color_video(tmp_path / "src.mp4")
    ass = tmp_path / "hook.ass"
    result = run_script(HOOK, ["--input", str(src), "--hook-start", "8",
                               "--hook-end", "11", "--out",
                               str(tmp_path / "hook.mp4"),
                               "--hook-text", "HOOK NYATA BANGET",
                               "--ass-out", str(ass)])
    assert result.returncode == 0, result.stderr
    text = ass.read_text(encoding="utf-8")
    assert "HOOK NYATA BANGET" in text
    assert "0:00:00.00,0:00:03.00,Hook" in text
    assert "PlayResX: 1080" in text


# ---------------------------------------------------------------------------
# make_ass.py default-preset contract (D6) — recorded here because
# test_scripts_smoke.py is outside this §5.2 agent's scope.
# ---------------------------------------------------------------------------

def test_make_ass_default_is_cross_post():
    mod = load_script(MAKE_ASS)
    assert mod.DEFAULT_PRESET == "cross-post"
    assert mod.resolve_preset(None, "auto") == "cross-post"
    assert mod.resolve_preset(None, "shorts") == "shorts-only"
    assert mod.resolve_preset(None, "tiktok") == "cross-post"
    assert mod.resolve_preset(None, "reels") == "cross-post"
    # Explicit --preset wins over --platform.
    assert mod.resolve_preset("shorts-only", "tiktok") == "shorts-only"
    assert mod.resolve_preset("cross-post", "shorts") == "cross-post"
    with pytest.raises(ValueError):
        mod.resolve_preset(None, "nonexistent")


def test_hook_style_inside_safe_zone():
    """Hook style must be inside the top safe zone (y>=288 cross-post).

    Regression: old MarginV=200 put text at y213-283 (measured on the
    real B1 clip) — above the safe zone. MarginV=300 -> y~313-383.
    """
    mod = load_script(MAKE_ASS)
    ass = mod.build_ass(MOMENT, WORDS, "cross-post", hook_text="HOOK UJI")
    hook_line = [ln for ln in ass.splitlines()
                 if ln.startswith("Style: Hook")][0]
    fields = hook_line.split(",")
    marginv = int(fields[-2])  # Style: ...,Alignment,MarginL,MarginR,MarginV,Encoding
    assert marginv >= 288, f"Hook MarginV {marginv} < 288 (top safe zone)"
    assert ",8," in hook_line  # Alignment 8 = top-center


def test_make_ass_cli_default_and_platform(tmp_path):
    words_p = write_json(tmp_path, "words.json",
                         {"segments": [{"words": WORDS}]})
    moments_p = write_json(tmp_path, "moments.json", MOMENTS)
    out = tmp_path / "default.ass"
    result = run_script(MAKE_ASS, ["--words", str(words_p), "--moments",
                                   str(moments_p), "--out", str(out)])
    assert result.returncode == 0, result.stderr
    assert "preset=cross-post" in result.stderr
    assert "40,40,672" in out.read_text(encoding="utf-8")
    out2 = tmp_path / "shorts.ass"
    result = run_script(MAKE_ASS, ["--words", str(words_p), "--moments",
                                   str(moments_p), "--platform", "shorts",
                                   "--out", str(out2)])
    assert result.returncode == 0, result.stderr
    assert "40,40,360" in out2.read_text(encoding="utf-8")


# ---------------------------------------------------------------------------
# Real B1 clip (local only, not committed) — hook reorder + hook-text
# position. SKIPPED if the file is absent.
# ---------------------------------------------------------------------------

@pytest.mark.skipif(not B1.exists(), reason="local B1 not present on this VM")
def test_hook_reorder_real_b1(tmp_path):
    src = tmp_path / "b1_12s.mp4"
    _ff(["ffmpeg", "-y", "-v", "error", "-ss", "0", "-t", "12", "-i",
         str(B1), "-c:v", "libx264", "-preset", "fast", "-pix_fmt",
         "yuv420p", "-c:a", "aac", str(src)], check=True)
    out = tmp_path / "b1_hook.mp4"
    result = run_script(HOOK, ["--input", str(src), "--hook-start", "8",
                               "--hook-end", "11", "--out", str(out)])
    assert result.returncode == 0, result.stderr
    assert _dur(out) == pytest.approx(12.0, abs=0.2)
    durs = _av_durs(out)
    assert abs(durs["video"] - durs["audio"]) <= 1 / 30.0 + 0.01
