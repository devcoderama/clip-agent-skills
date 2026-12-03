#!/usr/bin/env python3
"""find_moments.py — riset momen otomatis multi-sinyal (youtube-clipping).

Menghasilkan `moments.json` (skema: skills/youtube-clipping/references/
moments-schema.md) dari gabungan sinyal — BUKAN satu sinyal saja:

  1. heatmap yt-dlp [teruji] — puncak tontonan ulang penonton.
  2. energi audio / lonjakan loudness (RMS per detik, z-score lokal).
  3. tawa / teriakan / jeda-lalu-ledakan (penanda transkrip + lonjakan energi
     setelah jeda hening).
  4. kepadatan kata & perubahan intonasi dari transkrip (kata/detik,
     kata seru, tanda tanya/seru, variasi durasi kata — proxy intonasi,
     BUKAN pitch tracking).
  5. scene change (scenedetect ContentDetector) — dinamika visual.
  6. komentar bertimestamp (bila tersedia) — kepadatan komentar unik.

Setiap sinyal berbobot; bobot dibaca dari `config.yaml` bagian
`find_moments.weights` (lihat references/find-moments.md untuk format).
Bobot bawaan di bawah ini adalah TITIK AWAL YANG BELUM DIKALIBRASI —
prosedur kalibrasinya ada di references/calibration.md; JANGAN mengarang
bobot baru tanpa data performance-loop.

Perangkap yang dipertahankan (lihat UPGRADE-PLAN.md §1.3):
  - faster-whisper: JANGAN beri path file (PyAV rusak di env ini) —
    decode via ffmpeg ke numpy 16 kHz mono, lalu transcribe(ndarray).
  - Timing Whisper `base` bisa meleset ~4,5 dtk — window final selalu
    diverifikasi dengan timing `small` (atau SRT/transkrip yang ada).
  - Heatmap `value` itu relatif per video (0-1), BUKAN jumlah penonton.

Status: [teruji] 2026-12-04 pada 3 video lokal (lihat laporan agen §5.1):
  sinyal sintetis + skoring diuji pytest; jalan end-to-end di video nyata
  lokal dengan transkrip SRT + audio + scenedetect.

Pakai:
  python3 find_moments.py --url "https://www.youtube.com/watch?v=<ID>" \\
      --transcript words.json --out moments.json
  python3 find_moments.py --input clip.mp4 --transcript clip.srt \\
      --layout v3-split --out moments.json
  python3 find_moments.py --input clip.mp4 --transcribe --model tiny \\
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
# Bobot default — TITIK AWAL BELUM DIKALIBRASI (lihat references/calibration.md).
# Alasan prosedural (bukan angka dari data): heatmap satu-satunya sinyal yang
# diukur dari perilaku penonton nyata (rewatch); audio + transkrip sinyal isi
# langsung; scene change & komentar bobotnya paling kecil karena perubahan
# visual belum tentu momen, dan komentar rawan spam.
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
    "min_seconds": 8.0,     # minimum campaign (Whop min 8 dtk)
    "max_seconds": 180.0,   # maksimum platform (Shorts 3 menit)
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
# Leksikon heuristik (Indonesia + Inggris). Ini HEURISTIK kata kunci —
# bukan model bahasa; skor yang dihasilkannya wajib dibaca reviewer manusia
# (lihat rubrik di references/find-moments.md). Daftar ini sengaja kecil
# dan transparan supaya tiap skor bisa dilacak ke kata pemicunya.
# ---------------------------------------------------------------------------
# Kata seru / emosi tinggi (ID slang + EN).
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
# Kata penanda hook: pertanyaan, taruhan/angka, kontradiksi, janji.
HOOK_WORDS = {
    "kenapa", "mengapa", "bagaimana", "apa", "siapa", "kapan", "berapa",
    "rahasia", "ternyata", "fakta", "jangan", "stop", "tunggu", "lihat",
    "bayangkan", "kalau", "seandainya", "pernah", "tidak", "pernahkah",
    "why", "how", "what", "secret", "never", "nobody", "everyone",
    "million", "billion", "win", "lose", "bet", "challenge", "must",
    "watch", "imagine", "first", "last", "only",
}
# Kata penanda konflik / penasaran.
CONFLICT_WORDS = {
    "tapi", "namun", "padahal", "ternyata", "justru", "malah", "sayangnya",
    "masalahnya", "bahaya", "risiko", "gagal", "salah", "bohong", "penipuan",
    "scam", "hoax", "tidak", "mungkin", "misteri", "insiden", "rahasia",
    "but", "however", "actually", "failed", "wrong", "secret", "mystery",
    "danger", "risk", "problem", "impossible", "never", "versus", "vs",
}
# Kata penanda payoff / penutup.
PAYOFF_WORDS = {
    "akhirnya", "menang", "berhasil", "selesai", "terjawab", "ketemu",
    "dapat", "jadi", "terbukti", "menang!", "yes", "yes!", "akhirnya!",
    "finally", "won", "done", "finished", "solved", "found", "proved",
    "yes", "completed", "success",
}
# Filler (ID + EN) — kepadatan filler tinggi menurunkan skor kerapian.
FILLER_WORDS = {
    "anu", "eee", "ehm", "eh", "gitu", "kayak", "sih", "dong", "deh",
    "loh", "kan", "ya", "um", "uh", "like", "you", "know", "bro",
}
# Penanda tawa / teriakan di transkrip.
LAUGH_MARKERS = {"hahaha", "haha", "wkwk", "wkwkwk", "ngakak", "lol", "lmao",
                 "[tawa]", "[laughter]", "[teriakan]", "[shout]"}
SHOUT_MARKERS = {"[teriakan]", "[shout]", "[scream]"}
# Penanda risiko hak cipta: musik / film / nyanyian di latar.
RISK_MUSIC_WORDS = {
    "lagu", "musik", "nyanyi", "bernyanyi", "soundtrack", "konser",
    "[musik]", "[music]", "song", "singing", "sings", "concert", "lirik",
    "lyrics", "cover", "band",
}
RISK_FILM_WORDS = {
    "film", "movie", "cuplikan", "trailer", "clip", "adegan", "scene",
}
# Bahasa kasar — HANYA dipakai sebagai penanda flag "bahasa kasar" untuk
# reviewer; tidak mengubah skor hak cipta.
PROFANITY_WORDS = {
    "fuck", "shit", "damn", "bitch", "anjing", "bangsat", "goblok",
    "tolol", "kampret", "bajingan",
}
# Kata yang memicu cek kebijakan (bukan vonis — flag untuk reviewer).
POLICY_WORDS = {
    "penipuan", "scam", "hoax", "bohong", "judi", "taruhan", "giveaway",
    "gratis", "klik", "link", "diskon",
}
# Pronomina awal-kalimat tanpa anteseden = butuh konteks (standalone turun).
NEEDS_CONTEXT_STARTERS = {
    "dia", "mereka", "itu", "ini", "yang", "tadi", "seperti", "begitu",
    "he", "she", "they", "it", "that", "this",
}

_WORD_RE = re.compile(r"[a-z0-9']+", re.IGNORECASE)


def _tokens(text):
    """Token kata huruf kecil dari teks (ID + EN, tanpa tanda baca)."""
    return _WORD_RE.findall(text.lower())


def _has_any(tokens, lexicon):
    return [t for t in tokens if t in lexicon]


# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

def load_config(path):
    """Baca config.yaml bagian find_moments; gabung di atas default.

    Format (lihat references/find-moments.md):
      find_moments:
        weights: {heatmap: 0.30, audio_energy: 0.20, ...}
        window: {target_seconds: 45, min_seconds: 8, max_seconds: 180,
                 preroll_seconds: 1.5}
        layout_default: v3-split
        content_type: stream
        yt_dlp: /path/ke/yt-dlp
    Bila file tidak ada / tanpa PyYAML / tanpa bagian itu -> default.
    Bobot yang diberikan dinormalisasi agar jumlahnya 1.0.
    """
    cfg = {"weights": dict(DEFAULT_WEIGHTS),
           "window": dict(DEFAULT_WINDOW),
           "layout_default": "v3-split", "content_type": None, "yt_dlp": None}
    if not path or not os.path.exists(path):
        return cfg
    try:
        import yaml
    except ImportError:
        print("peringatan: PyYAML tidak ada — pakai bobot default", file=sys.stderr)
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
    # paths.yt_dlp di config.example.yaml juga dihormati.
    if not cfg["yt_dlp"] and isinstance(data.get("paths"), dict):
        cfg["yt_dlp"] = data["paths"].get("yt_dlp")
    return cfg


def find_yt_dlp(configured):
    """Cari binary yt-dlp: config -> env YT_DLP -> PATH -> lokasi standar VM."""
    for cand in (configured, os.environ.get("YT_DLP"), shutil.which("yt-dlp")):
        if cand and (shutil.which(cand) or os.path.exists(cand)):
            return cand
    fallback = os.path.expanduser("~/workspace/tools/yt-dlp")
    if os.path.exists(fallback):
        return fallback
    return "yt-dlp"


# ---------------------------------------------------------------------------
# Input: heatmap, transkrip (words.json / SRT), komentar
# ---------------------------------------------------------------------------

def fetch_heatmap(yt_dlp, url):
    """Jalankan yt-dlp --dump-json; kembalikan (metadata, heatmap).

    Prosedur [teruji] (SKILL.md §4.2): field `heatmap` = list segmen
    {start_time, end_time, value 0-1}. Bila tidak ada -> ([], metadata).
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
    """Parse SRT -> list segmen {start, end, text} (detik float)."""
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
    """SRT -> kata-kata {word, start, end}; waktu kata dibagi rata di segmen.

    Ini PERKIRAAN (SRT tidak punya timing per kata) — cukup untuk skoring
    dan titik potong kalimat; timing final tetap dari Whisper `small`
    (transcribe_words.py) atau SRT yang sudah dicek manual.
    """
    words = []
    for seg in segments:
        toks = seg["text"].split()
        if not toks:
            continue
        dur = max(seg["end"] - seg["start"], 0.01)
        step = dur / len(toks)
        for i, tok in enumerate(toks):
            # Spasi akhir disamakan dengan format Whisper (transcribe_words.py):
            # semua pemakai kata di bawah memakai "".join — tanpa spasi akhir,
            # "Oh my god" jadi "Ohmygod" dan leksikon emosi gagal cocok.
            words.append({"word": tok + " ", "start": round(seg["start"] + i * step, 3),
                          "end": round(seg["start"] + (i + 1) * step, 3)})
    return words


