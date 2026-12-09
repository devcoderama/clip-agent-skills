#!/usr/bin/env python3
"""qa_check.py — Gerbang QA otomatis sebelum upload klip short-form.

Memeriksa SATU file video hasil render + (opsional) file caption ASS dan
moments.json, lalu menulis laporan PASS/FAIL (teks + JSON + Markdown) dan
contact sheet (frame detik 0, 1, 3, tengah, akhir) di folder yang sama
dengan video. Sejak v0.2.0 ditambah contact sheet ber-overlay UI platform
(`*_contact_sheet_ui.png`).

DEFINISI HITUNG CEK (resmi v0.2.0 — menutup temuan Fase 0 §1.1.3):
  Satu cek = satu nama `check` di output JSON. `check_container`
  mengeluarkan 5 nama (audio_codec, durasi, resolusi, codec_pixfmt, fps)
  dan `check_true_peak_and_clipping` mengeluarkan 2 nama (true_peak,
  clipping). Run lengkap v2 = 14 nama (bukan 16 seperti disebut prompt
  v3 — diverifikasi empiris 4 Des 2026: 14 nama, PASS 14/14 di TESTING.md
  §3.1; "14 cek" di prompt = hitungan nama ini). Run lengkap v3 = 20 nama
  (14 lama + 6 baru: caption_pixels, caption_readability, ui_overlay,
  hook_auto, pacing, compliance). Cek yang inputnya tidak diberikan tetap
  dikeluarkan dengan status SKIP (bukan hilang), kecuali contact_sheet
  bila --no-contact-sheet. `total_checks` di JSON = jumlah nama cek.

Cek otomatis [teruji — ffmpeg 8.1.2, 4 Des 2026] (lama):
  durasi, resolusi 1080x1920, codec H.264 + yuv420p, fps, audio AAC,
  blackdetect, freezedetect, silencedetect, loudness (ebur128),
  true peak + clipping (loudnorm stats / volumedetect),
  caption di dalam safe zone (estimasi dari file ASS — lihat check_ass()),
  struktur moments.json (bila diberikan).

Cek baru v0.2.0 [teruji — ffmpeg 8.1.2 + PIL/numpy, 4 Des 2026]:
  caption_pixels — ukur piksel caption SEBENARNYA di frame render
    (threshold warna, BUKAN OCR — tesseract tidak ada di VM ini);
    tepi bawah glyph terukur vs batas preset; jumlah baris terukur.
  caption_readability — ukuran font minimum (dari ASS: tinggi cap
    ≈ FontSize x 0,49 [teruji — caption-preset.md §4]), kontras caption
    terhadap latar (dari piksel), maks 2 baris.
  ui_overlay — tabrakan bbox caption/hook terukur dengan zona UI platform
    (mock TikTok/Reels/Shorts, RESEARCH-2026-12 §1.2) + contact sheet
    ber-overlay untuk cek visual.
  hook_auto — heuristik hook (gerak 1 dtk pertama, teks hook, onset audio
    <1 dtk, bukan frame hitam): hasilnya WARN, bukan FAIL — nilai akhir
    tetap manual lewat rubrik SKILL.md §5.
  pacing — memanggil skills/editing-advanced/scripts/pacing_report.py
    --video (scene detection): shot diam >3 dtk, dead air (via
    silencedetect, sudah FAIL di cek lama), kepadatan transisi.
    Hasilnya WARN, bukan FAIL (ambang scene 0,4 [perlu-verifikasi] di
    footage nyata — jangan jadikan FAIL keras).
  compliance — kepatuhan campaign dari preflight-checklist.md (C3/C4/M1/
    E1/E3/E4/E5): durasi minimum campaign, watermark per-campaign
    (Mumford: none saja; Ella: none/clip-ship), teks wajib, audio live,
    1 klip = 1 platform (Ella). Perlu --campaign (+ --clip-json bila ada).

Frame hook "terbaca tanpa suara" TIDAK bisa dinilai penuh otomatis —
hook_auto hanya heuristik; penilaian akhir tetap manual lewat contact
sheet + rubrik di skills/clip-qa-gate/SKILL.md.

Kontrak preset caption (D6 — IDENTIK dengan make_ass.py, jangan ubah
sepihak): --platform {shorts,tiktok,reels,auto} (default auto) memilih
preset: shorts -> shorts-only, tiktok/reels -> cross-post, auto ->
cross-post. --caption-preset eksplisit MENANG atas --platform.
Default --caption-preset kini None (dulu cross-post) supaya eksplisit
vs turunan platform bisa dibedakan; hasil akhirnya sama (cross-post).

Dependensi: Python 3.10+ (stdlib) + ffmpeg/ffprobe di PATH. PIL + numpy
OPSIONAL (bila tidak ada, caption_pixels/ui_overlay/kontras jadi SKIP
dengan alasan jelas — cek ASS + contact sheet tetap jalan). pacing
membutuhkan pacing_report.py di repo ini (bila tidak ada -> SKIP).

Penggunaan:
  python3 qa_check.py klip.mp4 [--ass caption.ass] [--moments moments.json]
      [--caption-preset cross-post|shorts-only] [--platform auto]
      [--campaign mumford|ella|slash] [--clip-json clip.json]
      [--required-text STRANGERS] [--out-dir DIR]

Keluar: 0 = PASS (boleh ada WARN), 1 = FAIL (kembali ke edit), 2 = error
(file tidak ada / ffmpeg tidak ditemukan / probe gagal).

Standar yang dipakai (lihat ../../references/platform-specs.md):
  video 1080x1920 H.264 yuv420p AAC; loudness target -14 LUFS, true peak
  <= -1 dBTP; preset caption Shorts-only tepi bawah y1500-1560 (PASS s.d.
  1600) / cross-post <=1248.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

# --- Ambang default (bisa diubah lewat flag; semua [dari-repo] kecuali
# --- yang ditandai [teruji] di bawah) ---
TARGET_LUFS = -14.0        # target loudness [dari-repo — praktik umum, bukan spek resmi]
LOUDNESS_TOL = 2.0         # toleransi +/- LUFS [dari-repo]
MAX_TRUE_PEAK = -1.0       # dBTP [dari-repo]
MAX_VOLUME = -1.0          # dB — volumedetect max_volume, ambang WARN mendekati clipping [dari-repo]
CLIP_FAIL_DB = -0.5        # dB — max_volume >= ini = FAIL (sampel di ambang full-scale) [dari-repo]
MIN_DURATION = 8.0         # detik — minimum campaign Whop [dari-repo]
MAX_BLACK = 0.5            # detik — interval hitam terpanjang yang ditoleransi [dari-repo]
MAX_FREEZE = 1.0           # detik — interval beku terpanjang yang ditoleransi [dari-repo]
MAX_SILENCE_GAP = 3.0      # detik — jeda hening tunggal terpanjang [dari-repo]
MAX_SILENCE_FRAC = 0.30    # fraksi durasi yang boleh hening [dari-repo]
FPS_MIN, FPS_MAX = 24, 60  # [dari-repo]

PRESETS = {
    # tepi bawah caption maksimum (y) — lihat platform-specs.md §2.4
    "cross-post": 1248,    # tayang di >1 platform [dari-repo]
    "shorts-only": 1600,   # HANYA YouTube Shorts [dari-repo]
}
# Pemilihan preset dari target platform (D6 — IDENTIK dengan make_ass.py):
# shorts -> shorts-only; tiktok/reels -> cross-post; auto -> cross-post.
PLATFORM_PRESETS = {
    "shorts": "shorts-only",
    "tiktok": "cross-post",
    "reels": "cross-post",
    "auto": "cross-post",
}
LINE_SPACING = 1.2  # pengali tinggi baris vs FontSize (estimasi libass) [dari-repo]

# --- Ambang cek baru v0.2.0 ---
PIXEL_ROW_MIN = 25      # piksel kandidat minimum per baris (skala penuh 1080x1920) [teruji]
PIXEL_DILATE_R = 6      # radius dilasi mask gelap (px) — outline ~12 px [teruji]
PIXEL_OUTLINE = 12      # tebal outline caption (px) [teruji — caption-preset.md §4]
CAP_MIN_HEIGHT = 30     # tinggi cap minimum (px, 1920-space) [teruji: FontSize 48 -> 26 px "terlalu kecil"]
CAP_WARN_HEIGHT = 38    # tinggi cap di bawah ini = WARN [teruji: FontSize 88 -> 43 px]
CAP_HEIGHT_RATIO = 0.49  # tinggi cap ≈ FontSize x 0,49 [teruji — caption-preset.md §4: 88 -> 43 px]
CONTRAST_PASS = 3.0     # rasio kontras (WCAG teks besar 3:1) [dari-repo]
CONTRAST_WARN = 2.0     # di bawah ini = FAIL
MOTION_MIN = 2.0        # beda luma rata-rata antar frame 0/0,5/1 dtk [teruji]
HOOK_LUMA_MIN = 16      # luma rata-rata frame 0,5 dtk di bawah ini = hitam [teruji]
AUDIO_ONSET_DB = -60.0  # max_volume 1 dtk pertama di atas ini = ada onset audio [teruji]

# Zona UI platform (1080x1920) untuk mock overlay + cek tabrakan
# [dari-repo — RESEARCH-2026-12 §1.2: template iklan + pengukuran organik
# Shorts Nov 2026 (Fernya); Reels bawah [perlu-verifikasi]].
UI_ZONES = {
    # Kolom tombol memakai pengukuran ORGANIK (bukan template iklan):
    # TikTok kanan ~140 px (adchecklab 2026), Shorts kanan ~135 px
    # (Fernya, iOS Nov 2026). Template iklan TikTok lebih ketat
    # (kolom x780-960) — chunk caption standar repo (4 kata, FontSize 88,
    # berakhir ~x881) menyentuh kolom template itu tapi TIDAK menabrak
    # tombol organik; karena gerbang ini memeriksa postingan organik,
    # yang dipakai angka organik. Caption yang melewati x940 tetap FAIL.
    "shorts": [
        {"label": "atas", "x": 0, "y": 0, "w": 1080, "h": 221},
        {"label": "tombol kanan", "x": 945, "y": 600, "w": 135, "h": 1020},
        {"label": "judul+channel", "x": 48, "y": 1603, "w": 900, "h": 173},
        {"label": "tab bar", "x": 0, "y": 1824, "w": 1080, "h": 96},
    ],
    "tiktok": [
        {"label": "atas", "x": 0, "y": 0, "w": 1080, "h": 240},
        {"label": "tombol kanan", "x": 940, "y": 840, "w": 140, "h": 720},
        {"label": "caption bawah", "x": 48, "y": 1260, "w": 732, "h": 326},
        {"label": "nav bawah", "x": 0, "y": 1800, "w": 1080, "h": 120},
    ],
    "reels": [
        {"label": "atas", "x": 0, "y": 0, "w": 1080, "h": 269},
        {"label": "tombol kanan", "x": 960, "y": 900, "w": 120, "h": 700},
        {"label": "bawah", "x": 0, "y": 1500, "w": 1080, "h": 420},
    ],
}
# Platform overlay bila --platform auto: TikTok (paling ketat — kolom tombol
# x780 + caption bawah y1260 mengikat cross-post; Reels/Shorts lebih longgar).
OVERLAY_DEFAULT_PLATFORM = "tiktok"

# Aturan kepatuhan campaign (preflight-checklist.md §2-§5 [dari-repo]).
# Watermark per-campaign (C4): Mumford none saja; Ella none/clip-ship.
# CATATAN: bug §1.1.1 UPGRADE-PLAN (preflight.py menolak 'clip-ship')
# sudah diperbaiki di Wave B (whop-clip-ship v2.1.0); cek ini tetap
# mengimplementasikan C4 langsung dari checklist, dan sinkron dengan
# preflight.py dijaga oleh tests/test_cross_skill_consistency.py.
CAMPAIGNS = ("mumford", "ella", "slash")
CAMPAIGN_MIN_DUR = {"mumford": 8.0, "ella": 8.0, "slash": 8.0}
CAMPAIGN_RECOMMENDED_MIN_DUR = {"ella": 15.0}  # E5: tabel posting 15 dtk-2 mnt
CAMPAIGN_REQUIRED_WORDS = {"ella": {"strangers"}, "mumford": set(), "slash": set()}
CAMPAIGN_WATERMARK_OK = {
    "mumford": {"none"},
    "ella": {"none", "clip-ship"},
    "slash": {"none"},
}

# Rubrik manual (SKILL.md §5) — dicantumkan di JSON supaya tracker tahu
# skor ini TIDAK diisi mesin. Ambang mengikat: total <18/30 atau ada item
# 0 -> kembali ke edit.
RUBRIC_ITEMS = [
    "Hook (1-3 dtk)", "Retention", "Caption", "Audio",
    "Orisinalitas", "Kepatuhan campaign",
]


def run(cmd, timeout=600):
    """Jalankan perintah, kembalikan (returncode, stdout+stderr)."""
    try:
        p = subprocess.run(cmd, capture_output=True, text=True,
                           timeout=timeout, errors="replace")
        return p.returncode, p.stdout + p.stderr
    except FileNotFoundError:
        return 127, f"perintah tidak ditemukan: {cmd[0]}"
    except subprocess.TimeoutExpired:
        return 124, f"timeout setelah {timeout} dtk: {' '.join(cmd)}"


def resolve_preset(preset, platform="auto"):
    """Pilih preset akhir: --caption-preset eksplisit menang atas --platform.

    IDENTIK dengan make_ass.resolve_preset (kontrak D6 — jangan ubah
    sepihak): preset=None (tidak diberi) -> preset dari platform
    (default auto -> cross-post). preset eksplisit yang valid -> dipakai
    apa adanya.
    """
    if preset is not None:
        if preset not in PRESETS:
            raise ValueError(f"preset tidak dikenal: {preset}")
        return preset
    if platform not in PLATFORM_PRESETS:
        raise ValueError(f"platform tidak dikenal: {platform}")
    return PLATFORM_PRESETS[platform]


class Check:
    def __init__(self, name, status, detail, fix=""):
        self.name = name
        self.status = status  # PASS / FAIL / WARN / SKIP
        self.detail = detail
        self.fix = fix

    def as_dict(self):
        return {"check": self.name, "status": self.status,
                "detail": self.detail, "fix": self.fix}


def probe(video):
    rc, out = run(["ffprobe", "-v", "quiet", "-print_format", "json",
                   "-show_format", "-show_streams", video])
    if rc != 0:
        return None, f"ffprobe gagal (rc={rc}): {out.strip()[:300]}"
    try:
        return json.loads(out), ""
    except json.JSONDecodeError as e:
        return None, f"ffprobe mengeluarkan JSON tidak valid: {e}"


def check_container(info):
    fmt = info.get("format", {})
    streams = info.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    checks = []
    if video is None:
        return [Check("video_stream", "FAIL", "tidak ada video stream",
                      "render ulang — file ini bukan video")], 0.0
    if audio is None:
        checks.append(Check("audio_stream", "FAIL", "tidak ada audio stream",
                            "render ulang dengan audio; klip tanpa audio "
                            "tidak lolos QA"))
    else:
        codec = audio.get("codec_name", "?")
        if codec == "aac":
            checks.append(Check("audio_codec", "PASS", f"audio codec: {codec}"))
        else:
            checks.append(Check("audio_codec", "FAIL",
                                f"audio codec: {codec} (harus AAC)",
                                "encode ulang audio ke AAC "
                                "(-c:a aac -b:a 128k)"))
    dur = float(fmt.get("duration", 0) or 0)
    if dur <= 0:
        checks.append(Check("durasi", "FAIL", "durasi tidak terbaca dari ffprobe",
                            "periksa file — kemungkinan render rusak"))
    elif dur < MIN_DURATION:
        checks.append(Check("durasi", "FAIL",
                            f"durasi {dur:.2f} dtk < minimum {MIN_DURATION:.0f} dtk",
                            "perpanjang klip atau pilih window momen yang "
                            "lebih panjang (minimum campaign 8 detik)"))
    else:
        checks.append(Check("durasi", "PASS", f"durasi {dur:.2f} dtk"))
    w, h = video.get("width"), video.get("height")
    if (w, h) == (1080, 1920):
        checks.append(Check("resolusi", "PASS", "1080x1920 (9:16)"))
    else:
        checks.append(Check("resolusi", "FAIL", f"resolusi {w}x{h} (harus 1080x1920)",
                            "render ulang dengan scale=1080:1920 + crop/pad "
                            "ke 9:16 — jangan stretch"))
    codec = video.get("codec_name", "?")
    pix = video.get("pix_fmt", "?")
    if codec == "h264" and pix == "yuv420p":
        checks.append(Check("codec_pixfmt", "PASS", f"{codec} + {pix}"))
    else:
        checks.append(Check("codec_pixfmt", "FAIL",
                            f"codec {codec} + pix_fmt {pix} (harus H.264 + yuv420p)",
                            "encode ulang: -c:v libx264 -pix_fmt yuv420p "
                            "-movflags +faststart"))
    fps_s = video.get("avg_frame_rate", "0/1")
    try:
        num, den = fps_s.split("/")
        fps = float(num) / float(den) if float(den) else 0.0
    except (ValueError, ZeroDivisionError):
        fps = 0.0
    if fps <= 0:
        checks.append(Check("fps", "FAIL", "fps tidak terbaca",
                            "periksa file — kemungkinan render rusak"))
    elif FPS_MIN <= fps <= FPS_MAX:
        checks.append(Check("fps", "PASS", f"{fps:.2f} fps"))
    else:
        checks.append(Check("fps", "WARN",
                            f"{fps:.2f} fps di luar {FPS_MIN}-{FPS_MAX}",
                            "pertahankan fps sumber bila memungkinkan; "
                            "fps <24 terlihat patah, >60 boros ukuran"))
    return checks, dur


def _parse_intervals(out, prefix, dur):
    """Ambil [(start, end, duration)] dari log filter deteksi ffmpeg.

    Dua jebakan format log [teruji — ffmpeg 8.1.2]:
    1. Nilai start/end/duration TIDAK selalu satu baris: silencedetect
       menulis silence_start di baris sendiri, lalu silence_end |
       silence_duration di baris berikut (dengan prefix filter di antaranya).
    2. freezedetect TIDAK menulis freeze_end/freeze_duration bila beku
       berlangsung sampai akhir stream — hanya freeze_start yang tercatat.
       Interval tanpa end ditutup di durasi klip (dur - start).
    Karena itu token di-parse berurutan (start/end/duration), bukan lewat
    satu pola tiga field.
    """
    tokens = re.findall(rf"{prefix}_(start|end|duration):\s*([\d.]+)", out)
    intervals = []
    pending = {}
    def flush():
        if "start" in pending:
            s = pending["start"]
            if "duration" in pending:
                d = pending["duration"]
            elif "end" in pending:
                d = pending["end"] - s
            else:
                d = max(dur - s, 0.0)
            intervals.append((s, s + d, d))
        pending.clear()
    for kind, val in tokens:
        if kind == "start" and pending:
            flush()
        try:
            pending[kind] = float(val)
        except ValueError:
            continue
    flush()
    return intervals


def check_black(video, dur):
    rc, out = run(["ffmpeg", "-hide_banner", "-i", video,
                   "-vf", "blackdetect=d=0.5:pic_th=0.98:pix_th=0.10",
                   "-an", "-f", "null", "-"])
    iv = _parse_intervals(out, "black", dur)
    if rc != 0 and not iv:
        return Check("blackdetect", "SKIP", f"filter gagal jalan (rc={rc})",
                     "cek ffmpeg mendukung blackdetect; cek frame manual")
    if not iv:
        return Check("blackdetect", "PASS", "tidak ada frame hitam >=0,5 dtk")
    longest = max(d for _, _, d in iv)
    detail = f"{len(iv)} interval hitam, terpanjang {longest:.2f} dtk " \
             f"(awal {iv[0][0]:.2f} dtk)"
    if longest > MAX_BLACK:
        return Check("blackdetect", "FAIL", detail,
                     "potong segmen hitam / perbaiki fade atau transisi "
                     "yang salah (lihat transitions.md — fade in+out "
                     "yang berurutan membuat layar hitam/putih)")
    return Check("blackdetect", "WARN", detail,
                 "periksa apakah hitam itu disengaja (dip to black); "
                 "bila tidak, potong")


def check_freeze(video, dur):
    rc, out = run(["ffmpeg", "-hide_banner", "-i", video,
                   "-vf", "freezedetect=n=0.003:d=0.5",
                   "-an", "-f", "null", "-"])
    iv = _parse_intervals(out, "freeze", dur)
    if rc != 0 and not iv:
        return Check("freezedetect", "SKIP", f"filter gagal jalan (rc={rc})",
                     "cek ffmpeg mendukung freezedetect; cek frame manual")
    if not iv:
        return Check("freezedetect", "PASS", "tidak ada frame beku >=0,5 dtk")
    longest = max(d for _, _, d in iv)
    detail = f"{len(iv)} interval beku, terpanjang {longest:.2f} dtk"
    if longest > MAX_FREEZE:
        return Check("freezedetect", "FAIL", detail,
                     "ganti segmen beku dengan footage bergerak / potong; "
                     "frame diam >1 dtk dibaca penonton sebagai video macet")
    return Check("freezedetect", "WARN", detail,
                 "periksa apakah diam itu disengaja (freeze frame); "
                 "bila tidak, potong")


def check_silence(video, dur):
    rc, out = run(["ffmpeg", "-hide_banner", "-i", video,
                   "-af", "silencedetect=noise=-50dB:d=0.5",
                   "-vn", "-f", "null", "-"])
    iv = _parse_intervals(out, "silence", dur)
    if rc != 0 and not iv:
        return Check("silencedetect", "SKIP", f"filter gagal jalan (rc={rc})",
                     "cek ffmpeg mendukung silencedetect; dengarkan manual")
    total = sum(d for _, _, d in iv)
    frac = total / dur if dur > 0 else 0
    longest = max((d for _, _, d in iv), default=0.0)
    detail = f"hening total {total:.2f} dtk ({frac:.0%} durasi), " \
             f"terpanjang {longest:.2f} dtk"
    if frac > MAX_SILENCE_FRAC or longest > MAX_SILENCE_GAP:
        return Check("silencedetect", "FAIL", detail,
                     "potong dead air (silencedetect) — pertahankan hanya "
                     "jeda dramatis yang disengaja; cek audio sumber "
                     "tidak hilang saat render")
    if iv:
        return Check("silencedetect", "WARN", detail,
                     "dengarkan jeda heningnya — bila bukan jeda dramatis, "
                     "potong")
    return Check("silencedetect", "PASS", "tidak ada hening >=0,5 dtk")


def check_loudness(video):
    # ebur128: filter EBU R128 bawaan ffmpeg [teruji — ada di ffmpeg 8.1.2].
    # Ringkasannya memberi Integrated loudness (I) + LRA, tapi TIDAK memberi
    # True Peak di ffmpeg 8.1.2 — True Peak diambil dari loudnorm di bawah.
    rc, out = run(["ffmpeg", "-hide_banner", "-i", video, "-vn",
                   "-af", "ebur128=framelog=verbose", "-f", "null", "-"])
    m = re.search(r"Integrated loudness:\s*\n\s*I:\s*(-?[\d.]+)\s*LUFS", out)
    integrated = float(m.group(1)) if m else None
    if integrated is None:
        # Fallback: loudnorm single-pass, baca input_i (pengukuran sumber).
        rc2, out2 = run(["ffmpeg", "-hide_banner", "-i", video, "-vn",
                         "-af", "loudnorm=print_format=json", "-f", "null", "-"])
        m2 = re.search(r'"input_i"\s*:\s*"(-?[\d.]+)"', out2)
        integrated = float(m2.group(1)) if m2 else None
        source = "loudnorm input_i (fallback — ebur128 tidak memberi angka)"
    else:
        source = "ebur128"
    if integrated is None:
        return (Check("loudness", "SKIP",
                      "tidak bisa mengukur loudness (ebur128 + loudnorm gagal)",
                      "ukur manual dengan ffmpeg ebur128; jangan upload "
                      "tanpa angka loudness"), None)
    lo, hi = TARGET_LUFS - LOUDNESS_TOL, TARGET_LUFS + LOUDNESS_TOL
    detail = f"integrated {integrated:.1f} LUFS (target {TARGET_LUFS:.0f} " \
             f"+/-{LOUDNESS_TOL:.0f}, via {source})"
    if lo <= integrated <= hi:
        return Check("loudness", "PASS", detail), integrated
    return (Check("loudness", "FAIL", detail,
                  "normalisasi ulang dua-pass loudnorm ke -14 LUFS "
                  "(lihat loudnorm.sh di clip-production) lalu cek lagi"), integrated)


def check_true_peak_and_clipping(video):
    # loudnorm print_format=json memberi input_tp (true peak sumber, dBTP)
    # [teruji — ffmpeg 8.1.2 mencetak JSON input_tp].
    rc, out = run(["ffmpeg", "-hide_banner", "-i", video, "-vn",
                   "-af", "loudnorm=print_format=json", "-f", "null", "-"])
    m = re.search(r'"input_tp"\s*:\s*"(-?[\d.]+)"', out)
    checks = []
    if m is None:
        checks.append(Check("true_peak", "SKIP",
                            "loudnorm tidak memberi input_tp",
                            "cek manual dengan loudnorm print_format=json; "
                            "jangan upload tanpa angka true peak"))
    else:
        tp = float(m.group(1))
        detail = f"true peak {tp:.1f} dBTP (maks {MAX_TRUE_PEAK:.0f} dBTP)"
        if tp <= MAX_TRUE_PEAK:
            checks.append(Check("true_peak", "PASS", detail))
        else:
            checks.append(Check("true_peak", "FAIL", detail,
                                "turunkan gain / normalisasi ulang dengan "
                                "true peak <= -1 dBTP (loudnorm TP=-1)"))
    # volumedetect: max_volume mendekati 0 dB = clipping digital.
    rc, out = run(["ffmpeg", "-hide_banner", "-i", video, "-vn",
                   "-af", "volumedetect", "-f", "null", "-"])
    m = re.search(r"max_volume:\s*(-?[\d.]+)\s*dB", out)
    if m is None:
        checks.append(Check("clipping", "SKIP",
                            "volumedetect tidak memberi max_volume",
                            "cek manual dengan volumedetect"))
    else:
        mv = float(m.group(1))
        detail = f"max_volume {mv:.1f} dB (WARN >= {MAX_VOLUME:.0f} dB, " \
                 f"FAIL >= {CLIP_FAIL_DB:.1f} dB)"
        if mv < MAX_VOLUME:
            checks.append(Check("clipping", "PASS", detail))
        elif mv < CLIP_FAIL_DB:
            checks.append(Check("clipping", "WARN",
                                detail + " — mendekati clipping",
                                "turunkan gain dialog/SFX sedikit dan ukur lagi"))
        else:
            checks.append(Check("clipping", "FAIL", detail,
                                "audio clipping — turunkan gain, periksa "
                                "ducking SFX/musik terhadap dialog, ukur lagi"))
    return checks

def _ass_sections(text):
    sections = {}
    current = None
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("[") and line.endswith("]"):
            current = line[1:-1]
            sections[current] = []
        elif current is not None and line:
            sections[current].append(line)
    return sections


def _ass_time_to_sec(s):
    """Waktu ASS 'H:MM:SS.cc' -> detik (float); None bila tidak bisa diparse."""
    m = re.match(r"(\d+):(\d{2}):(\d{2})[.,](\d+)$", s.strip())
    if not m:
        return None
    h, mi, sec, cs = (int(m.group(i)) for i in range(1, 5))
    return h * 3600 + mi * 60 + sec + cs / 100.0


def _load_ass(ass_path):
    """Parse file ASS -> (data, error_check).

    data = {"playres": (1080, 1920), "styles": {nama: (fs, mv, al)},
            "events": [{"start","end","style","text","lines",
                        "has_pos_override","fontsize","marginv",
                        "alignment"}]}.
    error_check = Check FAIL bila file hilang / tidak terbaca / PlayRes
    salah / tanpa Style — sama seperti v2 (check_ass mengembalikan ini).
    """
    if not os.path.exists(ass_path):
        return None, Check("caption_ass", "FAIL", f"file ASS tidak ditemukan: {ass_path}",
                           "hasilkan caption ASS dulu (make_ass.py) atau hapus "
                           "flag --ass bila klip memang tanpa caption")
    try:
        with open(ass_path, encoding="utf-8-sig") as f:
            text = f.read()
    except (OSError, UnicodeDecodeError) as e:
        return None, Check("caption_ass", "FAIL", f"file ASS tidak bisa dibaca: {e}",
                           "periksa encoding file (harus UTF-8) dan isi file")
    sec = _ass_sections(text)
    info = {}
    for line in sec.get("Script Info", []):
        if ":" in line:
            k, v = line.split(":", 1)
            info[k.strip()] = v.strip()
    try:
        prx, pry = int(info.get("PlayResX", "0")), int(info.get("PlayResY", "0"))
    except ValueError:
        prx = pry = 0
    if (prx, pry) != (1080, 1920):
        return None, Check("caption_ass", "FAIL",
                           f"PlayResX/Y = {prx}/{pry} (harus 1080/1920 eksplisit)",
                           "hasilkan ulang ASS dengan PlayResX=1080, PlayResY=1920 "
                           "— tanpa ini FontSize bukan piksel nyata (quirk libass)")
    styles = {}
    fmt = None
    for line in sec.get("V4+ Styles", []) or sec.get("V4 Styles", []):
        if line.lower().startswith("format:"):
            fmt = [c.strip() for c in line.split(":", 1)[1].split(",")]
        elif line.lower().startswith("style:") and fmt:
            vals = [c.strip() for c in line.split(":", 1)[1].split(",")]
            d = dict(zip(fmt, vals))
            try:
                styles[d.get("Name", "")] = (
                    float(d.get("Fontsize", d.get("FontSize", "0"))),
                    float(d.get("MarginV", "0")),
                    int(float(d.get("Alignment", "2"))))
            except ValueError:
                continue
    if not styles:
        return None, Check("caption_ass", "FAIL",
                           "tidak ada Style yang bisa diparse di file ASS",
                           "periksa bagian [V4+ Styles] — butuh Format + Style "
                           "dengan FontSize dan MarginV")
    fmt_e = None
    events = []
    for line in sec.get("Events", []):
        if line.lower().startswith("format:"):
            fmt_e = [c.strip() for c in line.split(":", 1)[1].split(",")]
        elif line.lower().startswith("dialogue:") and fmt_e:
            body = line.split(":", 1)[1]
            parts = body.split(",", len(fmt_e) - 1)
            if len(parts) < len(fmt_e):
                continue
            d = dict(zip(fmt_e, [p.strip() for p in parts]))
            txt = d.get("Text", "")
            style_name = d.get("Style", "Default")
            fs, mv, al = styles.get(style_name, next(iter(styles.values())))
            clean = re.sub(r"\{[^}]*\}", "", txt)
            events.append({
                "start": _ass_time_to_sec(d.get("Start", "0:00:00.00")),
                "end": _ass_time_to_sec(d.get("End", "0:00:00.00")),
                "style": style_name,
                "text": re.sub(r"\\[Nn]", " ", clean).strip(),
                "raw_text": txt,
                "lines": clean.count("\\N") + clean.count("\\n") + 1,
                "has_pos_override": bool(re.search(r"\\(pos|move|org)\s*\(", txt)),
                "fontsize": fs, "marginv": mv, "alignment": al,
            })
    return {"playres": (prx, pry), "styles": styles, "events": events}, None


def _ass_event_bottom(ev, pry=1920):
    """Tepi bawah estimasi satu event ASS (logika v2 — dipakai check_ass
    dan sebagai band pencarian ukur piksel)."""
    block_h = ev["lines"] * ev["fontsize"] * LINE_SPACING
    al = ev["alignment"]
    if al in (7, 8, 9):
        return ev["marginv"] + block_h, block_h
    if al in (4, 5, 6):
        return pry / 2 + block_h / 2, block_h
    return pry - ev["marginv"], block_h


def check_ass(ass_path, preset):
    """Cek caption ASS terhadap preset safe zone.

    CARA JUJUR (baca ini): cek ini adalah ESTIMASI dari file ASS
    [dari-repo]:
      rata bawah (Alignment 1/2/3): tepi bawah = PlayResY - MarginV
      rata atas (Alignment 7/8/9): tepi bawah = MarginV + tinggi blok
      rata tengah (Alignment 4/5/6): tepi bawah = PlayResY/2 + tinggi/2
      tinggi blok = jumlah baris x FontSize x 1,2 (line spacing libass)
    Hanya event RATA BAWAH yang dihitung ke batas preset caption
    (shorts-only y1560 / cross-post y1248) — event rata atas (mis. teks
    hook) dilaporkan terpisah dan di-WARN bila tepi bawahnya > y600
    (heuristik [dari-repo]: hook terlalu rendah, bisa menabrak subjek).
    Estimasi ini benar bila PlayResX/Y eksplisit 1080/1920 dan style
    dipakai apa adanya (tanpa override \\pos/\\move/\\fs di tiap baris).
    Bila ada override posisi, estimasi bisa salah — kepastian dari UKUR
    PIKSEL (cek caption_pixels) + cek frame (contact sheet + tonton di HP).
    Override \\pos/\\move pada Dialogue membuat cek ini SKIP baris
    tersebut dengan alasan jelas.
    """
    data, err = _load_ass(ass_path)
    if err is not None:
        return err
    events = data["events"]
    worst_bottom, worst_lines, n_events, n_pos_override = 0, 0, 0, 0
    n_top, worst_top_bottom = 0, 0
    for ev in events:
        n_events += 1
        if ev["has_pos_override"]:
            n_pos_override += 1
            continue
        if ev["alignment"] in (7, 8, 9):
            n_top += 1
            bottom, _ = _ass_event_bottom(ev)
            worst_top_bottom = max(worst_top_bottom, bottom)
        else:
            bottom, _ = _ass_event_bottom(ev)
            worst_bottom = max(worst_bottom, bottom)
        worst_lines = max(worst_lines, ev["lines"])
    if n_events == 0:
        return Check("caption_ass", "FAIL", "file ASS tidak berisi Dialogue",
                     "hasilkan caption dari transkrip (make_ass.py) — "
                     "klip tanpa caption tidak lolos QA")
    limit = PRESETS[preset]
    detail = (f"{n_events} Dialogue, tepi bawah caption (rata bawah) estimasi "
              f"y{worst_bottom:.0f} (batas preset {preset}: y{limit}), "
              f"maks {worst_lines} baris/event")
    if n_top:
        detail += (f"; {n_top} event rata atas (hook) — tepi bawah estimasi "
                   f"y{worst_top_bottom:.0f} (tidak dihitung ke batas caption)")
    if n_pos_override:
        detail += f"; {n_pos_override} baris punya override \\pos/\\move " \
                  f"(tidak ikut estimasi — cek frame manual)"
    if worst_lines > 2:
        return Check("caption_ass", "FAIL",
                     detail + " — ada event >2 baris",
                     "pecah caption jadi maks 2 baris / 3-5 kata per chunk "
                     "(chunking ulang di make_ass.py)")
    if worst_bottom > limit:
        return Check("caption_ass", "FAIL", detail,
                     f"caption keluar safe zone preset {preset} — naikkan "
                     f"MarginV style (tepi bawah = 1920 - MarginV) atau "
                     f"pakai preset shorts-only bila klip HANYA tayang "
                     f"di Shorts; lalu cek frame di contact sheet")
    warn_top = worst_top_bottom > 600
    status = "WARN" if (n_pos_override or warn_top) else "PASS"
    fix = ""
    if n_pos_override:
        fix += ("cek frame contact sheet untuk baris ber-override posisi. ")
    if warn_top:
        fix += ("teks hook rata atas terlalu rendah (tepi bawah "
                f"y{worst_top_bottom:.0f} > y600) — naikkan posisinya "
                "(MarginV lebih kecil) agar tidak menabrak subjek.")
    return Check("caption_ass", status,
                 detail + " — ESTIMASI dari file ASS, bukan pengukuran "
                 "piksel; kepastian dari cek caption_pixels", fix)


def check_moments(path, dur):
    if not os.path.exists(path):
        return Check("moments_json", "FAIL", f"file tidak ditemukan: {path}",
                     "hasilkan moments.json dari youtube-clipping atau "
                     "hapus flag --moments")
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        return Check("moments_json", "FAIL", f"moments.json tidak valid: {e}",
                     "perbaiki JSON — butuh list/dict dengan start, end, "
                     "score, alasan, hook, layout, risiko_hak_cipta")
    items = data if isinstance(data, list) else data.get("moments", data.get("candidates", []))
    if not isinstance(items, list) or not items:
        return Check("moments_json", "FAIL",
                     "moments.json tidak berisi daftar kandidat momen",
                     "isi dengan 5-10 kandidat terurut (start, end, score, "
                     "alasan, hook, layout, risiko_hak_cipta)")
    required = ("start", "end", "score", "alasan", "hook", "layout", "risiko_hak_cipta")
    bad = [i for i, it in enumerate(items)
           if not isinstance(it, dict) or any(k not in it for k in required)]
    oob = [i for i, it in enumerate(items)
           if isinstance(it, dict) and isinstance(it.get("start"), (int, float))
           and isinstance(it.get("end"), (int, float))
           and (it["start"] < 0 or it["end"] > dur + 0.5 or it["end"] <= it["start"])]
    if bad:
        return Check("moments_json", "FAIL",
                     f"{len(bad)} dari {len(items)} kandidat kekurangan field "
                     f"wajib {required}",
                     "lengkapi field tiap kandidat (lihat youtube-clipping)")
    if oob:
        return Check("moments_json", "WARN",
                     f"{len(oob)} kandidat start/end di luar durasi klip "
                     f"({dur:.1f} dtk) — klip mungkin dipotong dari window lain",
                     "cocokkan window klip dengan kandidat yang dipilih")
    return Check("moments_json", "PASS",
                 f"{len(items)} kandidat, semua punya field wajib; "
                 f"tidak ada start/end di luar durasi")


def probe_video_duration(video):
    """Durasi stream video (detik) — BUKAN durasi container.

    Durasi format (container, ikut audio) bisa lebih panjang dari video:
    frame terakhir terpotong kuantisasi frame (contoh [teruji — e2e
    4 Des 2026]: format 9,80 dtk vs video 9,667 dtk). Pakai durasi video
    untuk waktu frame agar ekstraksi frame akhir tidak gagal.
    """
    rc, out = run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                   "-show_entries", "stream=duration",
                   "-of", "csv=p=0", video])
    try:
        return float(out.strip().splitlines()[0])
    except (ValueError, IndexError):
        return 0.0


def _contact_times(dur, video):
    """Waktu 5 frame contact sheet: 0, 1, 3, tengah, akhir."""
    vdur = probe_video_duration(video)
    base = min(dur, vdur) if vdur > 0 else dur
    return sorted({0.0, 1.0, 3.0, base / 2, max(base - 0.15, 0.0)})


def make_contact_sheet(video, dur, out_png):
    """Ekstrak frame detik 0, 1, 3, tengah, akhir lalu gabung tile 5x1.

    Frame hook (0/1/3 dtk) ada di sheet ini — nilai manual apakah hook
    terbaca tanpa suara (rubrik SKILL.md), jangan andalkan cek otomatis.
    """
    times = _contact_times(dur, video)
    tmpdir = out_png + ".frames"
    os.makedirs(tmpdir, exist_ok=True)
    frames = []
    try:
        for i, t in enumerate(times):
            fp = os.path.join(tmpdir, f"f{i}.png")
            rc, out = run(["ffmpeg", "-hide_banner", "-y", "-ss", f"{t:.3f}",
                           "-i", video, "-frames:v", "1", fp])
            if rc != 0 or not os.path.exists(fp):
                return None, f"ekstrak frame t={t:.2f} dtk gagal (rc={rc})"
            frames.append(fp)
        inputs = []
        for fp in frames:
            inputs += ["-i", fp]
        # JANGAN pakai filter `tile=5x1` tanpa label input: tile tanpa label
        # hanya membaca input PERTAMA (1 frame + 4 slot hitam) [teruji —
        # e2e 4 Des 2026: sheet 5400x1920 tapi hanya tile pertama berisi
        # frame]. Pakai hstack dengan label eksplisit per input.
        filt = "".join(f"[{i}:v]" for i in range(len(frames))) + \
            f"hstack=inputs={len(frames)}"
        rc, out = run(["ffmpeg", "-hide_banner", "-y", *inputs,
                       "-filter_complex", filt,
                       "-frames:v", "1", out_png])
        if rc != 0 or not os.path.exists(out_png):
            return None, f"gabung tile gagal (rc={rc}): {out.strip()[-200:]}"
        return out_png, f"frame pada detik {', '.join(f'{t:.1f}' for t in times)}"
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


# ===========================================================================
# Cek baru v0.2.0 — ukur piksel, keterbacaan, hook, pacing, overlay, patuh
# ===========================================================================

def _pil_numpy():
    """Import PIL + numpy bila ada; kembalikan (Image, np) atau (None, None).

    BUKAN OCR: tesseract tidak ada di VM ini (dicek 4 Des 2026) — metode
    ukur piksel di bawah memakai threshold luma + kedekatan outline,
    bukan pengenalan huruf. Jangan klaim OCR di mana pun.
    """
    try:
        from PIL import Image
        import numpy as np
        return Image, np
    except ImportError:
        return None, None


def _extract_frame_gray(video, t, tmpdir, width=None):
    """Ekstrak satu frame -> array luma numpy (atau None bila gagal).

    width: bila diisi, frame di-scale ke lebar itu (hemat RAM untuk cek
    gerak hook); bila None, resolusi asli (untuk ukur piksel caption).
    """
    Image, np = _pil_numpy()
    if Image is None:
        return None
    fp = os.path.join(tmpdir, f"px_{t:.2f}.png")
    cmd = ["ffmpeg", "-hide_banner", "-y", "-v", "error",
           "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1"]
    if width:
        cmd += ["-vf", f"scale={width}:-2"]
    cmd += [fp]
    rc, _ = run(cmd, timeout=120)
    if rc != 0 or not os.path.exists(fp):
        return None
    try:
        return np.asarray(Image.open(fp).convert("L")).astype(np.int16)
    except (OSError, ValueError):
        return None


def _dilate(mask, np, r):
    """Dilasi biner radius r TANPA wrap tepi (np.roll membungkus tepi —
    jangan dipakai: piksel tepi kanan akan 'bocor' ke tepi kiri)."""
    h, w = mask.shape
    padded = np.pad(mask, r, mode="constant", constant_values=False)
    out = np.zeros_like(mask)
    for dy in range(2 * r + 1):
        for dx in range(2 * r + 1):
            out |= padded[dy:dy + h, dx:dx + w]
    return out


def _glyph_x_range(cand, groups, y0, x0, np):
    """Rentang-x glyph dari mask kandidat (DEFECT-2, Des 2026).

    `cand`: mask kandidat (terang dekat gelap) di pita band; `groups`:
    daftar (atas, bawah) baris glyph yang dipertahankan (koordinat
    frame); `y0`/`x0`: offset pita. Kembalikan (xmin, xmax) koordinat
    frame atau None bila tidak ada kolom yang lolos.

    Hanya kolom yang mengandung glyph: per grup, kolom lolos bila
    punya >= max(5, 15% tinggi grup) piksel kandidat di baris grup
    itu. Ambang 15% + lantai 5 px: kolom tepi huruf melengkung
    ('s'/'y' di frame A3 220-230, t=1,69) punya 4-8 px/kolom — tepi
    sejati (x300: 8 px, x780: 6 px) lolos, sedangkan kolom bulu hewan
    di frame yang sama hanya <= 4 px/kolom (x920-1023) sehingga
    terbuang. Lalu diambil klaster kolom terpadat (celah <= 32 px =
    spasi antar kata ~17 px + tepi huruf melengkung) — gumpalan latar
    yang kebetulan lolos ambang tapi terpisah jauh dari teks tetap
    dibuang. Tanpa langkah ini x_range frame itu (300,1023) padahal
    teks berakhir x~781 (prediksi PIL x299-781) -> FAIL ui_overlay
    palsu; sesudah perbaikan (300,780).
    """
    supported = np.zeros(cand.shape[1], dtype=bool)
    for a, b in groups:
        height = b - a + 1
        threshold = max(5, int(round(0.15 * height)))
        cols = cand[a - y0:b - y0 + 1].sum(axis=0)
        supported |= cols >= threshold
    xs = np.where(supported)[0]
    if len(xs) == 0:
        return None
    clusters = []
    start = prev = int(xs[0])
    for v in (int(v) for v in xs[1:]):
        if v - prev <= 32:
            prev = v
        else:
            clusters.append((start, prev))
            start = prev = v
    clusters.append((start, prev))
    # Klaster terpadat (kolom pendukung terbanyak) — teks jauh lebih
    # padat daripada gumpalan latar yang tersebar.
    def _support(a, b):
        return int(supported[a:b + 1].sum())
    a, b = max(clusters, key=lambda c: (_support(*c), c[1] - c[0]))
    return (a + x0, b + x0)


def analyze_caption_band(gray, y0, y1, np, x0=40, x1=1040):
    """Deteksi baris teks di satu band frame (array luma, piksel frame).

    Metode [teruji — 4 Des 2026, caption 'Halo semua ini momen' di atas
    testsrc 1080x1920 vs kontrol tanpa caption]:
    caption = glyph PUTIH (luma >200) ber-outline HITAM (luma <60, ~12 px).
    Piksel kandidat = piksel terang yang punya piksel gelap dalam radius
    6 px (outline). Baris dengan >=25 kandidat/ baris dikelompokkan
    (jeda <=3 baris); grup yang total pikselnya <25% grup terbesar
    dibuang (artefak halo outline di latar ramai). Band dipersempit dari
    estimasi ASS (bukan seluruh frame) supaya objek terang lain tidak
    ikut terhitung. Tepi bawah yang dilaporkan = baris glyph terbawah,
    TERMASUK descender (huruf g/j/p/q/y) — teruji: 'oke lanjut lagi gas'
    terukur y1240 vs y1222 tanpa descender; keduanya <= batas cross-post
    y1248.
    Kembalikan dict {groups, bottom, lines, core_height, glyph_luma,
    outline_luma, bg_luma, contrast} atau None bila tidak ada grup.
    Semua y dalam piksel frame.

    x_range (DEFECT-2, Des 2026): HANYA kolom yang mengandung glyph —
    kolom lolos bila punya >= max(5, 15% tinggi grup) piksel kandidat
    di baris grup itu, lalu diambil klaster kolom terpadat (celah
    <= 32 px = spasi antar kata). Piksel terang latar (bulu hewan)
    yang sebaris dengan teks tapi tersebar (frame A3 220-230, t=1,69:
    teks 'so it's very, very' berakhir x~781 tapi kolom bulu di
    x920-1023 ikut terhitung -> x_range (300,1023) -> FAIL ui_overlay
    palsu) tidak ikut: kolom bulu itu <= 4 px/kolom, dan gumpalannya
    terpisah 140 px dari teks. Cara lama (semua kolom kandidat di
    rentang grup pertama-terakhir) menghitung bulu itu.
    """
    h, w = gray.shape
    y0, y1 = max(0, int(y0)), min(h, int(y1))
    x0, x1 = max(0, int(x0)), min(w, int(x1))
    if y1 - y0 < 5 or x1 - x0 < 20:
        return None
    sx = w / 1080.0  # skala lebar vs frame acuan 1080x1920
    row_min = max(10, int(round(PIXEL_ROW_MIN * sx)))
    band = gray[y0:y1, x0:x1]
    bright = band > 200
    dark = band < 60
    # Tepi glyph: piksel terang yang punya piksel gelap dalam radius 6 px
    # (outline). Sengaja TANPA langkah isi (fill): mengisi dari tepi juga
    # memperluas artefak halo outline di bawah glyph (teruji: event
    # ber-descender 'g' terukur y1255, bukan y1240 yang benar) — tepi
    # saja sudah tepat di semua event nyata yang diuji.
    cand = bright & _dilate(dark, np, max(1, int(round(PIXEL_DILATE_R * sx))))
    rows = cand.sum(axis=1)
    nz = np.where(rows >= row_min)[0]
    if len(nz) == 0:
        return None
    groups = []
    s = p = int(nz[0])
    for v in (int(v) for v in nz[1:]):
        if v - p <= 3:
            p = v
        else:
            groups.append((s + y0, p + y0))
            s = p = v
    groups.append((s + y0, p + y0))
    # Total piksel kandidat per grup; buang grup kecil (halo outline).
    scored = []
    for a, b in groups:
        total = int(cand[a - y0:b - y0 + 1].sum())
        scored.append((a, b, total))
    biggest = max(t for _, _, t in scored)
    kept = [(a, b, t) for a, b, t in scored if t >= 0.25 * biggest]
    if not kept:
        return None
    a0, b1 = kept[0][0], kept[-1][1]
    # Tinggi inti: baris padat (>=50% puncak baris grup terbesar) —
    # bukti pendukung keterbacaan (bukan penentu verdict).
    peak = int(rows.max())
    core_rows = np.where(rows >= 0.5 * peak)[0]
    core_height = int(core_rows.max() - core_rows.min() + 1) if len(core_rows) else 0
    # Kontras: glyph (persentil 90 luma di bbox) vs latar (median cincin
    # 30 px di luar bbox) vs outline (persentil 10). Skor = max(rasio
    # glyph/latar, rasio latar/outline) — teks terbaca bila glyph ATAU
    # outline-nya menonjol dari latar (outline hitam memang fungsinya).
    sub = gray[a0:b1 + 1, x0:x1]
    flat = np.sort(sub.flatten())
    glyph_luma = float(flat[int(0.90 * (len(flat) - 1))]) / 255.0
    outline_luma = float(flat[int(0.10 * (len(flat) - 1))]) / 255.0
    ring_top = gray[max(0, a0 - 30):max(0, a0 - 5), x0:x1]
    ring_bot = gray[b1 + 6:min(h, b1 + 36), x0:x1]
    ring = np.concatenate([ring_top.flatten(), ring_bot.flatten()]) \
        if ring_top.size and ring_bot.size else None
    bg_luma = float(np.median(ring)) / 255.0 if ring is not None and ring.size else 0.5

    def _ratio(l1, l2):
        hi, lo = max(l1, l2), min(l1, l2)
        return (hi + 0.05) / (lo + 0.05)

    contrast = max(_ratio(glyph_luma, bg_luma), _ratio(bg_luma, outline_luma))
    xs = _glyph_x_range(cand, [(a, b) for a, b, _ in kept], y0, x0, np)
    return {
        "groups": [(a, b) for a, b, _ in kept],
        "bottom": int(b1), "top": int(a0),
        "lines": len(kept), "core_height": core_height,
        "x_range": xs,
        "glyph_luma": round(glyph_luma, 3), "outline_luma": round(outline_luma, 3),
        "bg_luma": round(bg_luma, 3), "contrast": round(contrast, 2),
    }


def measure_caption_pixels(video, ass_data, preset, dur):
    """Ukur piksel caption sebenarnya di frame render.

    Sampel maks 3 event rata bawah (awal/tengah/akhir) + 1 event hook
    (bila ada): ekstrak frame di tengah event, deteksi band di sekitar
    estimasi ASS, ukur tepi bawah glyph. Semua y dikembalikan dalam
    ruang 1080x1920 (diskalakan bila video bukan 1080x1920).
    Kembalikan (measurement, error) — measurement None bila PIL/numpy
    tidak ada atau tidak ada event yang bisa diukur; error = alasan.
    """
    Image, np = _pil_numpy()
    if Image is None:
        return None, "PIL/numpy tidak terpasang — ukur piksel dilewati"
    events = [e for e in ass_data["events"]
              if e["start"] is not None and e["end"] is not None
              and not e["has_pos_override"]]
    bottom_events = [e for e in events if e["alignment"] not in (7, 8, 9)]
    hook_events = [e for e in events if e["alignment"] in (7, 8, 9)]
    if not bottom_events and not hook_events:
        return None, "tidak ada event ASS tanpa override posisi untuk diukur"
    sampled = []
    if bottom_events:
        idx = sorted({0, len(bottom_events) // 2, len(bottom_events) - 1})
        sampled = [bottom_events[i] for i in idx]
    tmpdir = tempfile.mkdtemp(prefix="qa_px_")
    try:
        frame0 = _extract_frame_gray(video, 0.0, tmpdir)
        if frame0 is None:
            return None, "ekstrak frame gagal (ffmpeg tidak bisa membaca video)"
        fh, fw = frame0.shape
        # Skala koordinat: estimasi ASS dalam ruang 1080x1920; frame bisa
        # lebih kecil (mis. 540x960 di tes). ke_frame = fh/1920 (bukan
        # 1920/fh — kebalikannya membuat band di luar frame!).
        to_frame_y, to_frame_x = fh / 1920.0, fw / 1080.0
        to_1920_y, to_1920_x = 1920.0 / fh, 1080.0 / fw
        results, hook_result = [], None
        for ev in sampled:
            t = min(max((ev["start"] + ev["end"]) / 2, 0.05), max(dur - 0.05, 0.05))
            gray = _extract_frame_gray(video, t, tmpdir)
            if gray is None:
                continue
            est_bottom, block_h = _ass_event_bottom(ev)
            y0 = (est_bottom - block_h - 60) * to_frame_y
            y1 = (est_bottom + 60) * to_frame_y
            res = analyze_caption_band(gray, y0, y1, np,
                                       x0=int(40 * to_frame_x),
                                       x1=int(1040 * to_frame_x))
            if res is None:
                continue
            res["t"] = round(t, 2)
            res["bottom_1920"] = int(round(res["bottom"] * to_1920_y))
            res["top_1920"] = int(round(res["top"] * to_1920_y))
            res["core_height_1920"] = int(round(res["core_height"] * to_1920_y))
            results.append(res)
        if hook_events:
            ev = hook_events[0]
            t = 1.0 if dur > 1.5 else min(max((ev["start"] + ev["end"]) / 2, 0.05), dur - 0.05)
            gray = _extract_frame_gray(video, t, tmpdir)
            if gray is not None:
                est_bottom, block_h = _ass_event_bottom(ev)
                y0 = (ev["marginv"] - 40) * to_frame_y
                y1 = (est_bottom + 40) * to_frame_y
                res = analyze_caption_band(gray, y0, y1, np,
                                           x0=int(40 * to_frame_x),
                                           x1=int(1040 * to_frame_x))
                if res is not None:
                    res["t"] = round(t, 2)
                    res["bottom_1920"] = int(round(res["bottom"] * to_1920_y))
                    res["top_1920"] = int(round(res["top"] * to_1920_y))
                    hook_result = res
        if not results and hook_result is None:
            return None, ("tidak ada teks terdeteksi di piksel pada frame "
                          "sampel — pastikan caption sudah di-burn ke video "
                          "(render_clip membakar ASS); bila klip memang tanpa "
                          "caption bakar, nilai manual di contact sheet")
        bottom_1920 = max((r["bottom_1920"] for r in results), default=None)
        lines_max = max([r["lines"] for r in results] +
                        ([hook_result["lines"]] if hook_result else [0]))
        contrast = next((r["contrast"] for r in results if r.get("contrast")), None)
        return {
            "events": results, "hook": hook_result,
            "bottom_1920": bottom_1920,
            "lines_max": lines_max, "contrast": contrast,
            "method": ("threshold luma (terang >200 dekat gelap <60, radius "
                       "6 px) di band estimasi ASS — BUKAN OCR"),
        }, None
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def check_caption_pixels(measurement, preset, error=None):
    """Cek caption_pixels dari hasil ukur piksel (atau SKIP/WARN)."""
    limit = PRESETS[preset]
    if measurement is None:
        if error and "tidak terpasang" in error:
            return Check("caption_pixels", "SKIP", error,
                         "pasang PIL + numpy, atau andalkan estimasi ASS "
                         "(caption_ass) + cek frame manual")
        return Check("caption_pixels", "WARN",
                     error or "pengukuran piksel tidak menghasilkan data",
                     "cek frame contact sheet manual — pastikan caption "
                     "sudah di-burn ke video (bukan hanya file ASS)")
    bottom = measurement["bottom_1920"]
    if bottom is None:
        return Check("caption_pixels", "WARN",
                     "hanya teks hook terdeteksi di piksel; caption rata "
                     "bawah tidak terdeteksi — cek frame manual",
                     "pastikan ada event caption rata bawah di rentang klip "
                     "dan caption sudah di-burn")
    detail = (f"tepi bawah glyph terukur y{bottom} (batas preset {preset}: "
              f"y{limit}), {measurement['lines_max']} baris terukur, "
              f"kontras {measurement['contrast']} — {measurement['method']}")
    if measurement["lines_max"] > 2:
        return Check("caption_pixels", "FAIL",
                     detail + " — ada baris teks >2 terukur di piksel",
                     "pecah caption jadi maks 2 baris (chunking ulang "
                     "di make_ass.py)")
    if bottom > limit:
        return Check("caption_pixels", "FAIL", detail,
                     f"caption terukur keluar safe zone preset {preset} — "
                     f"naikkan MarginV (tepi bawah = 1920 - MarginV) atau "
                     f"pakai preset shorts-only bila klip HANYA tayang di "
                     f"Shorts; lalu ukur ulang")
    return Check("caption_pixels", "PASS", detail)


def check_readability(ass_data, measurement):
    """Cek keterbacaan: ukuran font minimum, kontras, maks 2 baris.

    Ukuran dari ASS (tinggi cap ≈ FontSize x 0,49 — eksak bila PlayRes
    eksplisit, sama seperti yang dirender); kontras dari piksel bila
    ada pengukuran (bila tidak ada, kontras dilewati dengan catatan —
    status dari ukuran + baris saja).
    """
    events = [e for e in ass_data["events"] if not e["has_pos_override"]]
    if not events:
        return Check("caption_readability", "SKIP",
                     "tidak ada event ASS tanpa override posisi",
                     "nilai keterbacaan manual di contact sheet")
    max_lines = max(e["lines"] for e in events)
    min_fs = min(e["fontsize"] for e in events)
    cap_h = min_fs * CAP_HEIGHT_RATIO
    parts = [f"tinggi cap estimasi {cap_h:.0f} px (FontSize {min_fs:.0f} "
             f"x 0,49; minimum {CAP_MIN_HEIGHT} px)",
             f"maks {max_lines} baris/event"]
    contrast = measurement.get("contrast") if measurement else None
    if contrast is not None:
        parts.append(f"kontras terukur {contrast} (lolos >= {CONTRAST_PASS})")
    else:
        parts.append("kontras tidak terukur di piksel (caption belum "
                     "di-burn / PIL tidak ada) — cek visual di HP")
    detail = "; ".join(parts)
    fails, warns, fixes = [], [], []
    if max_lines > 2:
        fails.append("ada event >2 baris")
        fixes.append("pecah caption jadi maks 2 baris / 3-5 kata per chunk")
    if cap_h < CAP_MIN_HEIGHT:
        fails.append(f"tinggi cap {cap_h:.0f} px < {CAP_MIN_HEIGHT} px")
        fixes.append(f"naikkan FontSize (saat ini {min_fs:.0f}; FontSize 88 "
                     f"-> cap ~43 px [teruji])")
    elif cap_h < CAP_WARN_HEIGHT:
        warns.append(f"tinggi cap {cap_h:.0f} px di bawah {CAP_WARN_HEIGHT} px")
        fixes.append("pertimbangkan FontSize lebih besar untuk HP kecil")
    if contrast is not None:
        if contrast < CONTRAST_WARN:
            fails.append(f"kontras {contrast} < {CONTRAST_WARN}")
            fixes.append("pakai outline hitam lebih tebal / pindahkan caption "
                         "ke area latar gelap / ganti warna teks")
        elif contrast < CONTRAST_PASS:
            warns.append(f"kontras {contrast} di bawah {CONTRAST_PASS}")
            fixes.append("cek keterbacaan di HP kecil di atas footage ramai")
    if fails:
        return Check("caption_readability", "FAIL", detail + " — " + "; ".join(fails),
                     "; ".join(fixes))
    if warns:
        return Check("caption_readability", "WARN", detail + " — " + "; ".join(warns),
                     "; ".join(fixes))
    return Check("caption_readability", "PASS", detail)


def _mean_abs_diff(a, b, np):
    """Beda luma rata-rata dua frame (array numpy) — ukuran gerak."""
    if a is None or b is None or a.shape != b.shape:
        return None
    return float(np.abs(a.astype(np.float32) - b.astype(np.float32)).mean())


def _audio_onset_db(video):
    """max_volume 1 dtk pertama (dB); None bila tidak terukur."""
    rc, out = run(["ffmpeg", "-hide_banner", "-i", video, "-t", "1", "-vn",
                   "-af", "volumedetect", "-f", "null", "-"])
    m = re.search(r"max_volume:\s*(-?[\d.]+|-\s*inf)\s*dB", out)
    if m is None:
        return None
    try:
        return float(m.group(1))
    except ValueError:
        return None


def check_hook_auto(video, ass_data, moments_path, dur, measurement):
    """Cek hook otomatis (HEURISTIK — hasilnya WARN, bukan FAIL).

    4 sub-sinyal di 1 dtk pertama: (1) gerak/perubahan visual antar
    frame 0/0,5/1 dtk; (2) ada teks hook (ASS 0-3 dtk / moments.json /
    terdeteksi di piksel); (3) onset audio <1 dtk; (4) bukan frame
    hitam/logo (luma frame 0,5 dtk + ada gerak — logo statis gagal di
    sinyal gerak). PASS bila keempatnya ada; bila tidak, WARN dengan
    daftar sinyal yang hilang. Nilai akhir hook TETAP manual (rubrik
    SKILL.md §5 — heuristik tidak bisa menilai apakah hook itu menarik,
    hanya apakah ada sesuatu di detik pertama).
    """
    Image, np = _pil_numpy()
    signals = {}
    tmpdir = tempfile.mkdtemp(prefix="qa_hook_")
    try:
        if np is not None:
            f0 = _extract_frame_gray(video, 0.0, tmpdir, width=270)
            f05 = _extract_frame_gray(video, 0.5, tmpdir, width=270)
            f1 = _extract_frame_gray(video, 1.0, tmpdir, width=270)
            d1 = _mean_abs_diff(f0, f05, np)
            d2 = _mean_abs_diff(f05, f1, np)
            diffs = [d for d in (d1, d2) if d is not None]
            signals["gerak"] = (max(diffs) > MOTION_MIN) if diffs else None
            signals["gerak_detail"] = (
                f"beda luma antar frame {max(diffs):.1f} (ambang {MOTION_MIN})"
                if diffs else "frame tidak bisa diekstrak")
            signals["luma05"] = float(f05.mean()) if f05 is not None else None
        else:
            signals["gerak"] = None
            signals["gerak_detail"] = "PIL/numpy tidak ada — gerak tidak diukur"
            signals["luma05"] = None
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)
    # (2) teks hook: ASS event 0-3 dtk, atau moments.json, atau piksel.
    hook_text_sources = []
    if ass_data is not None:
        if any(e["start"] is not None and e["start"] < 3.0 and e["text"]
               for e in ass_data["events"]):
            hook_text_sources.append("ASS 0-3 dtk")
    if moments_path and os.path.exists(moments_path):
        try:
            with open(moments_path, encoding="utf-8") as f:
                mdata = json.load(f)
            items = mdata if isinstance(mdata, list) else mdata.get("moments", [])
            if any(isinstance(it, dict) and it.get("hook") for it in items):
                hook_text_sources.append("moments.json")
        except (OSError, json.JSONDecodeError):
            pass
    if measurement and measurement.get("hook"):
        hook_text_sources.append("piksel (terdeteksi di frame 1 dtk)")
    signals["teks_hook"] = bool(hook_text_sources)
    # (3) onset audio <1 dtk.
    onset = _audio_onset_db(video)
    signals["onset_audio"] = (onset is not None and onset > AUDIO_ONSET_DB)
    signals["onset_detail"] = (f"max_volume 1 dtk pertama {onset:.1f} dB"
                               if onset is not None else "audio 1 dtk pertama tidak terukur")
    # (4) bukan frame hitam (logo statis sudah gagal di sinyal gerak).
    luma05 = signals["luma05"]
    signals["bukan_hitam"] = (luma05 is not None and luma05 >= HOOK_LUMA_MIN)
    got = [k for k in ("gerak", "teks_hook", "onset_audio", "bukan_hitam")
           if signals.get(k) is True]
    missing = [k for k in ("gerak", "teks_hook", "onset_audio", "bukan_hitam")
               if signals.get(k) is not True]
    detail = (f"sinyal hook {len(got)}/4: gerak={'ya' if signals.get('gerak') else 'tidak'} "
              f"({signals['gerak_detail']}); "
              f"teks hook={'ya (' + ', '.join(hook_text_sources) + ')' if hook_text_sources else 'tidak'}; "
              f"onset audio={'ya' if signals.get('onset_audio') else 'tidak'} ({signals['onset_detail']}); "
              f"frame 0,5 dtk luma {luma05:.0f}" if luma05 is not None else
              f"sinyal hook {len(got)}/4: gerak={'ya' if signals.get('gerak') else 'tidak'} "
              f"({signals['gerak_detail']}); "
              f"teks hook={'ya (' + ', '.join(hook_text_sources) + ')' if hook_text_sources else 'tidak'}; "
              f"onset audio={'ya' if signals.get('onset_audio') else 'tidak'} ({signals['onset_detail']}); "
              f"frame 0,5 dtk tidak terukur")
    if len(got) == 4:
        return Check("hook_auto", "PASS", detail + " — heuristik saja; nilai akhir tetap manual (rubrik)")
    return Check("hook_auto", "WARN",
                 detail + f" — sinyal hilang: {', '.join(missing)}",
                 "perbaiki sinyal yang hilang (mulai dari momen terkuat di "
                 "detik pertama + teks hook terbaca tanpa suara), lalu nilai "
                 "ulang manual di rubrik — hook_auto tidak pernah FAIL")


def _pacing_script_path():
    """Lokasi mengikat pacing_report.py (UPGRADE-PLAN G3/G9)."""
    here = os.path.dirname(os.path.abspath(__file__))
    repo_root = os.path.dirname(os.path.dirname(os.path.dirname(here)))
    return os.path.join(repo_root, "skills", "editing-advanced",
                        "scripts", "pacing_report.py")


def check_pacing(video):
    """Cek pacing via pacing_report.py --video (lokasi mengikat).

    WARN (bukan FAIL) bila ada peringatan pacing — ambang scene detection
    0,4 [perlu-verifikasi] di footage nyata, jadi jangan jadikan FAIL
    keras. Dead air yang sebenarnya sudah FAIL di silencedetect.
    """
    script = _pacing_script_path()
    if not os.path.exists(script):
        return Check("pacing", "SKIP",
                     f"pacing_report.py tidak ditemukan di {script}",
                     "pulihkan file pacing_report.py (editing-advanced) "
                     "atau nilai pacing manual dari contact sheet")
    tmpdir = tempfile.mkdtemp(prefix="qa_pacing_")
    try:
        out_json = os.path.join(tmpdir, "pacing.json")
        rc, out = run([sys.executable, script, "--video", video,
                       "--json", out_json], timeout=600)
        if rc != 0 or not os.path.exists(out_json):
            return Check("pacing", "SKIP",
                         f"pacing_report.py gagal jalan (rc={rc}): {out.strip()[-200:]}",
                         "jalankan pacing_report.py manual; nilai pacing "
                         "dari contact sheet sementara itu")
        with open(out_json, encoding="utf-8") as f:
            rep = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        return Check("pacing", "SKIP", f"laporan pacing tidak terbaca: {e}",
                     "jalankan pacing_report.py manual")
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)
    detail = (f"{rep.get('num_shots')} shot, {rep.get('cuts_per_minute')} cut/menit, "
              f"shot terpanjang {rep.get('longest_shot_sec')} dtk, interval tanpa "
              f"perubahan visual terpanjang {rep.get('longest_gap_no_visual_change_sec')} dtk "
              f"(scene-detection ambang 0,4 [perlu-verifikasi])")
    warnings = rep.get("warnings", [])
    if not warnings:
        return Check("pacing", "PASS", detail + " — tidak ada peringatan pacing")
    codes = ", ".join(w.get("code", "?") for w in warnings)
    return Check("pacing", "WARN",
                 detail + f" — {len(warnings)} peringatan: {codes}",
                 "potong shot diam >3 dtk / tambah perubahan visual tiap "
                 "1-3 dtk (cut, punch-in, teks) — lihat pacing_report.py")


def _bbox_overlaps(bbox, zone):
    """Apakah bbox (x0,y0,x1,y1) bersinggungan dengan zona UI dict."""
    x0, y0, x1, y1 = bbox
    zx0, zy0 = zone["x"], zone["y"]
    zx1, zy1 = zone["x"] + zone["w"], zone["y"] + zone["h"]
    return x0 < zx1 and x1 > zx0 and y0 < zy1 and y1 > zy0


def check_ui_overlay(measurement, ass_data, platform):
    """Cek tabrakan caption/hook dengan zona UI platform.

    Bbox dari ukur piksel bila ada (tepat); bila tidak ada, dari estimasi
    ASS (lebar penuh area caption x40-1040 — konservatif) dan status
    maksimal WARN (estimasi, bukan kepastian). Platform auto memakai
    overlay TikTok (paling ketat).
    """
    overlay_platform = platform if platform in UI_ZONES else OVERLAY_DEFAULT_PLATFORM
    zones = UI_ZONES[overlay_platform]
    boxes = []  # (nama, bbox, sumber)
    if measurement is not None:
        for r in measurement.get("events", []):
            xs = r.get("x_range")
            if xs:
                boxes.append(("caption", (xs[0], r["top_1920"], xs[1],
                                         r["bottom_1920"] + PIXEL_OUTLINE), "piksel"))
        if measurement.get("hook"):
            h = measurement["hook"]
            xs = h.get("x_range")
            if xs:
                boxes.append(("hook", (xs[0], h["top_1920"], xs[1],
                                      h["bottom_1920"] + PIXEL_OUTLINE), "piksel"))
    if not boxes and ass_data is not None:
        # Fallback estimasi ASS: ASS menentukan posisi VERTIKAL dengan
        # tepat (MarginV) tapi TIDAK memberi lebar teks — pakai lebar zona
        # aman x120-888 (platform-specs §2.3) supaya fallback memeriksa
        # penempatan vertikal saja. Lebar sebenarnya hanya terukur dari
        # piksel (kolom tombol hanya dicek penuh bila ada measurement).
        for ev in ass_data["events"]:
            if ev["has_pos_override"]:
                continue
            bottom, block_h = _ass_event_bottom(ev)
            if ev["alignment"] in (7, 8, 9):
                top = ev["marginv"]
            elif ev["alignment"] in (4, 5, 6):
                top = 960 - block_h / 2
            else:
                top = bottom - block_h
            name = "hook" if ev["alignment"] in (7, 8, 9) else "caption"
            boxes.append((name, (120, int(top), 888, int(bottom)), "estimasi ASS"))
    if not boxes:
        return Check("ui_overlay", "SKIP",
                     "tidak ada bbox caption/hook (tanpa ASS dan tanpa ukur piksel)",
                     "beri --ass agar tabrakan UI bisa diperiksa, atau cek "
                     "visual di contact sheet ber-overlay")
    hits = []
    for name, bbox, src in boxes:
        for z in zones:
            if _bbox_overlaps(bbox, z):
                hit = (f"{name} menabrak zona UI {overlay_platform} "
                       f"'{z['label']}' (y{z['y']}-{z['y'] + z['h']}) [{src}]")
                if hit not in hits:
                    hits.append(hit)
    src_note = "piksel" if measurement is not None else "estimasi ASS"
    if hits:
        detail = "; ".join(hits) + f" — sumber bbox: {src_note}"
        if src_note == "piksel":
            return Check("ui_overlay", "FAIL", detail,
                         "geser caption/hook keluar zona UI (naikkan MarginV "
                         "caption / naikkan posisi hook) atau ganti preset "
                         "ke cross-post")
        return Check("ui_overlay", "WARN", detail,
                     "konfirmasi di contact sheet ber-overlay — bbox masih "
                     "estimasi ASS, bukan ukur piksel")
    return Check("ui_overlay", "PASS",
                 f"tidak ada tabrakan bbox caption/hook dengan zona UI "
                 f"{overlay_platform} (sumber bbox: {src_note})")


def make_overlay_sheet(video, dur, out_png, platform):
    """Contact sheet yang sama dengan make_contact_sheet, tapi tiap frame
    diberi kotak mock UI platform (drawbox tembus pandang + label).

    Platform auto -> TikTok (paling ketat). Kembalikan (path, detail) atau
    (None, alasan). Zona: UI_ZONES[platform] (RESEARCH-2026-12 §1.2),
    diskalakan ke ukuran frame video (zona dalam ruang 1080x1920).
    """
    overlay_platform = platform if platform in UI_ZONES else OVERLAY_DEFAULT_PLATFORM
    zones = UI_ZONES[overlay_platform]
    times = _contact_times(dur, video)
    tmpdir = out_png + ".frames"
    os.makedirs(tmpdir, exist_ok=True)
    frames = []
    try:
        for i, t in enumerate(times):
            fp = os.path.join(tmpdir, f"f{i}.png")
            rc, _ = run(["ffmpeg", "-hide_banner", "-y", "-ss", f"{t:.3f}",
                         "-i", video, "-frames:v", "1", fp])
            if rc != 0 or not os.path.exists(fp):
                return None, f"ekstrak frame t={t:.2f} dtk gagal (rc={rc})"
            frames.append(fp)
        # Zona UI_ZONES dalam ruang 1080x1920 — SKALAKAN ke ukuran frame
        # video (video tes 540x960: kotak x940-1080 jatuh DI LUAR frame
        # bila tidak diskala — bug yang membuat overlay 540p kosong).
        fw, fh = 1080, 1920
        info, _ = probe(video)
        if info is not None:
            vstream = next((s for s in info.get("streams", [])
                            if s.get("codec_type") == "video"), None)
            if vstream:
                fw = int(vstream.get("width") or 1080)
                fh = int(vstream.get("height") or 1920)
        sx, sy = fw / 1080.0, fh / 1920.0
        # Filter per tile: gambar zona UI di atas frame (koordinat tile),
        # lalu hstack 5 tile. Hanya drawbox (isi tembus pandang + garis
        # tepi) — TANPA drawtext: path font mengandung ':' yang merusak
        # parsing filter_complex, dan label zona sudah ada di laporan
        # teks/Markdown + JSON. Kotak merah = zona UI platform.
        tile_filters = []
        for i in range(len(frames)):
            chain = []
            for z in zones:
                x = int(round(z["x"] * sx))
                y = int(round(z["y"] * sy))
                w = int(round(z["w"] * sx))
                h = int(round(z["h"] * sy))
                chain.append(f"drawbox=x={x}:y={y}:w={w}:h={h}:color=red@0.25:t=fill")
                chain.append(f"drawbox=x={x}:y={y}:w={w}:h={h}:color=red:t=3")
            tile_filters.append(f"[{i}:v]" + ",".join(chain) + f"[v{i}]")
        filt = ";".join(tile_filters) + ";" + \
            "".join(f"[v{i}]" for i in range(len(frames))) + \
            f"hstack=inputs={len(frames)}"
        inputs = []
        for fp in frames:
            inputs += ["-i", fp]
        rc, out = run(["ffmpeg", "-hide_banner", "-y", *inputs,
                       "-filter_complex", filt, "-frames:v", "1", out_png])
        if rc != 0 or not os.path.exists(out_png):
            return None, f"gabung overlay gagal (rc={rc}): {out.strip()[-200:]}"
        detail = (f"mock UI {overlay_platform} (kotak merah: "
                  f"{', '.join(z['label'] for z in zones)}; nama zona ada "
                  f"di laporan, bukan di gambar)")
        return out_png, detail
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def evaluate_compliance(dur, campaign, clip, required_words_extra, ass_text):
    """Inti murni cek kepatuhan (bisa diuji tanpa video).

    clip: dict clip.json (boleh None). required_words_extra: set kata
    tambahan dari --required-text. ass_text: gabungan teks ASS (untuk
    cek kata wajib) atau "".
    Kembalikan (status, detail, fix).
    Aturan: preflight-checklist.md §2-§5 [dari-repo]; C4 per-campaign.
    """
    fails, warns, notes = [], [], []
    if campaign == "slash":
        return ("FAIL",
                "campaign slash: brief TERKUNCI sampai aplikasi disetujui "
                "(S1) — tidak ada checklist yang bisa diperiksa",
                "jangan submit klip Slash sebelum approved dan brief dibaca")
    min_dur = CAMPAIGN_MIN_DUR[campaign]
    if dur < min_dur:
        fails.append(f"durasi {dur:.1f} dtk < minimum campaign {min_dur:.0f} dtk (C3)")
    elif campaign in CAMPAIGN_RECOMMENDED_MIN_DUR and dur < CAMPAIGN_RECOMMENDED_MIN_DUR[campaign]:
        warns.append(f"durasi {dur:.1f} dtk di bawah rentang tabel posting "
                     f"{CAMPAIGN_RECOMMENDED_MIN_DUR[campaign]:.0f} dtk-2 mnt (E5) — "
                     f"lolos dengan catatan cek brief")
    else:
        notes.append(f"durasi {dur:.1f} dtk >= minimum {min_dur:.0f} dtk (C3)")
    if clip is None:
        warns.append("tanpa --clip-json: watermark / audio live / teks "
                     "wajib dari metadata tidak bisa diperiksa (C4/M1/E1/E3/E4)")
    else:
        wm = str(clip.get("watermark", "none")).lower()
        if wm in CAMPAIGN_WATERMARK_OK[campaign]:
            notes.append(f"watermark '{wm}' diizinkan campaign {campaign} (C4)")
        else:
            fails.append(f"watermark '{wm}' TIDAK diizinkan campaign {campaign} "
                         f"(C4: izin {sorted(CAMPAIGN_WATERMARK_OK[campaign])}) — "
                         f"watermark platform lain / tidak dikenal")
        if campaign == "mumford":
            if clip.get("audio_live_kept") is False:
                fails.append("audio live ditutup/diganti musik — DILARANG di Mumford (M1)")
            elif clip.get("audio_live_kept") is True:
                notes.append("audio live dipertahankan (M1)")
            # KOREKSI 9 Des 2026: brief live TIDAK mensyaratkan jumlah
            # kata hook — aturan lama "hook >= 5 kata" SALAH dan dihapus.
            # hook_word_count hanya informatif; teks NON-LIRIK dicek
            # manual (C9).
            if clip.get("on_screen_text") is True:
                hw = clip.get("hook_word_count")
                if isinstance(hw, (int, float)):
                    notes.append(f"on-screen text ada; hook {hw} kata "
                                 f"(informatif, M2)")
                else:
                    notes.append("on-screen text ada (M2)")
            else:
                fails.append("tanpa on-screen text (M2)")
        if campaign == "ella":
            if clip.get("on_screen_text") is False:
                fails.append("tanpa on-screen text = TIDAK DIBAYAR (E1)")
            elif clip.get("on_screen_text") is True:
                notes.append("on-screen text ada (E1)")
            plats = clip.get("platforms")
            if isinstance(plats, list):
                if len(plats) == 1:
                    notes.append(f"1 klip = 1 platform ({plats[0]}) (E4)")
                else:
                    fails.append(f"klip dipakai di {len(plats)} platform — "
                                 f"lintas platform DILARANG di Ella (E4)")
    words = set(CAMPAIGN_REQUIRED_WORDS.get(campaign, set()))
    words |= {w.strip().lower() for w in required_words_extra if w.strip()}
    if words:
        haystack = (ass_text or "")
        if clip is not None:
            haystack += " " + str(clip.get("title", "")) + " " + str(clip.get("caption", ""))
        missing = sorted(w for w in words if w.lower() not in haystack.lower())
        if missing:
            fails.append(f"teks wajib hilang: {', '.join(missing)} (E3)")
        else:
            notes.append(f"teks wajib ada: {', '.join(sorted(words))} (E3)")
    detail = "; ".join(notes + warns + fails)
    fix = ""
    if fails:
        fix = "perbaiki item FAIL di atas sebelum submit (brief campaign menang atas gerbang ini)"
    elif warns:
        fix = "periksa item WARN manual sebelum submit"
    status = "FAIL" if fails else ("WARN" if warns else "PASS")
    return status, f"campaign {campaign}: {detail}", fix


def check_compliance(dur, campaign, clip_json_path, required_text, ass_text):
    """Cek kepatuhan campaign (perlu --campaign; --clip-json bila ada)."""
    if not campaign:
        return Check("compliance", "SKIP",
                     "tidak ada --campaign — kepatuhan campaign tidak diperiksa",
                     "beri --campaign mumford|ella|slash (+ --clip-json "
                     "dari preflight) bila klip untuk submit Whop")
    clip = None
    clip_err = ""
    if clip_json_path:
        try:
            with open(clip_json_path, encoding="utf-8") as f:
                clip = json.load(f)
        except (OSError, json.JSONDecodeError) as e:
            clip_err = f"clip.json tidak terbaca ({e}) — cek metadata dilewati"
    extra = {w.strip() for w in (required_text or "").split(",") if w.strip()}
    status, detail, fix = evaluate_compliance(dur, campaign, clip, extra, ass_text)
    if clip_err:
        detail += f"; {clip_err}"
        if status == "PASS":
            status = "WARN"
    return Check("compliance", status, detail, fix)

def _auto_score(checks):
    """Skor otomatis: PASS=1, WARN=0,5, FAIL=0, SKIP tidak dihitung.

    Ini BUKAN rubrik manual 0-30 (SKILL.md §5) — hanya ringkasan mesin.
    """
    scored = [c for c in checks if c.status != "SKIP"]
    if not scored:
        return 0.0, 0
    total = sum(1.0 if c.status == "PASS" else 0.5 if c.status == "WARN" else 0.0
                for c in scored)
    return total, len(scored)


def write_md_report(path, video, verdict, preset, platform, preset_source,
                    campaign, checks, score, score_max, sheet_png, ui_png):
    """Laporan Markdown ringkas: verdict + tabel cek + saran perbaikan
    konkret per FAIL/WARN + rubrik manual (diisi manusia)."""
    n_fail = sum(1 for c in checks if c.status == "FAIL")
    n_warn = sum(1 for c in checks if c.status == "WARN")
    n_skip = sum(1 for c in checks if c.status == "SKIP")
    n_pass = len(checks) - n_fail - n_warn - n_skip
    lines = [f"# QA Gate — {os.path.basename(video)}",
             "",
             f"**Verdict: {verdict}** — {n_pass} PASS, "
             f"{n_warn} WARN, {n_fail} FAIL, {n_skip} SKIP dari {len(checks)} cek "
             f"(definisi hitung: 1 cek = 1 nama `check` di JSON).",
             f"Skor otomatis: **{score:g}/{score_max}** (PASS=1, WARN=0,5, "
             f"FAIL=0, SKIP tidak dihitung) — bukan rubrik manual.",
             f"Preset caption: `{preset}` (sumber: {preset_source}); "
             f"platform overlay: `{platform}`"
             + (f"; campaign: `{campaign}`" if campaign else "; tanpa campaign") + ".",
             "",
             "## Hasil per cek",
             "",
             "| Cek | Status | Detail |",
             "|---|---|---|"]
    for c in checks:
        detail = c.detail.replace("|", "/").replace("\n", " ")
        lines.append(f"| {c.name} | {c.status} | {detail} |")
    bad = [c for c in checks if c.status in ("FAIL", "WARN")]
    lines += ["",
              "## Saran perbaikan",
              ""]
    if not bad:
        lines.append("Tidak ada FAIL/WARN — lanjut ke rubrik manual di bawah.")
    for c in bad:
        lines.append(f"- **[{c.status}] {c.name}**: {c.detail}")
        if c.fix:
            lines.append(f"  - Perbaiki: {c.fix}")
    lines += ["",
              "## Rubrik manual (diisi manusia — SKILL.md §5)",
              "",
              "Nilai sambil menonton klip dengan suara mati DAN dengan suara. "
              "Skor 0-5 per item + alasan. **Total <18/30 atau ada item 0 → "
              "kembali ke edit.** Total ≥24 DAN qa_check PASS → boleh upload.",
              "",
              "| # | Item | Skor (0-5) | Alasan |",
              "|---|---|---|---|"]
    for i, item in enumerate(RUBRIC_ITEMS, 1):
        lines.append(f"| {i} | {item} |  |  |")
    lines += ["",
              "**Total rubrik: __/30**",
              "",
              "## File",
              "",
              f"- Laporan teks: `{os.path.basename(path.replace('_qa_report.md', '_qa_report.txt'))}`",
              f"- Laporan JSON: `{os.path.basename(path.replace('_qa_report.md', '_qa_report.json'))}`"]
    if sheet_png and os.path.exists(sheet_png):
        lines.append(f"- Contact sheet: `{os.path.basename(sheet_png)}`")
    if ui_png and os.path.exists(ui_png):
        lines.append(f"- Contact sheet ber-overlay UI: `{os.path.basename(ui_png)}`")
    lines.append("")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return path


def main(argv=None):
    global MIN_DURATION, TARGET_LUFS, LOUDNESS_TOL
    ap = argparse.ArgumentParser(
        description="Gerbang QA otomatis sebelum upload klip short-form.")
    ap.add_argument("video", help="file video hasil render (mp4)")
    ap.add_argument("--ass", default=None, help="file caption ASS")
    ap.add_argument("--moments", default=None, help="file moments.json")
    ap.add_argument("--caption-preset", choices=list(PRESETS), default=None,
                    help="preset safe zone caption (eksplisit menang atas "
                    "--platform; bila tidak diberi, preset dipilih dari "
                    "--platform, default: cross-post)")
    ap.add_argument("--platform", choices=list(PLATFORM_PRESETS), default="auto",
                    help="target platform untuk pemilihan preset otomatis "
                    "(D6, sama seperti make_ass.py): shorts -> shorts-only, "
                    "tiktok/reels -> cross-post, auto -> cross-post "
                    "(default: auto)")
    ap.add_argument("--campaign", choices=list(CAMPAIGNS), default=None,
                    help="campaign Whop untuk cek kepatuhan "
                    "(mumford|ella|slash)")
    ap.add_argument("--clip-json", default=None,
                    help="clip.json preflight (metadata campaign: watermark, "
                    "audio live, teks wajib, platform)")
    ap.add_argument("--required-text", default="",
                    help="teks wajib tambahan (dipisah koma, cth: STRANGERS) "
                    "yang harus ada di ASS/judul/caption")
    ap.add_argument("--out-dir", default=None,
                    help="folder laporan (default: folder video)")
    ap.add_argument("--no-contact-sheet", action="store_true")
    ap.add_argument("--no-pacing", action="store_true",
                    help="lewati cek pacing (pacing_report.py)")
    ap.add_argument("--no-pixel", action="store_true",
                    help="lewati ukur piksel caption (hanya estimasi ASS)")
    ap.add_argument("--min-duration", type=float, default=MIN_DURATION)
    ap.add_argument("--loudness-target", type=float, default=TARGET_LUFS)
    ap.add_argument("--loudness-tol", type=float, default=LOUDNESS_TOL)
    args = ap.parse_args(argv)

    MIN_DURATION = args.min_duration
    TARGET_LUFS = args.loudness_target
    LOUDNESS_TOL = args.loudness_tol

    try:
        preset = resolve_preset(args.caption_preset, args.platform)
    except ValueError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2
    if args.caption_preset is not None:
        preset_source = "--caption-preset (eksplisit)"
    elif args.platform != "auto":
        preset_source = f"--platform {args.platform}"
    else:
        preset_source = "default (auto -> cross-post)"

    for tool in ("ffmpeg", "ffprobe"):
        if shutil.which(tool) is None:
            print(f"ERROR: {tool} tidak ditemukan di PATH", file=sys.stderr)
            return 2
    if not os.path.exists(args.video):
        print(f"ERROR: file video tidak ditemukan: {args.video}", file=sys.stderr)
        return 2

    out_dir = args.out_dir or os.path.dirname(os.path.abspath(args.video))
    os.makedirs(out_dir, exist_ok=True)
    stem = os.path.splitext(os.path.basename(args.video))[0]
    report_txt = os.path.join(out_dir, f"{stem}_qa_report.txt")
    report_json = os.path.join(out_dir, f"{stem}_qa_report.json")
    report_md = os.path.join(out_dir, f"{stem}_qa_report.md")
    sheet_png = os.path.join(out_dir, f"{stem}_contact_sheet.png")
    ui_png = os.path.join(out_dir, f"{stem}_contact_sheet_ui.png")

    checks: list[Check] = []
    info, err = probe(args.video)
    if info is None:
        print(f"ERROR: {err}", file=sys.stderr)
        return 2
    container_checks, dur = check_container(info)
    checks.extend(container_checks)
    checks.append(check_black(args.video, dur))
    checks.append(check_freeze(args.video, dur))
    checks.append(check_silence(args.video, dur))
    loud, _ = check_loudness(args.video)
    checks.append(loud)
    checks.extend(check_true_peak_and_clipping(args.video))
    # ASS: parse sekali, pakai ulang di semua cek caption/hook/patuh.
    ass_data, ass_err = (None, None)
    ass_text = ""
    if args.ass:
        checks.append(check_ass(args.ass, preset))
        ass_data, ass_err = _load_ass(args.ass)
        if ass_data is not None:
            ass_text = " ".join(e["text"] for e in ass_data["events"])
    else:
        checks.append(Check("caption_ass", "SKIP",
                            "tidak ada file ASS (--ass tidak diberikan)",
                            "sertakan --ass agar caption dicek; bila klip "
                            "memang tanpa caption, nilai manual di rubrik"))
    # Ukur piksel + keterbacaan (butuh ASS; --no-pixel -> SKIP).
    measurement, px_error = None, None
    if args.ass and not args.no_pixel:
        if ass_data is not None:
            measurement, px_error = measure_caption_pixels(
                args.video, ass_data, preset, dur)
        checks.append(check_caption_pixels(measurement, preset, px_error))
        checks.append(check_readability(ass_data, measurement))
    elif args.ass:
        checks.append(Check("caption_pixels", "SKIP",
                            "dilewati (--no-pixel)",
                            "hapus --no-pixel agar caption diukur di piksel"))
        checks.append(check_readability(ass_data, measurement))
    else:
        checks.append(Check("caption_pixels", "SKIP",
                            "tidak ada file ASS (--ass tidak diberikan)",
                            "sertakan --ass + pastikan caption di-burn ke video"))
        checks.append(Check("caption_readability", "SKIP",
                            "tidak ada file ASS (--ass tidak diberikan)",
                            "sertakan --ass agar keterbacaan dicek"))
    if args.moments:
        checks.append(check_moments(args.moments, dur))
    else:
        checks.append(Check("moments_json", "SKIP",
                            "tidak ada moments.json (--moments tidak diberikan)",
                            "sertakan --moments bila klip berasal dari "
                            "youtube-clipping"))
    ui_sheet_path, ui_sheet_detail = "", ""
    if not args.no_contact_sheet:
        path, detail = make_contact_sheet(args.video, dur, sheet_png)
        if path:
            checks.append(Check("contact_sheet", "PASS",
                                f"tersimpan: {path} ({detail})"))
        else:
            checks.append(Check("contact_sheet", "FAIL",
                                f"contact sheet gagal dibuat: {detail}",
                                "cek ffmpeg bisa ekstrak frame (coba manual: "
                                "ffmpeg -ss 1 -i klip.mp4 -frames:v 1 tes.png)"))
        # Overlay UI di atas contact sheet yang sama.
        ui_path, ui_detail = make_overlay_sheet(args.video, dur, ui_png,
                                                args.platform)
        if ui_path:
            ui_sheet_path, ui_sheet_detail = ui_path, ui_detail
        else:
            ui_sheet_detail = f"overlay sheet gagal: {ui_detail}"
    else:
        sheet_png = ""
        ui_sheet_detail = "overlay dilewati (--no-contact-sheet)"
    overlay_check = check_ui_overlay(measurement, ass_data, args.platform)
    if ui_sheet_detail:
        overlay_check.detail += f"; {ui_sheet_detail}"
    checks.append(overlay_check)
    checks.append(check_hook_auto(args.video, ass_data, args.moments, dur,
                                  measurement))
    if args.no_pacing:
        checks.append(Check("pacing", "SKIP", "dilewati (--no-pacing)",
                            "hapus --no-pacing agar pacing diperiksa"))
    else:
        checks.append(check_pacing(args.video))
    checks.append(check_compliance(dur, args.campaign, args.clip_json,
                                   args.required_text, ass_text))

    n_fail = sum(1 for c in checks if c.status == "FAIL")
    n_warn = sum(1 for c in checks if c.status == "WARN")
    n_skip = sum(1 for c in checks if c.status == "SKIP")
    verdict = "FAIL" if n_fail else ("PASS_WITH_WARNINGS" if n_warn else "PASS")
    score, score_max = _auto_score(checks)

    lines = [f"QA GATE — {os.path.basename(args.video)}",
             f"Verdict: {verdict}  ({len(checks) - n_fail - n_warn - n_skip} PASS, "
             f"{n_warn} WARN, {n_fail} FAIL, {n_skip} SKIP — {len(checks)} cek)",
             f"Skor otomatis: {score:g}/{score_max} (bukan rubrik manual 0-30)",
             f"Preset caption: {preset} ({preset_source}; "
             f"tepi bawah maks y{PRESETS[preset]})",
             f"Platform overlay: {args.platform}"
             + (f"; campaign: {args.campaign}" if args.campaign else ""),
             ""]
    for c in checks:
        lines.append(f"[{c.status}] {c.name}: {c.detail}")
        if c.fix:
            lines.append(f"        Perbaiki: {c.fix}")
    if verdict == "FAIL":
        lines += ["",
                  "KEPUTUSAN: kembali ke edit, JANGAN upload. Perbaiki semua "
                  "item FAIL di atas, render ulang, jalankan qa_check.py lagi."]
    else:
        lines += ["",
                  "KEPUTUSAN: cek otomatis lolos. Lanjut ke rubrik manual "
                  "(SKILL.md §5) + lihat contact sheet sebelum upload — "
                  "cek otomatis TIDAK menilai hook, retention, dan "
                  "orisinalitas."]
    if sheet_png and os.path.exists(sheet_png):
        lines.append(f"Contact sheet: {sheet_png}")
    if ui_sheet_path and os.path.exists(ui_sheet_path):
        lines.append(f"Contact sheet ber-overlay UI: {ui_sheet_path}")
    text = "\n".join(lines) + "\n"
    with open(report_txt, "w", encoding="utf-8") as f:
        f.write(text)
    payload = {"video": os.path.abspath(args.video), "verdict": verdict,
               "caption_preset": preset, "preset_source": preset_source,
               "platform": args.platform,
               "campaign": args.campaign or "",
               "total_checks": len(checks),
               "checks_by_status": {
                   "PASS": len(checks) - n_fail - n_warn - n_skip,
                   "WARN": n_warn, "FAIL": n_fail, "SKIP": n_skip},
               "auto_score": {"score": score, "max": score_max},
               "rubric_manual": {
                   "note": "Diisi manusia (SKILL.md §5) — mesin tidak menilai "
                           "rubrik ini. Ambang: total <18/30 atau ada item 0 "
                           "-> kembali ke edit; >=24 DAN qa_check PASS -> upload.",
                   "items": [{"item": item, "score": None, "alasan": ""}
                             for item in RUBRIC_ITEMS]},
               "contact_sheet": sheet_png if os.path.exists(sheet_png or "") else "",
               "contact_sheet_ui": ui_sheet_path if os.path.exists(ui_sheet_path or "") else "",
               "report_txt": report_txt, "report_md": report_md,
               "checks": [c.as_dict() for c in checks]}
    with open(report_json, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    write_md_report(report_md, args.video, verdict, preset, args.platform,
                    preset_source, args.campaign, checks, score, score_max,
                    sheet_png, ui_sheet_path)
    print(text)
    print(f"Laporan teks: {report_txt}")
    print(f"Laporan JSON: {report_json}")
    print(f"Laporan Markdown: {report_md}")
    return 0 if verdict != "FAIL" else 1


if __name__ == "__main__":
    sys.exit(main())
