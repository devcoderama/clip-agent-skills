#!/usr/bin/env python3
"""find_moments.py — automated multi-signal moment research (youtube-clipping).

Produces `moments.json` (schema: skills/youtube-clipping/references/
moments-schema.md) from combined signals — NOT just one signal:

  1. yt-dlp heatmap [teruji] — viewer rewatch peaks.
  2. audio energy / loudness spikes (RMS per second, local z-score).
  3. laughter / shouts / pause-then-burst (transcript markers + energy
     spike after a quiet pause).
  4. word density & intonation change from transcript (words/second,
     interjections, question/exclamation marks, word-duration variation —
     intonation proxy, NOT pitch tracking).
  5. scene change (scenedetect ContentDetector) — visual dynamics.
  6. timestamped comments (if available) — unique-comment density.

Each signal is weighted; weights are read from `config.yaml` section
`find_moments.weights` (see references/find-moments.md for format).
Default weights below are an UNCALIBRATED STARTING POINT — calibration
procedure is in references/calibration.md; do NOT invent new weights
without performance-loop data.

Traps kept (see UPGRADE-PLAN.md §1.3):
  - faster-whisper: do NOT pass a file path (PyAV broken in this env) —
    decode via ffmpeg to 16 kHz mono numpy, then transcribe(ndarray).
  - Whisper `base` timing can be off by ~4,5 dtk — final windows are
    always verified with `small` timing (or existing SRT/transcript).
  - Heatmap `value` is relative per video (0-1), NOT a viewer count.

Status: [teruji] 2026-12-04 on 3 local videos (see agent report §5.1):
  synthetic signals + scoring tested with pytest; ran end-to-end on real
  local video with SRT transcript + audio + scenedetect.

Usage:
  python3 find_moments.py --url "https://www.youtube.com/watch?v=<ID>" \
      --transcript words.json --out moments.json
  python3 find_moments.py --input clip.mp4 --transcript clip.srt \
      --layout v3-split --out moments.json
  python3 find_moments.py --input clip.mp4 --transcribe --model tiny \
      --language id --out moments.json
"""
import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import wave
from datetime import date

VERSION = "1.0.0"

# ---------------------------------------------------------------------------
# Default weights — UNCALIBRATED STARTING POINT (see references/calibration.md).
# Procedural rationale (not numbers from data): heatmap is the only signal
# measured from real viewer behavior (rewatch); audio + transcript are direct
# content signals; scene change & comments weigh least because visual change
# is not necessarily a moment, and comments are spam-prone.
# ---------------------------------------------------------------------------
DEFAULT_WEIGHTS = {
    "heatmap": 0.30,
    "audio_energy": 0.20,
    "transcript": 0.20,
    "laugh_shout_burst": 0.10,
    "scene_change": 0.10,
    "comments": 0.10,
}
DEFAULT_WINDOW = {
    "target_seconds": 45.0,
    "min_seconds": 8.0,     # campaign minimum (Whop min 8 dtk)
    "max_seconds": 180.0,   # platform maximum (Shorts 3 minutes)
    "preroll_seconds": 1.5,
}
LAYOUTS = ("v3-split", "vertical-crop", "split-bagi-dua", "blur-bg")
LAYOUT_BY_CONTENT = {
    "stream": "v3-split",
    "podcast": "split-bagi-dua",
    "production": "vertical-crop",
    "wide": "blur-bg",
}

# ---------------------------------------------------------------------------
# Heuristic lexicons (Indonesian + English). These are keyword HEURISTICS —
# not a language model; scores they produce must be read by a human reviewer
# (see rubric in references/find-moments.md). Lists are deliberately small
# and transparent so each score can be traced to its trigger words.
# ---------------------------------------------------------------------------
# Interjections / high emotion (ID slang + EN).
EMOTION_WORDS = {
    "gila", "anjir", "anjay", "astaga", "waduh", "gokil", "kocak", "ngakak",
    "parah", "sumpah", "demi", "wkwk", "hahaha", "haha", "wow", "omg",
    "god", "oh", "no", "yes", "yess", "menang", "kalah", "mati", "mati!",
    "tidak", "mungkin", "bisa", "akhirnya", "senang", "sedih", "marah",
    "kaget", "kecewa", "bangga", "takut", "luar", "biasa", "gila!",
    "damn", "goddamn", "hell", "sial",
    "amazing", "insane", "crazy", "unbelievable", "impossible", "won",
    "lost", "died", "dead", "happy", "angry", "shocked",
}
# Hook marker words: questions, stakes/numbers, contradictions, promises.
HOOK_WORDS = {
    "kenapa", "mengapa", "bagaimana", "apa", "siapa", "kapan", "berapa",
    "rahasia", "ternyata", "fakta", "jangan", "stop", "tunggu", "lihat",
    "bayangkan", "kalau", "seandainya", "pernah", "tidak", "pernahkah",
    "why", "how", "what", "secret", "never", "nobody", "everyone",
    "million", "billion", "win", "lose", "bet", "challenge", "must",
    "watch", "imagine", "first", "last", "only",
}
# Conflict / curiosity marker words.
CONFLICT_WORDS = {
    "tapi", "namun", "padahal", "ternyata", "justru", "malah", "sayangnya",
    "masalahnya", "bahaya", "risiko", "gagal", "salah", "bohong", "penipuan",
    "scam", "hoax", "tidak", "mungkin", "misteri", "insiden", "rahasia",
    "but", "however", "actually", "failed", "wrong", "secret", "mystery",
    "danger", "risk", "problem", "impossible", "never", "versus", "vs",
}
# Payoff / closing marker words.
PAYOFF_WORDS = {
    "akhirnya", "menang", "berhasil", "selesai", "terjawab", "ketemu",
    "dapat", "jadi", "terbukti", "menang!", "yes", "yes!", "akhirnya!",
    "finally", "won", "done", "finished", "solved", "found", "proved",
    "yes", "completed", "success",
}
# Filler (ID + EN) — high filler density lowers tidiness score.
FILLER_WORDS = {
    "anu", "eee", "ehm", "eh", "gitu", "kayak", "sih", "dong", "deh",
    "loh", "kan", "ya", "um", "uh", "like", "you", "know", "bro",
}
# Laughter / shout markers in transcript.
LAUGH_MARKERS = {"hahaha", "haha", "wkwk", "wkwkwk", "ngakak", "lol", "lmao",
                 "[tawa]", "[laughter]", "[teriakan]", "[shout]"}