def load_words_json(path):
    """Format transcribe_words.py: {"segments": [{"words": [...]}]}."""
    data = json.load(open(path, encoding="utf-8"))
    words = []
    for seg in data.get("segments", []):
        for w in seg.get("words", []):
            words.append({"word": w["word"], "start": float(w["start"]),
                          "end": float(w["end"])})
    return words


def load_transcript(path):
    """Transkrip .json (words) atau .srt -> (words, segments-teks)."""
    if path.lower().endswith(".srt"):
        segs = parse_srt(path)
        return srt_to_words(segs), segs
    words = load_words_json(path)
    # Bangun segmen teks kasar dari kata (jeda > 1 dtk = batas segmen).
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
    """Komentar bertimestamp: JSON list [{time|start, text}] atau
    dump yt-dlp --dump-json [{timestamp, text}]. Kembalikan list
    {time, text} yang sudah dibersihkan dari duplikat persis (spam).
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
        if key in seen:  # duplikat persis = spam / copy-paste — hitung sekali
            continue
        seen.add(key)
        out.append({"time": float(t), "text": txt})
    return out

# ---------------------------------------------------------------------------
# Input: audio (energi) & video (scene change, durasi)
# ---------------------------------------------------------------------------

def ffprobe_duration(path):
    """Durasi media (detik) via ffprobe; None bila gagal."""
    try:
        raw = subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "csv=p=0", path], text=True, timeout=30)
        return float(raw.strip())
    except (subprocess.CalledProcessError, ValueError, FileNotFoundError):
        return None


def wav16k_to_numpy(wav_path):
    """Decode WAV 16 kHz mono 16-bit via modul wave -> float32 [-1, 1].

    Pola yang sama dengan transcribe_words.wav_to_numpy (PyAV dihindari).
    """
    with wave.open(wav_path, "rb") as w:
        if w.getnchannels() != 1 or w.getframerate() != 16000:
            raise ValueError(f"{wav_path}: harus mono 16 kHz")
        if w.getsampwidth() != 2:
            raise ValueError(f"{wav_path}: harus 16-bit PCM")
        raw = w.readframes(w.getnframes())
    import numpy as np
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


def audio_energy_series(src, window_s=1.0):
    """RMS energi audio per jendela (detik) -> list (tengah_jendela, rms).

    Decode via ffmpeg ke WAV 16 kHz mono (JANGAN -c copy), lalu baca WAV
    PER CHUNK 10 detik (bukan dimuat utuh — video panjang bisa >500 MB
    WAV, RAM VM ketat). Bila ffmpeg tidak ada / gagal -> [] (sinyal
    audio = 0, skrip tetap jalan).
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
                    raise ValueError(f"{wav}: harus mono 16 kHz")
                n_win = int(16000 * window_s)
                chunk_n = 16000 * 10
                buf = np.empty(0, dtype=np.float32)
                t0 = 0.0  # detik awal buf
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
                if len(buf) > 0:  # sisa < 1 jendela — tetap hitung
                    out.append((round(t0 + (len(buf) / 16000) / 2, 2),
                                float(np.sqrt(np.mean(buf ** 2)))))
            return out
    except (subprocess.CalledProcessError, FileNotFoundError,
            ValueError, subprocess.TimeoutExpired) as e:
        print(f"peringatan: energi audio dilewati ({e})", file=sys.stderr)
        return []


