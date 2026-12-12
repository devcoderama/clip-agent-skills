"""Unit + e2e tests for skills/clip-qa-gate/scripts/qa_check.py (v0.2.0).

v0.2.0 coverage — each NEW check has a PASS case + a FAIL case (or WARN
if that check is WARN-capped by design, noted in each test):
  caption_pixels   PASS (golden) / FAIL (shorts-only caption + tiktok)
  caption_readability PASS (golden) / FAIL (small font + low contrast)
  ui_overlay       PASS (golden) / FAIL (shorts-only caption + tiktok)
  hook_auto        PASS (golden) / WARN (static black video, no audio)
  pacing           PASS (golden, 5 shots) / WARN (video without cuts)
  compliance       PASS (mumford) / FAIL (slash + wrong watermark + required word)
D6 contract: --platform shorts/tiktok/reels/auto + explicit
--caption-preset wins — tested purely (resolve_preset) and e2e (CLI).

Video fixtures: 540x960, 9-10s (saves RAM/CPU — pixel measurement is
scaled to 1920 space; the resolution FAIL in 540p e2e is EXPECTED and
asserted explicitly). Render + QA run once per fixture (module scope) —
this file takes ~3 minutes; run targeted during development:
  python3 -m pytest tests/test_qa_check.py -x -q
No network, no model downloads. Fixture audience words/titles/hashtags
stay verbatim.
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
    """Minimal ASS: 1 Default style + 1 event per text line (0-5s)."""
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
# Module-scope fixtures: render once, run QA once
# ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def mod():
    return load_script(SCRIPT)


@pytest.fixture(scope="module")
def golden(tmp_path_factory):
    """'Good' clip: 5 testsrc/testsrc2 segments (cut every 2s, pacing
    passes), sine -14 LUFS, burned cross-post captions, Mumford campaign.

    The only expected FAIL: resolution (540x960, not 1080x1920).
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
    """'Wrong preset' clip: burned shorts-only captions (bottom edge
    ~y1544); checked with the cross-post default -> caption + overlay FAIL."""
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
    """'Dead' clip: static black frame + silent audio, cross-post ASS
    NOT burned in (caption_pixels WARN), Slash campaign (compliance FAIL)."""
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
# D6 contract + counting definition (pure)
# ---------------------------------------------------------------------------

def test_help_lists_new_flags():
    result = run_script(SCRIPT, ["--help"])
    assert result.returncode == 0
    for flag in ("--platform", "--campaign", "--clip-json",
                 "--required-text", "--no-pacing", "--no-pixel"):
        assert flag in result.stdout


def test_resolve_preset_matrix(mod):
    # Semantics IDENTICAL to make_ass.resolve_preset (D6 contract).
    assert mod.resolve_preset(None, "auto") == "cross-post"
    assert mod.resolve_preset(None, "shorts") == "shorts-only"
    assert mod.resolve_preset(None, "tiktok") == "cross-post"
    assert mod.resolve_preset(None, "reels") == "cross-post"
    # Explicit --caption-preset wins over --platform.
    assert mod.resolve_preset("shorts-only", "tiktok") == "shorts-only"
    assert mod.resolve_preset("cross-post", "shorts") == "cross-post"
    with pytest.raises(ValueError):
        mod.resolve_preset("tidak-ada", "auto")
    with pytest.raises(ValueError):
        mod.resolve_preset(None, "tidak-ada")
    # make_ass.py uses the same function + table (no one-sided contract).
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
    """Official v0.2.0 counting definition: 1 check = 1 `check` name in
    JSON; a full run = 20 names (14 old + 6 new)."""
    report = golden["report"]
    assert report["total_checks"] == 20
    assert {c["check"] for c in report["checks"]} == EXPECTED_20
    by_status = report["checks_by_status"]
    assert sum(by_status.values()) == 20
    assert by_status["FAIL"] == 1  # resolution only (540p) — see test_golden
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
# Pixel measurement (pure + e2e)
# ---------------------------------------------------------------------------

