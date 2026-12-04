#!/usr/bin/env python3
"""clipkit.py — orkestrator satu perintah pipeline clip-production (v3, G1).

Satu perintah mengubah satu momen (atau satu batch momen dari
``moments.json``) menjadi klip vertikal final + paket upload, tanpa
intervensi manual:

    fetch -> window -> transcribe -> dead-air/filler -> hook reorder
    -> auto-punch -> reframe (parameter) -> caption -> render
    -> loop (opsional) -> loudnorm -> qa_check -> paket upload

Aturan yang diwarisi (jangan dilanggar — lihat SKILL.md §6 / perangkap.md):
  - ffmpeg TIDAK BISA buka URL Google Video — selalu download dulu (yt-dlp).
  - Subtitle bergeser bila output-seeking + filter ass: pre-trim sumber ke
    file bersih dulu, render TANPA seeking, ASS berbasis waktu 0.
  - Whisper: model "small" = acuan timing ("base" meleset ~4,5 dtk);
    PyAV rusak — transcribe_words.py memakai numpy via `wave`, bukan path.
  - Render DETACHED bila lama (nohup); JANGAN `pkill -f <pattern>` bila
    pattern-nya ada di command line sendiri. Concurrency render = 1
    (RAM ketat); jangan render + Whisper bersamaan.
  - Preset caption default = cross-post (disamakan make_ass <-> qa_check);
    --platform memilih preset otomatis (D6): shorts -> shorts-only,
    tiktok/reels/auto -> cross-post; --preset eksplisit menang.

Dua hal yang clipkit lakukan SECARA SADAR berbeda dari urutan teks di atas:
  1. Transkripsi diulang bila timeline berubah. Dead-air dan hook reorder
     menggeser waktu; kata dari transkripsi pertama jadi tidak sejajar
     lagi. Bila keduanya tidak mengubah timeline, transkripsi hanya
     sekali. Punch + caption SELALU memakai kata yang sejajar dengan
     timeline akhir (transkripsi kedua bila ada).
  2. Reframe TIDAK me-render. `reframe.py` me-render video vertikal penuh
     dan `render_clip.sh` juga me-render layout — menjalankan keduanya
     berarti layout ganda. clipkit hanya menghitung parameter reframe
     (face-crop / crop-x / top-bot crop dari tracking YuNet via fungsi
     `reframe.py`) lalu `render_clip.sh` yang menerapkan layout SEKALI.

Resume: `--resume` melewati langkah yang sudah selesai BILA output-nya
ada + valid (video: ffprobe durasi > 0; JSON: bisa di-parse; ASS:
mengandung [Script Info]). Status tiap langkah dicatat di
`<clip-dir>/state.json`. Tanpa `--resume`, semua langkah dijalankan ulang.

Log: tiap langkah menulis stdout/stderr ke `<clip-dir>/logs/<langkah>.log`
dan satu baris ringkas ke `<clip-dir>/clipkit.log` + stdout. Aman nohup:
`nohup ./clipkit.py ... > run.log 2>&1 &` — tidak ada input interaktif.

Konfigurasi: `--config config.yaml` (lihat `config.schema.yaml` untuk
skema + pesan error; `config.example.yaml` untuk contoh nilai). Tanpa
`--config`, dipakai default bawaan ( = nilai contoh).

Status: [teruji] 2026-12-04 — 1 klip end-to-end (B1, v3-split) + batch
2 momen (A3) lolos qa_check; lihat tests/test_clipkit.py.
"""

import argparse
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

VERSION = "3.0.0"
# Paket user-site (faster-whisper/opencv/pytest) hidup di luar sys.path
# python3 sistem — clipkit harus bisa mengimpor cv2 sendiri untuk langkah
# reframe (in-process, bukan subprocess). Subprocess tetap memakai
# script_env() yang menambahkan path yang sama ke PYTHONPATH.
_USER_SITE = Path.home() / ".local" / "lib" / "python3.12" / "site-packages"
if _USER_SITE.is_dir() and str(_USER_SITE) not in sys.path:
    sys.path.insert(0, str(_USER_SITE))
# Langkah pipeline (nama kanonik; dipakai --skip-steps + state.json).
STEPS = ("fetch", "window", "transcribe", "deadair", "hook", "punch",
         "reframe", "caption", "render", "loop", "loudnorm", "qa",
         "package")
# Langkah yang boleh dilewati via --skip-steps (inti pipeline tidak boleh).
SKIPPABLE = ("deadair", "hook", "punch", "reframe", "loop")
PLATFORMS = ("shorts", "tiktok", "reels", "auto")
STYLE_NAMES = ("podcast-clean", "gaming-hype", "fakta-listicle",
               "musik-perform", "storytelling")
LAYOUTS = ("v3-split", "vertical-crop", "split-bagi-dua", "blur-bg", "pip")
# Normalisasi nilai `layout` dari moments.json (sering disingkat "v3").
LAYOUT_ALIASES = {"v3": "v3-split", "vertical": "vertical-crop",
                  "split": "split-bagi-dua", "blur": "blur-bg"}
CONTENT_LAYOUT = {"stream": "v3-split", "podcast": "split-bagi-dua",
                  "production": "vertical-crop", "wide": "blur-bg"}
# Layout default per content_type preset gaya (find_moments hanya memetakan
# stream/podcast/production/wide — gaya gaming/fakta/musik/storytelling
# dipetakan di sini; layout momen/--layout tetap menang atas ini).
STYLE_LAYOUT = {"podcast": "split-bagi-dua", "gaming": "v3-split",
                "fakta-listicle": "vertical-crop",
                "musik-perform": "vertical-crop",
                "storytelling": "vertical-crop"}
# Bobot find_moments W1 (disalin dari find_moments.py DEFAULT_WEIGHTS —
# bila berubah di sana, samakan di sini + config.schema.yaml).
DEFAULT_WEIGHTS = {"heatmap": 0.30, "audio_energy": 0.20,
                   "transcript": 0.20, "laugh_shout_burst": 0.10,
                   "scene_change": 0.10, "comments": 0.10}
DEFAULT_WINDOW = {"target_seconds": 45.0, "min_seconds": 8.0,
                  "max_seconds": 180.0, "preroll_seconds": 1.5}
WHISPER_MODELS = ("tiny", "base", "small", "medium", "large")
CAPTION_PRESETS = ("shorts-only", "cross-post")
CAMPAIGNS = ("mumford", "ella", "slash")
TECHNIQUE_IDS = tuple("abcdefghijklmnop")  # teknik editing-advanced (a)-(p)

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
                 "keep_intermediates": True},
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
# Util umum
# ---------------------------------------------------------------------------