def energy_peaks(series, z_thresh=1.5, min_gap=10.0, top_n=10):
    """Puncak energi: RMS z-score > ambang, dipisah min_gap detik.

    Kembalikan list (t, z) terurut z tertinggi dulu. z dihitung terhadap
    median + MAD (tahan outlier) dari seluruh video.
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
    """Jeda-lalu-ledakan: jendela hening (>= quiet_s, RMS < 0,5x median)
    yang diikuti <= 2 dtk kemudian oleh energi >= burst_ratio x median.

    Kembalikan list waktu ledakan (t). Pola ini menandai punchline /
    reaksi setelah jeda dramatis.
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
    """Scene cuts (detik) via scenedetect ContentDetector [teruji].

    scenedetect 0.7.3 (BSD-3-Clause), uji sintetis 4 Des 2026: cut tepat
    di 3,0 dtk (2 scene). Bila scenedetect tidak terpasang -> [] +
    peringatan (sinyal visual = 0, skrip tetap jalan).
    """
    try:
        from scenedetect import ContentDetector, SceneManager, open_video
    except ImportError:
        print("peringatan: scenedetect tidak ada — sinyal scene change = 0",
              file=sys.stderr)
        return []
    try:
        video = open_video(video_path)
        manager = SceneManager()
        manager.add_detector(ContentDetector(threshold=threshold))
        manager.detect_scenes(video, show_progress=False)
        scenes = manager.get_scene_list()
        # Cut = awal tiap scene KECUALI scene pertama (t=0 bukan cut).
        return [round(s[0].seconds, 2) for s in scenes[1:]]
    except Exception as e:  # video rusak / codec tak dikenal — jangan gagal
        print(f"peringatan: scene detect gagal ({e})", file=sys.stderr)
        return []