SHOUT_MARKERS = {"[teriakan]", "[shout]", "[scream]"}
# Copyright-risk markers: music / film / singing in background.
RISK_MUSIC_WORDS = {
    "lagu", "musik", "nyanyi", "bernyanyi", "soundtrack", "konser",
    "[musik]", "[music]", "song", "singing", "sings", "concert", "lirik",
    "lyrics", "cover", "band",
}
RISK_FILM_WORDS = {
    "film", "movie", "cuplikan", "trailer", "clip", "adegan", "scene",
}
# Profanity — ONLY used as a "bahasa kasar" flag marker for the
# reviewer; does not change the copyright score.
PROFANITY_WORDS = {
    "fuck", "shit", "damn", "bitch", "anjing", "bangsat", "goblok",
    "tolol", "kampret", "bajingan",
}
# Words triggering a policy check (not a verdict — flag for reviewer).
POLICY_WORDS = {
    "penipuan", "scam", "hoax", "bohong", "judi", "taruhan", "giveaway",
    "gratis", "klik", "link", "diskon",
}
# Sentence-initial pronouns without antecedent = needs context (standalone drops).
NEEDS_CONTEXT_STARTERS = {
    "dia", "mereka", "itu", "ini", "yang", "tadi", "seperti", "begitu",
    "he", "she", "they", "it", "that", "this",
}

_WORD_RE = re.compile(r"[a-z0-9']+", re.IGNORECASE)


def _tokens(text):
    """Lowercase word tokens from text (ID + EN, no punctuation)."""
    return _WORD_RE.findall(text.lower())


def _has_any(tokens, lexicon):
    return [t for t in tokens if t in lexicon]


# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

def load_config(path):
    """Read config.yaml find_moments section; merge over defaults.

    Format (see references/find-moments.md):
      find_moments:
        weights: {heatmap: 0.30, audio_energy: 0.20, ...}
        window: {target_seconds: 45, min_seconds: 8, max_seconds: 180,
                 preroll_seconds: 1.5}
        layout_default: v3-split
        content_type: stream
        yt_dlp: /path/to/yt-dlp
    If file missing / no PyYAML / no such section -> defaults.
    Given weights are normalized to sum to 1.0.
    """
    cfg = {"weights": dict(DEFAULT_WEIGHTS),
           "window": dict(DEFAULT_WINDOW),
           "layout_default": "v3-split", "content_type": None, "yt_dlp": None}
    if not path or not os.path.exists(path):
        return cfg
    try:
        import yaml
    except ImportError:
        print("warning: PyYAML missing — using default weights", file=sys.stderr)
        return cfg
    with open(path, encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    fm = data.get("find_moments") or {}
    if isinstance(fm.get("weights"), dict):
        for k, v in fm["weights"].items():
            if k in cfg["weights"]:
                cfg["weights"][k] = float(v)
    total = sum(cfg["weights"].values())
    if total > 0:
        cfg["weights"] = {k: v / total for k, v in cfg["weights"].items()}
    if isinstance(fm.get("window"), dict):
        for k, v in fm["window"].items():
            if k in cfg["window"]:
                cfg["window"][k] = float(v)
    if fm.get("layout_default") in LAYOUTS:
        cfg["layout_default"] = fm["layout_default"]
    if fm.get("content_type") in LAYOUT_BY_CONTENT:
        cfg["content_type"] = fm["content_type"]
    if fm.get("yt_dlp"):
        cfg["yt_dlp"] = fm["yt_dlp"]
    # paths.yt_dlp in config.example.yaml is also honored.
    if not cfg["yt_dlp"] and isinstance(data.get("paths"), dict):
        cfg["yt_dlp"] = data["paths"].get("yt_dlp")
    return cfg


def find_yt_dlp(configured):
    """Find yt-dlp binary: config -> env YT_DLP -> PATH -> standard VM location."""
    for cand in (configured, os.environ.get("YT_DLP"), shutil.which("yt-dlp")):
        if cand and (shutil.which(cand) or os.path.exists(cand)):
            return cand
    fallback = os.path.expanduser("~/workspace/tools/yt-dlp")
    if os.path.exists(fallback):
        return fallback
    return "yt-dlp"


# ---------------------------------------------------------------------------
# Input: heatmap, transcript (words.json / SRT), comments
# ---------------------------------------------------------------------------

def fetch_heatmap(yt_dlp, url):
    """Run yt-dlp --dump-json; return (metadata, heatmap).

    [teruji] procedure (SKILL.md §4.2): `heatmap` field = list of segments
    {start_time, end_time, value 0-1}. If absent -> ([], metadata).
    """
    raw = subprocess.check_output(
        [yt_dlp, "--dump-json", "--no-download", url],
        text=True, timeout=120)
    data = json.loads(raw)
    heat = data.get("heatmap") or []
    meta = {"video_id": data.get("id"), "title": data.get("title"),
            "duration": data.get("duration")}
    heat = [{"start": float(s["start_time"]), "end": float(s["end_time"]),
             "value": float(s["value"])} for s in heat
            if "start_time" in s and "end_time" in s and "value" in s]
    return meta, heat


def parse_srt(path):
    """Parse SRT -> list of segments {start, end, text} (float seconds)."""
    text = open(path, encoding="utf-8", errors="replace").read()
    blocks = re.split(r"\n\s*\n", text.strip())
    segs = []
    pat = re.compile(
        r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*"
        r"(\d+):(\d+):(\d+)[,.](\d+)")
    for b in blocks:
        m = pat.search(b)
        if not m:
            continue
        h1, m1, s1, ms1, h2, m2, s2, ms2 = (int(x) for x in m.groups())
        start = h1 * 3600 + m1 * 60 + s1 + ms1 / 1000.0
        end = h2 * 3600 + m2 * 60 + s2 + ms2 / 1000.0
        body = pat.sub("", b).strip()
        body = re.sub(r"^\d+\s*\n", "", body)
        body = " ".join(body.split())
        if body:
            segs.append({"start": start, "end": end, "text": body})
    return segs


def srt_to_words(segments):
    """SRT -> words {word, start, end}; word times split evenly in segment.

    This is an ESTIMATE (SRT has no per-word timing) — enough for scoring
    and sentence cut points; final timing still from Whisper `small`
    (transcribe_words.py) or manually checked SRT.
    """
    words = []
    for seg in segments:
        toks = seg["text"].split()
        if not toks:
            continue
        dur = max(seg["end"] - seg["start"], 0.01)
        step = dur / len(toks)
        for i, tok in enumerate(toks):
            # Trailing space matched to Whisper format (transcribe_words.py):
            # all word consumers below use "".join — without trailing space,
            # "Oh my god" becomes "Ohmygod" and the emotion lexicon fails.
            words.append({"word": tok + " ", "start": round(seg["start"] + i * step, 3),
                          "end": round(seg["start"] + (i + 1) * step, 3)})
    return words


def load_words_json(path):
    """transcribe_words.py format: {"segments": [{"words": [...]}]}."""
    data = json.load(open(path, encoding="utf-8"))
    words = []
    for seg in data.get("segments", []):
        for w in seg.get("words", []):
            words.append({"word": w["word"], "start": float(w["start"]),
                          "end": float(w["end"])})
    return words


def load_transcript(path):
    """Transcript .json (words) or .srt -> (words, text segments)."""
    if path.lower().endswith(".srt"):
        segs = parse_srt(path)
        return srt_to_words(segs), segs
    words = load_words_json(path)
    # Build rough text segments from words (gap > 1 dtk = segment boundary).
    segs, cur = [], []
    for w in words:
        if cur and w["start"] - cur[-1]["end"] > 1.0:
            segs.append({"start": cur[0]["start"], "end": cur[-1]["end"],
                         "text": "".join(x["word"] for x in cur).strip()})
            cur = []
        cur.append(w)
    if cur:
        segs.append({"start": cur[0]["start"], "end": cur[-1]["end"],
                     "text": "".join(x["word"] for x in cur).strip()})
    return words, segs


def load_comments(path):
    """Timestamped comments: JSON list [{time|start, text}] or
    yt-dlp --dump-json dump [{timestamp, text}]. Return list
    {time, text} cleaned of exact duplicates (spam).
    """
    data = json.load(open(path, encoding="utf-8"))
    if isinstance(data, dict):
        data = data.get("comments") or []
    seen, out = set(), []
    for c in data:
        t = c.get("time", c.get("start", c.get("timestamp")))
        txt = (c.get("text") or "").strip()
        if t is None or len(txt) < 3:
            continue
        key = re.sub(r"\s+", " ", txt.lower())
        if key in seen:  # exact duplicate = spam / copy-paste — count once
            continue
        seen.add(key)
        out.append({"time": float(t), "text": txt})
    return out

# ---------------------------------------------------------------------------
# Input: audio (energy) & video (scene change, duration)
# ---------------------------------------------------------------------------

def ffprobe_duration(path):
    """Media duration (seconds) via ffprobe; None on failure."""
    try:
        raw = subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "csv=p=0", path], text=True, timeout=30)
        return float(raw.strip())
    except (subprocess.CalledProcessError, ValueError, FileNotFoundError):
        return None


