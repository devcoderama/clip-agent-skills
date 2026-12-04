"""Test reframe.py — YuNet + tracking + layout (v3/blur-bg/pip/
split-bagi-dua/vertical-crop).

Aturan: tanpa jaringan, tanpa unduh model. Uji YuNet + klip nyata
di-SKIP bila model/fixture tidak ada — bukan dipalsukan. Model dicari
di $YUNET_MODEL, ~/.cache/clip-agent-skills/, atau /tmp (dipakai
verifikasi manual 4 Des 2026).
"""

import io
import json
import os
import subprocess

import numpy as np
import pytest
from PIL import Image

from conftest import REPO_ROOT, load_script, run_script

SCRIPT = "skills/clip-production/scripts/reframe.py"
A3 = REPO_ROOT / "tests" / "fixtures" / "downloads" / "a3-robyn-grant-whiskers.webm"
B1 = REPO_ROOT.parent / "youtube" / "media-reactor" / "speed-clip-source.mp4"
MODEL_CANDS = [os.environ.get("YUNET_MODEL", ""),
               os.path.expanduser("~/.cache/clip-agent-skills/"
                                  "face_detection_yunet_2023mar.onnx"),
               "/tmp/yunet_2023mar.onnx"]
MODEL = next((m for m in MODEL_CANDS if m and os.path.exists(m)), None)


def _ff(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def _probe(path):
    out = _ff(["ffprobe", "-v", "error", "-select_streams", "v:0",
               "-show_entries", "stream=width,height",
               "-show_entries", "format=duration", "-of", "json",
               str(path)], check=True)
    info = json.loads(out.stdout)
    s = info["streams"][0]
    return int(s["width"]), int(s["height"]), float(info["format"]["duration"])


def _frame(path, t, crop=None):
    args = ["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", str(path),
            "-vframes", "1"]
    if crop:
        args += ["-vf", f"crop={crop}"]
    args += ["-f", "image2pipe", "-vcodec", "png", "-"]
    proc = subprocess.run(args, capture_output=True, check=True)
    return np.asarray(Image.open(io.BytesIO(proc.stdout)).convert("L"),
                      dtype=np.float64)


def make_video(path, dur=5.0):
    _ff(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
         f"testsrc=size=640x360:rate=30:duration={dur}",
         "-f", "lavfi", "-i", f"sine=frequency=440:duration={dur}",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
         "-shortest", str(path)], check=True)
    return path


# ---------------------------------------------------------------------------
# Fungsi murni (tanpa model, tanpa video)
# ---------------------------------------------------------------------------

def test_ema_smooth_damps_jump():
    mod = load_script(SCRIPT)
    pts = [(0.0, 100.0, 100.0), (1.0, 500.0, 100.0), (2.0, 500.0, 100.0)]
    out = mod.ema_smooth(pts, alpha=0.35)
    assert out[0][1] == pytest.approx(100.0)
    assert out[1][1] == pytest.approx(240.0)  # 0,35*500+0,65*100
    assert out[1][1] < 500.0  # lompatan diredam, tidak langsung 500
    assert out[2][1] == pytest.approx(331.0)


def test_ema_smooth_carries_missing():
    mod = load_script(SCRIPT)
    pts = [(0.0, 100.0, 50.0), (1.0, None, None), (2.0, 120.0, 60.0)]
    out = mod.ema_smooth(pts)
    assert out[1][1] == pytest.approx(100.0)  # bawa nilai terakhir
    assert out[2][1] > 100.0


def test_limit_pan_speed_clamps():
    mod = load_script(SCRIPT)
    pts = [(0.0, 0.0, 0.0), (1.0, 1000.0, 0.0)]
    out = mod.limit_pan_speed(pts, max_px_per_s=200.0)
    assert out[1][1] == pytest.approx(200.0)  # dijepit ke 200 px/dtk
    pts2 = [(0.0, 0.0, 0.0), (1.0, 100.0, 0.0)]
    assert mod.limit_pan_speed(pts2, max_px_per_s=200.0)[1][1] == pytest.approx(100.0)


