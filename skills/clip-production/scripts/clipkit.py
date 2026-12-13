#!/usr/bin/env python3
"""clipkit.py — one-command clip-production pipeline orchestrator (v3, G1).

One command turns one moment (or a batch of moments from
``moments.json``) into a final vertical clip + upload package, without
manual intervention:

    fetch -> window -> transcribe -> dead-air/filler -> hook reorder
    -> auto-punch -> reframe (parameter) -> caption -> render
    -> loop (optional) -> loudnorm -> qa_check -> upload package

Inherited rules (do not break — see SKILL.md §6 / perangkap.md):
  - ffmpeg CANNOT open Google Video URLs — always download first (yt-dlp).
  - Subtitles shift with output-seeking + ass filter: pre-trim the source to
    a clean file first, render WITHOUT seeking, ASS is 0-based.
  - Whisper: "small" model = timing reference ("base" off by ~4.5 s);
    PyAV is broken — transcribe_words.py uses numpy via `wave`, not a path.
  - Render DETACHED if slow (nohup); NEVER `pkill -f <pattern>` if the
    pattern is in your own command line. Render concurrency = 1
    (tight RAM); do not render + run Whisper at the same time.
  - Default caption preset = cross-post (make_ass <-> qa_check matched);
    --platform picks the preset automatically (D6): shorts -> shorts-only,
    tiktok/reels/auto -> cross-post; explicit --preset wins.

Two things clipkit DELIBERATELY does differently from the text order above:
  1. Transcription repeats if the timeline changes. Dead-air and hook reorder
     shift time; words from the first transcription no longer align.
     If neither changes the timeline, transcription runs only
     once. Punch + caption ALWAYS use words aligned to the
     final timeline (second transcription if any).
  2. Reframe does NOT render. `reframe.py` renders a full vertical video
     and `render_clip.sh` also renders the layout — running both means
     a double layout. clipkit only computes reframe parameters
     (face-crop / crop-x / top-bot crop from YuNet tracking via
     `reframe.py` functions), then `render_clip.sh` applies the layout ONCE.

Resume: `--resume` skips finished steps IF their outputs
exist + are valid (video: ffprobe duration > 0; JSON: parseable; ASS:
contains [Script Info]). Each step's status is recorded in
`<clip-dir>/state.json`. Without `--resume`, all steps rerun.

Logs: each step writes stdout/stderr to `<clip-dir>/logs/<step>.log`
and one summary line to `<clip-dir>/clipkit.log` + stdout. nohup-safe:
`nohup ./clipkit.py ... > run.log 2>&1 &` — no interactive input.

Configuration: `--config config.yaml` (see `config.schema.yaml` for the
schema + error messages; `config.example.yaml` for example values). Without
`--config`, built-in defaults are used (= the example values).

Status: [teruji] 2026-12-04 — 1 end-to-end clip (B1, v3-split) + batch
of 2 moments (A3) passed qa_check; see tests/test_clipkit.py.
"""

import argparse
import importlib.util
import json
import os
import re
import resource
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

VERSION = "3.0.0"
# User-site packages (faster-whisper/opencv/pytest) live outside the system
# python3 sys.path — clipkit must import cv2 itself for the reframe step
# (in-process, not a subprocess). Subprocesses still use
# script_env(), which adds the same path to PYTHONPATH.
_USER_SITE = Path.home() / ".local" / "lib" / "python3.12" / "site-packages"
if _USER_SITE.is_dir() and str(_USER_SITE) not in sys.path:
    sys.path.insert(0, str(_USER_SITE))
# Pipeline steps (canonical names; used by --skip-steps + state.json).
STEPS = ("fetch", "window", "transcribe", "deadair", "hook", "punch",
         "reframe", "caption", "render", "loop", "loudnorm", "qa",
         "package")
# Steps skippable via --skip-steps (core pipeline steps are not).
SKIPPABLE = ("deadair", "hook", "punch", "reframe", "loop")
PLATFORMS = ("shorts", "tiktok", "reels", "auto")
STYLE_NAMES = ("podcast-clean", "gaming-hype", "fakta-listicle",
               "musik-perform", "storytelling")
LAYOUTS = ("v3-split", "vertical-crop", "split-bagi-dua", "blur-bg", "pip")
# Normalize `layout` values from moments.json (often shortened to "v3").
LAYOUT_ALIASES = {"v3": "v3-split", "vertical": "vertical-crop",
                  "split": "split-bagi-dua", "blur": "blur-bg"}
CONTENT_LAYOUT = {"stream": "v3-split", "podcast": "split-bagi-dua",
                  "production": "vertical-crop", "wide": "blur-bg"}
# Default layout per style-preset content_type (find_moments only maps
# stream/podcast/production/wide — gaming/fakta/musik/storytelling styles
# are mapped here; moment layout/--layout still wins over this).
STYLE_LAYOUT = {"podcast": "split-bagi-dua", "gaming": "v3-split",
                "fakta-listicle": "vertical-crop",
                "musik-perform": "vertical-crop",
                "storytelling": "vertical-crop"}
# find_moments W1 weights (copied from find_moments.py DEFAULT_WEIGHTS —
# if they change there, match them here + in config.schema.yaml).
DEFAULT_WEIGHTS = {"heatmap": 0.30, "audio_energy": 0.20,
                   "transcript": 0.20, "laugh_shout_burst": 0.10,
                   "scene_change": 0.10, "comments": 0.10}
DEFAULT_WINDOW = {"target_seconds": 45.0, "min_seconds": 8.0,
                  "max_seconds": 180.0, "preroll_seconds": 1.5}
WHISPER_MODELS = ("tiny", "base", "small", "medium", "large")
CAPTION_PRESETS = ("shorts-only", "cross-post")
CAMPAIGNS = ("mumford", "ella", "slash")
TECHNIQUE_IDS = tuple("abcdefghijklmnop")  # editing-advanced techniques (a)-(p)

REPO_ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = REPO_ROOT / "skills" / "clip-production" / "scripts"
FIND_MOMENTS = (REPO_ROOT / "skills" / "youtube-clipping" / "scripts"
                / "find_moments.py")
QA_CHECK = REPO_ROOT / "skills" / "clip-qa-gate" / "scripts" / "qa_check.py"
PACING_REPORT = (REPO_ROOT / "skills" / "editing-advanced" / "scripts"
                 / "pacing_report.py")
STYLES_DIR = REPO_ROOT / "skills" / "editing-advanced" / "styles"
SFX_ASSETS = REPO_ROOT / "skills" / "editing-advanced" / "sfx" / "assets.yaml"

DEFAULT_CONFIG = {
    "pipeline": {"workdir": "clipkit-out", "concurrency": 1,
                 "whisper_model": "small", "whisper_language": None,
                 "layout_default": "v3-split", "preroll_seconds": 10.0,
                 "encoding": "crf", "skip_steps": [],
                 "keep_intermediates": False,
                 # Step 0 resource safety (2026-12-12): /tmp may be a
                 # small tmpfs eating RAM — temp files go to disk.
                 "tmpdir": "~/tmp-clip",
                 # Heavy steps (Whisper/render) wait until MemAvailable
                 # >= mem_guard_mb, at most mem_guard_wait_min minutes.
                 "mem_guard_mb": 1200, "mem_guard_wait_min": 10,
                 # Load WhisperModel once per batch (in-process);
                 # subprocess transcribe_words.py stays the fallback.
                 "whisper_reuse": True,
                 # Stage A (2026-12-12, docs/PERF.md): intermediates are
                 # lossless utvideo + PCM .mkv (lowest encode+decode CPU
                 # measured); only the final render is delivery encode
                 # (veryfast CRF 18, PCM) and loudnorm writes AAC once.
                 "intermediate_codec": "utvideo",
                 "render_preset": "veryfast"},
    "find_moments": {"weights": dict(DEFAULT_WEIGHTS),
                     "window": dict(DEFAULT_WINDOW),
                     "layout_default": "v3-split",
                     "content_type": None, "yt_dlp": None},
    "styles": {"default": "podcast-clean", "dir": None},
    "caption": {"preset": None, "font": "Montserrat ExtraBold",
                "size_px": 88, "max_words_per_chunk": 4,
                "playres_x": 1080, "playres_y": 1920},
    "encoding": {"mode": "crf", "crf": 18, "audio_bitrate_kbps": 384,
                 "target_lufs": -14.0, "true_peak_db": -1.0},
    "qa": {"min_duration": 8.0, "loudness_target": -14.0,
           "loudness_tol": 2.0, "caption_preset": None,
           "fail_on_warn": False},
}

# ---------------------------------------------------------------------------
# General utilities
# ---------------------------------------------------------------------------

def load_module(name, path):
    """Load a repo script as a module (without executing its main)."""
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def script_env(extra=None):
    """Subprocess env: PYTHONPATH + user-site (faster-whisper/opencv)."""
    env = dict(os.environ)
    parts = [p for p in env.get("PYTHONPATH", "").split(os.pathsep) if p]
    user_site = Path.home() / ".local" / "lib" / "python3.12" / "site-packages"
    if user_site.is_dir() and str(user_site) not in parts:
        parts.append(str(user_site))
    env["PYTHONPATH"] = os.pathsep.join(parts)
    if _TMPDIR:
        env["TMPDIR"] = _TMPDIR
    if extra:
        env.update(extra)
    return env


# ---------------------------------------------------------------------------
# Step 0 resource safety (2026-12-12): disk TMPDIR, memory guard, nice/ionice
# ---------------------------------------------------------------------------
_TMPDIR = None
# Steps that saturate CPU/RAM: run niced, never two at once (concurrency 1).
HEAVY_STEPS = {"window", "transcribe", "transcribe-final", "deadair",
               "reframe", "render", "loudnorm"}


def ensure_tmpdir(config):
    """Point tempfile + subprocess TMPDIR at a disk dir (not tmpfs /tmp)."""
    global _TMPDIR
    raw = (config.get("pipeline") or {}).get("tmpdir") or "~/tmp-clip"
    path = Path(raw).expanduser()
    path.mkdir(parents=True, exist_ok=True)
    _TMPDIR = str(path)
    os.environ["TMPDIR"] = _TMPDIR
    import tempfile
    tempfile.tempdir = _TMPDIR
    return _TMPDIR


def mem_available_mb():
    """MemAvailable from /proc/meminfo in MB (None when unreadable)."""
    try:
        for line in Path("/proc/meminfo").read_text().splitlines():
            if line.startswith("MemAvailable:"):
                return int(line.split()[1]) // 1024
    except (OSError, ValueError, IndexError):
        pass
    return None


def wait_for_memory(step, config, log=None, poll_s=15):
    """Memory guard before heavy steps. True = proceed.

    Waits (poll) while MemAvailable < pipeline.mem_guard_mb, at most
    pipeline.mem_guard_wait_min minutes, then returns False so the
    caller fails with a clear message instead of OOM.
    """
    p = config.get("pipeline") or {}
    threshold = p.get("mem_guard_mb", 1200)
    wait_min = p.get("mem_guard_wait_min", 10)
    if not threshold:
        return True
    deadline = time.monotonic() + wait_min * 60
    while True:
        avail = mem_available_mb()
        if avail is None or avail >= threshold:
            return True
        if time.monotonic() >= deadline:
            msg = (f"memory guard: MemAvailable {avail} MB < "
                   f"{threshold} MB after waiting {wait_min} min — "
                   f"not starting heavy step '{step}' (raise "
                   "pipeline.mem_guard_wait_min or free RAM)")
            if log:
                log.log("-", step, msg)
            print(f"ERROR: {msg}", file=sys.stderr)
            return False
        if log:
            log.log("-", step,
                    f"memory guard: MemAvailable {avail} MB < "
                    f"{threshold} MB — waiting {poll_s}s")
        time.sleep(poll_s)


def heavy_prefix(step):
    """nice -n 10 + ionice -c3 prefix for heavy steps (when available)."""
    if step not in HEAVY_STEPS:
        return []
    prefix = []
    if shutil.which("nice"):
        prefix += ["nice", "-n", "10"]
    if shutil.which("ionice"):
        prefix += ["ionice", "-c3"]
    return prefix


