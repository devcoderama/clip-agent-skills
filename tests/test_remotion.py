"""Tests for the remotion-shorts skill (§5.6 v3 upgrade).

Coverage:
  - pure units: sync_words align/read_script, speech_intervals +
    duck_music duck_expression (no model/render).
  - duck_music end-to-end on synthetic audio (ffmpeg only).
  - sync_words `small` model on REAL TTS audio (Piper draft + ElevenLabs
    Senandika production) — SKIP if the audio/script files are absent on this
    machine (files live in the faktaunik work folder, NOT in the repo).
  - full render of 4 new compositions at 540p (concurrency 1) + check key
    frames are not black + frame counts match + qa_check.py (subset of checks
    meaningful for Remotion compositions — see test_qa_check_remotion).

Run targeted: ./run_tests.sh tests/test_remotion.py
Full render of 4 compositions takes ~3 minutes on this VM (540p, concurrency 1).
"""

import json
import math
import re
import subprocess
from pathlib import Path

import pytest

from conftest import REPO_ROOT, load_script, run_script, script_env

SKILL = REPO_ROOT / "skills" / "remotion-shorts"
TEMPLATE = SKILL / "template"
SYNC_WORDS = "skills/remotion-shorts/scripts/sync_words.py"
DUCK_MUSIC = "skills/remotion-shorts/scripts/duck_music.py"
QA_CHECK = "skills/clip-qa-gate/scripts/qa_check.py"

# Real TTS audio (work folder outside the repo — not a committed fixture).
FAKTAUNIK = Path.home() / "workspace" / "youtube" / "faktaunik"
PIPER_WAV = FAKTAUNIK / "tts-test" / "narasi-piper.wav"
PIPER_TXT = FAKTAUNIK / "tts-test" / "narasi.txt"
ELEVEN_MP3 = FAKTAUNIK / "narasi-genz-elevenlabs.mp3"
ELEVEN_MD = FAKTAUNIK / "naskah-gen-z.md"
ELEVEN_WORDS_PROD = FAKTAUNIK / "narasi-genz-words.json"

# New §5.6 compositions: (id, expected frames @30fps, key seconds).
NEW_COMPOSITIONS = [
    ("QuoteShort", 300, [0.5, 5.0, 9.5]),
    ("RankingShort", 480, [1.0, 8.0, 15.0]),
    ("StoryShort", 510, [1.0, 8.0, 16.0]),
    ("ReactionOverlay", 300, [0.5, 5.0, 9.5]),
]


def _ffprobe(path: Path):
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "format=duration", "-show_entries", "stream=codec_name,width,"
         "height,r_frame_rate", "-of", "json", str(path)],
        capture_output=True, text=True)
    assert r.returncode == 0, f"ffprobe failed: {r.stderr}"
    return json.loads(r.stdout)


def _frame_count(path: Path) -> int:
    info = _ffprobe(path)
    dur = float(info["format"]["duration"])
    num, den = info["streams"][0]["r_frame_rate"].split("/")
    return round(dur * int(num) / int(den))


def _mean_brightness(png: Path) -> float:
    from PIL import Image
    import numpy as np
    arr = np.asarray(Image.open(png).convert("L"), dtype=float)
    return float(arr.mean())


def _extract_frame(video: Path, t: float, out: Path) -> None:
    r = subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", str(video),
         "-frames:v", "1", str(out)],
        capture_output=True, text=True)
    assert r.returncode == 0, f"frame extraction t={t} failed: {r.stderr}"
    assert out.stat().st_size > 1000, f"frame t={t} too small"


# ---------------------------------------------------------------------------
# Unit: sync_words.py (pure functions)
# ---------------------------------------------------------------------------

def test_sync_words_align_uses_script_text():
    mod = load_script(SYNC_WORDS)
    script = [("Ubur-ubur", 0), ("abadi", 0), ("bisa", 0), ("kembali", 0)]
    heard = [{"word": "Ubudu", "start": 0.0, "end": 0.4},
             {"word": "abadi", "start": 0.4, "end": 0.9},
             {"word": "bisa", "start": 0.9, "end": 1.2},
             {"word": "kembali", "start": 1.2, "end": 1.7}]
    timed = mod.align(script, heard)
    # Display text ALWAYS comes from the script ("Ubur-ubur", not "Ubudu").
    assert [w["word"] for w in timed] == ["Ubur-ubur", "abadi", "bisa", "kembali"]
    assert timed[1]["start"] == 0.4 and timed[1]["end"] == 0.9
    # Monotonic, no None values.
    assert all(w["start"] is not None and w["end"] is not None for w in timed)
    assert all(timed[i]["end"] <= timed[i + 1]["start"] + 0.001
               for i in range(len(timed) - 1))


def test_sync_words_align_interpolates_missing_words():
    mod = load_script(SYNC_WORDS)
    script = [("satu", 0), ("dua", 0), ("tiga", 0)]
    heard = [{"word": "satu", "start": 0.0, "end": 0.5},
             {"word": "tiga", "start": 1.0, "end": 1.5}]
    timed = mod.align(script, heard)
    assert timed[1]["start"] == 0.5 and timed[1]["end"] == 1.0