def test_analyze_caption_band_synthetic(mod):
    """Synthetic frame: white bars on a black background -> detected;
    no text / no dark -> None. NOT OCR."""
    gray = np.zeros((1920, 1080), dtype=np.int16)
    # Fake 'glyphs' from thin strokes (like real letters — not solid
    # blocks: a solid 42x500 px block has no inner edges and is indeed
    # not detected by this outline method).
    for x0 in (300, 420, 540):  # three 'H' letters, 12 px thick, 42 px tall
        gray[1180:1222, x0:x0 + 12] = 255
        gray[1180:1222, x0 + 48:x0 + 60] = 255
        gray[1196:1208, x0:x0 + 60] = 255
    res = mod.analyze_caption_band(gray, 1100, 1300, np)
    assert res is not None
    assert res["bottom"] == 1221
    assert res["lines"] == 1
    assert res["contrast"] > 3.0  # white vs black
    assert mod.analyze_caption_band(np.zeros((1920, 1080), dtype=np.int16),
                                    1100, 1300, np) is None
    # All bright (no nearby dark pixels) -> not text.
    assert mod.analyze_caption_band(
        np.full((1920, 1080), 255, dtype=np.int16), 1100, 1300, np) is None


def test_glyph_x_range_pure(mod):
    """DEFECT-2 (pure): only columns with enough pixel support count;
    background clumps that pass the threshold but sit far away are
    dropped (the densest cluster wins)."""
    # Band of 60 rows x 500 columns; glyph group at frame rows 1010-1050
    # (height 41 -> threshold max(5, 15%*41)=6 px/column).
    cand = np.zeros((60, 500), dtype=bool)
    cand[10:45, 60:160] = True   # text: frame x100-199, 30 px/column
    cand[10:14, 260:270] = True  # scattered fur: x300-309, 4 px/column
    assert mod._glyph_x_range(cand, [(1010, 1050)], 1000, 40, np) == (100, 199)
    # Dense clump (passes the threshold) but 200 px away + smaller than
    # the text -> still dropped, text wins.
    cand[10:45, 360:410] = True  # x400-449, 30 px/column, 50 columns
    assert mod._glyph_x_range(cand, [(1010, 1050)], 1000, 40, np) == (100, 199)
    # No column passes -> None.
    assert mod._glyph_x_range(np.zeros((60, 500), dtype=bool),
                              [(1010, 1050)], 1000, 40, np) is None


def test_analyze_caption_band_x_range_ignores_fur(mod):
    """DEFECT-2 (synthetic frame): 'H' glyphs x300-500 + scattered bright
    fur at x900-1030 on the same rows. x_range MUST stay around the text
    (~x300-500), NOT reach x1026 — the old way counted every bright
    pixel in the band and gave (300,1023) on the real A3 220-230 frame
    (t=1,69). The 'H' letters sit close (10 px gaps, like real word
    letters — NOT 60 px) so one word does not split into separate
    clusters."""
    gray = np.zeros((1920, 1080), dtype=np.int16)
    for x0 in (300, 370, 440):  # three 'H' letters, 12 px thick, 42 px tall
        gray[1180:1222, x0:x0 + 12] = 255
        gray[1180:1222, x0 + 48:x0 + 60] = 255
        gray[1196:1208, x0:x0 + 60] = 255
    # Fur: scattered bright pixels over a dark background (each column
    # <= 4 px — below the glyph-column threshold), x900-1030.
    for i, x in enumerate(range(900, 1031)):
        for dy in range(i % 4 + 1):
            gray[1190 + (i * 7 + dy * 13) % 30, x] = 255
    res = mod.analyze_caption_band(gray, 1100, 1300, np)
    assert res is not None
    assert res["x_range"] is not None
    xmin, xmax = res["x_range"]
    assert 295 <= xmin <= 305, res["x_range"]
    assert 490 <= xmax <= 510, res["x_range"]
    # Without fur, the result is the same (fur changes nothing).
    gray2 = np.zeros((1920, 1080), dtype=np.int16)
    for x0 in (300, 370, 440):
        gray2[1180:1222, x0:x0 + 12] = 255
        gray2[1180:1222, x0 + 48:x0 + 60] = 255
        gray2[1196:1208, x0:x0 + 60] = 255
    res2 = mod.analyze_caption_band(gray2, 1100, 1300, np)
    assert res2["x_range"] == res["x_range"]


