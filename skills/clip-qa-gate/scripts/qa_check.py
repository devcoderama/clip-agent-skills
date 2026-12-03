#!/usr/bin/env python3
"""qa_check.py — Gerbang QA otomatis sebelum upload klip short-form.

Memeriksa SATU file video hasil render + (opsional) file caption ASS dan
moments.json, lalu menulis laporan PASS/FAIL (teks + JSON) dan contact sheet
(frame detik 0, 1, 3, tengah, akhir) di folder yang sama dengan video.

Cek otomatis [teruji — ffmpeg 8.1.2, 4 Des 2026]:
  durasi, resolusi 1080x1920, codec H.264 + yuv420p, fps, audio AAC,
  blackdetect, freezedetect, silencedetect, loudness (ebur128),
  true peak + clipping (loudnorm stats / volumedetect),
  caption di dalam safe zone (estimasi dari file ASS — BUKAN pengukuran
  piksel; lihat fungsi check_ass()),
  struktur moments.json (bila diberikan).

Frame hook "terbaca tanpa suara" TIDAK bisa dicek otomatis — dinilai manual
lewat contact sheet + rubrik di skills/clip-qa-gate/SKILL.md.

Dependensi: Python 3.10+ (stdlib saja) + ffmpeg/ffprobe di PATH.
TANPA PIL/numpy — contact sheet digabung dengan filter `tile` ffmpeg.

Penggunaan:
  python3 qa_check.py klip.mp4 [--ass caption.ass] [--moments moments.json]
      [--caption-preset cross-post|shorts-only] [--out-dir DIR]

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
LINE_SPACING = 1.2  # pengali tinggi baris vs FontSize (estimasi libass) [dari-repo]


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


def check_ass(ass_path, preset):
    """Cek caption ASS terhadap preset safe zone.

    CARA JUJUR (baca ini): script TIDAK mengukur piksel teks di frame.
    Yang dicek adalah ESTIMASI dari file ASS [dari-repo]:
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
    Bila ada override posisi, estimasi bisa salah — kepastian hanya dari
    cek frame (contact sheet + tonton di HP). Override \\pos/\\move pada
    Dialogue membuat cek ini SKIP baris tersebut dengan alasan jelas.
    """
    if not os.path.exists(ass_path):
        return Check("caption_ass", "FAIL", f"file ASS tidak ditemukan: {ass_path}",
                     "hasilkan caption ASS dulu (make_ass.py) atau hapus "
                     "flag --ass bila klip memang tanpa caption")
    try:
        with open(ass_path, encoding="utf-8-sig") as f:
            text = f.read()
    except (OSError, UnicodeDecodeError) as e:
        return Check("caption_ass", "FAIL", f"file ASS tidak bisa dibaca: {e}",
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
        return Check("caption_ass", "FAIL",
                     f"PlayResX/Y = {prx}/{pry} (harus 1080/1920 eksplisit)",
                     "hasilkan ulang ASS dengan PlayResX=1080, PlayResY=1920 "
                     "— tanpa ini FontSize bukan piksel nyata (quirk libass)")
    # Style: petakan nama -> (FontSize, MarginV, Alignment).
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
        return Check("caption_ass", "FAIL",
                     "tidak ada Style yang bisa diparse di file ASS",
                     "periksa bagian [V4+ Styles] — butuh Format + Style "
                     "dengan FontSize dan MarginV")
    # Events: Dialogue -> (style, jumlah baris, ada override posisi?).
    fmt_e = None
    worst_bottom, worst_lines, n_events, n_pos_override = 0, 0, 0, 0
    n_top, worst_top_bottom = 0, 0
    for line in sec.get("Events", []):
        if line.lower().startswith("format:"):
            fmt_e = [c.strip() for c in line.split(":", 1)[1].split(",")]
        elif line.lower().startswith("dialogue:") and fmt_e:
            body = line.split(":", 1)[1]
            # Text adalah kolom terakhir — gabung sisanya (teks bisa berisi koma).
            parts = body.split(",", len(fmt_e) - 1)
            if len(parts) < len(fmt_e):
                continue
            d = dict(zip(fmt_e, [p.strip() for p in parts]))
            n_events += 1
            txt = d.get("Text", "")
            if re.search(r"\\(pos|move|org)\s*\(", txt):
                n_pos_override += 1
                continue
            style_name = d.get("Style", "Default")
            fs, mv, al = styles.get(style_name, next(iter(styles.values())))
            clean = re.sub(r"\{[^}]*\}", "", txt)
            n_lines = clean.count("\\N") + clean.count("\\n") + 1
            block_h = n_lines * fs * 1.2
            if al in (7, 8, 9):
                # Rata atas (mis. teks hook): tepi bawah = MarginV + tinggi blok.
                # Tidak dihitung ke batas preset caption (rata bawah).
                n_top += 1
                worst_top_bottom = max(worst_top_bottom, mv + block_h)
            elif al in (4, 5, 6):
                # Rata tengah: blok berpusat di tengah frame.
                worst_bottom = max(worst_bottom, pry / 2 + block_h / 2)
            else:
                # Rata bawah (1/2/3, default): tepi bawah = PlayResY - MarginV.
                worst_bottom = max(worst_bottom, pry - mv)
            worst_lines = max(worst_lines, n_lines)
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
                 "piksel; kepastian dari cek frame", fix)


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


def make_contact_sheet(video, dur, out_png):
    """Ekstrak frame detik 0, 1, 3, tengah, akhir lalu gabung tile 5x1.

    Frame hook (0/1/3 dtk) ada di sheet ini — nilai manual apakah hook
    terbaca tanpa suara (rubrik SKILL.md), jangan andalkan cek otomatis.
    """
    vdur = probe_video_duration(video)
    base = min(dur, vdur) if vdur > 0 else dur
    times = sorted({0.0, 1.0, 3.0, base / 2, max(base - 0.15, 0.0)})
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


def main(argv=None):
    global MIN_DURATION, TARGET_LUFS, LOUDNESS_TOL
    ap = argparse.ArgumentParser(
        description="Gerbang QA otomatis sebelum upload klip short-form.")
    ap.add_argument("video", help="file video hasil render (mp4)")
    ap.add_argument("--ass", default=None, help="file caption ASS")
    ap.add_argument("--moments", default=None, help="file moments.json")
    ap.add_argument("--caption-preset", choices=list(PRESETS),
                    default="cross-post",
                    help="preset safe zone caption (default: cross-post)")
    ap.add_argument("--out-dir", default=None,
                    help="folder laporan (default: folder video)")
    ap.add_argument("--no-contact-sheet", action="store_true")
    ap.add_argument("--min-duration", type=float, default=MIN_DURATION)
    ap.add_argument("--loudness-target", type=float, default=TARGET_LUFS)
    ap.add_argument("--loudness-tol", type=float, default=LOUDNESS_TOL)
    args = ap.parse_args(argv)

    MIN_DURATION = args.min_duration
    TARGET_LUFS = args.loudness_target
    LOUDNESS_TOL = args.loudness_tol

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
    sheet_png = os.path.join(out_dir, f"{stem}_contact_sheet.png")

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
    if args.ass:
        checks.append(check_ass(args.ass, args.caption_preset))
    else:
        checks.append(Check("caption_ass", "SKIP",
                            "tidak ada file ASS (--ass tidak diberikan)",
                            "sertakan --ass agar caption dicek; bila klip "
                            "memang tanpa caption, nilai manual di rubrik"))
    if args.moments:
        checks.append(check_moments(args.moments, dur))
    else:
        checks.append(Check("moments_json", "SKIP",
                            "tidak ada moments.json (--moments tidak diberikan)",
                            "sertakan --moments bila klip berasal dari "
                            "youtube-clipping"))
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
    else:
        sheet_png = ""

    n_fail = sum(1 for c in checks if c.status == "FAIL")
    n_warn = sum(1 for c in checks if c.status == "WARN")
    verdict = "FAIL" if n_fail else ("PASS_WITH_WARNINGS" if n_warn else "PASS")

    lines = [f"QA GATE — {os.path.basename(args.video)}",
             f"Verdict: {verdict}  ({len(checks) - n_fail - n_warn} PASS, "
             f"{n_warn} WARN, {n_fail} FAIL)",
             f"Preset caption: {args.caption_preset} "
             f"(tepi bawah maks y{PRESETS[args.caption_preset]})",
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
    text = "\n".join(lines) + "\n"
    with open(report_txt, "w", encoding="utf-8") as f:
        f.write(text)
    payload = {"video": os.path.abspath(args.video), "verdict": verdict,
               "caption_preset": args.caption_preset,
               "contact_sheet": sheet_png if os.path.exists(sheet_png or "") else "",
               "report_txt": report_txt,
               "checks": [c.as_dict() for c in checks]}
    with open(report_json, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    print(text)
    print(f"Laporan teks: {report_txt}")
    print(f"Laporan JSON: {report_json}")
    return 0 if verdict != "FAIL" else 1


if __name__ == "__main__":
    sys.exit(main())
