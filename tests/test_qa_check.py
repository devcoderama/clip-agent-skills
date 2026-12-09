"""Unit + e2e test skills/clip-qa-gate/scripts/qa_check.py (v0.2.0).

Cakupan v0.2.0 — tiap cek BARU punya kasus PASS + kasus FAIL (atau
WARN bila cek itu WARN-capped oleh desain, dicatat di tiap test):
  caption_pixels   PASS (golden) / FAIL (caption shorts-only + tiktok)
  caption_readability PASS (golden) / FAIL (font kecil + kontras rendah)
  ui_overlay       PASS (golden) / FAIL (caption shorts-only + tiktok)
  hook_auto        PASS (golden) / WARN (video hitam statis tanpa audio)
  pacing           PASS (golden, 5 shot) / WARN (video tanpa cut)
  compliance       PASS (mumford) / FAIL (slash + watermark salah + kata wajib)
Kontrak D6: --platform shorts/tiktok/reels/auto + --caption-preset
eksplisit menang — diuji murni (resolve_preset) dan e2e (CLI).

Fixture video: 540x960, 9-10 dtk (hemat RAM/CPU — pengukuran piksel
diskalakan ke ruang 1920; resolusi FAIL di e2e 540p SUDAH diduga dan
diasertikan eksplisit). Render + run QA sekali per fixture (module
scope) — file ini ~3 menit; jalankan tertarget saat pengembangan:
  python3 -m pytest tests/test_qa_check.py -x -q
Tanpa jaringan, tanpa unduh model.
"""

import json
import re
import shutil
import subprocess

import numpy as np
import pytest

from conftest import REPO_ROOT, load_script, run_script, write_json

SCRIPT = "skills/clip-qa-gate/scripts/qa_check.py"
MAKE_ASS = "skills/clip-production/scripts/make_ass.py"

WORDS10 = [
    {"word": "Halo ", "start": 0.0, "end": 0.4},
    {"word": "semua ", "start": 0.4, "end": 0.9},
    {"word": "ini ", "start": 0.9, "end": 1.2},
    {"word": "momen ", "start": 1.2, "end": 1.7},
    {"word": "terbaik ", "start": 1.7, "end": 2.3},
    {"word": "dunia ", "start": 2.3, "end": 2.9},
    {"word": "tonton ", "start": 3.0, "end": 3.5},
    {"word": "sampai ", "start": 3.5, "end": 4.0},
    {"word": "habis ", "start": 4.0, "end": 4.6},
    {"word": "ya ", "start": 4.6, "end": 5.0},
    {"word": "kawan ", "start": 5.0, "end": 5.6},
    {"word": "semua ", "start": 5.6, "end": 6.2},
    {"word": "oke ", "start": 6.2, "end": 6.8},
    {"word": "lanjut ", "start": 6.8, "end": 7.4},
    {"word": "lagi ", "start": 7.4, "end": 8.0},
    {"word": "gas ", "start": 8.0, "end": 8.6},
    {"word": "terus ", "start": 8.6, "end": 9.2},
    {"word": "mantap ", "start": 9.2, "end": 9.8},
]
MOMENT10 = {"start": 0.0, "end": 10.0, "score": 8, "alasan": "uji",
            "hook": "HOOK UJI TEKS", "layout": "v3", "risiko_hak_cipta": "rendah"}
MOMENT9 = dict(MOMENT10, end=9.0)
MOMENTS10 = {"video_id": "uji123", "video_title": "Video Uji",
             "generated_at": "2026-12-04", "moments": [MOMENT10]}
MOMENTS9 = {"video_id": "uji123", "video_title": "Video Uji",
            "generated_at": "2026-12-04", "moments": [MOMENT9]}

MUMFORD10 = {
    "campaign": "mumford", "footage_from_official_folder": True,
    "audio_live_kept": True, "on_screen_text": True, "hook_word_count": 6,
    "hashtags": ["#mumfordandsons", "#chrisstapleton", "#cmas", "#performance"],
    "title": "Momen terbaik live Mumford", "title_unique": True,
    "duration_sec": 10, "watermark": "none", "overlay_format_used": True,
    "platforms": ["youtube", "instagram", "tiktok"],
}