def _pressure_avg10(name):
    try:
        for line in Path(f"/proc/pressure/{name}").read_text().splitlines():
            if line.startswith("some "):
                for part in line.split()[1:]:
                    if part.startswith("avg10="):
                        return float(part.split("=", 1)[1])
    except (OSError, ValueError):
        pass
    return None


def _cpu_stat():
    out = {}
    try:
        for line in Path("/sys/fs/cgroup/cpu.stat").read_text().splitlines():
            key, value = line.split()[:2]
            out[key] = int(value)
    except (OSError, ValueError):
        pass
    return out


def _vmstat_swap():
    out = {}
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            key, value = line.split()[:2]
            if key in ("pswpin", "pswpout"):
                out[key] = int(value)
    except (OSError, ValueError):
        pass
    return out


def resource_snapshot():
    """Environment counters recorded with each subprocess step.

    CPU time itself comes from wait4 rusage (ru_utime + ru_stime, the
    same counters GNU time -v reports); this snapshot adds load, PSI,
    cgroup cpu.stat (including nr_throttled when the kernel exposes
    it), MemAvailable, and cumulative swap in/out pages.
    """
    return {
        "loadavg": [round(x, 2) for x in os.getloadavg()],
        "mem_available_mb": mem_available_mb(),
        "pressure_cpu_some_avg10": _pressure_avg10("cpu"),
        "pressure_memory_some_avg10": _pressure_avg10("memory"),
        "cpu_stat": _cpu_stat(),
        "vmstat_swap_pages": _vmstat_swap(),
    }


def _swap_delta_mb(before, after):
    page_kb = os.sysconf("SC_PAGE_SIZE") // 1024
    out = {}
    for key in ("pswpin", "pswpout"):
        if key in before and key in after:
            out[key.replace("pswp", "swap_") + "_mb"] = round(
                max(0, after[key] - before[key]) * page_kb / 1024, 3)
    return out


def ffprobe_json(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "stream=width,height,codec_name,codec_type,r_frame_rate,duration",
         "-show_entries", "format=duration",
         "-of", "json", str(path)],
        capture_output=True, text=True, check=False)
    if out.returncode != 0:
        return None
    try:
        return json.loads(out.stdout)
    except json.JSONDecodeError:
        return None


def ffprobe_duration(path):
    info = ffprobe_json(path)
    if not info:
        return 0.0
    try:
        return float(info["format"]["duration"])
    except (KeyError, TypeError, ValueError):
        return 0.0


def _decoded_audio_duration(path):
    """DECODED audio duration (seconds) — counted from WAV sample count.

    MP4 audio-stream duration counts AAC priming/padding (~0.02-0.12
    s), so video-vs-audio stream-duration difference is NOT a sync measure
    (tested e2e B1: audio stream 19.800 s vs video 19.683 s, yet the
    waveform cross-correlation = 0-sample lag and the decoded sample count
    exactly matched the pre-loudnorm render — exact sync). Even ffmpeg's
    `time=` progress follows container timestamps (19.80), not samples.
    The only honest measure: decode to WAV and count frames.
    """
    import tempfile
    import wave
    try:
        with tempfile.TemporaryDirectory() as tmp:
            wav_path = os.path.join(tmp, "av.wav")
            proc = subprocess.run(
                ["ffmpeg", "-y", "-v", "error", "-i", str(path),
                 "-vn", "-ac", "1", "-f", "wav", wav_path],
                capture_output=True, text=True, check=False)
            if proc.returncode != 0 or not os.path.exists(wav_path):
                return None
            with wave.open(wav_path) as w:
                return w.getnframes() / w.getframerate()
    except (OSError, wave.Error):
        return None


def ffprobe_av_diff(path):
    """Video duration (ffprobe) vs decoded-audio difference (seconds).

    Returns (difference, video_duration). None if audio is absent /
    unmeasurable (then av_sync_ok=False — not assumed OK).
    """
    info = ffprobe_json(path)
    if not info:
        return None, 0.0
    v = None
    has_audio = False
    for s in info.get("streams", []):
        if s.get("codec_type") == "video" and v is None:
            try:
                v = float(s.get("duration", 0) or 0)
            except ValueError:
                v = 0.0
        elif s.get("codec_type") == "audio":
            has_audio = True
    if v is None:
        return None, 0.0
    if not has_audio:
        return None, v
    a = _decoded_audio_duration(path)
    if a is None:  # fallback: stream duration (rough, incl. AAC padding)
        for s in info.get("streams", []):
            if s.get("codec_type") == "audio":
                try:
                    a = float(s.get("duration", 0) or 0)
                except ValueError:
                    a = 0.0
                break
    if a is None:
        return None, v
    return abs(v - a), v


def ffprobe_fps(path):
    info = ffprobe_json(path)
    if not info:
        return 30.0
    for s in info.get("streams", []):
        if s.get("codec_type") == "video":
            try:
                num, den = s["r_frame_rate"].split("/")
                return float(num) / float(den)
            except (KeyError, ValueError, ZeroDivisionError):
                return 30.0
    return 30.0


def valid_video(path):
    return bool(path) and os.path.exists(path) \
        and os.path.getsize(path) > 0 and ffprobe_duration(path) > 0


def valid_json(path):
    if not path or not os.path.exists(path) or os.path.getsize(path) == 0:
        return False
    try:
        with open(path, encoding="utf-8") as f:
            json.load(f)
        return True
    except (OSError, json.JSONDecodeError, UnicodeDecodeError):
        return False


def valid_ass(path):
    if not path or not os.path.exists(path) or os.path.getsize(path) == 0:
        return False
    try:
        text = Path(path).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return False
    return "[Script Info]" in text and "Dialogue:" in text


def valid_output(kind, path):
    return {"video": valid_video, "json": valid_json,
            "ass": valid_ass}.get(kind, lambda p: os.path.exists(p))(path)


def slug(text):
    return re.sub(r"[^A-Za-z0-9_-]+", "-", str(text)).strip("-") or "clip"