def test_face_crop_centers_and_clamps():
    mod = load_script(SCRIPT)
    face = {"x": 862.0, "y": 101.0, "w": 224.0, "h": 316.0, "score": 0.94}
    crop = mod.face_crop(face, 1920, 1080, 1080, 960)
    w, h, x, y = (int(v) for v in crop.split(":"))
    assert abs(w / h - 1080 / 960) < 0.01  # aspek panel dipertahankan
    assert 0 <= x and x + w <= 1920 and 0 <= y and y + h <= 1080
    cx = x + w / 2
    assert abs(cx - (862 + 112)) < w / 2  # wajah di dalam crop


def test_cluster_speakers_two_vs_one():
    mod = load_script(SCRIPT)
    faces = [{"x": 200.0, "y": 600.0, "w": 110.0, "h": 150.0, "score": 0.93},
             {"x": 1600.0, "y": 600.0, "w": 100.0, "h": 140.0, "score": 0.91},
             {"x": 210.0, "y": 610.0, "w": 108.0, "h": 148.0, "score": 0.92}]
    clusters = mod.cluster_speakers(faces)
    assert len(clusters) == 2  # kiri vs kanan
    assert len(mod.cluster_speakers(faces[:1])) == 1


def test_filter_builders_contain_layout():
    mod = load_script(SCRIPT)
    assert "vstack" in mod.split_bagi_dua_filter("1215:1080:366:0",
                                                  "1215:1080:0:0")
    assert "1080:960" in mod.split_bagi_dua_filter("1215:1080:366:0",
                                                   "1215:1080:0:0")
    assert "y=958" in mod.split_bagi_dua_filter("1215:1080:366:0",
                                                "1215:1080:0:0")
    assert "gblur=sigma=40" in mod.blur_bg_filter()
    assert "1080:680" in mod.v3_filter("858:540:0:540")


def test_reframe_help():
    result = run_script(SCRIPT, ["--help"])
    assert result.returncode == 0
    assert "--mode" in result.stdout and "--out" in result.stdout


# ---------------------------------------------------------------------------
# Render sintetis (tanpa model — crop manual)
# ---------------------------------------------------------------------------

def test_reframe_split_bagi_dua_synthetic(tmp_path):
    src = make_video(tmp_path / "src.mp4")
    out = tmp_path / "s2.mp4"
    result = run_script(SCRIPT, ["--input", str(src), "--mode",
                                 "split-bagi-dua", "--top-crop",
                                 "320:360:0:0", "--bot-crop",
                                 "320:360:320:0", "--out", str(out)])
    assert result.returncode == 0, result.stderr
    w, h, d = _probe(out)
    assert (w, h) == (1080, 1920)
    assert d == pytest.approx(5.0, abs=0.15)
    top = _frame(out, 2.0, crop="1080:960:0:0")
    bot = _frame(out, 2.0, crop="1080:960:0:960")
    assert float(top.mean()) != pytest.approx(float(bot.mean()), abs=1.0)


def test_reframe_split_bagi_dua_divider_white(tmp_path):
    """Garis pemisah y=958 (drawbox hitam 50%): di atas sumber putih,
    strip garis harus abu-abu ~127 — jelas lebih gelap dari panel."""
    white = tmp_path / "white.mp4"
    _ff(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
         "color=c=white:size=640x360:rate=30:duration=3",
         "-f", "lavfi", "-i", "sine=frequency=440:duration=3",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
         "-shortest", str(white)], check=True)
    out = tmp_path / "s2w.mp4"
    result = run_script(SCRIPT, ["--input", str(white), "--mode",
                                 "split-bagi-dua", "--top-crop",
                                 "320:360:0:0", "--bot-crop",
                                 "320:360:320:0", "--out", str(out)])
    assert result.returncode == 0, result.stderr
    strip = _frame(out, 1.0, crop="1080:4:0:958")
    panel = _frame(out, 1.0, crop="1080:100:0:400")
    assert 80 < float(strip.mean()) < 180  # hitam 50% di atas putih
    assert float(strip.mean()) < float(panel.mean()) - 50


def test_reframe_blur_bg_synthetic(tmp_path):
    src = make_video(tmp_path / "src.mp4")
    out = tmp_path / "blur.mp4"
    result = run_script(SCRIPT, ["--input", str(src), "--mode", "blur-bg",
                                 "--out", str(out)])
    assert result.returncode == 0, result.stderr
    w, h, d = _probe(out)
    assert (w, h) == (1080, 1920)