def load_module(name, path):
    """Muat satu skrip repo sebagai modul (tanpa mengeksekusi main-nya)."""
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def script_env(extra=None):
    """Env subprocess: PYTHONPATH + user-site (faster-whisper/opencv)."""
    env = dict(os.environ)
    parts = [p for p in env.get("PYTHONPATH", "").split(os.pathsep) if p]
    user_site = Path.home() / ".local" / "lib" / "python3.12" / "site-packages"
    if user_site.is_dir() and str(user_site) not in parts:
        parts.append(str(user_site))
    env["PYTHONPATH"] = os.pathsep.join(parts)
    if extra:
        env.update(extra)
    return env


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
    """Durasi audio TER-DECODE (detik) — dihitung dari jumlah sampel WAV.

    Durasi stream audio di MP4 menghitung priming/padding AAC (~0,02-0,12
    dtk) sehingga selisih durasi stream video-vs-audio BUKAN ukuran sync
    (teruji e2e B1: stream audio 19,800 dtk vs video 19,683 dtk, padahal
    cross-correlation waveform = lag 0 sampel dan jumlah sampel ter-decode
    sama persis dengan render pra-loudnorm — sync persis). Bahkan `time=`
    progres ffmpeg mengikuti timestamp container (19,80), bukan sampel.
    Satu-satunya ukuran jujur: decode ke WAV lalu hitung frame.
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
    """Selisih durasi video (ffprobe) vs audio ter-decode (detik).

    Kembalikan (selisih, durasi_video). None bila audio tidak ada /
    tidak bisa diukur (maka av_sync_ok=False — bukan diasumsikan OK).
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
    if a is None:  # fallback: durasi stream (kasar, termasuk padding AAC)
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
    """Baca YAML; kembalikan dict ({} bila file kosong)."""
    try:
        import yaml
    except ImportError as e:
        raise RuntimeError(
            "config YAML butuh PyYAML (pip install pyyaml) — "
            f"tidak terpasang: {e}")
    with open(path, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    if data is None:
        return {}
    if not isinstance(data, dict):
        raise ValueError(
            f"config {path}: isi harus mapping YAML di level atas, "
            f"bukan {type(data).__name__}")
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
# Validasi config (config.schema.yaml) — pesan error menyebut field +
# nilai salah + yang diharapkan.
# ---------------------------------------------------------------------------

def _is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _err(errors, field, value, expected):
    errors.append(f"{field} = {value!r} (diharapkan: {expected})")


def validate_config(data):
    """Validasi dict config. Kembalikan (errors, warnings) — list string.

    errors: config TIDAK BOLEH dipakai (clipkit berhenti, exit 2).
    warnings: dipakai tapi ada yang janggal (dicetak, lanjut jalan).
    Bagian accounts/channels/paths/tools/posting/tts (config.example.yaml
    lama) tidak divalidasi di sini — ditoleransi apa adanya.
    """
    errors, warnings = [], []
    if not isinstance(data, dict):
        return [f"config: isi harus mapping YAML, bukan "
                f"{type(data).__name__}"], warnings
    known_sections = {"pipeline", "find_moments", "styles", "caption",
                      "encoding", "qa"}
    tolerated = {"accounts", "channels", "paths", "tools", "posting", "tts"}
    for key in data:
        if key not in known_sections and key not in tolerated:
            warnings.append(f"config: bagian tidak dikenal '{key}' — diabaikan")
    for section in known_sections:
        if section in data and not isinstance(data[section], dict):
            _err(errors, f"config.{section}", data[section],
                 "mapping (bagian YAML)")
    if errors:
        return errors, warnings

    # --- pipeline ---
    p = data.get("pipeline") or {}
    _check_keys(errors, "pipeline", p, {"workdir", "concurrency",
                 "whisper_model", "whisper_language", "layout_default",
                 "preroll_seconds", "encoding", "skip_steps",
                 "keep_intermediates"})
    if "workdir" in p and not isinstance(p["workdir"], str):
        _err(errors, "pipeline.workdir", p["workdir"], "string path")
    if "concurrency" in p:
        if not isinstance(p["concurrency"], int) \
                or isinstance(p["concurrency"], bool) \
                or p["concurrency"] != 1:
            _err(errors, "pipeline.concurrency", p["concurrency"],
                 "1 (render concurrency 1 — RAM ketat, jangan render + "
                 "Whisper bersamaan)")
    if "whisper_model" in p and p["whisper_model"] not in WHISPER_MODELS:
        _err(errors, "pipeline.whisper_model", p["whisper_model"],
             f"salah satu dari {list(WHISPER_MODELS)}")
    if "whisper_language" in p and p["whisper_language"] is not None \
            and not isinstance(p["whisper_language"], str):
        _err(errors, "pipeline.whisper_language", p["whisper_language"],
             "kode bahasa string (mis. 'en', 'id') atau null (auto-detect)")
    if "layout_default" in p and p["layout_default"] not in LAYOUTS:
        _err(errors, "pipeline.layout_default", p["layout_default"],
             f"salah satu dari {list(LAYOUTS)}")
    if "preroll_seconds" in p and (not _is_num(p["preroll_seconds"])
                                   or not 0 <= p["preroll_seconds"] <= 10):
        _err(errors, "pipeline.preroll_seconds", p["preroll_seconds"],
             "angka 0 s.d. 10 (perangkap (a): fetch minta start 10 dtk "
             "lebih awal)")
    if "encoding" in p and p["encoding"] not in ("crf", "bitrate"):
        _err(errors, "pipeline.encoding", p["encoding"], "'crf' atau 'bitrate'")
    if "skip_steps" in p:
        if not isinstance(p["skip_steps"], list) or any(
                s not in SKIPPABLE for s in p["skip_steps"]):
            _err(errors, "pipeline.skip_steps", p["skip_steps"],
                 f"list dari {list(SKIPPABLE)}")
    if "keep_intermediates" in p \
            and not isinstance(p["keep_intermediates"], bool):
        _err(errors, "pipeline.keep_intermediates",
             p["keep_intermediates"], "true/false")

    # --- find_moments ---
    fm = data.get("find_moments") or {}
    _check_keys(errors, "find_moments", fm, {"weights", "window",
                 "layout_default", "content_type", "yt_dlp"})
    if "weights" in fm:
        w = fm["weights"]
        if not isinstance(w, dict):
            _err(errors, "find_moments.weights", w, "mapping nama-sinyal: bobot")
        else:
            for k, v in w.items():
                if k not in DEFAULT_WEIGHTS:
                    _err(errors, f"find_moments.weights.{k}", k,
                         f"salah satu dari {sorted(DEFAULT_WEIGHTS)}")
                elif not _is_num(v) or not 0 <= v <= 1:
                    _err(errors, f"find_moments.weights.{k}", v,
                         "angka 0 s.d. 1")
            total = sum(v for v in w.values() if _is_num(v))
            if total <= 0:
                _err(errors, "find_moments.weights (jumlah)", total,
                     "jumlah bobot > 0")
            elif abs(total - 1.0) > 0.01:
                warnings.append(
                    f"find_moments.weights: jumlah bobot {total:.3f} bukan "
                    "1.0 — find_moments.py menormalisasi otomatis")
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
                         "angka >= 0")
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
                     f"antara min_seconds ({win['min_seconds']}) dan "
                     f"max_seconds ({win['max_seconds']})")
            if _is_num(win.get("min_seconds")) and win["min_seconds"] < 8:
                warnings.append(
                    "find_moments.window.min_seconds "
                    f"= {win['min_seconds']} < 8 — di bawah minimum campaign "
                    "Whop (8 dtk); klip bisa ditolak campaign")
            if _is_num(win.get("max_seconds")) and win["max_seconds"] > 180:
                _err(errors, "find_moments.window.max_seconds",
                     win["max_seconds"], "<= 180 (maksimum Shorts 3 menit)")
    if "layout_default" in fm and fm["layout_default"] not in LAYOUTS:
        _err(errors, "find_moments.layout_default", fm["layout_default"],
             f"salah satu dari {list(LAYOUTS)}")
    if "content_type" in fm and fm["content_type"] is not None \
            and fm["content_type"] not in CONTENT_LAYOUT:
        _err(errors, "find_moments.content_type", fm["content_type"],
             f"salah satu dari {sorted(CONTENT_LAYOUT)} atau null")
    if "yt_dlp" in fm and fm["yt_dlp"] is not None \
            and not isinstance(fm["yt_dlp"], str):
        _err(errors, "find_moments.yt_dlp", fm["yt_dlp"],
             "string path/binary yt-dlp atau null")

    # --- styles ---
    st = data.get("styles") or {}
    _check_keys(errors, "styles", st, {"default", "dir"})
    if "default" in st and st["default"] not in STYLE_NAMES:
        _err(errors, "styles.default", st["default"],
             f"salah satu dari {list(STYLE_NAMES)}")
    if "dir" in st and st["dir"] is not None \
            and not isinstance(st["dir"], str):
        _err(errors, "styles.dir", st["dir"], "string path atau null")

    # --- caption ---
    cap = data.get("caption") or {}
    _check_keys(errors, "caption", cap, {"preset", "font", "size_px",
                 "max_words_per_chunk", "playres_x", "playres_y",
                 "presets"})  # presets: detail dua varian (warisan contoh)
    if "preset" in cap and cap["preset"] is not None \
            and cap["preset"] not in CAPTION_PRESETS:
        _err(errors, "caption.preset", cap["preset"],
             f"salah satu dari {list(CAPTION_PRESETS)} atau null")
    if "font" in cap and not isinstance(cap["font"], str):
        _err(errors, "caption.font", cap["font"], "string nama font")
    if "size_px" in cap and (not isinstance(cap["size_px"], int)
                             or isinstance(cap["size_px"], bool)
                             or not 40 <= cap["size_px"] <= 200):
        _err(errors, "caption.size_px", cap["size_px"],
             "integer 40 s.d. 200 (lihat styles/README.md)")
    if "max_words_per_chunk" in cap \
            and (not isinstance(cap["max_words_per_chunk"], int)
                 or isinstance(cap["max_words_per_chunk"], bool)
                 or not 1 <= cap["max_words_per_chunk"] <= 5):
        _err(errors, "caption.max_words_per_chunk",
             cap["max_words_per_chunk"], "integer 1 s.d. 5")
    for k in ("playres_x", "playres_y"):
        if k in cap and (not isinstance(cap[k], int)
                         or isinstance(cap[k], bool) or cap[k] <= 0):
            _err(errors, f"caption.{k}", cap[k], "integer > 0")

    # --- encoding ---
    enc = data.get("encoding") or {}
    _check_keys(errors, "encoding", enc, {"mode", "crf",
                 "audio_bitrate_kbps", "target_lufs", "true_peak_db"})
    if "mode" in enc and enc["mode"] not in ("crf", "bitrate"):
        _err(errors, "encoding.mode", enc["mode"], "'crf' atau 'bitrate'")
    if "crf" in enc and (not isinstance(enc["crf"], int)
                         or isinstance(enc["crf"], bool)
                         or not 0 <= enc["crf"] <= 51):
        _err(errors, "encoding.crf", enc["crf"], "integer 0 s.d. 51")
    if "audio_bitrate_kbps" in enc \
            and (not isinstance(enc["audio_bitrate_kbps"], int)
                 or isinstance(enc["audio_bitrate_kbps"], bool)
                 or not 96 <= enc["audio_bitrate_kbps"] <= 384):
        _err(errors, "encoding.audio_bitrate_kbps",
             enc["audio_bitrate_kbps"],
             "integer 96 s.d. 384 (target resmi YouTube: 384)")
    if "target_lufs" in enc and (not _is_num(enc["target_lufs"])
                                 or not -30 <= enc["target_lufs"] <= 0):
        _err(errors, "encoding.target_lufs", enc["target_lufs"],
             "angka -30 s.d. 0 (target kerja -14 LUFS)")
    if "true_peak_db" in enc and (not _is_num(enc["true_peak_db"])
                                  or not -3 <= enc["true_peak_db"] <= 0):
        _err(errors, "encoding.true_peak_db", enc["true_peak_db"],
             "angka -3 s.d. 0 (batas pengiriman <= -1 dBTP)")

    # --- qa ---
    q = data.get("qa") or {}
    _check_keys(errors, "qa", q, {"min_duration", "loudness_target",
                 "loudness_tol", "caption_preset", "fail_on_warn"})
    if "min_duration" in q and (not _is_num(q["min_duration"])
                                or q["min_duration"] < 1):
        _err(errors, "qa.min_duration", q["min_duration"], "angka >= 1")
    if "loudness_target" in q and (not _is_num(q["loudness_target"])
                                   or not -30 <= q["loudness_target"] <= 0):
        _err(errors, "qa.loudness_target", q["loudness_target"],
             "angka -30 s.d. 0")
    if "loudness_tol" in q and (not _is_num(q["loudness_tol"])
                                or not 0 <= q["loudness_tol"] <= 5):
        _err(errors, "qa.loudness_tol", q["loudness_tol"], "angka 0 s.d. 5")
    if "caption_preset" in q and q["caption_preset"] is not None \
            and q["caption_preset"] not in CAPTION_PRESETS:
        _err(errors, "qa.caption_preset", q["caption_preset"],
             f"salah satu dari {list(CAPTION_PRESETS)} atau null")
    if "fail_on_warn" in q and not isinstance(q["fail_on_warn"], bool):
        _err(errors, "qa.fail_on_warn", q["fail_on_warn"], "true/false")
    return errors, warnings