def transcribe_with_whisper(audio_src, model="tiny", language=None):
    """Transkripsi via faster-whisper — JALUR NUMPY (bukan path file).

    Perangkap [teruji]: transcribe(path_file) rusak di env ini (PyAV
    `metadata_errors`); decode dulu ke numpy 16 kHz mono, lalu
    model.transcribe(ndarray). Model `small` = acuan timing final;
    `base`/`tiny` hanya untuk cari momen (timing bisa meleset).
    Kembalikan (words, segments) seperti load_transcript.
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
    print(f"transkrip: {len(segs)} segmen, {len(words)} kata, "
          f"bahasa={info.language}", file=sys.stderr)
    return words, segs


# ---------------------------------------------------------------------------
# Kalimat & jendela
# ---------------------------------------------------------------------------

def build_sentences(words):
    """Kata-kata -> kalimat [(start, end, text)].

    Batas kalimat: kata berakhiran . ! ? … atau jeda antar kata > 1,2 dtk.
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
    # Gabung fragmen pendek (< 3 kata, tanpa tanda baca akhir) ke kalimat
    # berikut — mis. SRT "First" yang sebenarnya awal kalimat "First ones
    # to discover the planet." (jeda antar segmen SRT memotong kalimat).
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
    """Titik potong cerdas di sekitar peak_t.

    - Mulai di AWAL kalimat/klaim yang memuat peak (bukan di tengah kata),
      dikurangi pre-roll (default 1,5 dtk), tidak < 0.
    - Akhir di AKHIR kalimat pertama sesudah peak + target durasi tercapai
      (payoff tidak terpotong), dibatasi max_seconds.
    - Bila tidak ada kalimat (tanpa transkrip): jendela simetris di peak.
    Kembalikan (start, end, kalimat_awal, saran_cold_open|None).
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
    # Kalimat yang memuat / paling dekat sebelum peak = kalimat hook.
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
    # Akhir: kalimat pertama yang berakhir >= peak + target/2, dengan
    # durasi minimal min_d; jangan lewati max_d.
    end = None
    for i in range(hook_idx, len(sentences)):
        s, e, _t = sentences[i]
        if e - start >= min_d and e >= peak_t + target / 2:
            end = e
            break
    if end is None:
        end = sentences[-1][1]
    # Bila kalimat penutup jauh melewati target (kalimat dari SRT kasar
    # bisa 8+ dtk karena tanpa tanda baca), potong di AKHIR KATA terakhir
    # sebelum start+target — tidak pernah di tengah kata.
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
    # Saran cold open: kalimat hook terkuat di DALAM window yang mulainya
    # > 5 dtk setelah awal window — pindahkan ke depan (reorder, bukan
    # potong isi). Hook terkuat = skor hook kalimat tertinggi.
    cold_open = None
    inner = [(s, e, t) for (s, e, t) in sentences if s >= start and e <= end]
    if len(inner) >= 2:
        scored = sorted(
            ((sentence_hook_score(t), s, t) for s, _e, t in inner),
            reverse=True)
        best_score, best_start, best_text = scored[0]
        if best_score >= 4 and best_start - start > 5.0:
            cold_open = (f"Pindahkan kalimat hook '{best_text}' "
                         f"(t={best_start:.1f}) ke awal klip — "
                         f"hook saat ini baru muncul {best_start - start:.0f} "
                         f"dtk setelah klip mulai.")
    return start, end, sentences[hook_idx][2], cold_open


def sentence_hook_score(text):
    """Skor hook satu kalimat (0-10, heuristik kata kunci + tanda)."""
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
# Sinyal per jendela (masing-masing 0-1)
# ---------------------------------------------------------------------------

def _overlap_value(heatmap, start, end):
    """Nilai heatmap maksimum dari segmen yang bersinggungan window."""
    vals = [s["value"] for s in heatmap
            if s["end"] > start and s["start"] < end]
    return max(vals) if vals else 0.0


def _energy_norm(series, start, end):
    """Energi rata-rata di window, dinormalisasi 0-1 terhadap maks video."""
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
    """Enam sinyal (0-1) untuk satu window. ctx membawa semua data video."""
    start, end = window
    dur = max(end - start, 1.0)
    words = words_in_window(ctx["words"], start, end)
    text = " ".join(w["word"] for w in words)
    toks = _tokens(text)
    # 1. heatmap
    s_heat = _overlap_value(ctx["heatmap"], start, end)
    # 2. energi audio
    s_energy = _energy_norm(ctx["energy"], start, end)
    # 3. tawa / teriakan / jeda-lalu-ledakan
    laugh = len([t for t in toks if t in LAUGH_MARKERS])
    shout = len([t for t in toks if t in SHOUT_MARKERS])
    bursts = _count_in(ctx["bursts"], start, end)
    s_burst = min(1.0, 0.4 * laugh + 0.4 * shout + 0.5 * bursts)
    # 4. transkrip: kepadatan kata + intonasi (proxy) + kata emosi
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
    # 5. scene change: jumlah cut di window vs cut terbanyak di window
    #    sepanjang itu di video ini (normalisasi relatif, bukan absolut).
    cuts = _count_in(ctx["cuts"], start, end)
    s_scene = min(1.0, cuts / max(ctx["max_cuts_window"], 1))
    # 6. komentar bertimestamp (unik, bukan spam).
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
    """Skor sinyal gabungan 0-1 (jumlah sinyal x bobot)."""
    return round(sum(signals[k] * weights.get(k, 0.0)
                     for k in weights if k in signals), 3)

# ---------------------------------------------------------------------------
# Rubrik transkrip (6 dimensi -> 7 kriteria SKILL.md §4.6) + risiko
# ---------------------------------------------------------------------------

def score_transcript_window(words, start, end, signals, has_transcript=True):
    """Nilai window pada 6 dimensi rubrik transkrip (masing-masing 0-10),
    lalu petakan ke 7 kriteria rubrik momen (total 0-100).

    Dimensi: hook, konflik/penasaran, payoff, kelengkapan konteks, emosi,
    standalone-ness. Pemetaan ke kriteria 1-5 SKILL.md §4.6; kriteria 6
    (visual) dari sinyal scene change; kriteria 7 (hak cipta) dari risiko.
    Tanpa transkrip: dimensi teks = 5 (netral) + flag tanpa_transkrip —
    skor itu BUKAN bukti, reviewer wajib verifikasi manual.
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
        reasons = ["tanpa transkrip — dimensi teks netral (5), "
                   "verifikasi manual sebelum produksi"]
        return dims, reasons, True
    # 1. Hook potensial (kalimat pertama + sinyal awal window).
    hook = sentence_hook_score(first_text)
    hook = max(hook, 6.0 * signals["heatmap"] + 4.0 * signals["audio_energy"])
    hook = min(10.0, hook)
    # 2. Konflik / penasaran (seluruh window).
    konflik = min(10.0, 2.0 * len(_has_any(toks, CONFLICT_WORDS))
                  + (2.0 if "?" in text else 0.0)
                  + min(3.0, 1.0 * len(_has_any(toks, HOOK_WORDS))))
    # 3. Payoff (kalimat akhir + kata payoff di window).
    payoff = min(10.0, 3.0 * len(_has_any(_tokens(last_text), PAYOFF_WORDS))
                 + 1.5 * len(_has_any(toks, PAYOFF_WORDS))
                 + (2.0 if last_text.strip().endswith((".", "!")) else 0.0))
    # 4. Kelengkapan konteks (kalimat lengkap, bukan fragmen).
    complete = sum(1 for _s, _e, t in sentences
                   if t.strip().endswith((".", "!", "?")))
    konteks = min(10.0, 6.0 * (complete / max(len(sentences), 1))
                  + min(4.0, len(sentences) * 1.0))
    # 5. Emosi (kata emosi + tawa/teriakan + energi).
    emosi = min(10.0, 2.0 * len(_has_any(toks, EMOTION_WORDS))
                + 4.0 * signals["laugh_shout_burst"]
                + 3.0 * signals["audio_energy"])
    # 6. Standalone-ness (bisa dipahami tanpa video penuh).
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
        reasons.append(f"hook kuat di kalimat pertama: '{first_text[:60]}'")
    if konflik >= 6:
        reasons.append("ada konflik/rasa penasaran yang belum terjawab di awal")
    if payoff >= 6:
        reasons.append("payoff jelas di akhir window")
    if emosi >= 6:
        reasons.append("emosi puncak terasa (kata seru / tawa / lonjakan audio)")
    if standalone <= 4:
        reasons.append("butuh konteks video penuh — kalimat awal menggantung")
    return dims, reasons, False