EXPECTED_20 = {
    "audio_codec", "durasi", "resolusi", "codec_pixfmt", "fps",
    "blackdetect", "freezedetect", "silencedetect", "loudness",
    "true_peak", "clipping", "caption_ass", "caption_pixels",
    "caption_readability", "moments_json", "contact_sheet", "ui_overlay",
    "hook_auto", "pacing", "compliance",
}


def _ffmpeg(args, timeout=180):
    subprocess.run(["ffmpeg", "-y", "-v", "error", *args],
                   check=True, timeout=timeout)


def _by_name(report):
    return {c["check"]: c for c in report["checks"]}


def _mini_ass(fontsize=88, marginv=672, lines=("Halo semua ini momen",)):
    """ASS minimal: 1 style Default + 1 event per baris teks (0-5 dtk)."""
    body = "\n".join(
        f"Dialogue: 0,0:00:00.00,0:00:05.00,Default,,0,0,0,,{t}" for t in lines)
    return (
        "[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n"
        "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, "
        "SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
        "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, "
        "Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
        f"Style: Default,Montserrat ExtraBold,{fontsize},&H00FFFFFF,&H00FFFF,"
        f"&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,12,0,2,40,40,{marginv},1\n"
        "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, "
        "MarginV, Effect, Text\n" + body + "\n")


# ---------------------------------------------------------------------------
# Fixture module-scope: render sekali, jalankan QA sekali
# ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def mod():
    return load_script(SCRIPT)


@pytest.fixture(scope="module")
def golden(tmp_path_factory):
    """Klip 'baik': 5 segmen testsrc/testsrc2 (cut tiap 2 dtk, pacing
    lulus), sine -14 LUFS, caption cross-post di-burn, campaign Mumford.

    Satu-satunya FAIL yang diduga: resolusi (540x960, bukan 1080x1920).
    """
    d = tmp_path_factory.mktemp("golden")
    make_ass = load_script(MAKE_ASS)
    words_p = write_json(d, "words.json", {"segments": [{"words": WORDS10}]})
    moments_p = write_json(d, "moments.json", MOMENTS10)
    ass_p = d / "cross.ass"
    ass_p.write_text(make_ass.build_ass(MOMENT10, WORDS10, "cross-post"),
                     encoding="utf-8")
    clip_p = write_json(d, "mumford.json", MUMFORD10)
    video = d / "golden.mp4"
    _ffmpeg([
        "-f", "lavfi", "-i", "testsrc=duration=2:size=540x960:rate=30",
        "-f", "lavfi", "-i", "testsrc2=duration=2:size=540x960:rate=30",
        "-f", "lavfi", "-i", "testsrc=duration=2:size=540x960:rate=30",
        "-f", "lavfi", "-i", "testsrc2=duration=2:size=540x960:rate=30",
        "-f", "lavfi", "-i", "testsrc=duration=2:size=540x960:rate=30",
        "-f", "lavfi", "-i", "sine=frequency=440:duration=10,volume=2.45",
        "-filter_complex",
        "[0:v][1:v][2:v][3:v][4:v]concat=n=5:v=1:a=0,ass=" + str(ass_p) + "[v]",
        "-map", "[v]", "-map", "5:a",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "28",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart", str(video),
    ])
    out = d / "out"
    result = run_script(SCRIPT, [str(video), "--ass", str(ass_p),
                                 "--moments", str(moments_p),
                                 "--campaign", "mumford",
                                 "--clip-json", str(clip_p),
                                 "--out-dir", str(out)], timeout=300)
    report = json.loads((out / "golden_qa_report.json").read_text(encoding="utf-8"))
    return {"dir": d, "video": video, "ass": ass_p, "moments": moments_p,
            "clip": clip_p, "out": out, "report": report,
            "returncode": result.returncode, "stdout": result.stdout}