def _check_keys(errors, section, mapping, allowed):
    for k in mapping:
        if k not in allowed:
            errors.append(
                f"config.{section}.{k} = {mapping[k]!r} (diharapkan: salah "
                f"satu dari {sorted(allowed)} — field tidak dikenal)")


def load_config(path):
    """Baca config.yaml + gabung di atas DEFAULT_CONFIG.

    Kembalikan (config, source_label, warnings). Bila path None: cari
    ./config.yaml lalu <repo>/config.yaml; bila tidak ada, default bawaan.
    ValueError bila file tidak valid / validasi gagal (pesan sudah jelas).
    """
    raw = {}
    label = "default bawaan (= config.example.yaml)"
    if path:
        if not os.path.exists(path):
            raise ValueError(f"config tidak ditemukan: {path}")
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
        raise ValueError("config tidak valid:\n  - " + "\n  - ".join(errors))
    return deep_merge(DEFAULT_CONFIG, raw), label, warnings


# ---------------------------------------------------------------------------
# Style preset (editing-advanced/styles/*.yaml)
# ---------------------------------------------------------------------------

# Alias nama SFX: styles + SKILL.md editing-advanced menyebut `hit` untuk
# bunyi impak punchline (teknik (n)), tapi file kit-nya bernama `thump`
# (assets.yaml role `thump`, synth_sfx.sh -> thump.wav). `hit` di sini
# dipetakan ke `thump`, bukan ditolak — bila editing-advanced menambah
# role `hit` sendiri ke assets.yaml, alias ini tidak lagi dipakai.
# Temuan ini dilaporkan ke koordinator (bukan diperbaiki di sini: styles/
# sfx milik editing-advanced, di luar scope clipkit).
SFX_KIT_ALIASES = {"hit": "thump"}


def load_sfx_roles():
    """Nama peran SFX dari sfx/assets.yaml (whoosh/pop/riser/...)."""
    try:
        data = load_yaml_file(SFX_ASSETS)
    except (OSError, ValueError):
        return []
    return [a.get("role") for a in data.get("assets", [])
            if isinstance(a, dict) and a.get("role")]