def test_check_caption_pixels_pure(mod):
    meas = {"bottom_1920": 1220, "lines_max": 1, "contrast": 9.0,
            "method": "threshold (test)"}
    assert mod.check_caption_pixels(meas, "cross-post").status == "PASS"
    bad = dict(meas, bottom_1920=1544)
    assert mod.check_caption_pixels(bad, "cross-post").status == "FAIL"
    assert mod.check_caption_pixels(bad, "shorts-only").status == "PASS"
    assert mod.check_caption_pixels(dict(meas, lines_max=3),
                                    "cross-post").status == "FAIL"
    # Without PIL/numpy -> SKIP; no text detected -> WARN (not FAIL).
    assert mod.check_caption_pixels(None, "cross-post",
                                   "PIL/numpy not installed").status == "SKIP"
    assert mod.check_caption_pixels(
        None, "cross-post", "no text detected").status == "WARN"


def test_golden_caption_pixels_pass(golden):
    by = _by_name(golden["report"])
    check = by["caption_pixels"]
    assert check["status"] == "PASS", check
    # Measured bottom edge (540p, scaled x2) still below the cross-post limit.
    bottom = int(re.search(r"y(\d+)", check["detail"]).group(1))
    assert 1100 <= bottom <= 1248, check["detail"]
    assert "NOT OCR" in check["detail"]


def test_bad_shorts_caption_pixels_fail(bad_shorts):
    by = _by_name(bad_shorts["report"])
    assert by["caption_ass"]["status"] == "FAIL"
    check = by["caption_pixels"]
    assert check["status"] == "FAIL", check
    bottom = int(re.search(r"y(\d+)", check["detail"]).group(1))
    assert 1450 <= bottom <= 1600, check["detail"]  # ~y1544 in the reference run
    assert by["caption_readability"]["status"] == "PASS"  # size+contrast good


# ---------------------------------------------------------------------------
# Readability (pure + e2e)
# ---------------------------------------------------------------------------

def test_readability_pure(mod, tmp_path):
    ass_p = tmp_path / "mini.ass"
    ass_p.write_text(_mini_ass(fontsize=88), encoding="utf-8")
    data, err = mod._load_ass(str(ass_p))
    assert err is None
    assert mod.check_readability(data, {"contrast": 9.0}).status == "PASS"
    # Small font (FontSize 40 -> cap ~20 px < 30 px) = FAIL.
    ass_p.write_text(_mini_ass(fontsize=40), encoding="utf-8")
    data, _ = mod._load_ass(str(ass_p))
    check = mod.check_readability(data, {"contrast": 9.0})
    assert check.status == "FAIL", check
    assert "20 px" in check.detail
    # Low contrast (gray on gray) = FAIL; 2-3 = WARN.
    ass_p.write_text(_mini_ass(fontsize=88), encoding="utf-8")
    data, _ = mod._load_ass(str(ass_p))
    assert mod.check_readability(data, {"contrast": 1.5}).status == "FAIL"
    assert mod.check_readability(data, {"contrast": 2.5}).status == "WARN"
    # 3 lines = FAIL.
    ass_p.write_text(_mini_ass(lines=("Satu\\NDua\\NTiga",)), encoding="utf-8")
    data, _ = mod._load_ass(str(ass_p))
    assert mod.check_readability(data, {"contrast": 9.0}).status == "FAIL"


def test_golden_readability_pass(golden):
    by = _by_name(golden["report"])
    check = by["caption_readability"]
    assert check["status"] == "PASS", check
    assert "43 px" in check["detail"]


# ---------------------------------------------------------------------------
# UI overlay (pure + e2e)
# ---------------------------------------------------------------------------

def test_bbox_overlaps_pure(mod):
    tiktok = mod.UI_ZONES["tiktok"]
    caption_zone = next(z for z in tiktok if z["label"] == "bottom caption")
    assert mod._bbox_overlaps((100, 1300, 800, 1500), caption_zone)
    assert not mod._bbox_overlaps((100, 1150, 800, 1240), caption_zone)
    top_zone = next(z for z in tiktok if z["label"] == "top")
    assert mod._bbox_overlaps((100, 100, 500, 200), top_zone)
    assert not mod._bbox_overlaps((300, 325, 800, 371), top_zone)