@pytest.fixture(scope="module")
def bad_shorts(tmp_path_factory):
    """Klip 'salah preset': caption shorts-only (tepi bawah ~y1544)
    di-burn; dicek default cross-post -> FAIL caption + overlay."""
    d = tmp_path_factory.mktemp("bad_shorts")
    make_ass = load_script(MAKE_ASS)
    words_p = write_json(d, "words.json", {"segments": [{"words": WORDS10}]})
    moments_p = write_json(d, "moments.json", MOMENTS9)
    ass_p = d / "shorts.ass"
    ass_p.write_text(make_ass.build_ass(MOMENT9, WORDS10, "shorts-only"),
                     encoding="utf-8")
    video = d / "bad.mp4"
    _ffmpeg([
        "-f", "lavfi", "-i", "testsrc=duration=9:size=540x960:rate=30",
        "-f", "lavfi", "-i", "sine=frequency=440:duration=9,volume=2.45",
        "-vf", "ass=" + str(ass_p),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "28",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart", str(video),
    ])
    out = d / "out_tiktok"
    result = run_script(SCRIPT, [str(video), "--ass", str(ass_p),
                                 "--moments", str(moments_p),
                                 "--platform", "tiktok",
                                 "--out-dir", str(out)], timeout=300)
    report = json.loads((out / "bad_qa_report.json").read_text(encoding="utf-8"))
    return {"dir": d, "video": video, "ass": ass_p, "moments": moments_p,
            "out": out, "report": report, "returncode": result.returncode}


@pytest.fixture(scope="module")
def static_clip(tmp_path_factory):
    """Klip 'mati': frame hitam statis + audio hening, ASS cross-post
    TIDAK di-burn (caption_pixels WARN), campaign Slash (compliance FAIL)."""
    d = tmp_path_factory.mktemp("static")
    make_ass = load_script(MAKE_ASS)
    ass_p = d / "cross.ass"
    ass_p.write_text(make_ass.build_ass(MOMENT10, WORDS10, "cross-post"),
                     encoding="utf-8")
    video = d / "static.mp4"
    _ffmpeg([
        "-f", "lavfi", "-i", "color=c=black:duration=9:size=540x960:rate=30",
        "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
        "-t", "9", "-c:v", "libx264", "-preset", "veryfast", "-crf", "28",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart", str(video),
    ])
    out = d / "out"
    result = run_script(SCRIPT, [str(video), "--ass", str(ass_p),
                                 "--campaign", "slash",
                                 "--no-contact-sheet",
                                 "--out-dir", str(out)], timeout=300)
    report = json.loads((out / "static_qa_report.json").read_text(encoding="utf-8"))
    return {"dir": d, "video": video, "ass": ass_p, "out": out,
            "report": report, "returncode": result.returncode}


# ---------------------------------------------------------------------------
# Kontrak D6 + definisi hitung (murni)
# ---------------------------------------------------------------------------

def test_help_lists_new_flags():
    result = run_script(SCRIPT, ["--help"])
    assert result.returncode == 0
    for flag in ("--platform", "--campaign", "--clip-json",
                 "--required-text", "--no-pacing", "--no-pixel"):
        assert flag in result.stdout


def test_resolve_preset_matrix(mod):
    # Semantik IDENTIK dengan make_ass.resolve_preset (kontrak D6).
    assert mod.resolve_preset(None, "auto") == "cross-post"
    assert mod.resolve_preset(None, "shorts") == "shorts-only"
    assert mod.resolve_preset(None, "tiktok") == "cross-post"
    assert mod.resolve_preset(None, "reels") == "cross-post"
    # --caption-preset eksplisit menang atas --platform.
    assert mod.resolve_preset("shorts-only", "tiktok") == "shorts-only"
    assert mod.resolve_preset("cross-post", "shorts") == "cross-post"
    with pytest.raises(ValueError):
        mod.resolve_preset("tidak-ada", "auto")
    with pytest.raises(ValueError):
        mod.resolve_preset(None, "tidak-ada")
    # make_ass.py memakai fungsi + tabel yang sama (kontrak tidak sepihak).
    make_ass = load_script(MAKE_ASS)
    assert make_ass.PLATFORM_PRESETS == mod.PLATFORM_PRESETS
    for platform in ("shorts", "tiktok", "reels", "auto"):
        assert make_ass.resolve_preset(None, platform) == \
            mod.resolve_preset(None, platform)


def test_ass_time_parsing(mod):
    assert mod._ass_time_to_sec("0:00:01.20") == 1.2
    assert mod._ass_time_to_sec("0:01:05.50") == 65.5
    assert mod._ass_time_to_sec("bukan-waktu") is None


def test_count_definition_golden(golden):
    """Definisi hitung resmi v0.2.0: 1 cek = 1 nama `check` di JSON;
    run lengkap = 20 nama (14 lama + 6 baru)."""
    report = golden["report"]
    assert report["total_checks"] == 20
    assert {c["check"] for c in report["checks"]} == EXPECTED_20
    by_status = report["checks_by_status"]
    assert sum(by_status.values()) == 20
    assert by_status["FAIL"] == 1  # hanya resolusi (540p) — lihat test_golden
    assert report["platform"] == "auto"
    assert report["caption_preset"] == "cross-post"
    assert report["preset_source"].startswith("default")
    assert report["campaign"] == "mumford"


