"""Test find_moments.py — riset momen multi-sinyal (youtube-clipping §5.1).

Aturan: tanpa jaringan dan tanpa unduh model di test default.
Yang diuji: fungsi murni dengan data sintetis + CLI end-to-end sintetis
(SRT + WAV buatan, ffmpeg lokal). Test video nyata lokal + heatmap live
ada di bagian akhir — di-SKIP kecuali diminta eksplisit (lihat marker di
bawah), supaya `./run_tests.sh` tetap cepat.
"""

import json
import os
import wave
from pathlib import Path

import numpy as np
import pytest

from conftest import REPO_ROOT, load_script, run_script, write_json

SCRIPT = "skills/youtube-clipping/scripts/find_moments.py"
MEDIA = Path.home() / "workspace" / "youtube" / "media-reactor"


@pytest.fixture(scope="module")
def fm():
    return load_script(SCRIPT)


# ---------------------------------------------------------------------------
# Data sintetis bersama
# ---------------------------------------------------------------------------

SRT_TEXT = """1
00:00:01,000 --> 00:00:03,000
He died! He died!

2
00:00:04,000 --> 00:00:06,500
I'm so glad I didn't rob this bank!

3
00:00:10,000 --> 00:00:12,000
Okay chat, let's play to see.
"""

ID_SRT_TEXT = """1
00:00:01,000 --> 00:00:03,500
Gila, kok bisa sih?

2
00:00:04,000 --> 00:00:07,000
Ternyata dia menang satu juta dolar!
"""


def make_words(fm, sentences):
    """[(start, text)] -> kata-kata {word, start, end} (ala Whisper)."""
    words = []
    for start, text in sentences:
        toks = text.split()
        step = 0.3
        for i, tok in enumerate(toks):
            words.append({"word": tok + " ",
                          "start": round(start + i * step, 3),
                          "end": round(start + (i + 1) * step, 3)})
    return words


def synth_ctx(fm, duration=300.0):
    """Konteks sintetis: 5 puncak heatmap + kata emosi tersebar."""
    sentences = [
        (10.0, "Halo semua, selamat datang di stream ini."),
        (25.0, "Kita main santai dulu sambil menunggu yang lain."),
        (30.0, "Gila! Tidak mungkin dia menang satu juta dolar?"),
        (45.0, "Oke, lanjut lagi ke ronde berikutnya ya."),
        (60.0, "Chat ramai sekali malam ini, terima kasih."),
        (75.0, "Sebentar, aku cek dulu pengaturannya."),
        (90.0, "Oh my god, he died! He died!"),
        (105.0, "Tidak bisa dipercaya, barusan itu gila sekali."),
        (120.0, "Kita ulangi dari awal, fokus lagi."),
        (135.0, "Suasananya makin seru, penonton makin banyak."),
        (150.0, "Akhirnya tantangan ini selesai, kita menang!"),
        (165.0, "Istirahat sebentar, minum dulu."),
        (180.0, "Balik lagi, masih ada ronde terakhir."),
        (195.0, "Semua bersiap, ini momen penentuan."),
        (210.0, "Kenapa semua orang tertawa? Apa yang terjadi?"),
        (225.0, "Aku juga tidak mengerti, tapi lucu sekali."),
        (240.0, "Sisa waktu tinggal sedikit, ayo selesaikan."),
        (255.0, "Hampir selesai, jangan sampai kalah."),
        (270.0, "Terima kasih sudah menonton, sampai jumpa lagi."),
        (285.0, "Jangan lupa subscribe dan sampai jumpa besok."),
    ]
    words = make_words(fm, sentences)
    heatmap = [{"start": t - 5, "end": t + 5, "value": v}
               for t, v in [(30, 0.8), (90, 1.0), (150, 0.6),
                            (210, 0.7), (270, 0.4)]]
    energy = [(float(t), 0.2 + (0.8 if t in (30, 90, 150) else 0.0))
              for t in range(0, 300)]
    return {"words": words, "heatmap": heatmap, "energy": energy,
            "energy_peaks": [(30.0, 3.0), (90.0, 4.0), (150.0, 2.5)],
            "bursts": [90.0], "cuts": [25.0, 90.0, 150.0, 210.0, 260.0],
            "comments": [{"time": 90.0, "text": "momen terbaik!"},
                         {"time": 91.0, "text": "wkwkwk ngakak"},
                         {"time": 150.0, "text": "akhirnya menang"}],
            "duration": duration, "median_wps": 2.5,
            "max_cuts_window": 2, "max_comments_window": 2,
            "weights": dict(fm.DEFAULT_WEIGHTS), "layout": "v3-split"}


# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

def test_load_config_defaults(fm):
    cfg = fm.load_config(None)
    assert cfg["weights"] == fm.DEFAULT_WEIGHTS
    assert cfg["window"]["target_seconds"] == 45.0
    assert cfg["layout_default"] == "v3-split"


def test_load_config_custom_weights_normalized(fm, tmp_path):
    cfg_p = tmp_path / "config.yaml"
    cfg_p.write_text(
        "find_moments:\n"
        "  weights: {heatmap: 6, audio_energy: 2, transcript: 2,\n"
        "            laugh_shout_burst: 1, scene_change: 1, comments: 1}\n"
        "  window: {target_seconds: 30}\n"
        "  layout_default: split-bagi-dua\n", encoding="utf-8")
    cfg = fm.load_config(str(cfg_p))
    # Total bobot mentah 13 -> heatmap 6/13 (bobot default sinyal lain
    # TIDAK ikut karena keenam bobot ditulis eksplisit di config).
    assert cfg["weights"]["heatmap"] == pytest.approx(6 / 13)
    assert abs(sum(cfg["weights"].values()) - 1.0) < 1e-9
    assert cfg["window"]["target_seconds"] == 30.0
    assert cfg["layout_default"] == "split-bagi-dua"


def test_load_config_missing_file_uses_defaults(fm, tmp_path):
    assert fm.load_config(str(tmp_path / "tidak-ada.yaml"))["weights"] \
        == fm.DEFAULT_WEIGHTS


# ---------------------------------------------------------------------------
# Transkrip: SRT + kalimat
# ---------------------------------------------------------------------------

def test_parse_srt_and_words_spacing(fm, tmp_path):
    """Regresi: kata SRT HARUS berspasi akhir (format Whisper) — tanpa itu
    'Oh my god' jadi 'Ohmygod' dan leksikon emosi gagal cocok."""
    p = tmp_path / "clip.srt"
    p.write_text(SRT_TEXT, encoding="utf-8")
    words, segs = fm.load_transcript(str(p))
    assert len(segs) == 3
    assert words[0]["word"] == "He "
    assert "".join(w["word"] for w in words[:4]) == "He died! He died! "
    toks = fm._tokens("".join(w["word"] for w in words))
    assert "died" in toks and "god" not in toks  # 'god' tidak ada di SRT ini
    p2 = tmp_path / "id.srt"
    p2.write_text(ID_SRT_TEXT, encoding="utf-8")
    words2, _ = fm.load_transcript(str(p2))
    toks2 = fm._tokens("".join(w["word"] for w in words2))
    assert "gila" in toks2 and "ternyata" in toks2  # slang ID dikenali


def test_build_sentences_merges_short_fragment(fm):
    """Regresi clip3: 'First' (1 kata, jeda SRT) bukan kalimat sendiri —
    digabung ke 'First ones to discover the planet.'"""
    words = make_words(fm, [(29.7, "First"),
                            (35.3, "ones to discover the planet.")])
    sents = fm.build_sentences(words)
    assert len(sents) == 1
    assert sents[0][2] == "First ones to discover the planet."