def test_ui_overlay_ass_fallback(mod, tmp_path):
    """Without pixels: ASS-estimate fallback (safe-zone width x120-888).
    Cross-post captions do not hit TikTok zones; shorts-only hits the
    bottom-caption zone -> WARN (an estimate, not certainty)."""
    ass_p = tmp_path / "mini.ass"
    ass_p.write_text(_mini_ass(fontsize=88, marginv=672), encoding="utf-8")
    data, _ = mod._load_ass(str(ass_p))
    assert mod.check_ui_overlay(None, data, "tiktok").status == "PASS"
    ass_p.write_text(_mini_ass(fontsize=88, marginv=360), encoding="utf-8")
    data, _ = mod._load_ass(str(ass_p))
    check = mod.check_ui_overlay(None, data, "tiktok")
    assert check.status == "WARN", check  # fallback capped at WARN


def test_golden_ui_overlay_pass_and_sheet(golden):
    by = _by_name(golden["report"])
    check = by["ui_overlay"]
    assert check["status"] == "PASS", check
    assert "pixels" in check["detail"]
    out = golden["out"]
    sheet = out / "golden_contact_sheet.png"
    ui_sheet = out / "golden_contact_sheet_ui.png"
    assert sheet.exists() and sheet.stat().st_size > 0
    assert ui_sheet.exists() and ui_sheet.stat().st_size > 0
    for p in (sheet, ui_sheet):
        assert p.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"
    # The overlay really draws red boxes in UI zones (compare the MEAN
    # red channel inside vs outside the zone — a single pixel may already
    # be saturated red in testsrc and thus unchanged).
    # 540p sheet: 5 tiles x 540 px -> the TikTok button zone (x940-1080,
    # y840-1560 in 1920 space) is in tile 0 around x470-540, y420-780.
    from PIL import Image
    a = np.asarray(Image.open(sheet).convert("RGB")).astype(int)
    b = np.asarray(Image.open(ui_sheet).convert("RGB")).astype(int)
    assert a.shape == b.shape
    zone_r = b[420:780, 470:540, 0].mean() - a[420:780, 470:540, 0].mean()
    assert zone_r > 5, f"mean red in the button zone only +{zone_r:.1f}"
    outside = np.abs(b[150:300, 100:400] - a[150:300, 100:400]).mean()
    assert outside == 0, f"outside the zone changed too: {outside}"


def test_bad_shorts_ui_overlay_fail(bad_shorts):
    by = _by_name(bad_shorts["report"])
    check = by["ui_overlay"]
    assert check["status"] == "FAIL", check
    assert "bottom caption" in check["detail"]


def test_bad_shorts_platform_shorts_passes(bad_shorts):
    """D6 e2e: shorts-only preset + shorts platform -> all PASS."""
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
    assert report["total_checks"] == 19  # without contact_sheet
    by = _by_name(report)
    assert by["caption_ass"]["status"] == "PASS"
    assert by["caption_pixels"]["status"] == "PASS"
    assert by["ui_overlay"]["status"] == "PASS"
    assert by["pacing"]["status"] == "SKIP"


def test_explicit_preset_wins_over_platform(bad_shorts):
    """D6 e2e: explicit --caption-preset wins over --platform."""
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
    assert "explicit" in report["preset_source"]
    assert _by_name(report)["caption_ass"]["status"] == "PASS"


# ---------------------------------------------------------------------------
# Hook (pure + e2e) — WARN-capped by design, never FAIL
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
    """Static black + silent video: hook_auto WARN (not FAIL — the final
    hook score stays manual)."""
    by = _by_name(static_clip["report"])
    check = by["hook_auto"]
    assert check["status"] == "WARN", check
    assert "motion" in check["detail"] or "missing signals" in check["detail"]
    # The hook NEVER fails — by design (SKILL.md §5).
    assert check["status"] != "FAIL"


# ---------------------------------------------------------------------------
# Pacing (e2e via pacing_report.py) — WARN-capped by design
# ---------------------------------------------------------------------------

def test_pacing_script_path_exists(mod):
    assert mod._pacing_script_path().endswith(
        "skills/editing-advanced/scripts/pacing_report.py")
    assert shutil.which("ffmpeg") is not None


def test_golden_pacing_pass(golden):
    by = _by_name(golden["report"])
    check = by["pacing"]
    assert check["status"] == "PASS", check
    assert "5 shots" in check["detail"]


def test_static_pacing_warns(static_clip):
    by = _by_name(static_clip["report"])
    check = by["pacing"]
    assert check["status"] == "WARN", check
    assert "LONG_STATIC_SHOT" in check["detail"]