def test_auto_score_pure(mod):
    def c(name, status):
        return mod.Check(name, status, "uji")
    score, maximum = mod._auto_score([c("a", "PASS"), c("b", "WARN"),
                                      c("c", "FAIL"), c("d", "SKIP")])
    assert (score, maximum) == (1.5, 3)


# ---------------------------------------------------------------------------
# Ukur piksel (murni + e2e)
# ---------------------------------------------------------------------------

def test_analyze_caption_band_synthetic(mod):
    """Frame sintetis: batang putih di atas latar hitam -> terdeteksi;
    tanpa teks / tanpa gelap -> None. BUKAN OCR."""
    gray = np.zeros((1920, 1080), dtype=np.int16)
    # 'Glyph' palsu dari stroke tipis (seperti huruf sungguhan — bukan
    # balok padat: balok padat 42x500 px tidak punya tepi dalam dan
    # memang tidak terdeteksi metode outline ini).
    for x0 in (300, 420, 540):  # tiga huruf 'H' 12 px tebal, 42 px tinggi
        gray[1180:1222, x0:x0 + 12] = 255
        gray[1180:1222, x0 + 48:x0 + 60] = 255
        gray[1196:1208, x0:x0 + 60] = 255
    res = mod.analyze_caption_band(gray, 1100, 1300, np)
    assert res is not None
    assert res["bottom"] == 1221
    assert res["lines"] == 1
    assert res["contrast"] > 3.0  # putih vs hitam
    assert mod.analyze_caption_band(np.zeros((1920, 1080), dtype=np.int16),
                                    1100, 1300, np) is None
    # Semua terang (tanpa piksel gelap di dekatnya) -> bukan teks.
    assert mod.analyze_caption_band(
        np.full((1920, 1080), 255, dtype=np.int16), 1100, 1300, np) is None


def test_glyph_x_range_pure(mod):
    """DEFECT-2 (murni): hanya kolom dengan dukungan piksel cukup yang
    dihitung; gumpalan latar yang lolos ambang tapi terpisah jauh
    dibuang (klaster terpadat menang)."""
    # Pita 60 baris x 500 kolom; grup glyph baris frame 1010-1050
    # (tinggi 41 -> ambang max(5, 15%*41)=6 px/kolom).
    cand = np.zeros((60, 500), dtype=bool)
    cand[10:45, 60:160] = True   # teks: x100-199 frame, 30 px/kolom
    cand[10:14, 260:270] = True  # bulu tersebar: x300-309, 4 px/kolom
    assert mod._glyph_x_range(cand, [(1010, 1050)], 1000, 40, np) == (100, 199)
    # Gumpalan padat (lolos ambang) tapi terpisah 200 px + lebih kecil
    # dari teks -> tetap dibuang, teks menang.
    cand[10:45, 360:410] = True  # x400-449, 30 px/kolom, 50 kolom
    assert mod._glyph_x_range(cand, [(1010, 1050)], 1000, 40, np) == (100, 199)
    # Tidak ada kolom yang lolos -> None.
    assert mod._glyph_x_range(np.zeros((60, 500), dtype=bool),
                              [(1010, 1050)], 1000, 40, np) is None