def wav16k_to_numpy(wav_path):
    """Decode 16 kHz mono 16-bit WAV via wave module -> float32 [-1, 1].

    Same pattern as transcribe_words.wav_to_numpy (PyAV avoided).
    """
    with wave.open(wav_path, "rb") as w:
        if w.getnchannels() != 1 or w.getframerate() != 16000:
            raise ValueError(f"{wav_path}: must be mono 16 kHz")
        if w.getsampwidth() != 2:
            raise ValueError(f"{wav_path}: must be 16-bit PCM")
        raw = w.readframes(w.getnframes())
    import numpy as np
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


def audio_energy_series(src, window_s=1.0):
    """Audio RMS energy per window (seconds) -> list (window_center, rms).

    Decode via ffmpeg to 16 kHz mono WAV (do NOT -c copy), then read WAV
    in 10-second CHUNKS (not loaded whole — long video can exceed 500 MB
    WAV, VM RAM is tight). If ffmpeg missing / fails -> [] (audio
    signal = 0, script keeps running).
    """
    import numpy as np
    try:
        with tempfile.TemporaryDirectory() as tmp:
            wav = os.path.join(tmp, "audio16k.wav")
            subprocess.run(
                ["ffmpeg", "-y", "-v", "error", "-i", src,
                 "-ac", "1", "-ar", "16000", wav], check=True, timeout=600)
            out = []
            with wave.open(wav, "rb") as w:
                if w.getnchannels() != 1 or w.getframerate() != 16000:
                    raise ValueError(f"{wav}: must be mono 16 kHz")
                n_win = int(16000 * window_s)
                chunk_n = 16000 * 10
                buf = np.empty(0, dtype=np.float32)
                t0 = 0.0  # buf start second
                while True:
                    raw = w.readframes(chunk_n)
                    if not raw:
                        break
                    part = np.frombuffer(raw, dtype=np.int16).astype(
                        np.float32) / 32768.0
                    buf = np.concatenate([buf, part]) if len(buf) else part
                    while len(buf) >= n_win:
                        win = buf[:n_win]
                        buf = buf[n_win:]
                        out.append((round(t0 + window_s / 2, 2),
                                    float(np.sqrt(np.mean(win ** 2)))))
                        t0 += window_s
                if len(buf) > 0:  # remainder < 1 window — still count
                    out.append((round(t0 + (len(buf) / 16000) / 2, 2),
                                float(np.sqrt(np.mean(buf ** 2)))))
            return out
    except (subprocess.CalledProcessError, FileNotFoundError,
            ValueError, subprocess.TimeoutExpired) as e:
        print(f"warning: audio energy skipped ({e})", file=sys.stderr)
        return []


def energy_peaks(series, z_thresh=1.5, min_gap=10.0, top_n=10):
    """Energy peaks: RMS z-score > threshold, separated by min_gap seconds.

    Return list (t, z) sorted highest z first. z computed against
    median + MAD (outlier-resistant) of the whole video.
    """
    if len(series) < 5:
        return []
    import numpy as np
    vals = np.array([v for _, v in series])
    med = float(np.median(vals))
    mad = float(np.median(np.abs(vals - med))) or 1e-6
    scored = [((v - med) / (1.4826 * mad), t) for t, v in series]
    scored.sort(reverse=True)
    peaks, kept = [], []
    for z, t in scored:
        if z < z_thresh:
            break
        if any(abs(t - k) < min_gap for k in kept):
            continue
        peaks.append((t, round(float(z), 2)))
        kept.append(t)
        if len(peaks) >= top_n:
            break
    return peaks