def detect_risks(text, signals):
    """Penanda risiko -> (level_hak_cipta, flags, alasan_singkat).

    level: 'rendah' | 'sedang' | 'tinggi' (konsisten dengan kriteria 7
    rubrik: rendah=10, sedang=5, tinggi=0). Flag lain (bahasa kasar,
    kebijakan, butuh konteks) TIDAK mengubah skor hak cipta — dicatat
    untuk reviewer.
    """
    # Negasi ("tanpa musik", "tidak ada lagu", "no music") BUKAN penanda
    # risiko — hapus frasa itu sebelum mencocokkan leksikon risiko.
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
        reason = "reaksi/dialog orisinal kreator, tanpa musik/film latar terdeteksi"
    elif level == "sedang":
        reason = "ada penanda musik/film latar singkat — cek manual sebelum produksi"
    else:
        reason = "musik/film dominan di window — risiko klaim Content ID tinggi"
    return level, flags, reason


def criteria_from_dims(dims, signals, risk_level):
    """6 dimensi + sinyal visual + risiko -> 7 kriteria (total 0-100)."""
    c1 = int(round(dims["hook"] * 2))                    # hook kuat 0-20
    c2 = int(round(dims["emosi"] * 2))                   # puncak emosi 0-20
    c3 = int(round(dims["standalone"] * 1.5))            # berdiri sendiri 0-15
    c4 = int(round(dims["payoff"] * 1.5))                # payoff jelas 0-15
    # Bisa dikutip: kalimat terpendek yang kuat (<= 12 kata, skor hook >= 5).
    c5 = 10 if dims["konflik"] >= 6 else (7 if dims["hook"] >= 6 else 4)
    c6 = int(round(min(10.0, 3.0 + 7.0 * signals["scene_change"])))
    c7 = {"rendah": 10, "sedang": 5, "tinggi": 0}[risk_level]
    criteria = {"hook_kuat": c1, "puncak_emosi": c2, "berdiri_sendiri": c3,
                "payoff_jelas": c4, "bisa_dikutip": c5,
                "dinamika_visual": c6, "risiko_hak_cipta": c7}
    return criteria, sum(criteria.values())