def test_analyze_caption_band_x_range_ignores_fur(mod):
    """DEFECT-2 (frame sintetis): glyph 'H' x300-500 + bulu terang
    tersebar di x900-1030 pada baris yang sama. x_range HARUS tetap
    di sekitar teks (~x300-500), BUKAN sampai x1026 — cara lama
    menghitung semua piksel terang di pita dan memberi (300,1023)
    di frame A3 220-230 nyata (t=1,69). Huruf 'H' diletakkan rapat
    (celah 10 px, seperti huruf kata nyata — BUKAN 60 px) supaya
    satu kata tidak terpecah jadi klaster terpisah."""
    gray = np.zeros((1920, 1080), dtype=np.int16)
    for x0 in (300, 370, 440):  # tiga huruf 'H' 12 px tebal, 42 px tinggi
        gray[1180:1222, x0:x0 + 12] = 255
        gray[1180:1222, x0 + 48:x0 + 60] = 255
        gray[1196:1208, x0:x0 + 60] = 255
    # Bulu: piksel terang tersebar di atas latar gelap (tiap kolom
    # <= 4 px — di bawah ambang kolom glyph), x900-1030.
    for i, x in enumerate(range(900, 1031)):
        for dy in range(i % 4 + 1):
            gray[1190 + (i * 7 + dy * 13) % 30, x] = 255
    res = mod.analyze_caption_band(gray, 1100, 1300, np)
    assert res is not None
    assert res["x_range"] is not None
    xmin, xmax = res["x_range"]
    assert 295 <= xmin <= 305, res["x_range"]
    assert 490 <= xmax <= 510, res["x_range"]
    # Tanpa bulu, hasilnya sama (bulu tidak mengubah apa-apa).
    gray2 = np.zeros((1920, 1080), dtype=np.int16)
    for x0 in (300, 370, 440):
        gray2[1180:1222, x0:x0 + 12] = 255
        gray2[1180:1222, x0 + 48:x0 + 60] = 255
        gray2[1196:1208, x0:x0 + 60] = 255
    res2 = mod.analyze_caption_band(gray2, 1100, 1300, np)
    assert res2["x_range"] == res["x_range"]


def test_check_caption_pixels_pure(mod):
    meas = {"bottom_1920": 1220, "lines_max": 1, "contrast": 9.0,
            "method": "threshold (uji)"}
    assert mod.check_caption_pixels(meas, "cross-post").status == "PASS"
    bad = dict(meas, bottom_1920=1544)
    assert mod.check_caption_pixels(bad, "cross-post").status == "FAIL"
    assert mod.check_caption_pixels(bad, "shorts-only").status == "PASS"
    assert mod.check_caption_pixels(dict(meas, lines_max=3),
                                    "cross-post").status == "FAIL"
    # Tanpa PIL/numpy -> SKIP; tanpa teks terdeteksi -> WARN (bukan FAIL).
    assert mod.check_caption_pixels(None, "cross-post",
                                   "PIL/numpy tidak terpasang").status == "SKIP"
    assert mod.check_caption_pixels(
        None, "cross-post", "tidak ada teks terdeteksi").status == "WARN"


def test_golden_caption_pixels_pass(golden):
    by = _by_name(golden["report"])
    check = by["caption_pixels"]
    assert check["status"] == "PASS", check
    # Tepi bawah terukur (540p, diskala x2) masih di bawah batas cross-post.
    bottom = int(re.search(r"y(\d+)", check["detail"]).group(1))
    assert 1100 <= bottom <= 1248, check["detail"]
    assert "BUKAN OCR" in check["detail"]


def test_bad_shorts_caption_pixels_fail(bad_shorts):
    by = _by_name(bad_shorts["report"])
    assert by["caption_ass"]["status"] == "FAIL"
    check = by["caption_pixels"]
    assert check["status"] == "FAIL", check
    bottom = int(re.search(r"y(\d+)", check["detail"]).group(1))
    assert 1450 <= bottom <= 1600, check["detail"]  # ~y1544 di run referensi
    assert by["caption_readability"]["status"] == "PASS"  # ukuran+kontras baik


# ---------------------------------------------------------------------------
# Keterbacaan (murni + e2e)
# ---------------------------------------------------------------------------

def test_readability_pure(mod, tmp_path):
    ass_p = tmp_path / "mini.ass"
    ass_p.write_text(_mini_ass(fontsize=88), encoding="utf-8")
    data, err = mod._load_ass(str(ass_p))
    assert err is None
    assert mod.check_readability(data, {"contrast": 9.0}).status == "PASS"
    # Font kecil (FontSize 40 -> cap ~20 px < 30 px) = FAIL.
    ass_p.write_text(_mini_ass(fontsize=40), encoding="utf-8")
    data, _ = mod._load_ass(str(ass_p))
    check = mod.check_readability(data, {"contrast": 9.0})
    assert check.status == "FAIL", check
    assert "20 px" in check.detail
    # Kontras rendah (abu-abu di atas abu-abu) = FAIL; 2-3 = WARN.
    ass_p.write_text(_mini_ass(fontsize=88), encoding="utf-8")
    data, _ = mod._load_ass(str(ass_p))
    assert mod.check_readability(data, {"contrast": 1.5}).status == "FAIL"
    assert mod.check_readability(data, {"contrast": 2.5}).status == "WARN"
    # 3 baris = FAIL.
    ass_p.write_text(_mini_ass(lines=("Satu\\NDua\\NTiga",)), encoding="utf-8")
    data, _ = mod._load_ass(str(ass_p))
    assert mod.check_readability(data, {"contrast": 9.0}).status == "FAIL"