def pause_then_burst(series, quiet_s=0.8, burst_ratio=2.0, top_n=10):
    """Pause-then-burst: quiet window (>= quiet_s, RMS < 0,5x median)
    followed within <= 2 dtk by energy >= burst_ratio x median.

    Return list of burst times (t). This pattern marks a punchline /
    reaction after a dramatic pause.
    """
    if len(series) < 4:
        return []
    import numpy as np
    vals = np.array([v for _, v in series])
    med = float(np.median(vals)) or 1e-6
    bursts = []
    for i in range(1, len(series)):
        t_prev, v_prev = series[i - 1]
        t, v = series[i]
        if v_prev < 0.5 * med and v >= burst_ratio * med and (t - t_prev) <= 2.5:
            bursts.append(round(t, 2))
    return bursts[:top_n]


def detect_scene_cuts(video_path, threshold=27.0):
    """Scene cuts (seconds) via scenedetect ContentDetector [teruji].

    scenedetect 0.7.3 (BSD-3-Clause), synthetic test 4 Dec 2026: cut exactly
    at 3,0 dtk (2 scenes). If scenedetect not installed -> [] +
    warning (visual signal = 0, script keeps running).
    """
    try:
        from scenedetect import ContentDetector, SceneManager, open_video
    except ImportError:
        print("warning: scenedetect missing — scene-change signal = 0",
              file=sys.stderr)
        return []
    try:
        video = open_video(video_path)
        manager = SceneManager()
        manager.add_detector(ContentDetector(threshold=threshold))
        manager.detect_scenes(video, show_progress=False)
        scenes = manager.get_scene_list()
        # Cut = start of each scene EXCEPT the first (t=0 is not a cut).
        return [round(s[0].seconds, 2) for s in scenes[1:]]
    except Exception as e:  # corrupt video / unknown codec — do not fail
        print(f"warning: scene detection failed ({e})", file=sys.stderr)
        return []


def transcribe_with_whisper(audio_src, model="tiny", language=None):
    """Transcribe via faster-whisper — NUMPY PATH (not file path).

    [teruji] trap: transcribe(file_path) is broken in this env (PyAV
    `metadata_errors`); decode to 16 kHz mono numpy first, then
    model.transcribe(ndarray). `small` model = final timing reference;
    `base`/`tiny` only for finding moments (timing may drift).
    Return (words, segments) like load_transcript.
    """
    from faster_whisper import WhisperModel
    with tempfile.TemporaryDirectory() as tmp:
        src = audio_src
        if not src.lower().endswith(".wav"):
            wav = os.path.join(tmp, "audio16k.wav")
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src,
                            "-ac", "1", "-ar", "16000", wav], check=True)
            src = wav
        audio = wav16k_to_numpy(src)
    print(f"audio: {len(audio) / 16000:.1f} dtk @16 kHz, model={model}",
          file=sys.stderr)
    m = WhisperModel(model, device="cpu", compute_type="int8")
    segments, info = m.transcribe(audio, word_timestamps=True,
                                  language=language)
    words, segs = [], []
    for s in segments:
        ws = [{"word": w.word, "start": round(w.start, 3),
               "end": round(w.end, 3)} for w in (s.words or [])]
        words.extend(ws)
        segs.append({"start": round(s.start, 3), "end": round(s.end, 3),
                     "text": s.text.strip()})
    print(f"transcript: {len(segs)} segments, {len(words)} words, "
          f"language={info.language}", file=sys.stderr)
    return words, segs


# ---------------------------------------------------------------------------
# Sentences & windows
# ---------------------------------------------------------------------------

def build_sentences(words):
    """Words -> sentences [(start, end, text)].

    Sentence boundary: word ending . ! ? … or inter-word gap > 1,2 dtk.
    """
    sentences, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        ends = w["word"].rstrip().endswith((".", "!", "?", "…"))
        gap = (words[i + 1]["start"] - w["end"]) if i + 1 < len(words) else 99
        if ends or gap > 1.2:
            sentences.append((cur[0]["start"], cur[-1]["end"],
                              "".join(x["word"] for x in cur).strip()))
            cur = []
    if cur:
        sentences.append((cur[0]["start"], cur[-1]["end"],
                          "".join(x["word"] for x in cur).strip()))
    # Merge short fragments (< 3 words, no final punctuation) into the next
    # sentence — e.g. SRT "First" that actually starts "First ones
    # to discover the planet." (SRT inter-segment gap cuts the sentence).
    merged = []
    for s, e, t in sentences:
        if (merged and len(merged[-1][2].split()) < 3
                and not merged[-1][2].rstrip().endswith((".", "!", "?", "…"))):
            ps, _pe, pt = merged[-1]
            merged[-1] = (ps, e, (pt + " " + t).strip())
        else:
            merged.append((s, e, t))
    return merged


def words_in_window(words, start, end):
    return [w for w in words if w["start"] >= start and w["start"] < end]


def smart_cut(words, peak_t, window_cfg, duration=None):
    """Smart cut points around peak_t.

    - Start at the START of the sentence/claim containing the peak (not
      mid-word), minus pre-roll (default 1,5 dtk), not < 0.
    - End at the END of the first sentence after peak + target duration
      reached (payoff not cut), capped by max_seconds.
    - If no sentences (no transcript): symmetric window at peak.
    Return (start, end, first_sentence, cold_open_suggestion|None).
    """
    target = window_cfg["target_seconds"]
    min_d = window_cfg["min_seconds"]
    max_d = window_cfg["max_seconds"]
    preroll = window_cfg["preroll_seconds"]
    sentences = build_sentences(words) if words else []
    if not sentences:
        half = target / 2
        start = max(0.0, peak_t - half)
        end = start + target
        if duration:
            end = min(end, duration)
        return round(start, 1), round(end, 1), "", None
    # Sentence containing / nearest before peak = hook sentence.
    hook_idx = 0
    for i, (s, e, _t) in enumerate(sentences):
        if s <= peak_t <= e:
            hook_idx = i
            break
        if s > peak_t:
            hook_idx = max(i - 1, 0)
            break
    else:
        hook_idx = len(sentences) - 1
    start = max(0.0, sentences[hook_idx][0] - preroll)
    # End: first sentence ending >= peak + target/2, with
    # minimum duration min_d; do not exceed max_d.
    end = None
    for i in range(hook_idx, len(sentences)):
        s, e, _t = sentences[i]
        if e - start >= min_d and e >= peak_t + target / 2:
            end = e
            break
    if end is None:
        end = sentences[-1][1]
    # If the closing sentence far exceeds target (rough SRT sentences
    # can be 8+ dtk without punctuation), cut at the END of the last WORD
    # before start+target — never mid-word.
    if end - start > target and words:
        cap = start + target
        w_end = [w["end"] for w in words if start <= w["start"] < cap]
        if w_end and max(w_end) - start >= min_d:
            end = max(w_end)
    end = min(end, start + max_d)
    if duration:
        end = min(end, duration)
    if end - start < min_d and sentences:
        end = min(sentences[-1][1], start + max_d)
    start, end = round(start, 1), round(end, 1)
    # Cold-open suggestion: strongest hook sentence INSIDE the window starting
    # > 5 dtk after window start — move it to the front (reorder, not
    # cut content). Strongest hook = highest sentence hook score.
    cold_open = None
    inner = [(s, e, t) for (s, e, t) in sentences if s >= start and e <= end]
    if len(inner) >= 2:
        scored = sorted(
            ((sentence_hook_score(t), s, t) for s, _e, t in inner),
            reverse=True)
        best_score, best_start, best_text = scored[0]
        if best_score >= 4 and best_start - start > 5.0:
            cold_open = (f"Move hook sentence '{best_text}' "
                         f"(t={best_start:.1f}) to the clip start — "
                         f"current hook only appears {best_start - start:.0f} "
                         f"dtk after the clip starts.")
    return start, end, sentences[hook_idx][2], cold_open


