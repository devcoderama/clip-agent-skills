"""Test remove_deadair.py — potong jeda + filler, A/V sync <=1 frame.

Aturan: tanpa jaringan, tanpa unduh model. Audio uji: sine 440 Hz
dengan jendela hening (volume envelope) — silencedetect harus
menemukannya, lalu potongan harus mempersingkat durasi tanpa
menggeser audio vs video.
"""

import json
import subprocess

import pytest

from conftest import REPO_ROOT, load_script, run_script, write_json

SCRIPT = "skills/clip-production/scripts/remove_deadair.py"
FRAME_TOL = 1 / 30.0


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


def make_gap_video(path, dur=10.0, gaps=((3.0, 5.0),), fps=30):
    """testsrc + sine; `gaps` = jendela hening (volume=0)."""
    cond = "+".join(f"between(t,{s},{e})" for s, e in gaps)
    expr = f"if({cond},0,1)" if gaps else "1"
    _ff(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
         f"testsrc=size=640x360:rate={fps}:duration={dur}",
         "-f", "lavfi", "-i", f"sine=frequency=440:duration={dur}",
         "-af", f"volume='{expr}':eval=frame",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
         "-shortest", str(path)], check=True)
    return path


# ---------------------------------------------------------------------------
# Fungsi murni
# ---------------------------------------------------------------------------

def test_detect_silences_finds_gap(tmp_path):
    mod = load_script(SCRIPT)
    src = make_gap_video(tmp_path / "gap.mp4")
    sil = mod.detect_silences(str(src))
    assert len(sil) == 1, sil
    assert sil[0][0] == pytest.approx(3.0, abs=0.1)
    assert sil[0][1] == pytest.approx(5.0, abs=0.1)


def test_filler_ranges():
    mod = load_script(SCRIPT)
    words = [{"word": "eee ", "start": 1.0, "end": 1.4},
             {"word": "halo ", "start": 1.5, "end": 1.9},
             {"word": "anu.", "start": 2.0, "end": 2.3},
             {"word": "UM ", "start": 3.0, "end": 3.2}]
    ranges = mod.filler_ranges(words)
    assert len(ranges) == 3  # eee, anu, UM (case-insensitive)
    assert ranges[0] == pytest.approx((0.95, 1.48))


def test_plan_cuts_keeps_dramatic_pause():
    mod = load_script(SCRIPT)
    cuts, kept = mod.plan_cuts(10.0, [(3.0, 5.0)], [], [])
    assert cuts == [(3.0, 5.0)]
    assert kept == [(0.0, 3.0), (5.0, 10.0)]
    # Jeda dramatis di --keep -> tidak dipotong.
    cuts, kept = mod.plan_cuts(10.0, [(3.0, 5.0)], [], [(3.0, 5.0)])
    assert cuts == [] and kept == [(0.0, 10.0)]
    # Filler di dalam keep juga dipertahankan.
    cuts, kept = mod.plan_cuts(10.0, [], [(4.0, 4.5)], [(3.0, 5.0)])
    assert cuts == []


def test_plan_cuts_drops_micro_segments():
    mod = load_script(SCRIPT)
    # Cut 0,05-9,95 menyisakan kept 0,05 + 0,05 dtk (keduanya <0,15)
    # -> cut dibatalkan, klip utuh.
    cuts, kept = mod.plan_cuts(10.0, [(0.05, 9.95)], [], [])
    assert cuts == [] and kept == [(0.0, 10.0)]
    # Cut normal tetap jalan bila kept di kedua sisi cukup panjang.
    cuts, kept = mod.plan_cuts(10.0, [(4.0, 5.0)], [], [])
    assert cuts == [(4.0, 5.0)] and kept == [(0.0, 4.0), (5.0, 10.0)]


def test_build_filter_single_and_chain():
    mod = load_script(SCRIPT)
    filt, v, a, per_join = mod.build_filter([(0.0, 10.0)])
    assert "xfade" not in filt and v == "[t0]"
    assert per_join == 0.0
    filt, v, a, per_join = mod.build_filter([(0.0, 3.0), (5.0, 10.0)],
                                            fps=30.0)
    assert "xfade=transition=fade:duration=0.020" in filt
    assert "acrossfade=d=0.053" in filt  # 0,02 + 1 frame @30fps
    assert "offset=2.947" in filt  # 3,0 - 0,02 - 1/30 (margin 1 frame)
    assert per_join == pytest.approx(0.02 + 1 / 30.0)