def test_golden_readability_pass(golden):
    by = _by_name(golden["report"])
    check = by["caption_readability"]
    assert check["status"] == "PASS", check
    assert "43 px" in check["detail"]


# ---------------------------------------------------------------------------
# Overlay UI (murni + e2e)
# ---------------------------------------------------------------------------

def test_bbox_overlaps_pure(mod):
    tiktok = mod.UI_ZONES["tiktok"]
    caption_zone = next(z for z in tiktok if z["label"] == "caption bawah")
    assert mod._bbox_overlaps((100, 1300, 800, 1500), caption_zone)
    assert not mod._bbox_overlaps((100, 1150, 800, 1240), caption_zone)
    top_zone = next(z for z in tiktok if z["label"] == "atas")
    assert mod._bbox_overlaps((100, 100, 500, 200), top_zone)
    assert not mod._bbox_overlaps((300, 325, 800, 371), top_zone)


def test_ui_overlay_ass_fallback(mod, tmp_path):
    """Tanpa piksel: fallback estimasi ASS (lebar zona aman x120-888).
    Caption cross-post tidak menabrak zona TikTok; shorts-only menabrak
    zona caption bawah -> WARN (estimasi, bukan kepastian)."""
    ass_p = tmp_path / "mini.ass"
    ass_p.write_text(_mini_ass(fontsize=88, marginv=672), encoding="utf-8")
    data, _ = mod._load_ass(str(ass_p))
    assert mod.check_ui_overlay(None, data, "tiktok").status == "PASS"
    ass_p.write_text(_mini_ass(fontsize=88, marginv=360), encoding="utf-8")
    data, _ = mod._load_ass(str(ass_p))
    check = mod.check_ui_overlay(None, data, "tiktok")
    assert check.status == "WARN", check  # fallback maksimal WARN


def test_golden_ui_overlay_pass_and_sheet(golden):
    by = _by_name(golden["report"])
    check = by["ui_overlay"]
    assert check["status"] == "PASS", check
    assert "piksel" in check["detail"]
    out = golden["out"]
    sheet = out / "golden_contact_sheet.png"
    ui_sheet = out / "golden_contact_sheet_ui.png"
    assert sheet.exists() and sheet.stat().st_size > 0
    assert ui_sheet.exists() and ui_sheet.stat().st_size > 0
    for p in (sheet, ui_sheet):
        assert p.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"
    # Overlay benar-benar menggambar kotak merah di zona UI (bandingkan
    # RATA-RATA kanal merah di dalam zona vs di luar zona — satu piksel
    # bisa sudah merah jenuh di testsrc sehingga tidak berubah).
    # Sheet 540p: 5 tile x 540 px -> zona tombol TikTok (x940-1080,
    # y840-1560 ruang 1920) ada di tile 0 sekitar x470-540, y420-780.
    from PIL import Image
    a = np.asarray(Image.open(sheet).convert("RGB")).astype(int)
    b = np.asarray(Image.open(ui_sheet).convert("RGB")).astype(int)
    assert a.shape == b.shape
    zone_r = b[420:780, 470:540, 0].mean() - a[420:780, 470:540, 0].mean()
    assert zone_r > 5, f"rata-rata merah di zona tombol hanya +{zone_r:.1f}"
    outside = np.abs(b[150:300, 100:400] - a[150:300, 100:400]).mean()
    assert outside == 0, f"di luar zona ikut berubah: {outside}"


def test_bad_shorts_ui_overlay_fail(bad_shorts):
    by = _by_name(bad_shorts["report"])
    check = by["ui_overlay"]
    assert check["status"] == "FAIL", check
    assert "caption bawah" in check["detail"]