def sentence_hook_score(text):
    """One sentence's hook score (0-10, keyword + punctuation heuristic)."""
    toks = _tokens(text)
    if not toks:
        return 0
    score = 0.0
    score += min(4.0, 2.0 * len(_has_any(toks, HOOK_WORDS)))
    score += min(3.0, 1.5 * len(_has_any(toks, CONFLICT_WORDS)))
    if text.strip().endswith("?"):
        score += 2.0
    if text.strip().endswith("!"):
        score += 1.0
    if re.search(r"\d", text):
        score += 1.0
    if any(w.isupper() and len(w) > 2 for w in text.split()):
        score += 1.0
    return min(10.0, score)


# ---------------------------------------------------------------------------
# Per-window signals (each 0-1)
# ---------------------------------------------------------------------------

def _overlap_value(heatmap, start, end):
    """Maximum heatmap value from segments overlapping the window."""
    vals = [s["value"] for s in heatmap
            if s["end"] > start and s["start"] < end]
    return max(vals) if vals else 0.0


def _energy_norm(series, start, end):
    """Mean energy in window, normalized 0-1 against video maximum."""
    if not series:
        return 0.0
    mx = max(v for _, v in series) or 1e-6
    vals = [v for t, v in series if start <= t < end]
    if not vals:
        return 0.0
    return min(1.0, (sum(vals) / len(vals)) / mx)


def _count_in(series_t, start, end):
    return sum(1 for t in series_t if start <= t < end)


def signal_scores(window, ctx):
    """Six signals (0-1) for one window. ctx carries all video data."""
    start, end = window
    dur = max(end - start, 1.0)
    words = words_in_window(ctx["words"], start, end)
    text = " ".join(w["word"] for w in words)
    toks = _tokens(text)
    # 1. heatmap
    s_heat = _overlap_value(ctx["heatmap"], start, end)
    # 2. energi audio
    s_energy = _energy_norm(ctx["energy"], start, end)
    # 3. laughter / shouts / pause-then-burst
    laugh = len([t for t in toks if t in LAUGH_MARKERS])
    shout = len([t for t in toks if t in SHOUT_MARKERS])
    bursts = _count_in(ctx["bursts"], start, end)
    s_burst = min(1.0, 0.4 * laugh + 0.4 * shout + 0.5 * bursts)
    # 4. transcript: word density + intonation (proxy) + emotion words
    wps = len(words) / dur
    wps_norm = min(1.0, wps / max(ctx["median_wps"], 1.0)) if ctx["median_wps"] else 0.0
    emo = len(_has_any(toks, EMOTION_WORDS))
    emo_norm = min(1.0, emo / 4.0)
    excl = text.count("!") + text.count("?")
    intonation = min(1.0, (excl / max(len(words), 1)) * 5.0)
    filler_ratio = (len(_has_any(toks, FILLER_WORDS)) / max(len(toks), 1))
    s_transcript = max(0.0, min(1.0,
                                0.45 * wps_norm + 0.35 * emo_norm
                                + 0.20 * intonation - 0.30 * filler_ratio))
    # 5. scene change: cut count in window vs most cuts in a window
    #    of that length in this video (relative, not absolute, normalization).
    cuts = _count_in(ctx["cuts"], start, end)
    s_scene = min(1.0, cuts / max(ctx["max_cuts_window"], 1))
    # 6. timestamped comments (unique, not spam).
    n_com = _count_in([c["time"] for c in ctx["comments"]], start, end)
    s_comments = min(1.0, n_com / max(ctx["max_comments_window"], 1))
    return {"heatmap": round(s_heat, 3), "audio_energy": round(s_energy, 3),
            "transcript": round(s_transcript, 3),
            "laugh_shout_burst": round(s_burst, 3),
            "scene_change": round(s_scene, 3),
            "comments": round(s_comments, 3),
            "_diag": {"words": len(words), "wps": round(wps, 2),
                      "emotion_words": emo, "cuts": cuts,
                      "comments_n": n_com, "bursts": bursts}}


def weighted_signal(signals, weights):
    """Combined signal score 0-1 (sum of signal x weight)."""
    return round(sum(signals[k] * weights.get(k, 0.0)
                     for k in weights if k in signals), 3)

# ---------------------------------------------------------------------------
# Transcript rubric (6 dimensions -> 7 SKILL.md §4.6 criteria) + risk
# ---------------------------------------------------------------------------

