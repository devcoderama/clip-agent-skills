"""Unit test skills/editing-advanced/scripts/pacing_report.py.

Data sintetis + satu video sintetis kecil (testsrc, bila ffmpeg ada).
Tanpa jaringan, tanpa unduh model, tanpa render Remotion.
"""

import json
import shutil
import subprocess

import pytest

from conftest import REPO_ROOT, load_script, run_script, write_json

SCRIPT = "skills/editing-advanced/scripts/pacing_report.py"

SHOTS_OK = [
    {"start": 0, "end": 2, "transition": "cut"},
    {"start": 2, "end": 4, "transition": "cut"},
    {"start": 4, "end": 6, "transition": "whip"},
    {"start": 6, "end": 8, "transition": "cut"},
    {"start": 8, "end": 10, "transition": "cut"},
]


@pytest.fixture(scope="module")
def mod():
    return load_script(SCRIPT)


def test_help():
    result = run_script(SCRIPT, ["--help"])
    assert result.returncode == 0
    assert "--shots" in result.stdout and "--video" in result.stdout


def test_clean_pacing_passes(mod):
    report = mod.analyze_shots(SHOTS_OK, 10)
    assert report["passed"] is True
    assert report["warnings"] == []
    assert report["num_shots"] == 5
    assert report["num_cuts"] == 4
    assert report["cuts_per_minute"] == 24.0
    assert report["longest_shot_sec"] == 2.0
    assert report["max_transitions_per_5s"] == 1


def test_long_static_shot_warns(mod):
    shots = [
        {"start": 0, "end": 2},
        {"start": 2, "end": 11},  # 9 dtk tanpa cut
        {"start": 11, "end": 13},
    ]
    report = mod.analyze_shots(shots, 13)
    codes = [w["code"] for w in report["warnings"]]
    assert "LONG_STATIC_SHOT" in codes
    assert "SPARSE_VISUAL_CHANGE" in codes
    assert report["longest_shot_sec"] == 9.0
    assert report["longest_gap_no_visual_change_sec"] == 9.0
    assert report["passed"] is False


def test_effect_transitions_warn_but_hard_cuts_do_not(mod):
    # 3 hard cut dalam 5 detik = BOLEH (potongan rapat pakai hard cut).
    hard = [{"start": i, "end": i + 2, "transition": "cut"} for i in range(0, 6, 2)]
    report = mod.analyze_shots(hard, 6)
    assert report["max_cuts_per_5s"] == 2  # cut di 2 dtk dan 4 dtk
    assert report["max_transitions_per_5s"] == 0
    assert report["passed"] is True
    # 2 transisi berefek (whip) dalam 5 detik = peringatan.
    fx = [
        {"start": 0, "end": 2, "transition": "cut"},
        {"start": 2, "end": 4, "transition": "whip"},
        {"start": 4, "end": 6, "transition": "whip"},
        {"start": 6, "end": 9, "transition": "cut"},
    ]
    report = mod.analyze_shots(fx, 9)
    assert report["max_transitions_per_5s"] == 2
    assert any(w["code"] == "TOO_MANY_TRANSITIONS" for w in report["warnings"])


def test_no_transition_info_means_no_transition_warning(mod):
    shots = [{"start": i, "end": i + 1} for i in range(6)]
    report = mod.analyze_shots(shots, 6)
    assert report["max_transitions_per_5s"] is None
    assert report["transition_info_present"] is False
    assert not any(w["code"] == "TOO_MANY_TRANSITIONS" for w in report["warnings"])


def test_shots_from_cuts(mod):
    shots = mod.shots_from_cuts([2.0, 4.0], 6.0)
    assert [(s["start"], s["end"]) for s in shots] == [(0, 2.0), (2.0, 4.0), (4.0, 6.0)]
    # Cut di luar durasi / duplikat diabaikan.
    assert len(mod.shots_from_cuts([0, 6, 3, 3], 6.0)) == 2


def test_max_transitions_in_window(mod):
    assert mod.max_transitions_in_window([1, 2, 3, 9, 10], 5.0) == 3
    assert mod.max_transitions_in_window([1, 9], 5.0) == 1
    assert mod.max_transitions_in_window([], 5.0) == 0


def test_invalid_inputs_raise(mod):
    with pytest.raises(ValueError):
        mod.analyze_shots([], 10)
    with pytest.raises(ValueError):
        mod.analyze_shots(SHOTS_OK, 0)


def test_cli_shots_json_and_fail_flag(tmp_path):
    path = write_json(tmp_path, "shots.json", {"shots": SHOTS_OK, "duration": 10})
    result = run_script(SCRIPT, ["--shots", str(path), "--fail-on-warning"])
    assert result.returncode == 0
    assert "LULUS" in result.stdout
    out = tmp_path / "pacing.json"
    result = run_script(SCRIPT, ["--shots", str(path), "--json", str(out)])
    assert result.returncode == 0
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["cuts_per_minute"] == 24.0
    assert data["passed"] is True


def test_cli_cuts_json_warns_and_exits_1(tmp_path):
    path = write_json(tmp_path, "cuts.json", {"cuts": [2, 11], "duration": 13})
    result = run_script(SCRIPT, ["--cuts", str(path), "--fail-on-warning"])
    assert result.returncode == 1
    assert "LONG_STATIC_SHOT" in result.stdout


def test_cli_plain_cut_list_needs_duration(tmp_path):
    path = write_json(tmp_path, "cuts.json", [2, 4])
    result = run_script(SCRIPT, ["--cuts", str(path)])
    assert result.returncode == 2  # durasi wajib
    result = run_script(SCRIPT, ["--cuts", str(path), "--duration", "6"])
    assert result.returncode == 0
    assert "3 shot" in result.stdout


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="ffmpeg tidak ada")
def test_cli_video_mode_detects_hard_cut(tmp_path):
    """Video sintetis 6 dtk: 3 dtk testsrc + 3 dtk merah polos.

    Scene detection harus menemukan cut di ~3 dtk dan melaporkan shot
    terpanjang ~3 dtk (bukan 6 dtk). Resolusi kecil (320x180) — hemat RAM.
    """
    video = tmp_path / "cut.mp4"
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "lavfi", "-i", "testsrc=duration=3:size=320x180:rate=30",
        "-f", "lavfi", "-i", "color=c=red:duration=3:size=320x180:rate=30",
        "-filter_complex", "[0:v][1:v]concat=n=2:v=1:a=0[v]",
        "-map", "[v]", "-c:v", "libx264", "-pix_fmt", "yuv420p",
        str(video),
    ]
    subprocess.run(cmd, check=True, timeout=120)
    result = run_script(SCRIPT, ["--video", str(video)], timeout=180)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "2 shot" in result.stdout
    assert "terpanjang 3.0 dtk" in result.stdout