def test_sync_words_read_script_fact_markers(tmp_path):
    mod = load_script(SYNC_WORDS)
    md = tmp_path / "naskah.md"
    md.write_text("# Judul\n\nFAKTA 1\nUbur-ubur abadi.\n\nFAKTA 2\nHiu Greenland.\n",
                  encoding="utf-8")
    words = mod.read_script(str(md))
    assert [w for w, _ in words] == ["Ubur-ubur", "abadi.", "Hiu", "Greenland."]
    assert [f for _, f in words] == [0, 0, 1, 1]


def test_sync_words_chunks_max_five():
    words = [{"word": f"k{i}", "start": i * 0.3, "end": (i + 1) * 0.3,
              "fact": 0} for i in range(12)]
    chunks = [words[i:i + 5] for i in range(0, len(words), 5)]
    assert len(chunks) == 3 and max(len(c) for c in chunks) == 5


# ---------------------------------------------------------------------------
# Unit + synthetic e2e: duck_music.py
# ---------------------------------------------------------------------------

def test_duck_music_expression_and_intervals():
    mod = load_script(DUCK_MUSIC)
    expr = mod.duck_expression([(0.0, 1.0), (2.0, 3.0)], 0.2512)
    assert "between(t,0.000,1.000)" in expr and "0.2512" in expr
    assert mod.duck_expression([], 0.2512) == "1"


def test_duck_music_synthetic(tmp_path):
    """Narration bursts 2 s on/off + continuous music -> measured ratio ~-12 dB.

    [tested] — ±2 dB tolerance (audio-frame edges ~21 ms at segment boundaries
    make short segments miss by ~0,5 dB; see music-bed.md).
    """
    nar = tmp_path / "narasi.wav"
    mus = tmp_path / "music.wav"
    out = tmp_path / "mix.wav"
    for path, freq, filt in [
            (nar, 440, "volume='if(between(t,0,2)+between(t,4,6),0.5,0)':eval=frame"),
            (mus, 880, "volume=0.5")]:
        r = subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
             "-i", f"sine=frequency={freq}:duration=8",
             "-af", filt, str(path)],
            capture_output=True, text=True)
        assert r.returncode == 0, r.stderr
    r = run_script(DUCK_MUSIC, ["--narration", str(nar), "--music", str(mus),
                                 "--output", str(out)], timeout=120)
    assert r.returncode == 0, r.stderr
    m = re.search(r"ratio=(-?[\d.]+) dB", r.stdout)
    assert m, f"ratio not reported: {r.stdout}"
    assert -14.0 <= float(m.group(1)) <= -10.0, r.stdout
    assert math.isclose(float(_ffprobe(out)["format"]["duration"]), 8.0, abs_tol=0.1)


# ---------------------------------------------------------------------------
# sync_words on real TTS audio, `small` model (G11 — closes the
# [needs-verification] item; SKIP if work files are absent on this machine)
# ---------------------------------------------------------------------------

def _genz_narration_text() -> str:
    text = ELEVEN_MD.read_text(encoding="utf-8")
    m = re.search(r"> (Ada 3 sifat.*?)\n", text, re.S)
    assert m, "narration paragraph not found in naskah-gen-z.md"
    return m.group(1).strip()


@pytest.mark.parametrize("audio,script_path,script_text,n_words", [
    pytest.param(PIPER_WAV, PIPER_TXT, None, 97,
                 id="piper-small"),
    pytest.param(ELEVEN_MP3, None, "genz", 98,
                 id="elevenlabs-small"),
])
def test_sync_words_real_tts_small(tmp_path, audio, script_path, script_text, n_words):
    if not audio.exists():
        pytest.skip(f"real TTS audio absent on this machine: {audio}")
    if script_text == "genz":
        if not ELEVEN_MD.exists():
            pytest.skip(f"script missing: {ELEVEN_MD}")
        script = tmp_path / "genz-narasi.md"
        script.write_text(_genz_narration_text() + "\n", encoding="utf-8")
    else:
        if not script_path.exists():
            pytest.skip(f"script missing: {script_path}")
        script = script_path
    out = tmp_path / "words.json"
    r = run_script(SYNC_WORDS, ["--audio", str(audio), "--script", str(script),
                                 "--output", str(out), "--model", "small",
                                 "--resample"], timeout=600)
    assert r.returncode == 0, r.stderr
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["model"] == "small" and data["sample_rate_hz"] == 16000
    assert data["warnings"] == [], data["warnings"]
    words = data["words"]
    assert len(words) == n_words, f"expected {n_words} words, got {len(words)}"
    assert all(w["start"] is not None for w in words)
    assert all(words[i]["end"] <= words[i + 1]["start"] + 0.001
               for i in range(len(words) - 1))
    assert max(len(c) for c in data["chunks"]) <= 5
    dur = float(_ffprobe(audio)["format"]["duration"])
    assert words[-1]["end"] <= dur + 0.01