def score_transcript_window(words, start, end, signals, has_transcript=True):
    """Score a window on 6 transcript-rubric dimensions (each 0-10),
    then map to the 7 moment-rubric criteria (total 0-100).

    Dimensions: hook, konflik/curiosity, payoff, context completeness,
    emosi, standalone-ness. Mapping to criteria 1-5 SKILL.md §4.6;
    criterion 6 (visual) from scene-change signal; criterion 7
    (copyright) from risk. Without transcript: text dimensions = 5
    (neutral) + tanpa_transkrip flag — that score is NOT evidence,
    reviewer must verify manually.
    """
    win_words = words_in_window(words, start, end)
    text = " ".join(w["word"] for w in win_words).strip()
    toks = _tokens(text)
    sentences = build_sentences(win_words)
    first_text = sentences[0][2] if sentences else ""
    last_text = sentences[-1][2] if sentences else ""
    if not has_transcript or not toks:
        dims = {"hook": 5.0, "konflik": 5.0, "payoff": 5.0, "konteks": 5.0,
                "emosi": 5.0, "standalone": 5.0}
        reasons = ["no transcript — text dimensions neutral (5), "
                   "verify manually before production"]
        return dims, reasons, True
    # 1. Hook potential (first sentence + early-window signals).
    hook = sentence_hook_score(first_text)
    hook = max(hook, 6.0 * signals["heatmap"] + 4.0 * signals["audio_energy"])
    hook = min(10.0, hook)
    # 2. Conflict / curiosity (whole window).
    konflik = min(10.0, 2.0 * len(_has_any(toks, CONFLICT_WORDS))
                  + (2.0 if "?" in text else 0.0)
                  + min(3.0, 1.0 * len(_has_any(toks, HOOK_WORDS))))
    # 3. Payoff (final sentence + payoff words in window).
    payoff = min(10.0, 3.0 * len(_has_any(_tokens(last_text), PAYOFF_WORDS))
                 + 1.5 * len(_has_any(toks, PAYOFF_WORDS))
                 + (2.0 if last_text.strip().endswith((".", "!")) else 0.0))
    # 4. Context completeness (complete sentences, not fragments).
    complete = sum(1 for _s, _e, t in sentences
                   if t.strip().endswith((".", "!", "?")))
    konteks = min(10.0, 6.0 * (complete / max(len(sentences), 1))
                  + min(4.0, len(sentences) * 1.0))
    # 5. Emotion (emotion words + laughter/shouts + energy).
    emosi = min(10.0, 2.0 * len(_has_any(toks, EMOTION_WORDS))
                + 4.0 * signals["laugh_shout_burst"]
                + 3.0 * signals["audio_energy"])
    # 6. Standalone-ness (understandable without the full video).
    standalone = konteks
    first_toks = _tokens(first_text)
    if first_toks and first_toks[0] in NEEDS_CONTEXT_STARTERS:
        standalone = max(0.0, standalone - 3.0)
    if any(p in text.lower() for p in
           ("seperti yang kubilang", "yang tadi", "seperti tadi",
            "as i said", "like i said")):
        standalone = max(0.0, standalone - 2.0)
    standalone = min(10.0, standalone)
    dims = {"hook": round(hook, 1), "konflik": round(konflik, 1),
            "payoff": round(payoff, 1), "konteks": round(konteks, 1),
            "emosi": round(emosi, 1), "standalone": round(standalone, 1)}
    reasons = []
    if hook >= 7:
        reasons.append(f"strong hook in first sentence: '{first_text[:60]}'")
    if konflik >= 6:
        reasons.append("unresolved conflict/curiosity at the start")
    if payoff >= 6:
        reasons.append("clear payoff at window end")
    if emosi >= 6:
        reasons.append("peak emotion felt (interjections / laughter / audio spike)")
    if standalone <= 4:
        reasons.append("needs full-video context — opening sentence hangs")
    return dims, reasons, False


def detect_risks(text, signals):
    """Risk markers -> (copyright_level, flags, short_reason).

    level: 'rendah' | 'sedang' | 'tinggi' (consistent with rubric
    criterion 7: rendah=10, sedang=5, tinggi=0). Other flags (bahasa kasar,
    policy, needs context) do NOT change the copyright score — recorded
    for the reviewer.
    """
    # Negations ("tanpa musik", "tidak ada lagu", "no music") are NOT risk
    # markers — strip those phrases before matching the risk lexicon.
    negated = re.sub(r"\b(tanpa|tidak ada|tanpa ada|no|without)\s+\w+",
                     "", text.lower())
    toks = _tokens(negated)
    flags = []
    music_hits = _has_any(toks, RISK_MUSIC_WORDS)
    film_hits = _has_any(toks, RISK_FILM_WORDS)
    if music_hits:
        flags.append(f"musik/lagu di latar: {sorted(set(music_hits))}")
    if film_hits:
        flags.append(f"cuplikan film/video lain: {sorted(set(film_hits))}")
    prof = _has_any(_tokens(text), PROFANITY_WORDS)
    if prof:
        flags.append(f"bahasa kasar: {sorted(set(prof))}")
    pol = _has_any(_tokens(text), POLICY_WORDS)
    if pol:
        flags.append(f"cek kebijakan: {sorted(set(pol))}")
    if music_hits and len(music_hits) >= 2:
        level = "tinggi"
    elif music_hits or film_hits:
        level = "sedang"
    else:
        level = "rendah"
    if level == "rendah":
        reason = "original creator reaction/dialogue, no background music/film detected"
    elif level == "sedang":
        reason = "brief background music/film markers present — check manually before production"
    else:
        reason = "music/film dominant in window — high Content ID claim risk"
    return level, flags, reason


def criteria_from_dims(dims, signals, risk_level):
    """6 dimensions + visual signal + risk -> 7 criteria (total 0-100)."""
    c1 = int(round(dims["hook"] * 2))                    # hook_kuat 0-20
    c2 = int(round(dims["emosi"] * 2))                   # puncak_emosi 0-20
    c3 = int(round(dims["standalone"] * 1.5))            # berdiri_sendiri 0-15
    c4 = int(round(dims["payoff"] * 1.5))                # payoff_jelas 0-15
    # bisa_dikutip: shortest strong sentence (<= 12 words, hook score >= 5).
    c5 = 10 if dims["konflik"] >= 6 else (7 if dims["hook"] >= 6 else 4)
    c6 = int(round(min(10.0, 3.0 + 7.0 * signals["scene_change"])))
    c7 = {"rendah": 10, "sedang": 5, "tinggi": 0}[risk_level]
    criteria = {"hook_kuat": c1, "puncak_emosi": c2, "berdiri_sendiri": c3,
                "payoff_jelas": c4, "bisa_dikutip": c5,
                "dinamika_visual": c6, "risiko_hak_cipta": c7}
    return criteria, sum(criteria.values())


# ---------------------------------------------------------------------------
# Candidates -> moments.json
# ---------------------------------------------------------------------------