def test_bad_shorts_platform_shorts_passes(bad_shorts):
    """D6 e2e: preset shorts-only + platform shorts -> semua PASS."""
    out = bad_shorts["dir"] / "out_shorts"
    result = run_script(SCRIPT, [str(bad_shorts["video"]),
                                 "--ass", str(bad_shorts["ass"]),
                                 "--moments", str(bad_shorts["moments"]),
                                 "--platform", "shorts",
                                 "--no-pacing", "--no-contact-sheet",
                                 "--out-dir", str(out)], timeout=300)
    report = json.loads((out / "bad_qa_report.json").read_text(encoding="utf-8"))
    assert report["caption_preset"] == "shorts-only"
    assert report["preset_source"] == "--platform shorts"
    assert report["total_checks"] == 19  # tanpa contact_sheet
    by = _by_name(report)
    assert by["caption_ass"]["status"] == "PASS"
    assert by["caption_pixels"]["status"] == "PASS"
    assert by["ui_overlay"]["status"] == "PASS"
    assert by["pacing"]["status"] == "SKIP"


def test_explicit_preset_wins_over_platform(bad_shorts):
    """D6 e2e: --caption-preset eksplisit menang atas --platform."""
    out = bad_shorts["dir"] / "out_explicit"
    result = run_script(SCRIPT, [str(bad_shorts["video"]),
                                 "--ass", str(bad_shorts["ass"]),
                                 "--moments", str(bad_shorts["moments"]),
                                 "--caption-preset", "shorts-only",
                                 "--platform", "tiktok",
                                 "--no-pacing", "--no-contact-sheet",
                                 "--out-dir", str(out)], timeout=300)
    assert result.returncode in (0, 1)
    report = json.loads((out / "bad_qa_report.json").read_text(encoding="utf-8"))
    assert report["caption_preset"] == "shorts-only"
    assert "eksplisit" in report["preset_source"]
    assert _by_name(report)["caption_ass"]["status"] == "PASS"


# ---------------------------------------------------------------------------
# Hook (murni + e2e) — WARN-capped oleh desain, tidak pernah FAIL
# ---------------------------------------------------------------------------

def test_mean_abs_diff_pure(mod):
    a = np.zeros((10, 10), dtype=np.int16)
    assert mod._mean_abs_diff(a, a.copy(), np) == 0.0
    b = a.copy()
    b[0, :] = 100
    assert mod._mean_abs_diff(a, b, np) > 0.0


def test_golden_hook_pass(golden):
    by = _by_name(golden["report"])
    check = by["hook_auto"]
    assert check["status"] == "PASS", check
    assert "4/4" in check["detail"]


def test_static_hook_warns(static_clip):
    """Video hitam statis + hening: hook_auto WARN (bukan FAIL — nilai
    akhir hook tetap manual)."""
    by = _by_name(static_clip["report"])
    check = by["hook_auto"]
    assert check["status"] == "WARN", check
    assert "gerak" in check["detail"] or "sinyal hilang" in check["detail"]
    # Hook TIDAK PERNAH fail — desain (SKILL.md §5).
    assert check["status"] != "FAIL"


# ---------------------------------------------------------------------------
# Pacing (e2e via pacing_report.py) — WARN-capped oleh desain
# ---------------------------------------------------------------------------

def test_pacing_script_path_exists(mod):
    assert mod._pacing_script_path().endswith(
        "skills/editing-advanced/scripts/pacing_report.py")
    assert shutil.which("ffmpeg") is not None


def test_golden_pacing_pass(golden):
    by = _by_name(golden["report"])
    check = by["pacing"]
    assert check["status"] == "PASS", check
    assert "5 shot" in check["detail"]


def test_static_pacing_warns(static_clip):
    by = _by_name(static_clip["report"])
    check = by["pacing"]
    assert check["status"] == "WARN", check
    assert "LONG_STATIC_SHOT" in check["detail"]


def test_bad_pacing_warns(bad_shorts):
    """Video tanpa cut (testsrc 9 dtk): pacing WARN — kasus 'gagal'
    pacing adalah WARN, bukan FAIL (ambang scene [perlu-verifikasi])."""
    by = _by_name(bad_shorts["report"])
    assert by["pacing"]["status"] == "WARN"


# ---------------------------------------------------------------------------
# Kepatuhan campaign (murni + e2e)
# ---------------------------------------------------------------------------