def test_bad_pacing_warns(bad_shorts):
    """Video without cuts (9s testsrc): pacing WARN — the pacing
    'failure' case is WARN, not FAIL (scene threshold [perlu-verifikasi])."""
    by = _by_name(bad_shorts["report"])
    assert by["pacing"]["status"] == "WARN"


# ---------------------------------------------------------------------------
# Campaign compliance (pure + e2e)
# ---------------------------------------------------------------------------

def test_compliance_matrix(mod):
    ev = mod.evaluate_compliance
    mumford = dict(MUMFORD10)
    assert ev(10.0, "mumford", mumford, set(), "")[0] == "PASS"
    # clip-ship watermark: FAIL for Mumford, PASS for Ella (C4 per campaign).
    assert ev(10.0, "mumford", dict(mumford, watermark="clip-ship"),
              set(), "")[0] == "FAIL"
    ella = {"campaign": "ella", "on_screen_text": True,
            "platforms": ["tiktok"], "watermark": "clip-ship",
            "title": "Strangers live duet", "caption": ""}
    assert ev(36.0, "ella", ella, set(), "")[0] == "PASS"
    # Required word 'strangers' missing (E3) = FAIL.
    ella_no_word = dict(ella, title="Duet live", caption="")
    assert ev(36.0, "ella", ella_no_word, set(), "")[0] == "FAIL"
    # Ella 10s: below the 15s posting table = WARN (E5).
    assert ev(10.0, "ella", ella, set(), "")[0] == "WARN"
    # Ella cross-platform (E4) = FAIL; watermark 'other' = FAIL.
    assert ev(36.0, "ella", dict(ella, platforms=["youtube", "tiktok"]),
              set(), "")[0] == "FAIL"
    assert ev(36.0, "ella", dict(ella, watermark="other"),
              set(), "")[0] == "FAIL"
    # Mumford without live audio (M1) = FAIL; duration <8s (C3) = FAIL.
    assert ev(10.0, "mumford", dict(mumford, audio_live_kept=False),
              set(), "")[0] == "FAIL"
    assert ev(5.0, "mumford", mumford, set(), "")[0] == "FAIL"
    # Mumford 2-word hook = PASS (CORRECTION 9 Dec 2026: the live brief
    # does not require a hook word count — M2 no longer FAILs).
    assert ev(10.0, "mumford", dict(mumford, hook_word_count=2),
              set(), "")[0] == "PASS"
    # Slash: locked brief = always FAIL (S1).
    assert ev(36.0, "slash", {}, set(), "")[0] == "FAIL"
    # Extra --required-text is checked too.
    assert ev(10.0, "mumford", mumford, {"wajibkata"}, "")[0] == "FAIL"
    assert ev(10.0, "mumford", mumford, {"wajibkata"},
              "ada wajibkata di sini")[0] == "PASS"
    # Without clip.json: watermark cannot be checked -> WARN.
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
    assert "LOCKED" in check["detail"]


def test_static_caption_pixels_warn_no_burn(static_clip):
    """ASS present but captions NOT burned into the video ->
    caption_pixels WARN (not FAIL): measurement cannot prove anything."""
    by = _by_name(static_clip["report"])
    assert by["caption_pixels"]["status"] == "WARN"
    assert by["caption_ass"]["status"] == "PASS"  # ASS estimate still runs
    # Overlay fallback (ASS estimate): cross-post captions do not collide.
    assert by["ui_overlay"]["status"] == "PASS"


# ---------------------------------------------------------------------------
# Reports: JSON + Markdown + auto score (e2e)
# ---------------------------------------------------------------------------

def test_golden_reports_and_score(golden):
    report = golden["report"]
    # The only FAIL = resolution (540p test video, not 1080x1920).
    fails = [c["check"] for c in report["checks"] if c["status"] == "FAIL"]
    assert fails == ["resolusi"], fails
    assert report["auto_score"] == {"score": 19.0, "max": 20}
    rubric = report["rubric_manual"]
    assert len(rubric["items"]) == 6
    assert all(item["score"] is None for item in rubric["items"])
    assert "18/30" in rubric["note"]
    md = (golden["out"] / "golden_qa_report.md").read_text(encoding="utf-8")
    assert "## Suggested fixes" in md
    assert "## Manual rubric" in md
    assert "Hook (1-3s)" in md
    txt = (golden["out"] / "golden_qa_report.txt").read_text(encoding="utf-8")
    assert "Auto score: 19/20" in txt