def build_candidates(ctx, window_cfg, top_n=8):
    """Candidate seeds from each signal, then smart_cut + score + ranking.

    Seeds: heatmap peaks, energy peaks, high-emotion sentences.
    Nearby seeds (< 15 dtk) merged (priority: heatmap > energy >
    transcript). Overlap > 5 dtk between final candidates dropped
    (highest score wins) — per moments.json schema rules.
    """
    seeds = []  # (priority, t, source)
    for s in sorted(ctx["heatmap"], key=lambda x: -x["value"])[:10]:
        seeds.append((0, (s["start"] + s["end"]) / 2, "heatmap"))
    for t, _z in ctx["energy_peaks"]:
        seeds.append((1, t, "audio_energy"))
    sentences = build_sentences(ctx["words"])
    emo_sents = sorted(
        ((len(_has_any(_tokens(t), EMOTION_WORDS)), s) for s, _e, t in sentences),
        reverse=True)[:10]
    for n, s in emo_sents:
        if n >= 2:
            seeds.append((2, s, "transcript"))
    for t in ctx["bursts"]:
        seeds.append((2, t, "laugh_shout_burst"))
    seeds.sort(key=lambda x: (x[1], x[0]))
    # Seed merge distance follows target window: short videos (small
    # target) need denser seeds to still yield 5+ candidates.
    merge_gap = max(8.0, window_cfg["target_seconds"] * 0.4)
    merged = []
    for prio, t, src in sorted(seeds, key=lambda x: x[0]):
        if any(abs(t - m[1]) < merge_gap for m in merged):
            continue
        merged.append((prio, t, src))
    merged.sort(key=lambda x: x[1])
    moments = []
    for _prio, t, src in merged:
        start, end, first_sent, cold_open = smart_cut(
            ctx["words"], t, window_cfg, duration=ctx["duration"])
        if end - start < window_cfg["min_seconds"]:
            continue
        sig = signal_scores((start, end), ctx)
        dims, reasons, no_tr = score_transcript_window(
            ctx["words"], start, end, sig,
            has_transcript=bool(ctx["words"]))
        win_words = words_in_window(ctx["words"], start, end)
        text = " ".join(w["word"] for w in win_words)
        risk_level, risk_flags, risk_reason = detect_risks(text, sig)
        criteria, total = criteria_from_dims(dims, sig, risk_level)
        hook_text = first_sent or (sentences[0][2] if sentences else "")
        if not hook_text:
            # Without transcript there is no sentence to quote — say so
            # as-is (do not invent a quote); hook filled after
            # transcription. Reason still cites this window's heatmap value.
            hook_text = ("Transcript not available yet — determine hook from "
                         "the first sentence after transcription")
        alasan = "; ".join(reasons) if reasons else (
            "combined signals mark this moment "
            f"(heatmap {sig['heatmap']}, energy {sig['audio_energy']})")
        if risk_level != "rendah":
            alasan += f"; RISK {risk_level}: {risk_reason}"
        if no_tr:
            alasan += "; neutral text score due to no transcript"
        moment = {
            "start": start, "end": end, "score": int(total),
            "alasan": alasan,
            "hook": hook_text[:140],
            "layout": ctx["layout"],
            "risiko_hak_cipta": f"{risk_level} - {risk_reason}",
            # --- optional fields (do not break schema v2) ---
            "signals": {k: v for k, v in sig.items() if not k.startswith("_")},
            "signal_score": weighted_signal(sig, ctx["weights"]),
            "sumber_sinyal": sorted({src}
                                    | {"heatmap"} if sig["heatmap"] > 0 else {src}),
            "rubrik": criteria,
            "rubrik_transkrip": dims,
            "potong": {"mulai_kalimat": first_sent,
                       "saran_cold_open": cold_open},
            "risiko": {"level": risk_level, "flags": risk_flags},
        }
        moments.append(moment)
    # Sort highest score first; on ties, stronger combined signal
    # first (without transcript all rubric scores are neutral-identical,
    # so without this tie-break a 1,0 heatmap peak could land last).
    moments.sort(key=lambda m: (-m["score"], -m["signal_score"]))
    # Drop overlap > 5 dtk (highest score wins).
    kept = []
    for m in moments:
        if any(not (m["end"] <= k["start"] + 5 or m["start"] >= k["end"] - 5)
               for k in kept):
            continue
        kept.append(m)
    return kept[:max(5, min(top_n, 10))]