def test_remove_deadair_help():
    result = run_script(SCRIPT, ["--help"])
    assert result.returncode == 0
    assert "--input" in result.stdout and "--out" in result.stdout


# ---------------------------------------------------------------------------
# Render sintetis: durasi + A/V sync
# ---------------------------------------------------------------------------

def test_remove_deadair_synthetic(tmp_path):
    src = make_gap_video(tmp_path / "gap.mp4")
    out = tmp_path / "tight.mp4"
    report = tmp_path / "report.json"
    result = run_script(SCRIPT, ["--input", str(src), "--out", str(out),
                                 "--report-out", str(report)])
    assert result.returncode == 0, result.stderr
    data = json.loads(report.read_text(encoding="utf-8"))
    assert len(data["cuts"]) == 1
    assert data["cuts"][0][0] == pytest.approx(3.0, abs=0.15)
    assert data["cuts"][0][1] == pytest.approx(5.0, abs=0.15)
    # Harapan: 10 - 2,0 (cut) - 0,053 (xfade 0,02 + 1 frame @30fps).
    assert data["duration_out"] == pytest.approx(
        data["duration_expected"], abs=0.1)
    assert data["duration_expected"] == pytest.approx(7.947, abs=0.05)
    assert data["av_sync_ok"] is True
    assert data["av_diff_sec"] <= FRAME_TOL
    durs = _av_durs(out)
    assert abs(durs["video"] - durs["audio"]) <= FRAME_TOL


def test_remove_deadair_60fps_short_first_segment(tmp_path):
    """Regresi bug B1 4 Des 2026: segmen pertama pendek (0,918 dtk)
    @60fps + rantai xfade tanpa margin 1 frame -> video 7,03 dtk vs
    audio 10,09 dtk (xfade membuang input pertama). Dengan margin,
    A/V sync harus <=1 frame."""
    src = make_gap_video(tmp_path / "gap60.mp4", fps=60,
                         gaps=((0.918, 2.184), (4.377, 4.981)))
    out = tmp_path / "tight60.mp4"
    report = tmp_path / "report60.json"
    result = run_script(SCRIPT, ["--input", str(src), "--out", str(out),
                                 "--report-out", str(report)])
    assert result.returncode == 0, result.stderr
    data = json.loads(report.read_text(encoding="utf-8"))
    assert data["av_sync_ok"] is True, data
    assert data["av_diff_sec"] <= FRAME_TOL
    assert data["duration_out"] == pytest.approx(
        data["duration_expected"], abs=0.1)


def test_remove_deadair_keeps_dramatic_pause(tmp_path):
    src = make_gap_video(tmp_path / "gap.mp4")
    out = tmp_path / "kept.mp4"
    result = run_script(SCRIPT, ["--input", str(src), "--out", str(out),
                                 "--keep", "3.0:5.0"])
    assert result.returncode == 0, result.stderr
    assert _dur(out) == pytest.approx(10.0, abs=0.15)


def test_remove_deadair_filler_from_words(tmp_path):
    mod = load_script(SCRIPT)
    src = make_gap_video(tmp_path / "gap.mp4", gaps=())
    words = [{"word": "eee ", "start": 4.0, "end": 4.6},
             {"word": "lanjut ", "start": 4.7, "end": 5.2}]
    words_p = write_json(tmp_path, "words.json",
                         {"segments": [{"words": words}]})
    out = tmp_path / "nofiller.mp4"
    report = tmp_path / "report.json"
    result = run_script(SCRIPT, ["--input", str(src), "--out", str(out),
                                 "--words", str(words_p),
                                 "--report-out", str(report)])
    assert result.returncode == 0, result.stderr
    data = json.loads(report.read_text(encoding="utf-8"))
    assert len(data["cuts"]) == 1  # filler 3.95-4.68
    assert data["av_sync_ok"] is True
    assert _dur(out) == pytest.approx(10.0 - 0.73 - 0.02, abs=0.2)
