"""Test auto_punch.py — automatic punch-in on emphasis words.

Rules: no network, no model downloads. Word energy is measured from
synthetic WAV (numpy): "loud" words (amplitude 0.5) vs normal words
(0.05). Render test: synthetic 12 s video; punch-window frame
must be zoomed, outside the window identical to the source.
"""

import io
import json
import subprocess
import wave

import numpy as np
import pytest
from PIL import Image

from conftest import REPO_ROOT, load_script, run_script, write_json

SCRIPT = "skills/clip-production/scripts/auto_punch.py"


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


def make_video(path, dur=12.0):
    _ff(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
         f"testsrc=size=640x360:rate=30:duration={dur}",
         "-f", "lavfi", "-i", f"sine=frequency=440:duration={dur}",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
         "-shortest", str(path)], check=True)
    return path


def make_wav(path, loud=((4.0, 5.0),), dur=12.0, sr=16000):
    """Sine 440 Hz: amplitude 0.5 in the `loud` windows, 0.05 outside."""
    t = np.arange(int(dur * sr)) / sr
    amp = np.full_like(t, 0.05)
    for s, e in loud:
        amp[(t >= s) & (t < e)] = 0.5
    samples = (np.sin(2 * np.pi * 440 * t) * amp * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(samples.tobytes())
    return path


WORDS = [{"word": "ini ", "start": 0.0, "end": 0.5},
         {"word": "GILA ", "start": 4.0, "end": 4.6},
         {"word": "banget ", "start": 4.7, "end": 5.2},
         {"word": "lanjut ", "start": 6.0, "end": 6.5},
         {"word": "biasa ", "start": 10.0, "end": 10.5}]


# ---------------------------------------------------------------------------
# Pure functions
# ---------------------------------------------------------------------------

def test_word_energy_loud_vs_quiet(tmp_path):
    mod = load_script(SCRIPT)
    wav = make_wav(tmp_path / "a.wav")
    audio = mod.wav_to_numpy(str(wav))
    energies = mod.word_energy(audio, WORDS)
    # "GILA" (4.0-4.6, fully in the loud window) ~10x a quiet word;
    # "banget" (4.7-5.2) crosses the loud/quiet boundary -> ~7.8x.
    assert energies[1] > 9 * energies[0]
    assert energies[2] > 5 * energies[4]


def test_find_emphasis_keyword_and_energy(tmp_path):
    mod = load_script(SCRIPT)
    wav = make_wav(tmp_path / "a.wav")
    audio = mod.wav_to_numpy(str(wav))
    energies = mod.word_energy(audio, WORDS)
    emph = mod.find_emphasis(WORDS, energies)
    reasons = " ".join(w.lower() for _, w, _ in emph)
    assert "gila" in reasons  # keyword + high energy
    assert "banget" in reasons
    assert "biasa" not in reasons  # quiet + not a keyword


def test_select_punches_enforces_min_gap():
    mod = load_script(SCRIPT)
    cands = [(2.0, "high-energy", 0.9), (3.0, "high-energy", 0.8),
             (8.0, "keyword:gila", 0.7), (8.5, "high-energy", 0.6)]
    punches = mod.select_punches(cands, min_gap=5.0)
    assert punches == [2.0, 8.0]  # 3.0 and 8.5 dropped (gap <5 s)
    assert mod.select_punches(cands, min_gap=5.0, max_punches=1) == [2.0]


def test_auto_punch_help():
    result = run_script(SCRIPT, ["--help"])
    assert result.returncode == 0
    assert "--words" in result.stdout and "--out" in result.stdout


# ---------------------------------------------------------------------------
# Synthetic render
# ---------------------------------------------------------------------------

def test_auto_punch_synthetic(tmp_path):
    src = make_video(tmp_path / "src.mp4")
    wav = make_wav(tmp_path / "a.wav")
    words_p = write_json(tmp_path, "words.json",
                         {"segments": [{"words": WORDS}]})
    out = tmp_path / "punch.mp4"
    report = tmp_path / "punch.json"
    result = run_script(SCRIPT, ["--input", str(src), "--words",
                                 str(words_p), "--audio", str(wav),
                                 "--out", str(out),
                                 "--report-out", str(report)])
    assert result.returncode == 0, result.stderr
    data = json.loads(report.read_text(encoding="utf-8"))
    assert len(data["punches"]) >= 1
    # Punch gaps >= 5 s (max 1 style per +-5 s).
    for a, b in zip(data["punches"], data["punches"][1:]):
        assert b - a >= 5.0
    assert data["duration_out"] == pytest.approx(12.0, abs=0.15)
    # Punch-window frame zoomed (big difference vs source); outside the
    # window nearly identical (small difference = re-encode noise).
    t_punch = data["punches"][0] + 0.25
    mad_punch = float(np.mean(np.abs(_frame_gray(out, t_punch) -
                                     _frame_gray(src, t_punch))))
    mad_plain = float(np.mean(np.abs(_frame_gray(out, 1.0) -
                                     _frame_gray(src, 1.0))))
    assert mad_punch > 5.0, f"MAD punch {mad_punch}"
    assert mad_plain < 3.0, f"MAD outside punch {mad_plain}"
    assert mad_punch > 3 * mad_plain


def test_auto_punch_no_emphasis_copies(tmp_path):
    src = make_video(tmp_path / "src.mp4")
    words = [{"word": "tenang ", "start": 1.0, "end": 1.5},
             {"word": "saja ", "start": 2.0, "end": 2.5}]
    wav = make_wav(tmp_path / "a.wav", loud=())
    words_p = write_json(tmp_path, "words.json",
                         {"segments": [{"words": words}]})
    out = tmp_path / "plain.mp4"
    result = run_script(SCRIPT, ["--input", str(src), "--words",
                                 str(words_p), "--audio", str(wav),
                                 "--out", str(out)])
    assert result.returncode == 0, result.stderr
    assert _dur(out) == pytest.approx(12.0, abs=0.15)