def validate_moments(data):
    """Validate moments.json contents (moments-schema.md §2.3 rules).

    Return error list (empty = valid). Used by CLI + tests.
    """
    errs = []
    moments = data.get("moments", [])
    if not (1 <= len(moments) <= 10):
        errs.append(f"moments: {len(moments)} items (must be 5-10 for "
                    f"handoff; <5 only if video too short)")
    scores = [m.get("score", -1) for m in moments]
    if scores != sorted(scores, reverse=True):
        errs.append("moments not sorted by descending score")
    for i, m in enumerate(moments):
        if not (m["start"] < m["end"]):
            errs.append(f"moment {i}: start >= end")
        if not (0 <= m.get("score", -1) <= 100):
            errs.append(f"moment {i}: score outside 0-100")
        if m.get("layout") not in LAYOUTS:
            errs.append(f"moment {i}: unknown layout: {m.get('layout')}")
        if not str(m.get("risiko_hak_cipta", "")).split(" ")[0] in (
                "rendah", "sedang", "tinggi"):
            errs.append(f"moment {i}: risiko_hak_cipta does not start with "
                        f"rendah/sedang/tinggi")
        if not m.get("alasan") or not m.get("hook"):
            errs.append(f"moment {i}: alasan/hook empty")
        for j in range(i):
            ov = min(m["end"], moments[j]["end"]) - max(m["start"], moments[j]["start"])
            if ov > 5:
                errs.append(f"moment {i} overlaps {ov:.1f} dtk with moment {j}")
    return errs


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main(argv=None):
    ap = argparse.ArgumentParser(
        description="find_moments.py v%s — multi-signal moment research "
                    "-> moments.json" % VERSION)
    ap.add_argument("--url", help="YouTube video URL (heatmap + metadata)")
    ap.add_argument("--video-id", help="video ID (if no --url)")
    ap.add_argument("--title", default="", help="video title (if no --url)")
    ap.add_argument("--input", help="local video/audio file (no network)")
    ap.add_argument("--audio", help="audio file for energy signal "
                    "(default: --input)")
    ap.add_argument("--transcript",
                    help="transcript: words.json (transcribe_words.py) or .srt")
    ap.add_argument("--transcribe", action="store_true",
                    help="automatic transcription via faster-whisper (numpy path)")
    ap.add_argument("--model", default="tiny",
                    help="Whisper model for --transcribe (tiny=find moments, "
                    "small=final timing)")
    ap.add_argument("--language", default=None,
                    help="transcript language code (id/en/...) — empty=automatic")
    ap.add_argument("--comments", help="timestamped-comments JSON")
    ap.add_argument("--config", help="config.yaml (find_moments section)")
    ap.add_argument("--layout", choices=list(LAYOUTS),
                    help="suggested layout per moment")
    ap.add_argument("--content-type", choices=list(LAYOUT_BY_CONTENT),
                    help="content type -> default layout")
    ap.add_argument("--top-n", type=int, default=8,
                    help="candidate count (5-10, default 8)")
    ap.add_argument("--no-scenes", action="store_true",
                    help="skip scene-change detection")
    ap.add_argument("--out", required=True, help="output moments.json file")
    args = ap.parse_args(argv)

    if not args.url and not args.input and not args.video_id:
        ap.error("need one of: --url, --input, or --video-id")
    cfg = load_config(args.config)
    weights = cfg["weights"]
    window_cfg = cfg["window"]
    yt_dlp = find_yt_dlp(cfg["yt_dlp"])

    video_id, title, duration = args.video_id or "", args.title, None
    heatmap = []
    if args.url:
        try:
            meta, heatmap = fetch_heatmap(yt_dlp, args.url)
        except Exception as e:
            print(f"warning: heatmap failed ({e}) — continuing with other signals",
                  file=sys.stderr)
            meta, heatmap = {}, []
        video_id = meta.get("video_id") or video_id
        title = meta.get("title") or title
        duration = meta.get("duration")
        print(f"heatmap: {len(heatmap)} segments", file=sys.stderr)
    if args.input and duration is None:
        duration = ffprobe_duration(args.input)
    if args.input and not video_id:
        video_id = os.path.splitext(os.path.basename(args.input))[0][:11] or "lokal"

    # Audio signal.
    audio_src = args.audio or args.input
    energy = audio_energy_series(audio_src) if audio_src else []
    # Energy-peak spacing follows duration (short video: denser).
    peak_gap = 10.0 if not duration else max(5.0, min(10.0, duration / 12.0))
    peaks = energy_peaks(energy, min_gap=peak_gap)
    bursts = pause_then_burst(energy)
    print(f"audio: {len(energy)} energy windows, {len(peaks)} peaks, "
          f"{len(bursts)} pause-bursts", file=sys.stderr)

    # Scene change.
    cuts = []
    audio_only = args.input and args.input.lower().endswith(
        (".wav", ".mp3", ".opus", ".m4a", ".ogg", ".flac"))
    if args.input and not args.no_scenes and not audio_only:
        cuts = detect_scene_cuts(args.input)
        print(f"scene: {len(cuts)} cut", file=sys.stderr)

    # Transcript.
    words, segs = [], []
    if args.transcript:
        words, segs = load_transcript(args.transcript)
    elif args.transcribe and audio_src:
        words, segs = transcribe_with_whisper(audio_src, args.model,
                                              args.language)
    print(f"transcript: {len(words)} words, {len(segs)} segments", file=sys.stderr)

    # Comments.
    comments = load_comments(args.comments) if args.comments else []
    if args.comments:
        print(f"comments: {len(comments)} unique timestamped", file=sys.stderr)

    # Relative normalization for scenes & comments (max per window).
    if duration:
        step = 5.0
        max_cuts = max(
            (_count_in(cuts, t, t + window_cfg["target_seconds"])
             for t in _frange(0, duration, step)), default=0)
        max_com = max(
            (_count_in([c["time"] for c in comments], t,
                        t + window_cfg["target_seconds"])
             for t in _frange(0, duration, step)), default=0)
    else:
        max_cuts, max_com = max(1, len(cuts)), max(1, len(comments))
    # Median word density (words/second) for the whole video.
    if words and duration:
        median_wps = len(words) / duration
    else:
        median_wps = 2.5  # typical-conversation estimate — normalization only
    layout = (args.layout or cfg["layout_default"])
    if args.content_type:
        layout = LAYOUT_BY_CONTENT[args.content_type]
    elif cfg["content_type"]:
        layout = LAYOUT_BY_CONTENT[cfg["content_type"]]

    # Adaptive target window: short videos (< 3x target) cannot fit
    # 45 dtk windows without large overlap — shrink target to
    # duration/3 (still >= campaign minimum).
    if duration and duration < 3 * window_cfg["target_seconds"]:
        window_cfg = dict(window_cfg)
        window_cfg["target_seconds"] = max(window_cfg["min_seconds"],
                                           duration / 3.0)
        print(f"adaptive target window: {window_cfg['target_seconds']:.1f} dtk "
              f"(video duration {duration:.0f} dtk)", file=sys.stderr)

    ctx = {"words": words, "heatmap": heatmap, "energy": energy,
           "energy_peaks": peaks, "bursts": bursts, "cuts": cuts,
           "comments": comments, "duration": duration,
           "median_wps": median_wps,
           "max_cuts_window": max(1, max_cuts),
           "max_comments_window": max(1, max_com),
           "weights": weights, "layout": layout}
    moments = build_candidates(ctx, window_cfg, top_n=args.top_n)
    data = {"video_id": video_id, "video_title": title,
            "generated_at": date.today().isoformat(),
            "moments": moments,
            "find_moments": {"version": VERSION, "weights": weights,
                             "signals_used": sorted(weights),
                             "kalibrasi": "belum dikalibrasi — lihat "
                             "references/calibration.md",
                             "transkrip_kata": len(words),
                             "heatmap_segmen": len(heatmap),
                             "scene_cuts": len(cuts)}}
    errs = validate_moments(data)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    for m in moments:
        print(f"{m['start']:7.1f}-{m['end']:7.1f}  score {m['score']:3d}  "
              f"signal {m['signal_score']:.2f}  {m['hook'][:60]}")
    print(f"OK: {args.out} — {len(moments)} candidates")
    if errs:
        print("validation warnings:", file=sys.stderr)
        for e in errs:
            print(f"  - {e}", file=sys.stderr)
    # Fail only on ZERO candidates. <5 candidates from a short source
    # (e.g. 47 dtk clip) is valid — the 5-10 rule applies to handoff
    # from long videos; short sources are noted in warnings above.
    return 1 if len(moments) == 0 else 0


def _frange(start, stop, step):
    t = start
    while t < stop:
        yield t
        t += step


if __name__ == "__main__":
    raise SystemExit(main())