def test_compliance_matrix(mod):
    ev = mod.evaluate_compliance
    mumford = dict(MUMFORD10)
    assert ev(10.0, "mumford", mumford, set(), "")[0] == "PASS"
    # Watermark clip-ship: FAIL di Mumford, PASS di Ella (C4 per-campaign).
    assert ev(10.0, "mumford", dict(mumford, watermark="clip-ship"),
              set(), "")[0] == "FAIL"
    ella = {"campaign": "ella", "on_screen_text": True,
            "platforms": ["tiktok"], "watermark": "clip-ship",
            "title": "Strangers live duet", "caption": ""}
    assert ev(36.0, "ella", ella, set(), "")[0] == "PASS"
    # Kata wajib 'strangers' hilang (E3) = FAIL.
    ella_no_word = dict(ella, title="Duet live", caption="")
    assert ev(36.0, "ella", ella_no_word, set(), "")[0] == "FAIL"
    # Ella 10 dtk: di bawah tabel posting 15 dtk = WARN (E5).
    assert ev(10.0, "ella", ella, set(), "")[0] == "WARN"
    # Ella lintas platform (E4) = FAIL; watermark 'other' = FAIL.
    assert ev(36.0, "ella", dict(ella, platforms=["youtube", "tiktok"]),
              set(), "")[0] == "FAIL"
    assert ev(36.0, "ella", dict(ella, watermark="other"),
              set(), "")[0] == "FAIL"
    # Mumford tanpa audio live (M1) = FAIL; durasi <8 dtk (C3) = FAIL.
    assert ev(10.0, "mumford", dict(mumford, audio_live_kept=False),
              set(), "")[0] == "FAIL"
    assert ev(5.0, "mumford", mumford, set(), "")[0] == "FAIL"
    # Mumford hook 2 kata = PASS (KOREKSI 9 Des 2026: brief live tidak
    # mensyaratkan jumlah kata hook — M2 tidak lagi FAIL).
    assert ev(10.0, "mumford", dict(mumford, hook_word_count=2),
              set(), "")[0] == "PASS"
    # Slash: brief terkunci = selalu FAIL (S1).
    assert ev(36.0, "slash", {}, set(), "")[0] == "FAIL"
    # --required-text tambahan ikut diperiksa.
    assert ev(10.0, "mumford", mumford, {"wajibkata"}, "")[0] == "FAIL"
    assert ev(10.0, "mumford", mumford, {"wajibkata"},
              "ada wajibkata di sini")[0] == "PASS"
    # Tanpa clip.json: watermark tidak bisa diperiksa -> WARN.
    assert ev(10.0, "mumford", None, set(), "")[0] == "WARN"


def test_golden_compliance_pass(golden):
    by = _by_name(golden["report"])
    check = by["compliance"]
    assert check["status"] == "PASS", check
    assert "C4" in check["detail"] and "M1" in check["detail"]


def test_static_compliance_slash_fails(static_clip):
    by = _by_name(static_clip["report"])
    check = by["compliance"]
    assert check["status"] == "FAIL", check
    assert "TERKUNCI" in check["detail"]


def test_static_caption_pixels_warn_no_burn(static_clip):
    """ASS ada tapi caption TIDAK di-burn ke video -> caption_pixels WARN
    (bukan FAIL): pengukuran tidak bisa membuktikan apa-apa."""
    by = _by_name(static_clip["report"])
    assert by["caption_pixels"]["status"] == "WARN"
    assert by["caption_ass"]["status"] == "PASS"  # estimasi ASS tetap jalan
    # Overlay fallback (estimasi ASS): caption cross-post tidak menabrak.
    assert by["ui_overlay"]["status"] == "PASS"


# ---------------------------------------------------------------------------
# Laporan: JSON + Markdown + skor otomatis (e2e)
# ---------------------------------------------------------------------------

def test_golden_reports_and_score(golden):
    report = golden["report"]
    # Satu-satunya FAIL = resolusi (video tes 540p, bukan 1080x1920).
    fails = [c["check"] for c in report["checks"] if c["status"] == "FAIL"]
    assert fails == ["resolusi"], fails
    assert report["auto_score"] == {"score": 19.0, "max": 20}
    rubric = report["rubric_manual"]
    assert len(rubric["items"]) == 6
    assert all(item["score"] is None for item in rubric["items"])
    assert "18/30" in rubric["note"]
    md = (golden["out"] / "golden_qa_report.md").read_text(encoding="utf-8")
    assert "## Saran perbaikan" in md
    assert "## Rubrik manual" in md
    assert "Hook (1-3 dtk)" in md
    txt = (golden["out"] / "golden_qa_report.txt").read_text(encoding="utf-8")
    assert "Skor otomatis: 19/20" in txt