# ---------------------------------------------------------------------------
# YuNet (butuh model) + klip nyata (butuh fixture/file lokal)
# ---------------------------------------------------------------------------

@pytest.mark.skipif(MODEL is None, reason="Model YuNet tidak ada di VM ini")
def test_yunet_detects_facecam_b1_frame(tmp_path):
    import cv2
    mod = load_script(SCRIPT)
    pytest.importorskip("cv2")
    frame = tmp_path / "b1_5.png"
    _ff(["ffmpeg", "-y", "-v", "error", "-ss", "5", "-i", str(B1),
         "-vframes", "1", str(frame)], check=True)
    img = cv2.imread(str(frame))
    faces = mod.detect_faces(cv2, img, MODEL)
    assert len(faces) >= 1
    best = mod.pick_facecam(faces, img.shape[0])
    assert best is not None and best["score"] > 0.9
    # Facecam Speed kiri-bawah: x ~200-300, y ~600-700 (frame 1920x1080).
    assert 100 < best["x"] < 400 and 500 < best["y"] < 800
    # Skor HARUS 0-1 (perangkap indeks 14): f[4] lama memberi ~282.
    assert 0.0 < best["score"] <= 1.0


@pytest.mark.skipif(not A3.exists(), reason="Fixture A3 belum diunduh")
@pytest.mark.skipif(MODEL is None, reason="Model YuNet tidak ada di VM ini")
def test_split_bagi_dua_real_a3(tmp_path):
    """A3 (podcast nyata, 1 pembicara): window 65-70 dtk — pembicara
    tengah frame (terdeteksi skor 0,94-0,96 di 66-68 dtk; video ini
    menyelingi B-roll, jadi window dipilih dari hasil scan wajah).
    Panel atas close-up, panel bawah crop konteks; garis pemisah di
    y~960; wajah utuh di panel atas. Label [draft] tetap menunggu
    reviewer."""
    clip = tmp_path / "a3_65_70.mp4"
    _ff(["ffmpeg", "-y", "-v", "error", "-ss", "65", "-t", "5", "-i",
         str(A3), "-c:v", "libx264", "-preset", "fast", "-pix_fmt",
         "yuv420p", "-c:a", "aac", str(clip)], check=True)
    out = tmp_path / "a3_s2.mp4"
    track = tmp_path / "track.json"
    result = run_script(SCRIPT, ["--input", str(clip), "--mode",
                                 "split-bagi-dua", "--model", MODEL,
                                 "--track-out", str(track),
                                 "--out", str(out)], timeout=180)
    assert result.returncode == 0, result.stderr
    w, h, d = _probe(out)
    assert (w, h) == (1080, 1920)
    assert d == pytest.approx(5.0, abs=0.2)
    data = json.loads(track.read_text(encoding="utf-8"))
    n_faces = sum(1 for p in data["track"] if p["face"])
    assert n_faces >= 3  # mayoritas sampel 1 fps berwajah
    top = _frame(out, 2.0, crop="1080:960:0:0")
    bot = _frame(out, 2.0, crop="1080:960:0:960")
    assert float(top.std()) > 10 and float(bot.std()) > 10  # tidak datar
    assert abs(float(top.mean()) - float(bot.mean())) > 1.0  # panel beda
    # Garis pemisah lebih gelap dari konten tetangga (±10 px).
    strip = _frame(out, 2.0, crop="1080:4:0:958")
    neigh = _frame(out, 2.0, crop="1080:16:0:940")
    neigh2 = _frame(out, 2.0, crop="1080:16:0:964")
    assert float(strip.mean()) < 0.95 * float(
        np.concatenate([neigh.ravel(), neigh2.ravel()]).mean())
    # Wajah terdeteksi di panel atas output (frame tengah, crop atas).
    import cv2
    top_png = tmp_path / "top.png"
    _ff(["ffmpeg", "-y", "-v", "error", "-ss", "2", "-i", str(out),
         "-vframes", "1", "-vf", "crop=1080:960:0:0", str(top_png)],
        check=True)
    img = cv2.imread(str(top_png))
    mod = load_script(SCRIPT)
    faces = mod.detect_faces(cv2, img, MODEL)
    assert len(faces) >= 1 and faces[0]["score"] > 0.7