def validate_style(style):
    """Validasi dict preset gaya (aturan styles/README.md).

    Kembalikan list error (kosong = valid).
    """
    errors = []
    name = style.get("name", "?")
    if not isinstance(style.get("version"), int):
        errors.append(f"style {name}: version = {style.get('version')!r} "
                      "(diharapkan: integer, mulai 1)")
    if style.get("content_type") not in (
            "podcast", "gaming", "fakta-listicle", "musik-perform",
            "storytelling"):
        errors.append(
            f"style {name}: content_type = {style.get('content_type')!r} "
            "(diharapkan: podcast/gaming/fakta-listicle/musik-perform/"
            "storytelling)")
    techs = style.get("techniques")
    if not isinstance(techs, list) or not 2 <= len(techs) <= 3:
        errors.append(f"style {name}: techniques = {len(techs) if isinstance(techs, list) else techs!r} "
                      "item (diharapkan: list 2-3 teknik)")
    elif any(not isinstance(t, dict) or t.get("id") not in TECHNIQUE_IDS
             for t in techs):
        errors.append(f"style {name}: techniques berisi id di luar (a)-(p) "
                      "(diharapkan: id teknik editing-advanced (a)-(p))")
    cap = style.get("caption") or {}
    if cap.get("style") not in ("karaoke", "pill", "dynamic", "minimal"):
        errors.append(f"style {name}: caption.style = {cap.get('style')!r} "
                      "(diharapkan: karaoke/pill/dynamic/minimal)")
    size = cap.get("size_px")
    if not isinstance(size, int) or isinstance(size, bool) \
            or not 40 <= size <= 200:
        errors.append(f"style {name}: caption.size_px = {size!r} "
                      "(diharapkan: integer 40 s.d. 200)")
    if cap.get("preset") not in CAPTION_PRESETS:
        errors.append(f"style {name}: caption.preset = {cap.get('preset')!r} "
                      f"(diharapkan: salah satu dari {list(CAPTION_PRESETS)})")
    mwc = cap.get("max_words_per_chunk")
    if not isinstance(mwc, int) or isinstance(mwc, bool) or mwc > 5 or mwc < 1:
        errors.append(f"style {name}: caption.max_words_per_chunk = {mwc!r} "
                      "(diharapkan: integer 1 s.d. 5)")
    pacing = style.get("pacing") or {}
    if _is_num(pacing.get("max_static_shot_sec")) \
            and pacing["max_static_shot_sec"] > 3:
        errors.append(
            f"style {name}: pacing.max_static_shot_sec = "
            f"{pacing['max_static_shot_sec']!r} (diharapkan: <= 3)")
    if isinstance(pacing.get("max_transitions_per_5s"), int) \
            and pacing["max_transitions_per_5s"] > 1:
        errors.append(
            f"style {name}: pacing.max_transitions_per_5s = "
            f"{pacing['max_transitions_per_5s']!r} (diharapkan: <= 1)")
    sfx = style.get("sfx") or {}
    roles = load_sfx_roles()
    if roles:
        def _kit_name(v):
            return SFX_KIT_ALIASES.get(v, v)
        if _kit_name(sfx.get("transition")) not in roles:
            errors.append(
                f"style {name}: sfx.transition = {sfx.get('transition')!r} "
                f"(diharapkan: salah satu dari {roles})")
        for moment, s in (sfx.get("moment_map") or {}).items():
            if _kit_name(s) not in roles:
                errors.append(
                    f"style {name}: sfx.moment_map.{moment} = {s!r} "
                    f"(diharapkan: salah satu dari {roles})")
    duck = sfx.get("ducking_db")
    if _is_num(duck) and not -24 <= duck <= -6:
        errors.append(f"style {name}: sfx.ducking_db = {duck!r} "
                      "(diharapkan: angka -24 s.d. -6)")
    mv = sfx.get("max_volume_db")
    if _is_num(mv) and not mv < 0:
        errors.append(f"style {name}: sfx.max_volume_db = {mv!r} "
                      "(diharapkan: angka < 0)")
    return errors


def resolve_style(name, styles_dir=None):
    """Muat + validasi preset gaya. Kembalikan dict preset.

    ValueError bila nama tidak dikenal / file hilang / tidak valid.
    """
    if name not in STYLE_NAMES:
        raise ValueError(
            f"style tidak dikenal: {name!r} (diharapkan: salah satu dari "
            f"{list(STYLE_NAMES)})")
    d = Path(styles_dir) if styles_dir else STYLES_DIR
    path = d / f"{name}.yaml"
    if not path.exists():
        raise ValueError(f"file preset style tidak ditemukan: {path}")
    style = load_yaml_file(path)
    if style.get("name") != name:
        raise ValueError(
            f"style {name}: field name = {style.get('name')!r} "
            f"(diharapkan: {name!r} — nama file harus sama dengan nama preset)")
    errors = validate_style(style)
    if errors:
        raise ValueError("preset style tidak valid:\n  - "
                         + "\n  - ".join(errors))
    style["_path"] = str(path)
    return style


def resolve_preset(preset, platform="auto"):
    """Preset caption akhir — impor resolve_preset dari make_ass.py (D6).

    --preset eksplisit menang atas --platform; fallback lokal bila impor
    gagal (logika sama: shorts -> shorts-only, lainnya -> cross-post).
    """
    try:
        make_ass = load_module("make_ass_mod",
                               SCRIPTS / "make_ass.py")
        return make_ass.resolve_preset(preset, platform)
    except (OSError, ImportError, AttributeError):
        if preset is not None:
            if preset not in CAPTION_PRESETS:
                raise ValueError(f"preset tidak dikenal: {preset}")
            return preset
        mapping = {"shorts": "shorts-only", "tiktok": "cross-post",
                   "reels": "cross-post", "auto": "cross-post"}
        if platform not in mapping:
            raise ValueError(f"platform tidak dikenal: {platform}")
        return mapping[platform]


def normalize_layout(value):
    """Normalisasi layout dari moments.json / CLI ke nama render_clip.sh."""
    if value is None:
        return None
    v = str(value).strip()
    v = LAYOUT_ALIASES.get(v, v)
    if v not in LAYOUTS:
        raise ValueError(
            f"layout tidak dikenal: {value!r} (diharapkan: salah satu dari "
            f"{list(LAYOUTS)} — alias: {sorted(LAYOUT_ALIASES)})")
    return v


# ---------------------------------------------------------------------------
# Logger + state resume
# ---------------------------------------------------------------------------

class Logger:
    """Tulis ke stdout + file log (format satu baris per kejadian)."""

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