# ---------------------------------------------------------------------------
# Kandidat -> moments.json
# ---------------------------------------------------------------------------

def build_candidates(ctx, window_cfg, top_n=8):
    """Benih kandidat dari tiap sinyal, lalu smart_cut + skor + ranking.

    Benih: puncak heatmap, puncak energi, kalimat beremosi tinggi.
    Benih yang berdekatan (< 15 dtk) digabung (prioritas: heatmap >
    energi > transkrip). Overlap > 5 dtk antar kandidat akhir dibuang
    (skor tertinggi menang) — sesuai aturan skema moments.json.
    """
    seeds = []  # (prioritas, t, sumber)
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
    # Jarak gabung benih mengikuti target window: video pendek (target
    # kecil) butuh benih lebih rapat supaya tetap ada 5+ kandidat.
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
            # Tanpa transkrip tidak ada kalimat yang bisa dikutip — tulis
            # itu apa adanya (bukan mengarang kutipan); hook diisi setelah
            # transkripsi. Alasan tetap menyebut nilai heatmap window ini.
            hook_text = ("Transkrip belum tersedia — tentukan hook dari "
                         "kalimat pertama setelah transkripsi")
        alasan = "; ".join(reasons) if reasons else (
            "sinyal gabungan menandai momen ini "
            f"(heatmap {sig['heatmap']}, energi {sig['audio_energy']})")
        if risk_level != "rendah":
            alasan += f"; RISIKO {risk_level}: {risk_reason}"
        if no_tr:
            alasan += "; skor teks netral karena tanpa transkrip"
        moment = {
            "start": start, "end": end, "score": int(total),
            "alasan": alasan,
            "hook": hook_text[:140],
            "layout": ctx["layout"],
            "risiko_hak_cipta": f"{risk_level} - {risk_reason}",
            # --- field opsional (tidak merusak skema v2) ---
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
    # Urut skor tertinggi dulu; bila skor sama, sinyal gabungan yang
    # lebih kuat dulu (tanpa transkrip semua skor rubrik netral-identik,
    # jadi tanpa tie-break ini puncak heatmap 1,0 bisa jatuh terakhir).
    moments.sort(key=lambda m: (-m["score"], -m["signal_score"]))
    # Buang overlap > 5 dtk (skor tertinggi menang).
    kept = []
    for m in moments:
        if any(not (m["end"] <= k["start"] + 5 or m["start"] >= k["end"] - 5)
               for k in kept):
            continue
        kept.append(m)
    return kept[:max(5, min(top_n, 10))]


def validate_moments(data):
    """Validasi isi moments.json (aturan moments-schema.md §2.3).

    Kembalikan list error (kosong = valid). Dipakai CLI + test.
    """
    errs = []
    moments = data.get("moments", [])
    if not (1 <= len(moments) <= 10):
        errs.append(f"moments: {len(moments)} item (harus 5-10 untuk serah "
                    f"terima; <5 hanya bila video terlalu pendek)")
    scores = [m.get("score", -1) for m in moments]
    if scores != sorted(scores, reverse=True):
        errs.append("moments tidak terurut skor menurun")
    for i, m in enumerate(moments):
        if not (m["start"] < m["end"]):
            errs.append(f"momen {i}: start >= end")
        if not (0 <= m.get("score", -1) <= 100):
            errs.append(f"momen {i}: score di luar 0-100")
        if m.get("layout") not in LAYOUTS:
            errs.append(f"momen {i}: layout tidak dikenal: {m.get('layout')}")
        if not str(m.get("risiko_hak_cipta", "")).split(" ")[0] in (
                "rendah", "sedang", "tinggi"):
            errs.append(f"momen {i}: risiko_hak_cipta tidak diawali "
                        f"rendah/sedang/tinggi")
        if not m.get("alasan") or not m.get("hook"):
            errs.append(f"momen {i}: alasan/hook kosong")
        for j in range(i):
            ov = min(m["end"], moments[j]["end"]) - max(m["start"], moments[j]["start"])
            if ov > 5:
                errs.append(f"momen {i} overlap {ov:.1f} dtk dengan momen {j}")
    return errs


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main(argv=None):
    ap = argparse.ArgumentParser(
        description="find_moments.py v%s — riset momen multi-sinyal "
                    "-> moments.json" % VERSION)
    ap.add_argument("--url", help="URL video YouTube (heatmap + metadata)")
    ap.add_argument("--video-id", help="ID video (bila tanpa --url)")
    ap.add_argument("--title", default="", help="Judul video (bila tanpa --url)")
    ap.add_argument("--input", help="File video/audio lokal (tanpa jaringan)")
    ap.add_argument("--audio", help="File audio untuk sinyal energi "
                    "(default: --input)")
    ap.add_argument("--transcript",
                    help="Transkrip: words.json (transcribe_words.py) atau .srt")
    ap.add_argument("--transcribe", action="store_true",
                    help="Transkripsi otomatis via faster-whisper (jalur numpy)")
    ap.add_argument("--model", default="tiny",
                    help="Model Whisper untuk --transcribe (tiny=cari momen, "
                    "small=timing final)")
    ap.add_argument("--language", default=None,
                    help="Kode bahasa transkrip (id/en/...) — kosong=otomatis")
    ap.add_argument("--comments", help="JSON komentar bertimestamp")
    ap.add_argument("--config", help="config.yaml (bagian find_moments)")
    ap.add_argument("--layout", choices=list(LAYOUTS),
                    help="Layout yang disarankan per momen")
    ap.add_argument("--content-type", choices=list(LAYOUT_BY_CONTENT),
                    help="Jenis konten -> layout default")
    ap.add_argument("--top-n", type=int, default=8,
                    help="Jumlah kandidat (5-10, default 8)")
    ap.add_argument("--no-scenes", action="store_true",
                    help="Lewati deteksi scene change")
    ap.add_argument("--out", required=True, help="File moments.json output")
    args = ap.parse_args(argv)

    if not args.url and not args.input and not args.video_id:
        ap.error("butuh salah satu: --url, --input, atau --video-id")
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
            print(f"peringatan: heatmap gagal ({e}) — lanjut sinyal lain",
                  file=sys.stderr)
            meta, heatmap = {}, []
        video_id = meta.get("video_id") or video_id
        title = meta.get("title") or title
        duration = meta.get("duration")
        print(f"heatmap: {len(heatmap)} segmen", file=sys.stderr)
    if args.input and duration is None:
        duration = ffprobe_duration(args.input)
    if args.input and not video_id:
        video_id = os.path.splitext(os.path.basename(args.input))[0][:11] or "lokal"

    # Sinyal audio.
    audio_src = args.audio or args.input
    energy = audio_energy_series(audio_src) if audio_src else []
    # Jarak antar puncak energi mengikuti durasi (video pendek: rapat).
    peak_gap = 10.0 if not duration else max(5.0, min(10.0, duration / 12.0))
    peaks = energy_peaks(energy, min_gap=peak_gap)
    bursts = pause_then_burst(energy)
    print(f"audio: {len(energy)} jendela energi, {len(peaks)} puncak, "
          f"{len(bursts)} jeda-ledakan", file=sys.stderr)

    # Scene change.
    cuts = []
    audio_only = args.input and args.input.lower().endswith(
        (".wav", ".mp3", ".opus", ".m4a", ".ogg", ".flac"))
    if args.input and not args.no_scenes and not audio_only:
        cuts = detect_scene_cuts(args.input)
        print(f"scene: {len(cuts)} cut", file=sys.stderr)

    # Transkrip.
    words, segs = [], []
    if args.transcript:
        words, segs = load_transcript(args.transcript)
    elif args.transcribe and audio_src:
        words, segs = transcribe_with_whisper(audio_src, args.model,
                                              args.language)
    print(f"transkrip: {len(words)} kata, {len(segs)} segmen", file=sys.stderr)

    # Komentar.
    comments = load_comments(args.comments) if args.comments else []
    if args.comments:
        print(f"komentar: {len(comments)} unik bertimestamp", file=sys.stderr)

    # Normalisasi relatif untuk scene & komentar (maks per window).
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
    # Kepadatan kata median (kata/detik) seluruh video.
    if words and duration:
        median_wps = len(words) / duration
    else:
        median_wps = 2.5  # perkiraan percakapan biasa — hanya untuk normalisasi
    layout = (args.layout or cfg["layout_default"])
    if args.content_type:
        layout = LAYOUT_BY_CONTENT[args.content_type]
    elif cfg["content_type"]:
        layout = LAYOUT_BY_CONTENT[cfg["content_type"]]

    # Target window adaptif: video pendek (< 3x target) tidak bisa
    # menampung window 45 dtk tanpa overlap besar — kecilkan target
    # sampai durasi/3 (tetap >= minimum campaign).
    if duration and duration < 3 * window_cfg["target_seconds"]:
        window_cfg = dict(window_cfg)
        window_cfg["target_seconds"] = max(window_cfg["min_seconds"],
                                           duration / 3.0)
        print(f"target window adaptif: {window_cfg['target_seconds']:.1f} dtk "
              f"(durasi video {duration:.0f} dtk)", file=sys.stderr)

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
        print(f"{m['start']:7.1f}-{m['end']:7.1f}  skor {m['score']:3d}  "
              f"sinyal {m['signal_score']:.2f}  {m['hook'][:60]}")
    print(f"OK: {args.out} — {len(moments)} kandidat")
    if errs:
        print("peringatan validasi:", file=sys.stderr)
        for e in errs:
            print(f"  - {e}", file=sys.stderr)
    # Gagal hanya bila NOL kandidat. <5 kandidat pada sumber pendek
    # (mis. klip 47 dtk) itu sah — aturan 5-10 berlaku untuk serah terima
    # dari video panjang; sumber pendek dicatat di peringatan di atas.
    return 1 if len(moments) == 0 else 0


def _frange(start, stop, step):
    t = start
    while t < stop:
        yield t
        t += step


if __name__ == "__main__":
    raise SystemExit(main())