def load_yaml_file(path):
    """Read YAML; return a dict ({} if the file is empty)."""
    try:
        import yaml
    except ImportError as e:
        raise RuntimeError(
            "YAML config needs PyYAML (pip install pyyaml) — "
            f"not installed: {e}")
    with open(path, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    if data is None:
        return {}
    if not isinstance(data, dict):
        raise ValueError(
            f"config {path}: content must be a top-level YAML mapping, "
            f"not {type(data).__name__}")
    return data


def deep_merge(base, override):
    out = {k: (dict(v) if isinstance(v, dict) else v)
           for k, v in base.items()}
    for k, v in (override or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = deep_merge(out[k], v)
        else:
            out[k] = v
    return out


# ---------------------------------------------------------------------------
# Config validation (config.schema.yaml) — error messages name field +
# wrong value + what is expected.
# ---------------------------------------------------------------------------

def _is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _err(errors, field, value, expected):
    errors.append(f"{field} = {value!r} (expected: {expected})")


def validate_config(data):
    """Validate a config dict. Returns (errors, warnings) — string lists.

    errors: config must NOT be used (clipkit stops, exit 2).
    warnings: used, but something is odd (printed, keeps going).
    The accounts/channels/paths/tools/posting/tts sections (old
    config.example.yaml) are not validated here — tolerated as-is.
    """
    errors, warnings = [], []
    if not isinstance(data, dict):
        return [f"config: content must be a YAML mapping, not "
                f"{type(data).__name__}"], warnings
    known_sections = {"pipeline", "find_moments", "styles", "caption",
                      "encoding", "qa"}
    tolerated = {"accounts", "channels", "paths", "tools", "posting", "tts"}
    for key in data:
        if key not in known_sections and key not in tolerated:
            warnings.append(f"config: unknown section '{key}' — ignored")
    for section in known_sections:
        if section in data and not isinstance(data[section], dict):
            _err(errors, f"config.{section}", data[section],
                 "mapping (YAML section)")
    if errors:
        return errors, warnings

    # --- pipeline ---
    p = data.get("pipeline") or {}
    _check_keys(errors, "pipeline", p, {"workdir", "concurrency",
                 "whisper_model", "whisper_language", "layout_default",
                 "preroll_seconds", "encoding", "skip_steps",
                 "keep_intermediates", "tmpdir", "mem_guard_mb",
                 "mem_guard_wait_min", "whisper_reuse",
                 "intermediate_codec", "render_preset"})
    if "workdir" in p and not isinstance(p["workdir"], str):
        _err(errors, "pipeline.workdir", p["workdir"], "string path")
    if "concurrency" in p:
        if not isinstance(p["concurrency"], int) \
                or isinstance(p["concurrency"], bool) \
                or p["concurrency"] != 1:
            _err(errors, "pipeline.concurrency", p["concurrency"],
                 "1 (render concurrency 1 — tight RAM, do not render + "
                 "run Whisper at the same time)")
    if "whisper_model" in p and p["whisper_model"] not in WHISPER_MODELS:
        _err(errors, "pipeline.whisper_model", p["whisper_model"],
             f"one of {list(WHISPER_MODELS)}")
    if "whisper_language" in p and p["whisper_language"] is not None \
            and not isinstance(p["whisper_language"], str):
        _err(errors, "pipeline.whisper_language", p["whisper_language"],
             "language-code string (e.g. 'en', 'id') or null (auto-detect)")
    if "layout_default" in p and p["layout_default"] not in LAYOUTS:
        _err(errors, "pipeline.layout_default", p["layout_default"],
             f"one of {list(LAYOUTS)}")
    if "preroll_seconds" in p and (not _is_num(p["preroll_seconds"])
                                   or not 0 <= p["preroll_seconds"] <= 10):
        _err(errors, "pipeline.preroll_seconds", p["preroll_seconds"],
             "number 0 to 10 (trap (a): fetch requests start 10 s "
             "early)")
    if "encoding" in p and p["encoding"] not in ("crf", "bitrate"):
        _err(errors, "pipeline.encoding", p["encoding"], "'crf' or 'bitrate'")
    if "skip_steps" in p:
        if not isinstance(p["skip_steps"], list) or any(
                s not in SKIPPABLE for s in p["skip_steps"]):
            _err(errors, "pipeline.skip_steps", p["skip_steps"],
                 f"list from {list(SKIPPABLE)}")
    if "keep_intermediates" in p \
            and not isinstance(p["keep_intermediates"], bool):
        _err(errors, "pipeline.keep_intermediates",
             p["keep_intermediates"], "true/false")
    if "tmpdir" in p and not isinstance(p["tmpdir"], str):
        _err(errors, "pipeline.tmpdir", p["tmpdir"],
             "string path (disk dir for temp files, not tmpfs /tmp)")
    if "mem_guard_mb" in p and (not _is_num(p["mem_guard_mb"])
                                or p["mem_guard_mb"] < 0):
        _err(errors, "pipeline.mem_guard_mb", p["mem_guard_mb"],
             "number >= 0 (MemAvailable MB required before heavy steps)")
    if "mem_guard_wait_min" in p and (not _is_num(p["mem_guard_wait_min"])
                                      or p["mem_guard_wait_min"] < 0):
        _err(errors, "pipeline.mem_guard_wait_min",
             p["mem_guard_wait_min"],
             "number >= 0 (max minutes the memory guard waits)")
    if "whisper_reuse" in p and not isinstance(p["whisper_reuse"], bool):
        _err(errors, "pipeline.whisper_reuse", p["whisper_reuse"],
             "true/false")
    if "intermediate_codec" in p and p["intermediate_codec"] not in (
            "utvideo", "ultrafast", "ffv1", "delivery"):
        _err(errors, "pipeline.intermediate_codec",
             p["intermediate_codec"],
             "one of ['utvideo', 'ultrafast', 'ffv1', 'delivery']")
    if "render_preset" in p and p["render_preset"] not in (
            "ultrafast", "superfast", "veryfast", "faster", "fast",
            "medium", "slow", "slower", "veryslow"):
        _err(errors, "pipeline.render_preset", p["render_preset"],
             "an x264 preset name")

    # --- find_moments ---
    fm = data.get("find_moments") or {}
    _check_keys(errors, "find_moments", fm, {"weights", "window",
                 "layout_default", "content_type", "yt_dlp"})
    if "weights" in fm:
        w = fm["weights"]
        if not isinstance(w, dict):
            _err(errors, "find_moments.weights", w, "signal-name: weight mapping")
        else:
            for k, v in w.items():
                if k not in DEFAULT_WEIGHTS:
                    _err(errors, f"find_moments.weights.{k}", k,
                         f"one of {sorted(DEFAULT_WEIGHTS)}")
                elif not _is_num(v) or not 0 <= v <= 1:
                    _err(errors, f"find_moments.weights.{k}", v,
                         "number 0 to 1")
            total = sum(v for v in w.values() if _is_num(v))
            if total <= 0:
                _err(errors, "find_moments.weights (sum)", total,
                     "weight sum > 0")
            elif abs(total - 1.0) > 0.01:
                warnings.append(
                    f"find_moments.weights: weight sum {total:.3f} is not "
                    "1.0 — find_moments.py normalizes automatically")
    if "window" in fm:
        win = fm["window"]
        if not isinstance(win, dict):
            _err(errors, "find_moments.window", win, "mapping")
        else:
            _check_keys(errors, "find_moments.window", win,
                        {"target_seconds", "min_seconds", "max_seconds",
                         "preroll_seconds"})
            for k in ("target_seconds", "min_seconds", "max_seconds",
                      "preroll_seconds"):
                if k in win and (not _is_num(win[k]) or win[k] < 0):
                    _err(errors, f"find_moments.window.{k}", win[k],
                         "number >= 0")
            if _is_num(win.get("min_seconds")) \
                    and _is_num(win.get("max_seconds")) \
                    and win["min_seconds"] > win["max_seconds"]:
                _err(errors, "find_moments.window.min_seconds",
                     win["min_seconds"],
                     f"<= max_seconds ({win['max_seconds']})")
            if _is_num(win.get("target_seconds")) \
                    and _is_num(win.get("min_seconds")) \
                    and _is_num(win.get("max_seconds")) \
                    and not win["min_seconds"] <= win["target_seconds"] \
                    <= win["max_seconds"]:
                _err(errors, "find_moments.window.target_seconds",
                     win["target_seconds"],
                     f"between min_seconds ({win['min_seconds']}) and "
                     f"max_seconds ({win['max_seconds']})")
            if _is_num(win.get("min_seconds")) and win["min_seconds"] < 8:
                warnings.append(
                    "find_moments.window.min_seconds "
                    f"= {win['min_seconds']} < 8 — below the Whop campaign minimum "
                    "(8 s); the clip may be rejected by the campaign")
            if _is_num(win.get("max_seconds")) and win["max_seconds"] > 180:
                _err(errors, "find_moments.window.max_seconds",
                     win["max_seconds"], "<= 180 (Shorts maximum 3 minutes)")
    if "layout_default" in fm and fm["layout_default"] not in LAYOUTS:
        _err(errors, "find_moments.layout_default", fm["layout_default"],
             f"one of {list(LAYOUTS)}")
    if "content_type" in fm and fm["content_type"] is not None \
            and fm["content_type"] not in CONTENT_LAYOUT:
        _err(errors, "find_moments.content_type", fm["content_type"],
             f"one of {sorted(CONTENT_LAYOUT)} or null")
    if "yt_dlp" in fm and fm["yt_dlp"] is not None \
            and not isinstance(fm["yt_dlp"], str):
        _err(errors, "find_moments.yt_dlp", fm["yt_dlp"],
             "yt-dlp path/binary string or null")

    # --- styles ---
    st = data.get("styles") or {}
    _check_keys(errors, "styles", st, {"default", "dir"})
    if "default" in st and st["default"] not in STYLE_NAMES:
        _err(errors, "styles.default", st["default"],
             f"one of {list(STYLE_NAMES)}")
    if "dir" in st and st["dir"] is not None \
            and not isinstance(st["dir"], str):
        _err(errors, "styles.dir", st["dir"], "path string or null")

    # --- caption ---
    cap = data.get("caption") or {}
    _check_keys(errors, "caption", cap, {"preset", "font", "size_px",
                 "max_words_per_chunk", "playres_x", "playres_y",
                 "presets"})  # presets: two-variant detail (example legacy)
    if "preset" in cap and cap["preset"] is not None \
            and cap["preset"] not in CAPTION_PRESETS:
        _err(errors, "caption.preset", cap["preset"],
             f"one of {list(CAPTION_PRESETS)} or null")
    if "font" in cap and not isinstance(cap["font"], str):
        _err(errors, "caption.font", cap["font"], "font-name string")
    if "size_px" in cap and (not isinstance(cap["size_px"], int)
                             or isinstance(cap["size_px"], bool)
                             or not 40 <= cap["size_px"] <= 200):
        _err(errors, "caption.size_px", cap["size_px"],
             "integer 40 to 200 (see styles/README.md)")
    if "max_words_per_chunk" in cap \
            and (not isinstance(cap["max_words_per_chunk"], int)
                 or isinstance(cap["max_words_per_chunk"], bool)
                 or not 1 <= cap["max_words_per_chunk"] <= 5):
        _err(errors, "caption.max_words_per_chunk",
             cap["max_words_per_chunk"], "integer 1 to 5")
    for k in ("playres_x", "playres_y"):
        if k in cap and (not isinstance(cap[k], int)
                         or isinstance(cap[k], bool) or cap[k] <= 0):
            _err(errors, f"caption.{k}", cap[k], "integer > 0")

    # --- encoding ---
    enc = data.get("encoding") or {}
    _check_keys(errors, "encoding", enc, {"mode", "crf",
                 "audio_bitrate_kbps", "target_lufs", "true_peak_db"})
    if "mode" in enc and enc["mode"] not in ("crf", "bitrate"):
        _err(errors, "encoding.mode", enc["mode"], "'crf' or 'bitrate'")
    if "crf" in enc and (not isinstance(enc["crf"], int)
                         or isinstance(enc["crf"], bool)
                         or not 0 <= enc["crf"] <= 51):
        _err(errors, "encoding.crf", enc["crf"], "integer 0 to 51")
    if "audio_bitrate_kbps" in enc \
            and (not isinstance(enc["audio_bitrate_kbps"], int)
                 or isinstance(enc["audio_bitrate_kbps"], bool)
                 or not 96 <= enc["audio_bitrate_kbps"] <= 384):
        _err(errors, "encoding.audio_bitrate_kbps",
             enc["audio_bitrate_kbps"],
             "integer 96 to 384 (official YouTube target: 384)")
    if "target_lufs" in enc and (not _is_num(enc["target_lufs"])
                                 or not -30 <= enc["target_lufs"] <= 0):
        _err(errors, "encoding.target_lufs", enc["target_lufs"],
             "number -30 to 0 (working target -14 LUFS)")
    if "true_peak_db" in enc and (not _is_num(enc["true_peak_db"])
                                  or not -3 <= enc["true_peak_db"] <= 0):
        _err(errors, "encoding.true_peak_db", enc["true_peak_db"],
             "number -3 to 0 (delivery limit <= -1 dBTP)")

    # --- qa ---
    q = data.get("qa") or {}
    _check_keys(errors, "qa", q, {"min_duration", "loudness_target",
                 "loudness_tol", "caption_preset", "fail_on_warn"})
    if "min_duration" in q and (not _is_num(q["min_duration"])
                                or q["min_duration"] < 1):
        _err(errors, "qa.min_duration", q["min_duration"], "number >= 1")
    if "loudness_target" in q and (not _is_num(q["loudness_target"])
                                   or not -30 <= q["loudness_target"] <= 0):
        _err(errors, "qa.loudness_target", q["loudness_target"],
             "number -30 to 0")
    if "loudness_tol" in q and (not _is_num(q["loudness_tol"])
                                or not 0 <= q["loudness_tol"] <= 5):
        _err(errors, "qa.loudness_tol", q["loudness_tol"], "number 0 to 5")
    if "caption_preset" in q and q["caption_preset"] is not None \
            and q["caption_preset"] not in CAPTION_PRESETS:
        _err(errors, "qa.caption_preset", q["caption_preset"],
             f"one of {list(CAPTION_PRESETS)} or null")
    if "fail_on_warn" in q and not isinstance(q["fail_on_warn"], bool):
        _err(errors, "qa.fail_on_warn", q["fail_on_warn"], "true/false")
    return errors, warnings


def _check_keys(errors, section, mapping, allowed):
    for k in mapping:
        if k not in allowed:
            errors.append(
                f"config.{section}.{k} = {mapping[k]!r} (expected: one "
                f"of {sorted(allowed)} — unknown field)")


def load_config(path):
    """Read config.yaml + merge over DEFAULT_CONFIG.

    Returns (config, source_label, warnings). If path is None: look for
    ./config.yaml then <repo>/config.yaml; if none, built-in defaults.
    ValueError if the file is invalid / validation fails (clear message).
    """
    raw = {}
    label = "built-in defaults (= config.example.yaml)"
    if path:
        if not os.path.exists(path):
            raise ValueError(f"config not found: {path}")
        raw = load_yaml_file(path)
        label = str(path)
    else:
        for cand in (Path.cwd() / "config.yaml", REPO_ROOT / "config.yaml"):
            if cand.exists():
                raw = load_yaml_file(cand)
                label = str(cand)
                break
    errors, warnings = validate_config(raw)
    if errors:
        raise ValueError("invalid config:\n  - " + "\n  - ".join(errors))
    return deep_merge(DEFAULT_CONFIG, raw), label, warnings


# ---------------------------------------------------------------------------
# Style presets (editing-advanced/styles/*.yaml)
# ---------------------------------------------------------------------------

# SFX name alias: editing-advanced styles + SKILL.md call the punchline
# impact sound `hit` (technique (n)), but the kit file is named `thump`
# (assets.yaml role `thump`, synth_sfx.sh -> thump.wav). `hit` here is
# mapped to `thump`, not rejected — if editing-advanced adds its own
# `hit` role to assets.yaml, this alias is no longer used.
# This finding was reported to the coordinator (not fixed here: styles/
# sfx belong to editing-advanced, outside clipkit's scope).
SFX_KIT_ALIASES = {"hit": "thump"}


def load_sfx_roles():
    """SFX role names from sfx/assets.yaml (whoosh/pop/riser/...)."""
    try:
        data = load_yaml_file(SFX_ASSETS)
    except (OSError, ValueError):
        return []
    return [a.get("role") for a in data.get("assets", [])
            if isinstance(a, dict) and a.get("role")]


def validate_style(style):
    """Validate a style-preset dict (styles/README.md rules).

    Returns an error list (empty = valid).
    """
    errors = []
    name = style.get("name", "?")
    if not isinstance(style.get("version"), int):
        errors.append(f"style {name}: version = {style.get('version')!r} "
                      "(expected: integer, starting at 1)")
    if style.get("content_type") not in (
            "podcast", "gaming", "fakta-listicle", "musik-perform",
            "storytelling"):
        errors.append(
            f"style {name}: content_type = {style.get('content_type')!r} "
            "(expected: podcast/gaming/fakta-listicle/musik-perform/"
            "storytelling)")
    techs = style.get("techniques")
    if not isinstance(techs, list) or not 2 <= len(techs) <= 3:
        errors.append(f"style {name}: techniques = {len(techs) if isinstance(techs, list) else techs!r} "
                      "items (expected: list of 2-3 techniques)")
    elif any(not isinstance(t, dict) or t.get("id") not in TECHNIQUE_IDS
             for t in techs):
        errors.append(f"style {name}: techniques contains an id outside (a)-(p) "
                      "(expected: editing-advanced technique ids (a)-(p))")
    cap = style.get("caption") or {}
    if cap.get("style") not in ("karaoke", "pill", "dynamic", "minimal"):
        errors.append(f"style {name}: caption.style = {cap.get('style')!r} "
                      "(expected: karaoke/pill/dynamic/minimal)")
    size = cap.get("size_px")
    if not isinstance(size, int) or isinstance(size, bool) \
            or not 40 <= size <= 200:
        errors.append(f"style {name}: caption.size_px = {size!r} "
                      "(expected: integer 40 to 200)")
    if cap.get("preset") not in CAPTION_PRESETS:
        errors.append(f"style {name}: caption.preset = {cap.get('preset')!r} "
                      f"(expected: one of {list(CAPTION_PRESETS)})")
    mwc = cap.get("max_words_per_chunk")
    if not isinstance(mwc, int) or isinstance(mwc, bool) or mwc > 5 or mwc < 1:
        errors.append(f"style {name}: caption.max_words_per_chunk = {mwc!r} "
                      "(expected: integer 1 to 5)")
    pacing = style.get("pacing") or {}
    if _is_num(pacing.get("max_static_shot_sec")) \
            and pacing["max_static_shot_sec"] > 3:
        errors.append(
            f"style {name}: pacing.max_static_shot_sec = "
            f"{pacing['max_static_shot_sec']!r} (expected: <= 3)")
    if isinstance(pacing.get("max_transitions_per_5s"), int) \
            and pacing["max_transitions_per_5s"] > 1:
        errors.append(
            f"style {name}: pacing.max_transitions_per_5s = "
            f"{pacing['max_transitions_per_5s']!r} (expected: <= 1)")
    sfx = style.get("sfx") or {}
    roles = load_sfx_roles()
    if roles:
        def _kit_name(v):
            return SFX_KIT_ALIASES.get(v, v)
        if _kit_name(sfx.get("transition")) not in roles:
            errors.append(
                f"style {name}: sfx.transition = {sfx.get('transition')!r} "
                f"(expected: one of {roles})")
        for moment, s in (sfx.get("moment_map") or {}).items():
            if _kit_name(s) not in roles:
                errors.append(
                    f"style {name}: sfx.moment_map.{moment} = {s!r} "
                    f"(expected: one of {roles})")
    duck = sfx.get("ducking_db")
    if _is_num(duck) and not -24 <= duck <= -6:
        errors.append(f"style {name}: sfx.ducking_db = {duck!r} "
                      "(expected: number -24 to -6)")
    mv = sfx.get("max_volume_db")
    if _is_num(mv) and not mv < 0:
        errors.append(f"style {name}: sfx.max_volume_db = {mv!r} "
                      "(expected: number < 0)")
    return errors


def resolve_style(name, styles_dir=None):
    """Load + validate a style preset. Returns the preset dict.

    ValueError if the name is unknown / file missing / invalid.
    """
    if name not in STYLE_NAMES:
        raise ValueError(
            f"unknown style: {name!r} (expected: one of "
            f"{list(STYLE_NAMES)})")
    d = Path(styles_dir) if styles_dir else STYLES_DIR
    path = d / f"{name}.yaml"
    if not path.exists():
        raise ValueError(f"style preset file not found: {path}")
    style = load_yaml_file(path)
    if style.get("name") != name:
        raise ValueError(
            f"style {name}: field name = {style.get('name')!r} "
            f"(expected: {name!r} — file name must match the preset name)")
    errors = validate_style(style)
    if errors:
        raise ValueError("invalid style preset:\n  - "
                         + "\n  - ".join(errors))
    style["_path"] = str(path)
    return style


def resolve_preset(preset, platform="auto"):
    """Final caption preset — imports resolve_preset from make_ass.py (D6).

    Explicit --preset wins over --platform; local fallback if the import
    fails (same logic: shorts -> shorts-only, others -> cross-post).
    """
    try:
        make_ass = load_module("make_ass_mod",
                               SCRIPTS / "make_ass.py")
        return make_ass.resolve_preset(preset, platform)
    except (OSError, ImportError, AttributeError):
        if preset is not None:
            if preset not in CAPTION_PRESETS:
                raise ValueError(f"unknown preset: {preset}")
            return preset
        mapping = {"shorts": "shorts-only", "tiktok": "cross-post",
                   "reels": "cross-post", "auto": "cross-post"}
        if platform not in mapping:
            raise ValueError(f"unknown platform: {platform}")
        return mapping[platform]


def normalize_layout(value):
    """Normalize a layout from moments.json / CLI to a render_clip.sh name."""
    if value is None:
        return None
    v = str(value).strip()
    v = LAYOUT_ALIASES.get(v, v)
    if v not in LAYOUTS:
        raise ValueError(
            f"unknown layout: {value!r} (expected: one of "
            f"{list(LAYOUTS)} — aliases: {sorted(LAYOUT_ALIASES)})")
    return v


# ---------------------------------------------------------------------------
# Logger + resume state
# ---------------------------------------------------------------------------

class Logger:
    """Write to stdout + a log file (one line per event)."""

    def __init__(self, log_path=None):
        self.log_path = Path(log_path) if log_path else None
        self.lines = []

    def log(self, clip_id, step, msg):
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        line = f"[{ts}] [{clip_id}] [{step}] {msg}"
        self.lines.append(line)
        print(line, flush=True)
        if self.log_path:
            try:
                with open(self.log_path, "a", encoding="utf-8") as f:
                    f.write(line + "\n")
            except OSError:
                pass


def intermediate_opts(codec):
    """Stage A intermediate encode options (delivery = legacy fast+AAC)."""
    if codec == "utvideo":
        return ["-c:v", "utvideo", "-pix_fmt", "yuv420p",
                "-c:a", "pcm_s16le", "-ar", "48000"]
    if codec == "ultrafast":
        return ["-c:v", "libx264", "-preset", "ultrafast", "-crf", "12",
                "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", "-ar", "48000"]
    if codec == "ffv1":
        return ["-c:v", "ffv1", "-level", "3", "-pix_fmt", "yuv420p",
                "-c:a", "pcm_s16le", "-ar", "48000"]
    return ["-c:v", "libx264", "-preset", "fast", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-ar", "48000"]


class ClipRunner:
    """Runs the pipeline for ONE moment."""

    def __init__(self, ctx, moment, index):
        self.ctx = ctx
        self.moment = moment
        self.index = index
        self.clip_id = slug(moment.get("id") or
                            f"{ctx['video_id']}-{index:02d}")
        self.dir = Path(ctx["out_dir"]) / self.clip_id
        self.logs_dir = self.dir / "logs"
        self.dir.mkdir(parents=True, exist_ok=True)
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        self.log = Logger(self.dir / "clipkit.log")
        self.state_path = self.dir / "state.json"
        self.state = self._load_state()
        self.summary = {"clip_id": self.clip_id, "moment_index": index,
                        "moment": {"start": moment.get("start"),
                                   "end": moment.get("end"),
                                   "hook": moment.get("hook"),
                                   "layout": moment.get("layout")},
                        "steps": {}, "status": "pending"}
        self.cur = None          # "current" video file in the pre-render chain
        self.words_path = None   # words.json aligned to the final timeline
        self.words_count = 0
        self.timeline_changed = False
        self.emphasis_times = []
        self.render_seconds = 0.0
        self._step_metrics = {}

    # -- state ---------------------------------------------------------
    def _load_state(self):
        if self.state_path.exists():
            try:
                return json.loads(self.state_path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                return {"steps": {}}
        return {"steps": {}}

    def _save_state(self):
        try:
            self.state_path.write_text(
                json.dumps({"version": 1, "clip_id": self.clip_id,
                            "steps": self.state.get("steps", {})},
                           ensure_ascii=False, indent=2), encoding="utf-8")
        except OSError:
            pass

    def _step_done(self, name, outputs):
        """Resume: step finished + all its outputs valid?"""
        if not self.ctx["resume"]:
            return False
        rec = self.state.get("steps", {}).get(name)
        if not rec or rec.get("status") != "done":
            return False
        return all(valid_output(kind, p) for kind, p in outputs)

    def _mark(self, name, status, seconds=0.0, detail="", outputs=()):
        self.state.setdefault("steps", {})[name] = {
            "status": status, "seconds": round(seconds, 2),
            "detail": detail,
            "outputs": [str(p) for _, p in outputs]}
        self._save_state()
        entry = {"status": status, "seconds": round(seconds, 2),
                 "detail": detail}
        metrics = self._step_metrics.pop(name, None)
        if metrics:
            entry["metrics"] = metrics
        self.summary["steps"][name] = entry

    # -- execution -----------------------------------------------------
    def _record_metrics(self, step, metrics):
        """Aggregate repeated commands under one step (loudnorm retries)."""
        prev = self._step_metrics.get(step)
        if not prev:
            self._step_metrics[step] = metrics
            return
        for key in ("wall_s", "cpu_user_s", "cpu_sys_s", "cpu_total_s",
                    "swap_in_mb", "swap_out_mb"):
            if key in prev or key in metrics:
                prev[key] = round(prev.get(key, 0) + metrics.get(key, 0), 3)
        prev["peak_child_rss_mb"] = max(
            prev.get("peak_child_rss_mb", 0),
            metrics.get("peak_child_rss_mb", 0))
        prev["commands"] = prev.get("commands", 1) + 1
        prev["env_after"] = metrics.get("env_after")

    def run_cmd(self, step, cmd, env_extra=None, timeout=None):
        """Run a command; stdout+stderr -> logs/<step>.log. (rc, seconds).

        wait4 rusage gives per-step CPU time (user+sys, including waited
        descendants) and peak child RSS without GNU time -v.
        """
        log_path = self.logs_dir / f"{step}.log"
        # .sh scripts are called explicitly via bash: the executable bit (+x)
        # can be lost when files are pushed via the GitHub API / ZIP-downloaded,
        # so direct execution ("./render_clip.sh") fails with
        # Permission denied (Errno 13) in CI. `bash script.sh` does not
        # depend on the +x bit and behaves identically (bash shebang).
        # Applies to all three scripts clipkit calls:
        # fetch_source.sh, render_clip.sh, loudnorm.sh.
        cmd = list(cmd)
        if cmd and str(cmd[0]).endswith(".sh"):
            cmd = ["bash", str(cmd[0])] + [str(c) for c in cmd[1:]]
        cmd = heavy_prefix(step) + [str(c) for c in cmd]
        before = resource_snapshot()
        t0 = time.monotonic()
        with open(log_path, "w", encoding="utf-8") as lf:
            lf.write(f"$ {' '.join(str(c) for c in cmd)}\n")
            lf.flush()
            proc = subprocess.Popen(
                cmd, stdout=lf, stderr=subprocess.STDOUT,
                env=script_env(env_extra), start_new_session=True)
            deadline = t0 + timeout if timeout else None
            while True:
                pid, status, ru = os.wait4(proc.pid, os.WNOHANG)
                if pid:
                    break
                if deadline and time.monotonic() >= deadline:
                    try:
                        os.killpg(proc.pid, 9)
                    except (ProcessLookupError, PermissionError):
                        proc.kill()
                    pid, status, ru = os.wait4(proc.pid, 0)
                    proc.returncode = os.waitstatus_to_exitcode(status)
                    dt = time.monotonic() - t0
                    raise subprocess.TimeoutExpired(cmd, timeout)
                time.sleep(0.05)
        dt = time.monotonic() - t0
        rc = os.waitstatus_to_exitcode(status)
        proc.returncode = rc
        after = resource_snapshot()
        metrics = {
            "wall_s": round(dt, 3),
            "cpu_user_s": round(ru.ru_utime, 3),
            "cpu_sys_s": round(ru.ru_stime, 3),
            "cpu_total_s": round(ru.ru_utime + ru.ru_stime, 3),
            "peak_child_rss_mb": round(ru.ru_maxrss / 1024, 1),
            "env_before": before,
            "env_after": after,
            **_swap_delta_mb(before["vmstat_swap_pages"],
                             after["vmstat_swap_pages"]),
        }
        self._record_metrics(step, metrics)
        return rc, dt, log_path

    def _fail(self, step, msg):
        self.log.log(self.clip_id, step, f"FAILED: {msg}")
        self.summary["status"] = "failed"
        self.summary["failed_step"] = step
        self.summary["error"] = msg
        return False

    # -- steps ---------------------------------------------------------
    def step_fetch(self):
        step, ctx = "fetch", self.ctx
        out = self.dir / "source.mp4"
        if self._step_done(step, [("video", out)]):
            self.log.log(self.clip_id, step, f"resume: skipping ({out.name} already exists + valid)")
            self._mark(step, "skipped", detail="resume")
            self.summary["source_offset"] = self.state["steps"][step].get(
                "detail", "")
            return True
        if ctx["source"]:
            src = Path(ctx["source"]).expanduser()
            if not src.exists():
                return self._fail(step, f"source file not found: {src}")
            shutil.copyfile(src, out)
            offset = 0.0
            self.log.log(self.clip_id, step, f"copying local source {src} -> {out.name}")
        else:
            # fetch_source.sh: section start-10 s (trap (a)) — the offset
            # is recorded so window knows the true start position in this file.
            start, end = float(self.moment["start"]), float(self.moment["end"])
            offset = max(0.0, start - ctx["config"]["pipeline"]["preroll_seconds"])
            env = {}
            yt = ctx["config"]["find_moments"].get("yt_dlp") \
                or ctx["config"].get("paths", {}).get("yt_dlp")
            if yt:
                env["YT_DLP"] = yt
            rc, dt, _ = self.run_cmd(step, [
                str(SCRIPTS / "fetch_source.sh"), "--url", ctx["url"],
                "--start", str(start), "--end", str(end),
                "--out", str(out)], env_extra=env)
            if rc != 0 or not valid_video(out):
                return self._fail(step, "fetch_source.sh failed "
                                  f"(rc={rc}); see logs/fetch.log")
            self.log.log(self.clip_id, step,
                         f"downloaded {ctx['url']} -> {out.name} "
                         f"({dt:.1f} s; source offset {offset} s)")
        self._mark(step, "done", detail=str(offset),
                   outputs=[("video", out)])
        self.summary["source_offset"] = offset
        self.summary["source"] = str(out)
        return True

    def step_window(self):
        step = "window"
        out = self.dir / "window.mkv"
        if self._step_done(step, [("video", out)]):
            self.log.log(self.clip_id, step, "resume: skipping")
            self._mark(step, "skipped", detail="resume")
            self.cur = out
            return True
        src = self.dir / "source.mp4"
        offset = float(self.summary.get("source_offset", 0.0))
        start = float(self.moment["start"]) - offset
        dur = float(self.moment["end"]) - float(self.moment["start"])
        if start < 0 or dur <= 0:
            return self._fail(step, f"invalid window: start={start} "
                              f"dur={dur} (source offset {offset})")
        # Pre-trim (input seeking, no subtitle filter) -> clean file;
        # render later WITHOUT seeking (trap (e)).
        rc, dt, _ = self.run_cmd(step, [
            "ffmpeg", "-y", "-v", "error", "-ss", f"{start:.3f}",
            "-t", f"{dur:.3f}", "-i", str(src),
            "-af", f"aresample=48000,apad,atrim=end_sample={int(dur * 48000)},asetpts=N/SR/TB",
            *intermediate_opts(
                self.ctx["config"]["pipeline"].get(
                    "intermediate_codec", "utvideo")), str(out)])
        if rc != 0 or not valid_video(out):
            return self._fail(step, f"pre-trim failed (rc={rc}); see logs/window.log")
        got = ffprobe_duration(out)
        self.log.log(self.clip_id, step,
                     f"window {self.moment['start']}-{self.moment['end']} "
                     f"-> {out.name} ({got:.2f} s, {dt:.1f} s)")
        self._mark(step, "done", dt, outputs=[("video", out)])
        self.cur = out
        return True

    def _transcribe(self, step_name, input_path, out_name):
        """Transcribe via transcribe_words.py. (words_path, n_words|None)."""
        out = self.dir / out_name
        if self._step_done(step_name, [("json", out)]):
            self.log.log(self.clip_id, step_name, "resume: skipping")
            self._mark(step_name, "skipped", detail="resume")
            return out, self._count_words(out)
        cfg = self.ctx["config"]["pipeline"]
        if not wait_for_memory(step_name, self.ctx["config"], self.log):
            self._mark(step_name, "skipped", detail="memory guard")
            return None, 0
        # Model reuse: one WhisperModel per batch, in-process.
        # Any failure falls back to the subprocess path below.
        if cfg.get("whisper_reuse", True):
            try:
                t0 = time.monotonic()
                env_before = resource_snapshot()
                ru_before = (resource.getrusage(resource.RUSAGE_SELF),
                             resource.getrusage(resource.RUSAGE_CHILDREN))
                cache = self.ctx.setdefault("_whisper_cache", {})
                if "model" not in cache:
                    tw = load_module("transcribe_words",
                                     SCRIPTS / "transcribe_words.py")
                    model, load_s = tw.load_model(
                        self.ctx["whisper_model"])
                    cache.update(module=tw, model=model)
                    self.log.log(self.clip_id, step_name,
                                 f"whisper model loaded once "
                                 f"({load_s:.1f} s, reused for batch)")
                result, n, tr_s = cache["module"].transcribe_file(
                    cache["model"], str(input_path),
                    self.ctx["whisper_model"], self.ctx["language"])
                out.write_text(json.dumps(result, ensure_ascii=False,
                                          indent=2), encoding="utf-8")
                dt = time.monotonic() - t0
                env_after = resource_snapshot()
                ru_after = (resource.getrusage(resource.RUSAGE_SELF),
                            resource.getrusage(resource.RUSAGE_CHILDREN))
                cpu_user = sum(a.ru_utime - b.ru_utime
                               for a, b in zip(ru_after, ru_before))
                cpu_sys = sum(a.ru_stime - b.ru_stime
                              for a, b in zip(ru_after, ru_before))
                self._record_metrics(step_name, {
                    "wall_s": round(dt, 3),
                    "cpu_user_s": round(cpu_user, 3),
                    "cpu_sys_s": round(cpu_sys, 3),
                    "cpu_total_s": round(cpu_user + cpu_sys, 3),
                    "peak_child_rss_mb": round(
                        ru_after[0].ru_maxrss / 1024, 1),
                    "env_before": env_before,
                    "env_after": env_after,
                    **_swap_delta_mb(env_before["vmstat_swap_pages"],
                                     env_after["vmstat_swap_pages"]),
                })
                self.log.log(self.clip_id, step_name,
                             f"{n} words from {input_path.name} "
                             f"(model={self.ctx['whisper_model']}, "
                             f"reused, transcribe {tr_s:.1f} s)")
                self._mark(step_name, "done", dt, f"{n} words",
                           outputs=[("json", out)])
                return out, n
            except Exception as e:  # fallback: subprocess below
                self.log.log(self.clip_id, step_name,
                             f"WARNING: in-process whisper failed "
                             f"({type(e).__name__}: {e}) — subprocess "
                             "fallback")
                self.ctx.pop("_whisper_cache", None)
        cmd = [sys.executable, str(SCRIPTS / "transcribe_words.py"),
               "--input", str(input_path),
               "--model", self.ctx["whisper_model"], "--out", str(out)]
        if self.ctx["language"]:
            cmd += ["--language", self.ctx["language"]]
        rc, dt, _ = self.run_cmd(step_name, cmd)
        if rc != 0 or not valid_json(out):
            self.log.log(self.clip_id, step_name,
                         f"WARNING: transcription failed (rc={rc}) — continuing "
                         "without words (caption/punch skipped)")
            self._mark(step_name, "skipped", dt, "transcription failed")
            return None, 0
        n = self._count_words(out)
        self.log.log(self.clip_id, step_name,
                     f"{n} words from {input_path.name} "
                     f"(model={self.ctx['whisper_model']}, {dt:.1f} s)")
        self._mark(step_name, "done", dt, f"{n} words",
                   outputs=[("json", out)])
        return out, n

    @staticmethod
    def _count_words(path):
        try:
            data = json.loads(Path(path).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return 0
        return sum(len(s.get("words", []))
                   for s in data.get("segments", []))

    def step_transcribe(self):
        words, n = self._transcribe("transcribe", self.cur, "words.json")
        self.words_path, self.words_count = words, n
        return True  # never fatal: without words, caption is skipped

    def step_deadair(self):
        step = "deadair"
        if step in self.ctx["skip_steps"]:
            self.log.log(self.clip_id, step, "skipped (--skip-steps)")
            self._mark(step, "skipped", detail="--skip-steps")
            return True
        out = self.dir / "deadair.mkv"
        report = self.dir / "deadair_report.json"
        if self._step_done(step, [("video", out), ("json", report)]):
            self.log.log(self.clip_id, step, "resume: skipping")
            self._mark(step, "skipped", detail="resume")
            self.cur = out
            self.timeline_changed = self._deadair_changed(report)
            return True
        cmd = [sys.executable, str(SCRIPTS / "remove_deadair.py"),
               "--input", str(self.cur), "--out", str(out),
               "--moments", str(self.ctx["moments_path"]),
               "--moment-index", str(self.index),
               "--report-out", str(report),
               "--intermediate-codec",
               self.ctx["config"]["pipeline"].get(
                   "intermediate_codec", "utvideo")]
        if self.words_path:
            cmd += ["--words", str(self.words_path)]
        rc, dt, _ = self.run_cmd(step, cmd)
        if rc != 0 or not valid_video(out):
            return self._fail(step, "remove_deadair.py failed "
                              f"(rc={rc}) — A/V sync >1 frame or error; "
                              "see logs/deadair.log")
        changed = self._deadair_changed(report)
        self.timeline_changed = self.timeline_changed or changed
        self.log.log(self.clip_id, step,
                     f"{out.name} ({dt:.1f} s; cuts: "
                     f"{'yes' if changed else 'none'} — "
                     f"{'timeline changed, re-transcribing' if changed else 'timeline unchanged'})")
        self._mark(step, "done", dt, f"changed={changed}",
                   outputs=[("video", out), ("json", report)])
        self.cur = out
        return True

    @staticmethod
    def _deadair_changed(report_path):
        try:
            rep = json.loads(Path(report_path).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return True  # report missing: assume changed (safe)
        return len(rep.get("cuts", [])) > 0

    def step_hook(self):
        step = "hook"
        if step in self.ctx["skip_steps"]:
            self.log.log(self.clip_id, step, "skipped (--skip-steps)")
            self._mark(step, "skipped", detail="--skip-steps")
            return True
        out = self.dir / "hook.mkv"
        plan = self.dir / "hook_plan.json"
        if self._step_done(step, [("video", out), ("json", plan)]):
            self.log.log(self.clip_id, step, "resume: skipping")
            self._mark(step, "skipped", detail="resume")
            self.cur = out
            try:
                self.timeline_changed = self.timeline_changed or json.loads(
                    plan.read_text(encoding="utf-8")).get("reorder", False)
            except (OSError, json.JSONDecodeError):
                pass
            return True
        cmd = [sys.executable, str(SCRIPTS / "hook_reorder.py"),
               "--input", str(self.cur),
               "--moments", str(self.ctx["moments_path"]),
               "--moment-index", str(self.index),
               "--out", str(out), "--plan-out", str(plan),
               "--intermediate-codec",
               self.ctx["config"]["pipeline"].get(
                   "intermediate_codec", "utvideo")]
        hs, he = self.moment.get("hook_start"), self.moment.get("hook_end")
        if hs is not None and he is not None:
            cmd += ["--hook-start", str(hs), "--hook-end", str(he)]
        elif self.words_path:
            cmd += ["--words", str(self.words_path)]
        else:
            self.log.log(self.clip_id, step,
                         "skipped: no hook_start/hook_end in the moment "
                         "and no words for automatic detection")
            self._mark(step, "skipped", detail="no hook window")
            return True
        rc, dt, _ = self.run_cmd(step, cmd)
        if rc != 0 or not valid_video(out):
            return self._fail(step, f"hook_reorder.py failed (rc={rc}); "
                              "see logs/hook.log")
        reorder = False
        try:
            reorder = bool(json.loads(plan.read_text(encoding="utf-8"))
                           .get("reorder", False))
        except (OSError, json.JSONDecodeError):
            reorder = True
        self.timeline_changed = self.timeline_changed or reorder
        self.log.log(self.clip_id, step,
                     f"reorder={'yes' if reorder else 'no'} "
                     f"({dt:.1f} s)")
        self._mark(step, "done", dt, f"reorder={reorder}",
                   outputs=[("video", out), ("json", plan)])
        self.cur = out
        return True

    def step_punch(self):
        step = "punch"
        if step in self.ctx["skip_steps"] or not self.words_path:
            self.log.log(self.clip_id, step,
                         "skipped (--skip-steps or no words)")
            self._mark(step, "skipped",
                       detail="--skip-steps" if step in self.ctx["skip_steps"]
                       else "no words")
            return True
        out = self.dir / "punch.mkv"
        report = self.dir / "punch_report.json"
        if self._step_done(step, [("video", out), ("json", report)]):
            self.log.log(self.clip_id, step, "resume: skipping")
            self._mark(step, "skipped", detail="resume")
            self.cur = out
            self._read_punch_report(report)
            return True
        # If the timeline changed, re-transcribe first so punch uses
        # words aligned to the final timeline.
        if self.timeline_changed:
            words2, n2 = self._transcribe("transcribe-final", self.cur,
                                          "words_final.json")
            if words2:
                self.words_path, self.words_count = words2, n2
        cmd = [sys.executable, str(SCRIPTS / "auto_punch.py"),
               "--input", str(self.cur), "--words", str(self.words_path),
               "--out", str(out), "--report-out", str(report),
               "--intermediate-codec",
               self.ctx["config"]["pipeline"].get(
                   "intermediate_codec", "utvideo")]
        rc, dt, _ = self.run_cmd(step, cmd)
        if rc != 0 or not valid_video(out):
            # Punch = enhancement; failure is not fatal — continue without it.
            self.log.log(self.clip_id, step,
                         f"WARNING: auto_punch.py failed (rc={rc}) — "
                         "continuing without punch; see logs/punch.log")
            self._mark(step, "skipped", dt, "auto_punch failed")
            return True
        self._read_punch_report(report)
        self.log.log(self.clip_id, step,
                     f"{len(self.emphasis_times)} emphasis words, "
                     f"punches applied ({dt:.1f} s)")
        self._mark(step, "done", dt, f"{len(self.emphasis_times)} punch",
                   outputs=[("video", out), ("json", report)])
        self.cur = out
        return True

    def _read_punch_report(self, report_path):
        try:
            rep = json.loads(Path(report_path).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            self.emphasis_times = []
            return
        self.emphasis_times = [p for p in rep.get("punches", [])]

    def step_reframe(self):
        """Compute layout parameters (NOT rendering — see module docstring).

        YuNet tracking via reframe.py functions; if model/face absent,
        fall back to a center crop + WARN (clip still proceeds).
        """
        step = "reframe"
        params_path = self.dir / "reframe.json"
        if step in self.ctx["skip_steps"]:
            self.log.log(self.clip_id, step, "skipped (--skip-steps)")
            self._mark(step, "skipped", detail="--skip-steps")
            self.summary["reframe"] = self._default_reframe_params()
            return True
        if self._step_done(step, [("json", params_path)]):
            self.log.log(self.clip_id, step, "resume: skipping")
            self._mark(step, "skipped", detail="resume")
            try:
                self.summary["reframe"] = json.loads(
                    params_path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                self.summary["reframe"] = self._default_reframe_params()
            return True
        params = self._compute_reframe_params()
        params_path.write_text(json.dumps(params, ensure_ascii=False,
                                          indent=2), encoding="utf-8")
        self.summary["reframe"] = params
        self.log.log(self.clip_id, step,
                     f"layout={params['layout']} {params['detail']}")
        self._mark(step, "done", 0.0, params["detail"],
                   outputs=[("json", params_path)])
        return True

    def _default_reframe_params(self):
        layout = self._resolve_layout()
        return {"layout": layout, "face_crop": None, "crop_x": 656,
                "top_crop": None, "bot_crop": None,
                "detail": "default (no tracking)",
                "tracked": False}

    def _resolve_layout(self):
        ctx = self.ctx
        if ctx["layout"]:
            return normalize_layout(ctx["layout"])
        if self.moment.get("layout"):
            return normalize_layout(self.moment["layout"])
        style = ctx.get("style")
        if style:
            return STYLE_LAYOUT.get(style.get("content_type"), "v3-split")
        return normalize_layout(
            ctx["config"]["pipeline"].get("layout_default") or "v3-split")

    def _compute_reframe_params(self):
        layout = self._resolve_layout()
        params = {"layout": layout, "face_crop": None, "crop_x": 656,
                  "top_crop": None, "bot_crop": None,
                  "detail": "fallback: center crop (no tracking)",
                  "tracked": False}
        try:
            refr = load_module("reframe_mod", SCRIPTS / "reframe.py")
            info = refr.ffprobe_info(str(self.cur))
            model = refr.find_model()
            if not model:
                params["detail"] = ("fallback: YuNet model not found "
                                    "(~/.cache/clip-agent-skills/) — center crop")
                return params
            track = refr.sample_track(str(self.cur), model, 1.0)
            faces = [p["face"] for p in track if p.get("face")]
            if not faces:
                params["detail"] = ("fallback: no face detected "
                                    "— center crop")
                return params
            w, h = info["w"], info["h"]
            if layout in ("v3-split", "pip"):
                face = refr.pick_facecam(faces, h)
                params["face_crop"] = refr.face_crop(face, w, h, 858, 540)
                params["detail"] = (f"facecam detected "
                                    f"({len(faces)} samples with faces) -> "
                                    f"{params['face_crop']}")
            elif layout == "vertical-crop":
                med = sorted(faces, key=lambda f: f["x"])[len(faces) // 2]
                cx = med["x"] + med["w"] / 2
                params["crop_x"] = int(max(0, min(w - 608, cx - 304)))
                params["detail"] = (f"subject detected (cx {cx:.0f}) -> "
                                    f"crop-x {params['crop_x']}")
            elif layout == "split-bagi-dua":
                all_faces = [f for p in track for f in p.get("all", [])]
                clusters = refr.cluster_speakers(all_faces)
                if len(clusters) >= 2:
                    top_f = max(clusters[0]["faces"],
                                key=lambda f: f["score"])
                    bot_f = max(clusters[1]["faces"],
                                key=lambda f: f["score"])
                    params["top_crop"] = refr.face_crop(top_f, w, h, 1080, 960)
                    params["bot_crop"] = refr.face_crop(bot_f, w, h, 1080, 960)
                    params["detail"] = "2 speakers detected (cluster-x)"
                elif len(clusters) == 1:
                    f1 = max(clusters[0]["faces"],
                             key=lambda f: f["score"])
                    params["top_crop"] = refr.face_crop(f1, w, h, 1080, 960)
                    params["detail"] = "1 speaker — bottom panel default"
            params["tracked"] = True
            (self.dir / "reframe_track.json").write_text(
                json.dumps({"model": model, "track": track, "info": info},
                           ensure_ascii=False, indent=2, default=str),
                encoding="utf-8")
        except Exception as e:  # noqa: BLE001 — tracking must not be fatal
            params["detail"] = (f"fallback: tracking failed ({e}) — center crop")
        return params

    def step_caption(self):
        step = "caption"
        out = self.dir / "clip.ass"
        if not self.words_path:
            self.log.log(self.clip_id, step,
                         "skipped: no words (no transcription)")
            self._mark(step, "skipped", detail="no words")
            self.summary["ass"] = None
            return True
        if self._step_done(step, [("ass", out)]):
            self.log.log(self.clip_id, step, "resume: skipping")
            self._mark(step, "skipped", detail="resume")
            self.summary["ass"] = str(out)
            return True
        # If the timeline changed and punch did not run (e.g. skipped),
        # the final transcription must still be made here.
        if self.timeline_changed and self.words_path.name != "words_final.json" \
                and "transcribe-final" not in self.summary["steps"]:
            words2, n2 = self._transcribe("transcribe-final", self.cur,
                                          "words_final.json")
            if words2:
                self.words_path, self.words_count = words2, n2
        cmd = [sys.executable, str(SCRIPTS / "make_ass.py"),
               "--words", str(self.words_path),
               "--moments", str(self.ctx["moments_path"]),
               "--moment-index", str(self.index),
               "--platform", self.ctx["platform"],
               "--out", str(out)]
        if self.ctx["preset"]:
            cmd += ["--preset", self.ctx["preset"]]
        rc, dt, _ = self.run_cmd(step, cmd)
        if rc != 0 or not valid_ass(out):
            return self._fail(step, f"make_ass.py failed (rc={rc}); "
                              "see logs/caption.log")
        self.log.log(self.clip_id, step,
                     f"{out.name} preset={self.ctx['preset_resolved']} "
                     f"(platform={self.ctx['platform']}, "
                     f"{self.words_count} words, {dt:.1f} s)")
        self._mark(step, "done", dt, f"preset={self.ctx['preset_resolved']}",
                   outputs=[("ass", out)])
        self.summary["ass"] = str(out)
        return True

    def step_render(self):
        step = "render"
        out = self.dir / "rendered.mkv"
        if self._step_done(step, [("video", out)]):
            self.log.log(self.clip_id, step, "resume: skipping")
            self._mark(step, "skipped", detail="resume")
            self.cur = out
            return True
        params = self.summary.get("reframe") or self._default_reframe_params()
        cmd = [str(SCRIPTS / "render_clip.sh"),
               "--input", str(self.cur),
               "--layout", params["layout"],
               "--output", str(out),
               "--encoding", self.ctx["encoding"],
               "--preset", self.ctx["config"]["pipeline"].get(
                   "render_preset", "veryfast"),
               "--audio-codec", "pcm"]
        if self.summary.get("ass"):
            cmd += ["--ass", self.summary["ass"]]
        if params.get("face_crop"):
            cmd += ["--face-crop", params["face_crop"]]
        if params.get("crop_x") is not None \
                and params["layout"] == "vertical-crop":
            cmd += ["--crop-x", str(params["crop_x"])]
        if params.get("top_crop"):
            cmd += ["--top-crop", params["top_crop"]]
        if params.get("bot_crop"):
            cmd += ["--bot-crop", params["bot_crop"]]
        if self.ctx["config"]["encoding"].get("crf") is not None:
            cmd += ["--crf", str(self.ctx["config"]["encoding"]["crf"])]
        if not wait_for_memory(step, self.ctx["config"], self.log):
            return self._fail(step, "memory guard: not enough free RAM "
                              "to render (see clipkit.log)")
        rc, dt, _ = self.run_cmd(step, cmd)
        self.render_seconds = dt
        if rc != 0 or not valid_video(out):
            return self._fail(step, f"render_clip.sh failed (rc={rc}); "
                              "see logs/render.log")
        self.log.log(self.clip_id, step,
                     f"{out.name} 1080x1920 ({ffprobe_duration(out):.2f} s, "
                     f"render {dt:.1f} s)")
        self._mark(step, "done", dt, f"render {dt:.1f} s",
                   outputs=[("video", out)])
        self.summary["render_seconds"] = round(dt, 2)
        self.cur = out
        return True

    def step_loop(self):
        step = "loop"
        mode = self.ctx["loop_mode"]
        if mode == "none":
            self.log.log(self.clip_id, step, "skipped (loop not requested)")
            self._mark(step, "skipped", detail="--loop-mode none")
            return True
        out = self.dir / "looped.mkv"
        if self._step_done(step, [("video", out)]):
            self.log.log(self.clip_id, step, "resume: skipping")
            self._mark(step, "skipped", detail="resume")
            self.cur = out
            return True
        cmd = [sys.executable, str(SCRIPTS / "loop_ending.py"),
               "--input", str(self.cur), "--mode", mode,
               "--out", str(out), "--intermediate-codec",
               self.ctx["config"]["pipeline"].get(
                   "intermediate_codec", "utvideo")]
        if self.ctx.get("loop_text"):
            cmd += ["--text", self.ctx["loop_text"]]
        rc, dt, _ = self.run_cmd(step, cmd)
        if rc != 0 or not valid_video(out):
            self.log.log(self.clip_id, step,
                         f"WARNING: loop_ending.py failed (rc={rc}) — "
                         "continuing without loop; see logs/loop.log")
            self._mark(step, "skipped", dt, "loop failed")
            return True
        self.log.log(self.clip_id, step, f"loop {mode} -> {out.name}")
        self._mark(step, "done", dt, outputs=[("video", out)])
        self.cur = out
        return True

    def step_loudnorm(self):
        step = "loudnorm"
        out = self.dir / "final.mp4"
        if self._step_done(step, [("video", out)]):
            self.log.log(self.clip_id, step, "resume: skipping")
            self._mark(step, "skipped", detail="resume")
            self.cur = out
            return True
        enc = self.ctx["config"]["encoding"]
        # loudnorm.sh enforces the delivery limit (TP <= true_peak_db) on the
        # output AFTER AAC encoding — and AAC raises TP ~0.3 dB
        # (loudnorm.sh trap: TP=-1 -> measured -0.73). So the
        # --tp passed to the script = limit - 0.5 dB; true_peak_db in config
        # still means the DELIVERY LIMIT (-1.0 dBTP).
        # RETRY: some audio (e.g. strong HF content ~12 kHz in fixture A3)
        # has TP overshoot far above 0.3 dB — output TP can be +1.29
        # dBTP even at --tp -1.5. If verification fails on TRUE PEAK
        # (not loudness), retry with --tp 1 dB lower, max
        # 3 times (floor -6 dB); each attempt is logged.
        tp_arg = round(float(enc["true_peak_db"]) - 0.5, 2)
        last_rc, last_dt = 1, 0.0
        for attempt in range(4):
            rc, dt, log_path = self.run_cmd(step, [
                str(SCRIPTS / "loudnorm.sh"), "--input", str(self.cur),
                "--output", str(out),
                "--target", str(enc["target_lufs"]),
                "--tp", str(tp_arg)])
            last_rc, last_dt = rc, dt
            if rc == 0 and valid_video(out):
                break
            try:
                log_text = Path(log_path).read_text(encoding="utf-8")
            except OSError:
                log_text = ""
            if "measured true peak" not in log_text or attempt == 3:
                break
            # Save the failed attempt's log (run_cmd overwrites logs/loudnorm.log).
            try:
                shutil.copyfile(log_path, self.logs_dir /
                                f"loudnorm-attempt{attempt + 1}.log")
            except OSError:
                pass
            self.log.log(self.clip_id, step,
                         f"WARNING: TP verification failed (--tp {tp_arg}) — "
                         f"retrying with --tp {tp_arg - 1.0}")
            tp_arg = round(tp_arg - 1.0, 2)
        if last_rc != 0 or not valid_video(out):
            return self._fail(step, f"loudnorm.sh failed (rc={last_rc}) "
                              "after --tp retries — see logs/loudnorm.log")
        self.log.log(self.clip_id, step,
                     f"{out.name} ({last_dt:.1f} s; target "
                     f"{enc['target_lufs']} LUFS, TP limit "
                     f"{enc['true_peak_db']} dBTP, script --tp {tp_arg} dB)")
        self._mark(step, "done", dt, outputs=[("video", out)])
        self.cur = out
        self.summary["final"] = str(out)
        return True

    def step_qa(self):
        step = "qa"
        qa_dir = self.dir / "qa"
        qa_dir.mkdir(parents=True, exist_ok=True)
        report = qa_dir / "final_qa_report.json"
        if self._step_done(step, [("json", report)]):
            self.log.log(self.clip_id, step, "resume: skipping")
            self._mark(step, "skipped", detail="resume")
            try:
                self.summary["qa_verdict"] = json.loads(
                    report.read_text(encoding="utf-8")).get("verdict")
            except (OSError, json.JSONDecodeError):
                pass
            return self.summary.get("qa_verdict") in ("PASS",
                                                      "PASS_WITH_WARNINGS")
        # Per-clip moments.json: start=0, end=final duration — so
        # check_moments compares the right window (not the source window
        # already cut by dead-air/hook).
        final_dur = ffprobe_duration(self.cur)
        moments_clip = dict(self.moment)
        moments_clip["start"], moments_clip["end"] = 0.0, round(final_dur, 3)
        for k, default in (("score", 0), ("alasan", "clipkit"),
                           ("hook", moments_clip.get("hook") or ""),
                           ("layout", self.summary.get("reframe", {})
                            .get("layout", "v3-split")),
                           ("risiko_hak_cipta", "rendah")):
            moments_clip.setdefault(k, default)
        moments_clip_path = self.dir / "moments_clip.json"
        moments_clip_path.write_text(json.dumps(
            {"video_id": self.ctx["video_id"],
             "video_title": self.ctx.get("video_title", ""),
             "generated_at": datetime.now().strftime("%Y-%m-%d"),
             "moments": [moments_clip]}, ensure_ascii=False, indent=2),
            encoding="utf-8")
        qcfg = self.ctx["config"]["qa"]
        cmd = [sys.executable, str(QA_CHECK), str(self.cur),
               "--moments", str(moments_clip_path),
               "--platform", self.ctx["platform"],
               "--out-dir", str(qa_dir),
               "--min-duration", str(qcfg["min_duration"]),
               "--loudness-target", str(qcfg["loudness_target"]),
               "--loudness-tol", str(qcfg["loudness_tol"])]
        if self.summary.get("ass"):
            cmd += ["--ass", self.summary["ass"]]
        if self.ctx["preset"]:
            cmd += ["--caption-preset", self.ctx["preset"]]
        if self.ctx["campaign"]:
            cmd += ["--campaign", self.ctx["campaign"]]
        rc, dt, _ = self.run_cmd(step, cmd)
        verdict = None
        if valid_json(report):
            verdict = json.loads(report.read_text(
                encoding="utf-8")).get("verdict")
        self.summary["qa_verdict"] = verdict
        self.summary["qa_report"] = str(report)
        if verdict == "PASS_WITH_WARNINGS" \
                and qcfg.get("fail_on_warn"):
            return self._fail(step, "qa_check PASS_WITH_WARNINGS but "
                              "qa.fail_on_warn=true — treating as failed; "
                              f"see {report}")
        if verdict in ("PASS", "PASS_WITH_WARNINGS"):
            self.log.log(self.clip_id, step,
                         f"{verdict} ({dt:.1f} s; report {report.name})")
            self._mark(step, "done", dt, verdict,
                       outputs=[("json", report)])
            return True
        return self._fail(step, f"qa_check verdict={verdict} (rc={rc}) — "
                          f"fix the FAIL items in {report} then --resume")

    def step_package(self):
        step = "package"
        out_dir = self.dir / "upload_package" / self.clip_id
        meta_path = out_dir / "metadata.json"
        if self._step_done(step, [("json", meta_path),
                                  ("video", out_dir / "video.mp4")]):
            self.log.log(self.clip_id, step, "resume: skipping")
            self._mark(step, "skipped", detail="resume")
            self.summary["package"] = str(out_dir)
            return True
        try:
            up = load_module("upload_package_mod",
                             SCRIPTS / "upload_package.py")
        except (OSError, ImportError) as e:
            return self._fail(step, f"cannot import upload_package.py: {e}")
        platforms = ((self.ctx["platform"],)
                     if self.ctx["platform"] != "auto"
                     else ("youtube", "tiktok", "instagram"))
        final_dur = ffprobe_duration(self.cur)
        try:
            result = up.build_package(
                str(self.cur), str(out_dir), self.clip_id,
                self.moment, final_dur, platforms=platforms,
                emphasis_times=tuple(self.emphasis_times),
                title=self.ctx.get("title"),
                hashtags=self.ctx.get("hashtags"),
                schedule=self.ctx.get("schedule") or "19:00",
                description=self.ctx.get("description"))
        except Exception as e:  # noqa: BLE001 — report, no raw traceback
            return self._fail(step, f"build_package() failed: {e}")
        self.log.log(self.clip_id, step,
                     f"upload package at {out_dir} "
                     f"(files: {', '.join(result['files'])})")
        self._mark(step, "done", 0.0, str(out_dir),
                   outputs=[("json", meta_path),
                            ("video", out_dir / "video.mp4")])
        self.summary["package"] = str(out_dir)
        return True

    # -- orchestration -------------------------------------------------
    def run(self):
        t0 = time.monotonic()
        order = [("fetch", self.step_fetch),
                 ("window", self.step_window),
                 ("transcribe", self.step_transcribe),
                 ("deadair", self.step_deadair),
                 ("hook", self.step_hook),
                 ("punch", self.step_punch),
                 ("reframe", self.step_reframe),
                 ("caption", self.step_caption),
                 ("render", self.step_render),
                 ("loop", self.step_loop),
                 ("loudnorm", self.step_loudnorm),
                 ("qa", self.step_qa),
                 ("package", self.step_package)]
        ok = True
        for name, fn in order:
            if self.ctx["dry_run"]:
                continue
            try:
                if not fn():
                    ok = False
                    break
            except Exception as e:  # noqa: BLE001 — one clip failing != crash
                self._fail(name, f"exception: {e}")
                ok = False
                break
        # Final A/V sync (§5.2 pass criterion): video/audio stream difference.
        final = self.dir / "final.mp4"
        av_diff, vdur = (None, 0.0)
        if valid_video(final):
            av_diff, vdur = ffprobe_av_diff(final)
            fps = ffprobe_fps(final)
            tol = 1.0 / fps + 0.02
            self.summary["av_diff_sec"] = (round(av_diff, 4)
                                           if av_diff is not None else None)
            self.summary["av_sync_ok"] = bool(
                av_diff is not None and av_diff <= tol)
            self.summary["av_sync_method"] = "decoded"
            self.summary["final_duration_sec"] = round(vdur, 3)
            self.log.log(self.clip_id, "av-sync",
                         f"decoded video/audio duration difference {av_diff} s "
                         f"(tolerance 1 frame + 0.02 = {tol:.3f}) — "
                         f"{'OK' if self.summary['av_sync_ok'] else 'FAILED'}")
        self.summary["status"] = "ok" if ok else "failed"
        self.summary["words_count"] = self.words_count
        self.summary["words_path"] = (str(self.words_path)
                                      if self.words_path else None)
        self.summary["total_seconds"] = round(time.monotonic() - t0, 2)
        if ok and not self.ctx["config"]["pipeline"].get(
                "keep_intermediates", True):
            for name in ("source.mp4", "window.mkv", "deadair.mkv",
                         "hook.mkv", "punch.mkv", "rendered.mkv",
                         "looped.mkv", "window.mp4", "deadair.mp4",
                         "hook.mp4", "punch.mp4", "rendered.mp4",
                         "looped.mp4"):
                try:
                    (self.dir / name).unlink(missing_ok=True)
                except OSError:
                    pass
            self.log.log(self.clip_id, "clipkit",
                         "intermediates deleted (keep_intermediates=false; "
                         "final.mp4 + logs + qa + package kept)")
        (self.dir / "summary.json").write_text(
            json.dumps(self.summary, ensure_ascii=False, indent=2),
            encoding="utf-8")
        self.log.log(self.clip_id, "clipkit",
                     f"done: status={self.summary['status']} "
                     f"({self.summary['total_seconds']} s)")
        return ok


# ---------------------------------------------------------------------------
# Moments + batch + CLI
# ---------------------------------------------------------------------------

def load_moments(path):
    """Read moments.json; minimal validation. Returns (data, moments)."""
    if not os.path.exists(path):
        raise ValueError(f"moments.json not found: {path}")
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        raise ValueError(f"invalid moments.json ({path}): {e}")
    moments = data.get("moments") if isinstance(data, dict) else None
    if not isinstance(moments, list) or not moments:
        raise ValueError(
            f"moments.json {path}: needs a non-empty 'moments' list "
            "(youtube-clipping schema: video_id, moments[] with "
            "start/end/score/alasan/hook/layout/risiko_hak_cipta)")
    for i, m in enumerate(moments):
        if not isinstance(m, dict):
            raise ValueError(f"moments.json: moments[{i}] is not an object")
        for k in ("start", "end"):
            if not _is_num(m.get(k)):
                raise ValueError(
                    f"moments.json: moments[{i}].{k} = {m.get(k)!r} "
                    f"(expected: seconds number)")
        if not m["end"] > m["start"]:
            raise ValueError(
                f"moments.json: moments[{i}] end ({m['end']}) must be > start "
                f"({m['start']})")
        if m["end"] - m["start"] < 1:
            raise ValueError(
                f"moments.json: moments[{i}] duration "
                f"{m['end'] - m['start']:.2f} s < 1 s")
    return data, moments


def run_find_moments(ctx):
    """Generate moments.json via find_moments.py (--find-moments flag)."""
    out = Path(ctx["out_dir"]) / "moments.json"
    cmd = [sys.executable, str(FIND_MOMENTS), "--url", ctx["url"],
           "--out", str(out)]
    cfg = ctx["config"]["find_moments"]
    if ctx["config_path"]:
        cmd += ["--config", str(ctx["config_path"])]
    if cfg.get("layout_default"):
        cmd += ["--layout", cfg["layout_default"]]
    if cfg.get("content_type"):
        cmd += ["--content-type", cfg["content_type"]]
    print(f"[clipkit] [find-moments] $ {' '.join(cmd)}", flush=True)
    proc = subprocess.run(cmd, env=script_env(), text=True)
    if proc.returncode != 0 or not valid_json(out):
        raise ValueError("find_moments.py failed — create moments.json manually "
                         "(see youtube-clipping) then run again")
    return out


def build_plan(ctx, moments):
    """Execution plan (for --dry-run): list of dicts per clip."""
    plan = []
    for i, m in enumerate(moments):
        clip_id = slug(m.get("id") or f"{ctx['video_id']}-{i:02d}")
        steps = []
        for name in STEPS:
            if name in ctx["skip_steps"]:
                steps.append(f"{name} (skipped --skip-steps)")
            elif name == "loop" and ctx["loop_mode"] == "none":
                steps.append("loop (skipped — not requested)")
            elif name == "caption" and ctx.get("no_words_note"):
                steps.append(f"{name} (skipped if no words)")
            else:
                steps.append(name)
        plan.append({"clip_id": clip_id, "moment_index": i,
                     "window": [m["start"], m["end"]],
                     "duration": round(m["end"] - m["start"], 2),
                     "layout": ctx["layout"] or m.get("layout")
                     or ctx["config"]["pipeline"].get("layout_default"),
                     "steps": steps})
    return plan


def build_parser():
    ap = argparse.ArgumentParser(
        prog="clipkit.py",
        description="clip-production pipeline orchestrator: one command "
                    "from URL/moments.json to final clip + upload package.")
    ap.add_argument("--moments", default=None,
                    help="moments.json (youtube-clipping). Required unless "
                         "--find-moments.")
    ap.add_argument("--moment-index", type=int, default=0,
                    help="moment index to process (default 0)")
    ap.add_argument("--all", action="store_true",
                    help="batch: process ALL moments in moments.json "
                         "(sequential, concurrency 1)")
    ap.add_argument("--source", default=None,
                    help="local video file (instead of --url; for local "
                         "tests / fixtures)")
    ap.add_argument("--url", default=None,
                    help="YouTube video/stream URL (downloaded by fetch_source.sh)")
    ap.add_argument("--out-dir", default=None,
                    help="output folder (default: pipeline.workdir in config)")
    ap.add_argument("--config", default=None,
                    help="config.yaml (schema: config.schema.yaml)")
    ap.add_argument("--style", default=None, choices=list(STYLE_NAMES),
                    help="editing-advanced style preset (picks default layout "
                         "+ caption preset; default from config)")
    ap.add_argument("--platform", default="auto", choices=list(PLATFORMS),
                    help="target platform (D6): shorts -> shorts-only "
                         "preset; tiktok/reels/auto -> cross-post")
    ap.add_argument("--preset", default=None, choices=list(CAPTION_PRESETS),
                    help="explicit caption preset (wins over --platform)")
    ap.add_argument("--layout", default=None,
                    help="forced layout (v3-split|vertical-crop|split-bagi-dua|"
                         "blur-bg|pip; wins over moment/style/config)")
    ap.add_argument("--whisper-model", default=None, choices=list(WHISPER_MODELS),
                    help="Whisper model (config default: small = timing reference)")
    ap.add_argument("--language", default=None,
                    help="transcription language code (en/id/etc; empty = auto)")
    ap.add_argument("--encoding", default=None, choices=("crf", "bitrate"),
                    help="render encoding (bitrate = official YouTube target)")
    ap.add_argument("--campaign", default=None, choices=list(CAMPAIGNS),
                    help="Whop campaign for qa_check compliance checks")
    ap.add_argument("--find-moments", action="store_true",
                    help="generate moments.json first via find_moments.py "
                         "(needs --url)")
    ap.add_argument("--skip-steps", default="",
                    help="optional steps to skip, comma-separated "
                         "(deadair,hook,punch,reframe,loop)")
    ap.add_argument("--loop-mode", default="none",
                    choices=("none", "crossfade", "closing-line"),
                    help="loop ending (default none)")
    ap.add_argument("--loop-text", default=None,
                    help="closing line (closing-line mode)")
    ap.add_argument("--title", default=None, help="upload package title")
    ap.add_argument("--description", default=None,
                    help="upload package description")
    ap.add_argument("--hashtags", default=None,
                    help="upload package hashtags, comma-separated")
    ap.add_argument("--schedule", default=None,
                    help="WIB posting schedule (default 19:00)")
    ap.add_argument("--dry-run", action="store_true",
                    help="show the plan without executing")
    ap.add_argument("--resume", action="store_true",
                    help="skip finished + valid steps")
    ap.add_argument("--version", action="store_true",
                    help="show version and exit")
    return ap


def main(argv=None):
    ap = build_parser()
    args = ap.parse_args(argv)
    if args.version:
        print(f"clipkit {VERSION}")
        return 0
    t_start = time.monotonic()

    # --- config ---
    try:
        config, config_label, config_warnings = load_config(args.config)
    except (ValueError, RuntimeError) as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2
    for w in config_warnings:
        print(f"WARNING: {w}", file=sys.stderr)
    ensure_tmpdir(config)  # Step 0: temp files on disk, not tmpfs /tmp
    if args.style is None:
        args.style = config["styles"].get("default")
    style = None
    if args.style:
        try:
            style = resolve_style(
                args.style, config["styles"].get("dir"))
        except ValueError as e:
            print(f"ERROR: {e}", file=sys.stderr)
            return 2
    # Final caption preset: style -> config -> platform (D6); --preset wins.
    preset_arg = args.preset or config["caption"].get("preset")
    try:
        preset_resolved = resolve_preset(preset_arg, args.platform)
    except ValueError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2
    if style and not preset_arg:
        preset_resolved = style["caption"]["preset"]
        preset_arg = preset_resolved
    skip_steps = ({s.strip() for s in args.skip_steps.split(",") if s.strip()}
                  | set(config["pipeline"].get("skip_steps") or []))
    bad_skip = skip_steps - set(SKIPPABLE)
    if bad_skip:
        print(f"ERROR: --skip-steps must not contain {sorted(bad_skip)} "
              f"(only allowed: {sorted(SKIPPABLE)})", file=sys.stderr)
        return 2
    if not args.source and not args.url:
        print("ERROR: give --source FILE or --url URL", file=sys.stderr)
        return 2
    if args.source and args.url:
        print("ERROR: --source and --url must not be used together",
              file=sys.stderr)
        return 2

    out_dir = Path(args.out_dir or config["pipeline"].get("workdir")
                   or "clipkit-out").expanduser()
    ctx = {"config": config, "config_path": args.config,
           "config_label": config_label, "style": style,
           "platform": args.platform, "preset": preset_arg,
           "preset_resolved": preset_resolved,
           "layout": args.layout,
           "whisper_model": args.whisper_model
           or config["pipeline"].get("whisper_model") or "small",
           "language": args.language
           or config["pipeline"].get("whisper_language"),
           "encoding": args.encoding
           or config["pipeline"].get("encoding") or "crf",
           "campaign": args.campaign, "skip_steps": skip_steps,
           "loop_mode": args.loop_mode, "loop_text": args.loop_text,
           "title": args.title, "description": args.description,
           "hashtags": ([h.strip() for h in args.hashtags.split(",")
                         if h.strip()] if args.hashtags else None),
           "schedule": args.schedule,
           "dry_run": args.dry_run, "resume": args.resume,
           "out_dir": str(out_dir), "source": args.source,
           "url": args.url}
    out_dir.mkdir(parents=True, exist_ok=True)

    # --- moments ---
    moments_path = args.moments
    if args.find_moments:
        if not args.url:
            print("ERROR: --find-moments needs --url", file=sys.stderr)
            return 2
        try:
            moments_path = str(run_find_moments(ctx))
        except ValueError as e:
            print(f"ERROR: {e}", file=sys.stderr)
            return 2
    if not moments_path:
        print("ERROR: give --moments FILE or --find-moments --url URL",
              file=sys.stderr)
        return 2
    try:
        data, moments = load_moments(moments_path)
    except ValueError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2
    ctx["moments_path"] = moments_path
    ctx["video_id"] = slug(data.get("video_id") or "video")
    ctx["video_title"] = data.get("video_title") or ""
    indices = list(range(len(moments))) if args.all else [args.moment_index]
    for i in indices:
        if not 0 <= i < len(moments):
            print(f"ERROR: --moment-index {i} outside 0..{len(moments) - 1}",
                  file=sys.stderr)
            return 2
    selected = [moments[i] for i in indices]

    # --- plan header ---
    print(f"clipkit {VERSION} — config: {config_label}")
    print(f"  style: {args.style or '-'} "
          f"(caption preset: {preset_resolved}, platform: {args.platform})")
    print(f"  source: {args.source or args.url}")
    print(f"  out-dir: {out_dir} | momen: "
          f"{[i for i in indices]} of {len(moments)}")
    if args.dry_run:
        plan = build_plan(ctx, selected)
        print("DRY-RUN — plan (nothing executed):")
        for item in plan:
            print(f"  [{item['clip_id']}] window {item['window'][0]}-"
                  f"{item['window'][1]} s ({item['duration']} s), "
                  f"layout={item['layout']}")
            print(f"    steps: {' -> '.join(item['steps'])}")
        print("  per-step commands are recorded in <clip-dir>/logs/ during "
              "real runs; resume uses <clip-dir>/state.json.")
        return 0

    # --- sequential batch (concurrency 1 — tight RAM) ---
    results = []
    for moment, idx in zip(selected, indices):
        runner = ClipRunner(ctx, moment, idx)
        ok = runner.run()
        results.append({"clip_id": runner.clip_id, "moment_index": idx,
                        "status": runner.summary["status"],
                        "final": runner.summary.get("final"),
                        "qa_verdict": runner.summary.get("qa_verdict"),
                        "render_seconds": runner.summary.get("render_seconds"),
                        "av_diff_sec": runner.summary.get("av_diff_sec"),
                        "av_sync_ok": runner.summary.get("av_sync_ok"),
                        "total_seconds": runner.summary.get("total_seconds"),
                        "package": runner.summary.get("package")})
    run_summary = {"clipkit_version": VERSION, "config": config_label,
                   "style": args.style, "platform": args.platform,
                   "preset": preset_resolved,
                   "total_seconds": round(time.monotonic() - t_start, 2),
                   "clips": results}
    (out_dir / "run_summary.json").write_text(
        json.dumps(run_summary, ensure_ascii=False, indent=2),
        encoding="utf-8")
    print(f"\nclipkit done ({run_summary['total_seconds']} s):")
    for r in results:
        print(f"  [{r['clip_id']}] status={r['status']} "
              f"qa={r['qa_verdict']} render={r['render_seconds']} s "
              f"av_diff={r['av_diff_sec']} s "
              f"(sync={'OK' if r['av_sync_ok'] else 'FAILED'}) "
              f"-> {r['final'] or '-'}")
    print(f"  summary: {out_dir / 'run_summary.json'}")
    failed = [r for r in results if r["status"] != "ok"]
    if failed:
        print(f"FAILED: {len(failed)} of {len(results)} clips — "
              "see <clip-dir>/clipkit.log + summary.json; "
              "fix then rerun with --resume.",
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