class ClipRunner:
    """Menjalankan pipeline untuk SATU momen."""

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
        self.cur = None          # file video "saat ini" di rantai pra-render
        self.words_path = None   # words.json yang sejajar timeline akhir
        self.words_count = 0
        self.timeline_changed = False
        self.emphasis_times = []
        self.render_seconds = 0.0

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
        """Resume: langkah selesai + semua output-nya valid?"""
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
        self.summary["steps"][name] = {
            "status": status, "seconds": round(seconds, 2),
            "detail": detail}

    # -- eksekusi ------------------------------------------------------
    def run_cmd(self, step, cmd, env_extra=None, timeout=None):
        """Jalankan perintah; stdout+stderr -> logs/<step>.log. (rc, detik)."""
        log_path = self.logs_dir / f"{step}.log"
        t0 = time.monotonic()
        # Skrip .sh dipanggil eksplisit via bash: bit executable (+x) bisa
        # hilang saat file di-push lewat GitHub API / diunduh sebagai ZIP,
        # sehingga eksekusi langsung ("./render_clip.sh") gagal dengan
        # Permission denied (Errno 13) di CI. `bash script.sh` tidak
        # bergantung pada bit +x dan perilakunya identik (shebang bash).
        # Berlaku untuk ketiga skrip yang dipanggil clipkit:
        # fetch_source.sh, render_clip.sh, loudnorm.sh.
        cmd = list(cmd)
        if cmd and str(cmd[0]).endswith(".sh"):
            cmd = ["bash", str(cmd[0])] + [str(c) for c in cmd[1:]]
        with open(log_path, "w", encoding="utf-8") as lf:
            lf.write(f"$ {' '.join(str(c) for c in cmd)}\n")
            lf.flush()
            proc = subprocess.run(cmd, stdout=lf, stderr=subprocess.STDOUT,
                                  text=True, env=script_env(env_extra),
                                  timeout=timeout)
        dt = time.monotonic() - t0
        return proc.returncode, dt, log_path

    def _fail(self, step, msg):
        self.log.log(self.clip_id, step, f"GAGAL: {msg}")
        self.summary["status"] = "failed"
        self.summary["failed_step"] = step
        self.summary["error"] = msg
        return False

    # -- langkah -------------------------------------------------------
    def step_fetch(self):
        step, ctx = "fetch", self.ctx
        out = self.dir / "source.mp4"
        if self._step_done(step, [("video", out)]):
            self.log.log(self.clip_id, step, f"resume: lewati ({out.name} sudah ada + valid)")
            self._mark(step, "skipped", detail="resume")
            self.summary["source_offset"] = self.state["steps"][step].get(
                "detail", "")
            return True
        if ctx["source"]:
            src = Path(ctx["source"]).expanduser()
            if not src.exists():
                return self._fail(step, f"file sumber tidak ditemukan: {src}")
            shutil.copyfile(src, out)
            offset = 0.0
            self.log.log(self.clip_id, step, f"salin sumber lokal {src} -> {out.name}")
        else:
            # fetch_source.sh: section start-10 dtk (perangkap (a)) — offset
            # dicatat supaya window tahu posisi awal sebenarnya di file ini.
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
                return self._fail(step, "fetch_source.sh gagal "
                                  f"(rc={rc}); lihat logs/fetch.log")
            self.log.log(self.clip_id, step,
                         f"unduh {ctx['url']} -> {out.name} "
                         f"({dt:.1f} dtk; offset sumber {offset} dtk)")
        self._mark(step, "done", detail=str(offset),
                   outputs=[("video", out)])
        self.summary["source_offset"] = offset
        self.summary["source"] = str(out)
        return True

    def step_window(self):
        step = "window"
        out = self.dir / "window.mp4"
        if self._step_done(step, [("video", out)]):
            self.log.log(self.clip_id, step, "resume: lewati")
            self._mark(step, "skipped", detail="resume")
            self.cur = out
            return True
        src = self.dir / "source.mp4"
        offset = float(self.summary.get("source_offset", 0.0))
        start = float(self.moment["start"]) - offset
        dur = float(self.moment["end"]) - float(self.moment["start"])
        if start < 0 or dur <= 0:
            return self._fail(step, f"window tidak valid: start={start} "
                              f"dur={dur} (offset sumber {offset})")
        # Pre-trim (input seeking, tanpa filter subtitle) -> file bersih;
        # render nanti TANPA seeking (perangkap (e)).
        rc, dt, _ = self.run_cmd(step, [
            "ffmpeg", "-y", "-v", "error", "-ss", f"{start:.3f}",
            "-t", f"{dur:.3f}", "-i", str(src),
            "-c:v", "libx264", "-preset", "fast", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-ar", "48000", str(out)])
        if rc != 0 or not valid_video(out):
            return self._fail(step, f"pre-trim gagal (rc={rc}); lihat logs/window.log")
        got = ffprobe_duration(out)
        self.log.log(self.clip_id, step,
                     f"window {self.moment['start']}-{self.moment['end']} "
                     f"-> {out.name} ({got:.2f} dtk, {dt:.1f} dtk)")
        self._mark(step, "done", dt, outputs=[("video", out)])
        self.cur = out
        return True

    def _transcribe(self, step_name, input_path, out_name):
        """Transkripsi via transcribe_words.py. (words_path, n_words|None)."""
        out = self.dir / out_name
        if self._step_done(step_name, [("json", out)]):
            self.log.log(self.clip_id, step_name, "resume: lewati")
            self._mark(step_name, "skipped", detail="resume")
            return out, self._count_words(out)
        cfg = self.ctx["config"]["pipeline"]
        cmd = [sys.executable, str(SCRIPTS / "transcribe_words.py"),
               "--input", str(input_path),
               "--model", self.ctx["whisper_model"], "--out", str(out)]
        if self.ctx["language"]:
            cmd += ["--language", self.ctx["language"]]
        rc, dt, _ = self.run_cmd(step_name, cmd)
        if rc != 0 or not valid_json(out):
            self.log.log(self.clip_id, step_name,
                         f"PERINGATAN: transkripsi gagal (rc={rc}) — lanjut "
                         "tanpa kata (caption/punch dilewati)")
            self._mark(step_name, "skipped", dt, "transkripsi gagal")
            return None, 0
        n = self._count_words(out)
        self.log.log(self.clip_id, step_name,
                     f"{n} kata dari {input_path.name} "
                     f"(model={self.ctx['whisper_model']}, {dt:.1f} dtk)")
        self._mark(step_name, "done", dt, f"{n} kata",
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
        return True  # tidak pernah fatal: tanpa kata, caption dilewati

    def step_deadair(self):
        step = "deadair"
        if step in self.ctx["skip_steps"]:
            self.log.log(self.clip_id, step, "dilewati (--skip-steps)")
            self._mark(step, "skipped", detail="--skip-steps")
            return True
        out = self.dir / "deadair.mp4"
        report = self.dir / "deadair_report.json"
        if self._step_done(step, [("video", out), ("json", report)]):
            self.log.log(self.clip_id, step, "resume: lewati")
            self._mark(step, "skipped", detail="resume")
            self.cur = out
            self.timeline_changed = self._deadair_changed(report)
            return True
        cmd = [sys.executable, str(SCRIPTS / "remove_deadair.py"),
               "--input", str(self.cur), "--out", str(out),
               "--moments", str(self.ctx["moments_path"]),
               "--moment-index", str(self.index),
               "--report-out", str(report)]
        if self.words_path:
            cmd += ["--words", str(self.words_path)]
        rc, dt, _ = self.run_cmd(step, cmd)
        if rc != 0 or not valid_video(out):
            return self._fail(step, "remove_deadair.py gagal "
                              f"(rc={rc}) — A/V sync >1 frame atau error; "
                              "lihat logs/deadair.log")
        changed = self._deadair_changed(report)
        self.timeline_changed = self.timeline_changed or changed
        self.log.log(self.clip_id, step,
                     f"{out.name} ({dt:.1f} dtk; potongan: "
                     f"{'ada' if changed else 'tidak ada'} — "
                     f"{'timeline berubah, transkripsi diulang' if changed else 'timeline sama'})")
        self._mark(step, "done", dt, f"changed={changed}",
                   outputs=[("video", out), ("json", report)])
        self.cur = out
        return True

    @staticmethod
    def _deadair_changed(report_path):
        try:
            rep = json.loads(Path(report_path).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return True  # laporan hilang: anggap berubah (aman)
        return len(rep.get("cuts", [])) > 0

    def step_hook(self):
        step = "hook"
        if step in self.ctx["skip_steps"]:
            self.log.log(self.clip_id, step, "dilewati (--skip-steps)")
            self._mark(step, "skipped", detail="--skip-steps")
            return True
        out = self.dir / "hook.mp4"
        plan = self.dir / "hook_plan.json"
        if self._step_done(step, [("video", out), ("json", plan)]):
            self.log.log(self.clip_id, step, "resume: lewati")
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
               "--out", str(out), "--plan-out", str(plan)]
        hs, he = self.moment.get("hook_start"), self.moment.get("hook_end")
        if hs is not None and he is not None:
            cmd += ["--hook-start", str(hs), "--hook-end", str(he)]
        elif self.words_path:
            cmd += ["--words", str(self.words_path)]
        else:
            self.log.log(self.clip_id, step,
                         "dilewati: tidak ada hook_start/hook_end di momen "
                         "dan tidak ada kata untuk deteksi otomatis")
            self._mark(step, "skipped", detail="tidak ada jendela hook")
            return True
        rc, dt, _ = self.run_cmd(step, cmd)
        if rc != 0 or not valid_video(out):
            return self._fail(step, f"hook_reorder.py gagal (rc={rc}); "
                              "lihat logs/hook.log")
        reorder = False
        try:
            reorder = bool(json.loads(plan.read_text(encoding="utf-8"))
                           .get("reorder", False))
        except (OSError, json.JSONDecodeError):
            reorder = True
        self.timeline_changed = self.timeline_changed or reorder
        self.log.log(self.clip_id, step,
                     f"reorder={'ya' if reorder else 'tidak'} "
                     f"({dt:.1f} dtk)")
        self._mark(step, "done", dt, f"reorder={reorder}",
                   outputs=[("video", out), ("json", plan)])
        self.cur = out
        return True

    def step_punch(self):
        step = "punch"
        if step in self.ctx["skip_steps"] or not self.words_path:
            self.log.log(self.clip_id, step,
                         "dilewati (--skip-steps atau tanpa kata)")
            self._mark(step, "skipped",
                       detail="--skip-steps" if step in self.ctx["skip_steps"]
                       else "tanpa kata")
            return True
        out = self.dir / "punch.mp4"
        report = self.dir / "punch_report.json"
        if self._step_done(step, [("video", out), ("json", report)]):
            self.log.log(self.clip_id, step, "resume: lewati")
            self._mark(step, "skipped", detail="resume")
            self.cur = out
            self._read_punch_report(report)
            return True
        # Bila timeline berubah, transkripsi diulang dulu supaya punch
        # memakai kata yang sejajar timeline akhir.
        if self.timeline_changed:
            words2, n2 = self._transcribe("transcribe-final", self.cur,
                                          "words_final.json")
            if words2:
                self.words_path, self.words_count = words2, n2
        cmd = [sys.executable, str(SCRIPTS / "auto_punch.py"),
               "--input", str(self.cur), "--words", str(self.words_path),
               "--out", str(out), "--report-out", str(report)]
        rc, dt, _ = self.run_cmd(step, cmd)
        if rc != 0 or not valid_video(out):
            # Punch = enhancement; gagal bukan fatal — lanjut tanpa punch.
            self.log.log(self.clip_id, step,
                         f"PERINGATAN: auto_punch.py gagal (rc={rc}) — "
                         "lanjut tanpa punch; lihat logs/punch.log")
            self._mark(step, "skipped", dt, "auto_punch gagal")
            return True
        self._read_punch_report(report)
        self.log.log(self.clip_id, step,
                     f"{len(self.emphasis_times)} kata penekanan, "
                     f"punch diterapkan ({dt:.1f} dtk)")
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
        """Hitung parameter layout (BUKAN render — lihat docstring modul).

        Tracking YuNet via fungsi reframe.py; bila model/wajah tidak ada,
        fallback ke crop tengah + WARN (klip tetap jalan).
        """
        step = "reframe"
        params_path = self.dir / "reframe.json"
        if step in self.ctx["skip_steps"]:
            self.log.log(self.clip_id, step, "dilewati (--skip-steps)")
            self._mark(step, "skipped", detail="--skip-steps")
            self.summary["reframe"] = self._default_reframe_params()
            return True
        if self._step_done(step, [("json", params_path)]):
            self.log.log(self.clip_id, step, "resume: lewati")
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
                "detail": "default (tanpa tracking)",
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
                  "detail": "fallback: crop tengah (tanpa tracking)",
                  "tracked": False}
        try:
            refr = load_module("reframe_mod", SCRIPTS / "reframe.py")
            info = refr.ffprobe_info(str(self.cur))
            model = refr.find_model()
            if not model:
                params["detail"] = ("fallback: model YuNet tidak ditemukan "
                                    "(~/.cache/clip-agent-skills/) — crop tengah")
                return params
            track = refr.sample_track(str(self.cur), model, 1.0)
            faces = [p["face"] for p in track if p.get("face")]
            if not faces:
                params["detail"] = ("fallback: tidak ada wajah terdeteksi "
                                    "— crop tengah")
                return params
            w, h = info["w"], info["h"]
            if layout in ("v3-split", "pip"):
                face = refr.pick_facecam(faces, h)
                params["face_crop"] = refr.face_crop(face, w, h, 858, 540)
                params["detail"] = (f"facecam terdeteksi "
                                    f"({len(faces)} sampel berwajah) -> "
                                    f"{params['face_crop']}")
            elif layout == "vertical-crop":
                med = sorted(faces, key=lambda f: f["x"])[len(faces) // 2]
                cx = med["x"] + med["w"] / 2
                params["crop_x"] = int(max(0, min(w - 608, cx - 304)))
                params["detail"] = (f"subjek terdeteksi (cx {cx:.0f}) -> "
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
                    params["detail"] = "2 pembicara terdeteksi (cluster-x)"
                elif len(clusters) == 1:
                    f1 = max(clusters[0]["faces"],
                             key=lambda f: f["score"])
                    params["top_crop"] = refr.face_crop(f1, w, h, 1080, 960)
                    params["detail"] = "1 pembicara — panel bawah default"
            params["tracked"] = True
            (self.dir / "reframe_track.json").write_text(
                json.dumps({"model": model, "track": track, "info": info},
                           ensure_ascii=False, indent=2, default=str),
                encoding="utf-8")
        except Exception as e:  # noqa: BLE001 — tracking tidak boleh fatal
            params["detail"] = (f"fallback: tracking gagal ({e}) — crop tengah")
        return params

    def step_caption(self):
        step = "caption"
        out = self.dir / "clip.ass"
        if not self.words_path:
            self.log.log(self.clip_id, step,
                         "dilewati: tanpa kata (tidak ada transkripsi)")
            self._mark(step, "skipped", detail="tanpa kata")
            self.summary["ass"] = None
            return True
        if self._step_done(step, [("ass", out)]):
            self.log.log(self.clip_id, step, "resume: lewati")
            self._mark(step, "skipped", detail="resume")
            self.summary["ass"] = str(out)
            return True
        # Bila timeline berubah dan punch tidak jalan (mis. di-skip),
        # transkripsi final tetap harus dibuat di sini.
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
            return self._fail(step, f"make_ass.py gagal (rc={rc}); "
                              "lihat logs/caption.log")
        self.log.log(self.clip_id, step,
                     f"{out.name} preset={self.ctx['preset_resolved']} "
                     f"(platform={self.ctx['platform']}, "
                     f"{self.words_count} kata, {dt:.1f} dtk)")
        self._mark(step, "done", dt, f"preset={self.ctx['preset_resolved']}",
                   outputs=[("ass", out)])
        self.summary["ass"] = str(out)
        return True

    def step_render(self):
        step = "render"
        out = self.dir / "rendered.mp4"
        if self._step_done(step, [("video", out)]):
            self.log.log(self.clip_id, step, "resume: lewati")
            self._mark(step, "skipped", detail="resume")
            self.cur = out
            return True
        params = self.summary.get("reframe") or self._default_reframe_params()
        cmd = [str(SCRIPTS / "render_clip.sh"),
               "--input", str(self.cur),
               "--layout", params["layout"],
               "--output", str(out),
               "--encoding", self.ctx["encoding"]]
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
        rc, dt, _ = self.run_cmd(step, cmd)
        self.render_seconds = dt
        if rc != 0 or not valid_video(out):
            return self._fail(step, f"render_clip.sh gagal (rc={rc}); "
                              "lihat logs/render.log")
        self.log.log(self.clip_id, step,
                     f"{out.name} 1080x1920 ({ffprobe_duration(out):.2f} dtk, "
                     f"render {dt:.1f} dtk)")
        self._mark(step, "done", dt, f"render {dt:.1f} dtk",
                   outputs=[("video", out)])
        self.summary["render_seconds"] = round(dt, 2)
        self.cur = out
        return True

    def step_loop(self):
        step = "loop"
        mode = self.ctx["loop_mode"]
        if mode == "none":
            self.log.log(self.clip_id, step, "dilewati (loop tidak diminta)")
            self._mark(step, "skipped", detail="--loop-mode none")
            return True
        out = self.dir / "looped.mp4"
        if self._step_done(step, [("video", out)]):
            self.log.log(self.clip_id, step, "resume: lewati")
            self._mark(step, "skipped", detail="resume")
            self.cur = out
            return True
        cmd = [sys.executable, str(SCRIPTS / "loop_ending.py"),
               "--input", str(self.cur), "--mode", mode,
               "--out", str(out)]
        if self.ctx.get("loop_text"):
            cmd += ["--text", self.ctx["loop_text"]]
        rc, dt, _ = self.run_cmd(step, cmd)
        if rc != 0 or not valid_video(out):
            self.log.log(self.clip_id, step,
                         f"PERINGATAN: loop_ending.py gagal (rc={rc}) — "
                         "lanjut tanpa loop; lihat logs/loop.log")
            self._mark(step, "skipped", dt, "loop gagal")
            return True
        self.log.log(self.clip_id, step, f"loop {mode} -> {out.name}")
        self._mark(step, "done", dt, outputs=[("video", out)])
        self.cur = out
        return True

    def step_loudnorm(self):
        step = "loudnorm"
        out = self.dir / "final.mp4"
        if self._step_done(step, [("video", out)]):
            self.log.log(self.clip_id, step, "resume: lewati")
            self._mark(step, "skipped", detail="resume")
            self.cur = out
            return True
        enc = self.ctx["config"]["encoding"]
        # loudnorm.sh menegakkan batas pengiriman (TP <= true_peak_db) pada
        # output SETELAH encode AAC — dan AAC menaikkan TP ~0,3 dB
        # (perangkap loudnorm.sh: TP=-1 -> terukur -0,73). Karena itu
        # terusan --tp ke script = batas - 0,5 dB; true_peak_db di config
        # tetap berarti BATAS pengiriman (-1,0 dBTP).
        # RETRY: sebagian audio (mis. konten HF kuat ~12 kHz di fixture A3)
        # punya overshoot TP jauh di atas 0,3 dB — output TP bisa +1,29
        # dBTP walau --tp -1,5. Bila verifikasi gagal karena TRUE PEAK
        # (bukan loudness), ulangi dengan --tp 1 dB lebih rendah, maks
        # 3 kali (lantai -6 dB); tiap percobaan dicatat di log.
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
            if "true peak terukur" not in log_text or attempt == 3:
                break
            # Simpan log percobaan yang gagal (run_cmd menimpa logs/loudnorm.log).
            try:
                shutil.copyfile(log_path, self.logs_dir /
                                f"loudnorm-attempt{attempt + 1}.log")
            except OSError:
                pass
            self.log.log(self.clip_id, step,
                         f"PERINGATAN: verifikasi TP gagal (--tp {tp_arg}) — "
                         f"coba lagi dengan --tp {tp_arg - 1.0}")
            tp_arg = round(tp_arg - 1.0, 2)
        if last_rc != 0 or not valid_video(out):
            return self._fail(step, f"loudnorm.sh gagal (rc={last_rc}) "
                              "setelah retry --tp — lihat logs/loudnorm.log")
        self.log.log(self.clip_id, step,
                     f"{out.name} ({last_dt:.1f} dtk; target "
                     f"{enc['target_lufs']} LUFS, batas TP "
                     f"{enc['true_peak_db']} dBTP, --tp script {tp_arg} dB)")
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
            self.log.log(self.clip_id, step, "resume: lewati")
            self._mark(step, "skipped", detail="resume")
            try:
                self.summary["qa_verdict"] = json.loads(
                    report.read_text(encoding="utf-8")).get("verdict")
            except (OSError, json.JSONDecodeError):
                pass
            return self.summary.get("qa_verdict") in ("PASS",
                                                      "PASS_WITH_WARNINGS")
        # moments.json per-klip: start=0, end=durasi final — supaya
        # check_moments membandingkan window yang benar (bukan window
        # sumber yang sudah dipotong dead-air/hook).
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
            return self._fail(step, "qa_check PASS_WITH_WARNINGS tapi "
                              "qa.fail_on_warn=true — anggap gagal; "
                              f"lihat {report}")
        if verdict in ("PASS", "PASS_WITH_WARNINGS"):
            self.log.log(self.clip_id, step,
                         f"{verdict} ({dt:.1f} dtk; laporan {report.name})")
            self._mark(step, "done", dt, verdict,
                       outputs=[("json", report)])
            return True
        return self._fail(step, f"qa_check verdict={verdict} (rc={rc}) — "
                          f"perbaiki item FAIL di {report} lalu --resume")

    def step_package(self):
        step = "package"
        out_dir = self.dir / "upload_package" / self.clip_id
        meta_path = out_dir / "metadata.json"
        if self._step_done(step, [("json", meta_path),
                                  ("video", out_dir / "video.mp4")]):
            self.log.log(self.clip_id, step, "resume: lewati")
            self._mark(step, "skipped", detail="resume")
            self.summary["package"] = str(out_dir)
            return True
        try:
            up = load_module("upload_package_mod",
                             SCRIPTS / "upload_package.py")
        except (OSError, ImportError) as e:
            return self._fail(step, f"tidak bisa impor upload_package.py: {e}")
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
        except Exception as e:  # noqa: BLE001 — laporkan, jangan traceback mentah
            return self._fail(step, f"build_package() gagal: {e}")
        self.log.log(self.clip_id, step,
                     f"paket upload di {out_dir} "
                     f"(file: {', '.join(result['files'])})")
        self._mark(step, "done", 0.0, str(out_dir),
                   outputs=[("json", meta_path),
                            ("video", out_dir / "video.mp4")])
        self.summary["package"] = str(out_dir)
        return True

    # -- orkestrasi ----------------------------------------------------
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
            except Exception as e:  # noqa: BLE001 — satu klip gagal != crash
                self._fail(name, f"exception: {e}")
                ok = False
                break
        # A/V sync final (kriteria lulus §5.2): selisih stream video/audio.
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
                         f"selisih durasi ter-decode video/audio {av_diff} dtk "
                         f"(toleransi 1 frame + 0,02 = {tol:.3f}) — "
                         f"{'OK' if self.summary['av_sync_ok'] else 'GAGAL'}")
        self.summary["status"] = "ok" if ok else "failed"
        self.summary["words_count"] = self.words_count
        self.summary["words_path"] = (str(self.words_path)
                                      if self.words_path else None)
        self.summary["total_seconds"] = round(time.monotonic() - t0, 2)
        if ok and not self.ctx["config"]["pipeline"].get(
                "keep_intermediates", True):
            for name in ("source.mp4", "window.mp4", "deadair.mp4",
                         "hook.mp4", "punch.mp4", "rendered.mp4",
                         "looped.mp4"):
                try:
                    (self.dir / name).unlink(missing_ok=True)
                except OSError:
                    pass
            self.log.log(self.clip_id, "clipkit",
                         "file antara dihapus (keep_intermediates=false; "
                         "final.mp4 + logs + qa + paket tetap ada)")
        (self.dir / "summary.json").write_text(
            json.dumps(self.summary, ensure_ascii=False, indent=2),
            encoding="utf-8")
        self.log.log(self.clip_id, "clipkit",
                     f"selesai: status={self.summary['status']} "
                     f"({self.summary['total_seconds']} dtk)")
        return ok


# ---------------------------------------------------------------------------
# Moments + batch + CLI
# ---------------------------------------------------------------------------

def load_moments(path):
    """Baca moments.json; validasi minimal. Kembalikan (data, moments)."""
    if not os.path.exists(path):
        raise ValueError(f"moments.json tidak ditemukan: {path}")
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        raise ValueError(f"moments.json tidak valid ({path}): {e}")
    moments = data.get("moments") if isinstance(data, dict) else None
    if not isinstance(moments, list) or not moments:
        raise ValueError(
            f"moments.json {path}: butuh list 'moments' tidak kosong "
            "(skema youtube-clipping: video_id, moments[] dengan "
            "start/end/score/alasan/hook/layout/risiko_hak_cipta)")
    for i, m in enumerate(moments):
        if not isinstance(m, dict):
            raise ValueError(f"moments.json: moments[{i}] bukan object")
        for k in ("start", "end"):
            if not _is_num(m.get(k)):
                raise ValueError(
                    f"moments.json: moments[{i}].{k} = {m.get(k)!r} "
                    f"(diharapkan: angka detik)")
        if not m["end"] > m["start"]:
            raise ValueError(
                f"moments.json: moments[{i}] end ({m['end']}) harus > start "
                f"({m['start']})")
        if m["end"] - m["start"] < 1:
            raise ValueError(
                f"moments.json: moments[{i}] durasi "
                f"{m['end'] - m['start']:.2f} dtk < 1 dtk")
    return data, moments


def run_find_moments(ctx):
    """Hasilkan moments.json via find_moments.py (flag --find-moments)."""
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
        raise ValueError("find_moments.py gagal — buat moments.json manual "
                         "(lihat youtube-clipping) lalu jalankan lagi")
    return out


def build_plan(ctx, moments):
    """Rencana eksekusi (untuk --dry-run): list dict per klip."""
    plan = []
    for i, m in enumerate(moments):
        clip_id = slug(m.get("id") or f"{ctx['video_id']}-{i:02d}")
        steps = []
        for name in STEPS:
            if name in ctx["skip_steps"]:
                steps.append(f"{name} (dilewati --skip-steps)")
            elif name == "loop" and ctx["loop_mode"] == "none":
                steps.append("loop (dilewati — tidak diminta)")
            elif name == "caption" and ctx.get("no_words_note"):
                steps.append(f"{name} (dilewati bila tanpa kata)")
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
        description="Orkestrator pipeline clip-production: satu perintah "
                    "dari URL/moments.json menjadi klip final + paket upload.")
    ap.add_argument("--moments", default=None,
                    help="moments.json (youtube-clipping). Wajib kecuali "
                         "--find-moments.")
    ap.add_argument("--moment-index", type=int, default=0,
                    help="indeks momen yang diproses (default 0)")
    ap.add_argument("--all", action="store_true",
                    help="batch: proses SEMUA momen di moments.json "
                         "(berurutan, concurrency 1)")
    ap.add_argument("--source", default=None,
                    help="file video lokal (pengganti --url; untuk uji "
                         "lokal / fixture)")
    ap.add_argument("--url", default=None,
                    help="URL video/stream YouTube (diunduh fetch_source.sh)")
    ap.add_argument("--out-dir", default=None,
                    help="folder output (default: pipeline.workdir di config)")
    ap.add_argument("--config", default=None,
                    help="config.yaml (skema: config.schema.yaml)")
    ap.add_argument("--style", default=None, choices=list(STYLE_NAMES),
                    help="preset gaya editing-advanced (memilih layout "
                         "default + preset caption; default dari config)")
    ap.add_argument("--platform", default="auto", choices=list(PLATFORMS),
                    help="target platform (D6): shorts -> preset "
                         "shorts-only; tiktok/reels/auto -> cross-post")
    ap.add_argument("--preset", default=None, choices=list(CAPTION_PRESETS),
                    help="preset caption eksplisit (menang atas --platform)")
    ap.add_argument("--layout", default=None,
                    help="layout paksa (v3-split|vertical-crop|split-bagi-dua|"
                         "blur-bg|pip; menang atas momen/style/config)")
    ap.add_argument("--whisper-model", default=None, choices=list(WHISPER_MODELS),
                    help="model Whisper (default config: small = acuan timing)")
    ap.add_argument("--language", default=None,
                    help="kode bahasa transkripsi (en/id/dll; kosong = auto)")
    ap.add_argument("--encoding", default=None, choices=("crf", "bitrate"),
                    help="encoding render (bitrate = target resmi YouTube)")
    ap.add_argument("--campaign", default=None, choices=list(CAMPAIGNS),
                    help="campaign Whop untuk cek kepatuhan qa_check")
    ap.add_argument("--find-moments", action="store_true",
                    help="hasilkan moments.json dulu via find_moments.py "
                         "(butuh --url)")
    ap.add_argument("--skip-steps", default="",
                    help="langkah opsional yang dilewati, dipisah koma "
                         "(deadair,hook,punch,reframe,loop)")
    ap.add_argument("--loop-mode", default="none",
                    choices=("none", "crossfade", "closing-line"),
                    help="loop ending (default none)")
    ap.add_argument("--loop-text", default=None,
                    help="kalimat penutup (mode closing-line)")
    ap.add_argument("--title", default=None, help="judul paket upload")
    ap.add_argument("--description", default=None,
                    help="deskripsi paket upload")
    ap.add_argument("--hashtags", default=None,
                    help="hashtag paket upload, dipisah koma")
    ap.add_argument("--schedule", default=None,
                    help="jadwal posting WIB (default 19:00)")
    ap.add_argument("--dry-run", action="store_true",
                    help="tampilkan rencana tanpa eksekusi")
    ap.add_argument("--resume", action="store_true",
                    help="lewati langkah yang sudah selesai + valid")
    ap.add_argument("--version", action="store_true",
                    help="tampilkan versi dan keluar")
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
        print(f"PERINGATAN: {w}", file=sys.stderr)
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
    # Preset caption akhir: style -> config -> platform (D6); --preset menang.
    preset_arg = args.preset or config["caption"].get("preset")
    try:
        preset_resolved = resolve_preset(preset_arg, args.platform)
    except ValueError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2
    if style and not preset_arg:
        preset_resolved = style["caption"]["preset"]
        preset_arg = preset_resolved
    skip_steps = {s.strip() for s in args.skip_steps.split(",") if s.strip()}
    bad_skip = skip_steps - set(SKIPPABLE)
    if bad_skip:
        print(f"ERROR: --skip-steps tidak boleh berisi {sorted(bad_skip)} "
              f"(hanya boleh: {sorted(SKIPPABLE)})", file=sys.stderr)
        return 2
    if not args.source and not args.url:
        print("ERROR: beri --source FILE atau --url URL", file=sys.stderr)
        return 2
    if args.source and args.url:
        print("ERROR: --source dan --url tidak boleh dipakai bersamaan",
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
            print("ERROR: --find-moments butuh --url", file=sys.stderr)
            return 2
        try:
            moments_path = str(run_find_moments(ctx))
        except ValueError as e:
            print(f"ERROR: {e}", file=sys.stderr)
            return 2
    if not moments_path:
        print("ERROR: beri --moments FILE atau --find-moments --url URL",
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
            print(f"ERROR: --moment-index {i} di luar 0..{len(moments) - 1}",
                  file=sys.stderr)
            return 2
    selected = [moments[i] for i in indices]

    # --- header rencana ---
    print(f"clipkit {VERSION} — config: {config_label}")
    print(f"  style: {args.style or '-'} "
          f"(preset caption: {preset_resolved}, platform: {args.platform})")
    print(f"  sumber: {args.source or args.url}")
    print(f"  out-dir: {out_dir} | momen: "
          f"{[i for i in indices]} dari {len(moments)}")
    if args.dry_run:
        plan = build_plan(ctx, selected)
        print("DRY-RUN — rencana (tidak ada yang dieksekusi):")
        for item in plan:
            print(f"  [{item['clip_id']}] window {item['window'][0]}-"
                  f"{item['window'][1]} dtk ({item['duration']} dtk), "
                  f"layout={item['layout']}")
            print(f"    langkah: {' -> '.join(item['steps'])}")
        print("  perintah per langkah dicatat di <clip-dir>/logs/ saat "
              "jalan nyata; resume memakai <clip-dir>/state.json.")
        return 0

    # --- batch berurutan (concurrency 1 — RAM ketat) ---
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
    print(f"\nclipkit selesai ({run_summary['total_seconds']} dtk):")
    for r in results:
        print(f"  [{r['clip_id']}] status={r['status']} "
              f"qa={r['qa_verdict']} render={r['render_seconds']} dtk "
              f"av_diff={r['av_diff_sec']} dtk "
              f"(sync={'OK' if r['av_sync_ok'] else 'GAGAL'}) "
              f"-> {r['final'] or '-'}")
    print(f"  ringkasan: {out_dir / 'run_summary.json'}")
    failed = [r for r in results if r["status"] != "ok"]
    if failed:
        print(f"GAGAL: {len(failed)} dari {len(results)} klip — "
              "lihat <clip-dir>/clipkit.log + summary.json; "
              "perbaiki lalu jalankan lagi dengan --resume.",
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