def test_sentence_hook_score_question_beats_plain(fm):
    assert fm.sentence_hook_score("Kenapa dia bisa menang satu juta?") > \
        fm.sentence_hook_score("Dia pergi ke toko kemarin.")
    assert fm.sentence_hook_score("") == 0


# ---------------------------------------------------------------------------
# Sinyal audio
# ---------------------------------------------------------------------------

def test_energy_peaks_finds_spike(fm):
    series = [(float(t), 0.2) for t in range(60)]
    series[30] = (30.0, 0.95)
    series[45] = (45.0, 0.9)
    peaks = fm.energy_peaks(series)
    assert peaks[0][0] == 30.0
    assert len(peaks) == 2


def test_pause_then_burst(fm):
    series = [(float(t), 0.5) for t in range(20)]
    series[10] = (10.0, 0.05)  # hening
    series[11] = (11.0, 1.2)  # ledakan >= 2x median (2 x 0,5 = 1,0)
    assert 11.0 in fm.pause_then_burst(series)


def test_audio_energy_series_synthetic_wav(fm, tmp_path):
    """WAV 16 kHz mono: jendela keras di tengah harus terbaca lebih tinggi."""
    p = tmp_path / "nada.wav"
    sr = 16000
    quiet = (np.sin(np.linspace(0, 40 * np.pi, sr)) * 1000).astype(np.int16)
    loud = (np.sin(np.linspace(0, 40 * np.pi, sr)) * 20000).astype(np.int16)
    data = np.concatenate([quiet, loud, quiet])
    with wave.open(str(p), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(data.tobytes())
    series = fm.audio_energy_series(str(p))
    assert len(series) == 3
    assert series[1][1] > 5 * series[0][1]


# ---------------------------------------------------------------------------
# Skoring sinyal + rubrik transkrip
# ---------------------------------------------------------------------------

def test_signal_scores_heatmap_peak_highest(fm):
    ctx = synth_ctx(fm)
    hot = fm.signal_scores((85.0, 95.0), ctx)
    cold = fm.signal_scores((250.0, 260.0), ctx)
    assert hot["heatmap"] == 1.0
    assert hot["heatmap"] > cold["heatmap"]
    assert hot["transcript"] > cold["transcript"]  # kata emosi di 90


def test_weighted_signal(fm):
    sig = {"heatmap": 1.0, "audio_energy": 0.5, "transcript": 0.0,
           "laugh_shout_burst": 0.0, "scene_change": 0.0, "comments": 0.0}
    w = {"heatmap": 0.3, "audio_energy": 0.2, "transcript": 0.2,
         "laugh_shout_burst": 0.1, "scene_change": 0.1, "comments": 0.1}
    assert fm.weighted_signal(sig, w) == pytest.approx(0.4)


def test_rubric_emotional_beats_flat(fm):
    ctx = synth_ctx(fm)
    words = ctx["words"]
    sig_hot = fm.signal_scores((85.0, 100.0), ctx)
    sig_flat = fm.signal_scores((5.0, 20.0), ctx)
    dims_hot, _r, _n = fm.score_transcript_window(words, 85.0, 100.0, sig_hot)
    dims_flat, _r2, _n2 = fm.score_transcript_window(words, 5.0, 20.0, sig_flat)
    assert dims_hot["emosi"] > dims_flat["emosi"]
    assert dims_hot["hook"] > dims_flat["hook"]


def test_rubric_standalone_penalty_pronoun_start(fm):
    ctx = synth_ctx(fm)
    words = make_words(fm, [(0.0, "Dia melakukannya lagi kemarin."),
                            (5.0, "Semua orang terkejut dan menang!")])
    sig = {"heatmap": 0.0, "audio_energy": 0.0, "transcript": 0.0,
           "laugh_shout_burst": 0.0, "scene_change": 0.0, "comments": 0.0}
    dims, _r, _n = fm.score_transcript_window(words, 0.0, 10.0, sig)
    assert dims["standalone"] < dims["konteks"]  # 'Dia...' di awal = butuh konteks


def test_rubric_no_transcript_is_neutral_and_flagged(fm):
    sig = {"heatmap": 1.0, "audio_energy": 0.0, "transcript": 0.0,
           "laugh_shout_burst": 0.0, "scene_change": 0.0, "comments": 0.0}
    dims, _r, no_tr = fm.score_transcript_window([], 0.0, 45.0, sig,
                                                 has_transcript=False)
    assert no_tr is True
    assert all(v == 5.0 for v in dims.values())


def test_detect_risks(fm):
    level, flags, _ = fm.detect_risks("reaksi murni kreator tanpa musik", {})
    assert level == "rendah" and flags == []  # negasi bukan penanda risiko
    level2, flags2, _ = fm.detect_risks("lagu ini dinyanyikan live", {})
    assert level2 in ("sedang", "tinggi") and flags2
    level3, _, _ = fm.detect_risks("lagu lagu musik soundtrack konser", {})
    assert level3 == "tinggi"
    _lv, flags4, _ = fm.detect_risks("shut the fuck up bro", {})
    assert any("bahasa kasar" in f for f in flags4)


def test_criteria_sum_and_copyright_mapping(fm):
    dims = {"hook": 8.0, "konflik": 7.0, "payoff": 9.0, "konteks": 8.0,
            "emosi": 9.0, "standalone": 7.0}
    sig = {"scene_change": 1.0}
    crit, total = fm.criteria_from_dims(dims, sig, "rendah")
    assert total == sum(crit.values()) and 0 <= total <= 100
    assert crit["risiko_hak_cipta"] == 10
    crit2, _ = fm.criteria_from_dims(dims, sig, "tinggi")
    assert crit2["risiko_hak_cipta"] == 0
    crit3, _ = fm.criteria_from_dims(dims, sig, "sedang")
    assert crit3["risiko_hak_cipta"] == 5


# ---------------------------------------------------------------------------
# Titik potong cerdas + kandidat
# ---------------------------------------------------------------------------

def test_smart_cut_starts_at_sentence(fm):
    words = make_words(fm, [(0.0, "Kalimat pembuka yang biasa saja."),
                            (10.0, "Kenapa dia bisa menang 1 juta dolar?"),
                            (20.0, "Akhirnya semua selesai dan kita menang!")])
    cfg = dict(fm.DEFAULT_WINDOW)
    start, end, first, _cold = fm.smart_cut(words, 12.0, cfg, duration=60.0)
    assert start == pytest.approx(8.5)  # awal kalimat hook - pre-roll 1,5
    assert first.startswith("Kenapa")
    assert end > 20.0  # payoff tidak terpotong
    assert end - start <= cfg["max_seconds"]


def test_smart_cut_cold_open_suggestion(fm):
    words = make_words(fm, [(0.0, "Halo semua, ini pembukaan yang panjang dan biasa."),
                            (20.0, "Lalu ada bagian tengah yang datar saja."),
                            (40.0, "Kenapa dia bisa menang 1 juta dolar?"),
                            (50.0, "Akhirnya selesai, kita menang!")])
    cfg = dict(fm.DEFAULT_WINDOW)
    _s, _e, _f, cold = fm.smart_cut(words, 5.0, cfg, duration=90.0)
    assert cold is not None and "1 juta" in cold


def test_smart_cut_no_transcript_is_symmetric(fm):
    cfg = dict(fm.DEFAULT_WINDOW)
    start, end, first, cold = fm.smart_cut([], 100.0, cfg, duration=300.0)
    assert start == pytest.approx(77.5) and end == pytest.approx(122.5)
    assert first == "" and cold is None


def test_build_candidates_sorted_valid(fm):
    ctx = synth_ctx(fm)
    moments = fm.build_candidates(ctx, dict(fm.DEFAULT_WINDOW), top_n=8)
    assert 5 <= len(moments) <= 8
    scores = [m["score"] for m in moments]
    assert scores == sorted(scores, reverse=True)
    assert moments[0]["start"] <= 95.0 and moments[0]["end"] >= 85.0  # puncak 1.0
    data = {"video_id": "uji123", "video_title": "Uji",
            "generated_at": "2026-12-04", "moments": moments}
    assert fm.validate_moments(data) == []


def test_validate_moments_catches_problems(fm):
    base = {"video_id": "uji", "video_title": "Uji",
            "generated_at": "2026-12-04", "moments": []}
    m = {"start": 0.0, "end": 45.0, "score": 80, "alasan": "ok",
         "hook": "hook", "layout": "v3-split",
         "risiko_hak_cipta": "rendah - ok"}
    assert fm.validate_moments({**base, "moments": [dict(m), dict(m, score=90)]})
    assert fm.validate_moments({**base, "moments": [dict(m, layout="aneh")]})
    assert fm.validate_moments({**base, "moments": [dict(m, start=10.0, end=60.0),
                                                    dict(m, start=12.0, end=50.0)]})
    assert fm.validate_moments({**base, "moments": [dict(m)]}) == []


# ---------------------------------------------------------------------------
# CLI end-to-end sintetis (tanpa jaringan / model)
# ---------------------------------------------------------------------------

def _write_wav(path, seconds=12, loud_at=None):
    sr = 16000
    data = (np.sin(np.linspace(0, 2 * np.pi * 440 * seconds, sr * seconds))
            * 3000).astype(np.int16)
    if loud_at is not None:
        i0 = int(loud_at * sr)
        data[i0:i0 + sr] = (np.sin(np.linspace(0, 2 * np.pi * 440, sr))
                            * 20000).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(data.tobytes())


def test_cli_help(fm):
    result = run_script(SCRIPT, ["--help"])
    assert result.returncode == 0
    assert "--transcript" in result.stdout and "--out" in result.stdout


def test_cli_synthetic_srt_wav(fm, tmp_path):
    srt_p = tmp_path / "clip.srt"
    srt_p.write_text(SRT_TEXT, encoding="utf-8")
    wav_p = tmp_path / "clip.wav"
    _write_wav(wav_p, seconds=12, loud_at=4)
    out = tmp_path / "moments.json"
    result = run_script(SCRIPT, ["--input", str(wav_p), "--transcript",
                                 str(srt_p), "--layout", "v3-split",
                                 "--out", str(out)])
    assert result.returncode == 0, result.stderr
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["moments"], "harus ada kandidat"
    assert fm.validate_moments(data) == []
    top = data["moments"][0]
    assert top["score"] > 30
    assert "He died" in top["hook"] or "bank" in top["hook"]
    assert data["find_moments"]["kalibrasi"].startswith("belum dikalibrasi")


def test_cli_config_weights_reflected(tmp_path):
    srt_p = tmp_path / "clip.srt"
    srt_p.write_text(SRT_TEXT, encoding="utf-8")
    wav_p = tmp_path / "clip.wav"
    _write_wav(wav_p, seconds=12, loud_at=4)
    cfg_p = tmp_path / "config.yaml"
    cfg_p.write_text("find_moments:\n  weights: {heatmap: 1.0, audio_energy: 0,"
                     " transcript: 0, laugh_shout_burst: 0, scene_change: 0,"
                     " comments: 0}\n", encoding="utf-8")
    out = tmp_path / "moments.json"
    result = run_script(SCRIPT, ["--input", str(wav_p), "--transcript",
                                 str(srt_p), "--config", str(cfg_p),
                                 "--out", str(out)])
    assert result.returncode == 0, result.stderr
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["find_moments"]["weights"]["heatmap"] == pytest.approx(1.0)
    assert all(m["signal_score"] == 0.0 for m in data["moments"])  # tanpa heatmap


def test_cli_comments_boost_signal(tmp_path):
    srt_p = tmp_path / "clip.srt"
    srt_p.write_text(SRT_TEXT, encoding="utf-8")
    wav_p = tmp_path / "clip.wav"
    _write_wav(wav_p, seconds=12)
    com_p = write_json(tmp_path, "comments.json",
                       [{"time": 1.5, "text": "momen terbaik!"},
                        {"time": 1.6, "text": "momen terbaik!"},
                        {"time": 2.0, "text": "wkwkwk"}])
    out = tmp_path / "moments.json"
    result = run_script(SCRIPT, ["--input", str(wav_p), "--transcript",
                                 str(srt_p), "--comments", str(com_p),
                                 "--out", str(out)])
    assert result.returncode == 0, result.stderr
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["moments"][0]["signals"]["comments"] > 0  # duplikat dihitung 1x


def test_cli_missing_input_fails():
    result = run_script(SCRIPT, ["--out", "/tmp/tidak-penting.json"])
    assert result.returncode != 0


# ---------------------------------------------------------------------------
# Video nyata — hanya bila diminta eksplisit (lambat: scenedetect 1080p60)
# ---------------------------------------------------------------------------

REAL = pytest.mark.skipif(
    os.environ.get("CLIP_REAL_VIDEO") != "1",
    reason="video nyata lokal — jalankan dengan CLIP_REAL_VIDEO=1")


@REAL
@pytest.mark.parametrize("clip", ["clip2", "clip3", "clip4"])
def test_real_local_clip(clip, tmp_path):
    """Klip lokal (b) 46-49 dtk + SRT: skrip jalan, kandidat valid.

    Reviewer: agen (bukan Rams) — lihat laporan §5.1 untuk penilaian
    'layak klip' tiap kandidat teratas.
    """
    src = MEDIA / f"{clip}-source.mp4"
    srt = MEDIA / f"{clip}-subs.srt"
    if not src.exists() or not srt.exists():
        pytest.skip(f"file lokal tidak ada: {src}")
    out = tmp_path / "moments.json"
    result = run_script(SCRIPT, ["--input", str(src), "--transcript",
                                 str(srt), "--layout", "v3-split",
                                 "--out", str(out)], timeout=180)
    assert result.returncode == 0, result.stderr
    data = json.loads(out.read_text(encoding="utf-8"))
    assert 1 <= len(data["moments"]) <= 10
    assert load_script(SCRIPT).validate_moments(data) == []
    assert all(m["hook"] and m["alasan"] for m in data["moments"])


@REAL
def test_real_speed_clip_audio_whisper_tiny(tmp_path):
    """Audio 43,5 dtk 'He died!' + --transcribe tiny (jalur numpy).

    Membuktikan jalur faster-whisper tanpa path file di audio nyata.
    """
    wav = MEDIA / "clip-audio.wav"
    if not wav.exists():
        pytest.skip(f"file lokal tidak ada: {wav}")
    out = tmp_path / "moments.json"
    result = run_script(SCRIPT, ["--input", str(wav), "--transcribe",
                                 "--model", "tiny", "--language", "en",
                                 "--layout", "v3-split",
                                 "--out", str(out)], timeout=180)
    assert result.returncode == 0, result.stderr
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["moments"]
    assert "died" in data["moments"][0]["hook"].lower()


@pytest.mark.network
def test_real_heatmap_speed_full_video(tmp_path):
    """Heatmap live video Speed GTA 6 (ID tercatat di lampiran):
    puncak 1,0 (11759-11935) harus jadi kandidat #1, 8 kandidat."""
    out = tmp_path / "moments.json"
    result = run_script(
        SCRIPT, ["--url", "https://www.youtube.com/watch?v=91c96JtcIFg",
                 "--layout", "v3-split", "--out", str(out)], timeout=180)
    assert result.returncode == 0, result.stderr
    data = json.loads(out.read_text(encoding="utf-8"))
    assert len(data["moments"]) == 8
    top = data["moments"][0]
    assert top["signals"]["heatmap"] == 1.0
    assert 11700 <= top["start"] <= 11935