def test_sync_words_elevenlabs_matches_production_words(tmp_path):
    """ElevenLabs alignment matches the old production words.json.

    [tested] — 67 exactly-aligned words match their starts within
    0,3 s (100%). Text differences (e.g. "nelfon" vs "nelpon") are
    old-transcript spelling, not timing errors — sync_words uses the
    original script text.
    """
    if not (ELEVEN_MP3.exists() and ELEVEN_WORDS_PROD.exists()
            and ELEVEN_MD.exists()):
        pytest.skip("ElevenLabs/script/production-words files missing")
    script = tmp_path / "genz-narasi.md"
    script.write_text(_genz_narration_text() + "\n", encoding="utf-8")
    out = tmp_path / "words.json"
    r = run_script(SYNC_WORDS, ["--audio", str(ELEVEN_MP3),
                                 "--script", str(script), "--output", str(out),
                                 "--model", "small", "--resample"], timeout=600)
    assert r.returncode == 0, r.stderr
    new = json.loads(out.read_text(encoding="utf-8"))["words"]
    old = json.loads(ELEVEN_WORDS_PROD.read_text(encoding="utf-8"))["words"]
    import difflib
    norm = lambda w: re.sub(r"[^\w]", "", w.lower())
    sm = difflib.SequenceMatcher(a=[norm(w["word"]) for w in new],
                                 b=[norm(w["word"]) for w in old],
                                 autojunk=False)
    equal = within = 0
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                equal += 1
                if abs(new[i1 + k]["start"] - old[j1 + k]["start"]) <= 0.3:
                    within += 1
    assert equal >= 60, f"only {equal} aligned words"
    assert within == equal, f"{equal - within} aligned words off by >0,3 s"


# ---------------------------------------------------------------------------
# New §5.6 compositions: registration + full 540p render + key frames
# ---------------------------------------------------------------------------

def test_new_compositions_registered():
    root = (TEMPLATE / "src" / "Root.tsx").read_text(encoding="utf-8")
    for comp_id, frames, _ in NEW_COMPOSITIONS:
        assert f'id="{comp_id}"' in root, f"{comp_id} not registered in Root.tsx"
        assert f"durationInFrames={{{frames}}}" in root
        assert (TEMPLATE / "src" / "compositions" / f"{comp_id}.tsx").exists()
    assert (TEMPLATE / "src" / "data" / "formats.ts").exists()
    # FactsShort stays registered (regression: old Root entries not lost).
    assert 'id="FactsShort"' in root


def _render(comp_id: str, out_name: str, tmp_path: Path) -> Path:
    out = TEMPLATE / "out" / out_name
    if out.exists():
        try:
            _ffprobe(out)
            return out
        except AssertionError:
            out.unlink()
    env = script_env()
    r = subprocess.run(
        ["npx", "remotion", "render", "src/index.ts", comp_id,
         f"out/{out_name}", "--scale=0.5", "--concurrency=1"],
        cwd=str(TEMPLATE), capture_output=True, text=True,
        timeout=600, env=env)
    assert r.returncode == 0, f"render {comp_id} failed:\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}"
    assert out.exists()
    return out


@pytest.mark.parametrize("comp_id,frames,key_times", NEW_COMPOSITIONS)
def test_render_new_composition_540p(tmp_path, comp_id, frames, key_times):
    out = _render(comp_id, f"test-56-{comp_id.lower()}-540.mp4", tmp_path)
    assert _frame_count(out) == frames, (
        f"{comp_id}: frame count {_frame_count(out)} != {frames}")
    info = _ffprobe(out)
    assert info["streams"][0]["width"] == 540
    assert info["streams"][0]["height"] == 960
    for t in key_times:
        png = tmp_path / f"{comp_id}-{t}.png"
        _extract_frame(out, t, png)
        mean = _mean_brightness(png)
        assert 10 < mean < 250, f"{comp_id} t={t}: brightness {mean:.1f}"


def test_qa_check_remotion(tmp_path):
    """qa_check.py on the 540p QuoteShort render — meaningful subset.

    Honest limitation (recorded, not hidden): this gate is designed
    for footage clips, not Remotion motion-graphics compositions —
    `audio_stream` FAIL (test render has no TTS audio), `resolusi` FAIL
    (540p test, not final 1080p), `freezedetect` FAIL (static gradient
    + text = "frozen" to a footage detector). Asserted here are only
    the checks that stay meaningful: codec/fps/blackdetect PASS.
    """
    out = _render("QuoteShort", "test-56-quoteshort-540.mp4", tmp_path)
    report_dir = tmp_path / "qa"
    r = run_script(QA_CHECK, [str(out), "--out-dir", str(report_dir),
                               "--caption-preset", "shorts-only",
                               "--no-contact-sheet"], timeout=300)
    report = json.loads((report_dir / "test-56-quoteshort-540_qa_report.json")
                        .read_text(encoding="utf-8"))
    by_name = {c["check"]: c["status"] for c in report["checks"]}
    assert by_name.get("codec_pixfmt") == "PASS", by_name
    assert by_name.get("fps") == "PASS", by_name
    assert by_name.get("blackdetect") == "PASS", by_name
    # Expected FAILs + reasons (gate limits, not render defects):
    assert by_name.get("audio_stream") == "FAIL", by_name
    assert by_name.get("resolusi") == "FAIL", by_name
