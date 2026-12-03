#!/usr/bin/env python3
"""reframe.py — deteksi wajah YuNet + tracking pembicara aktif + layout.

Masalah (UPGRADE-PLAN G4, TERTUTUP-SEBAGIAN): deteksi facecam YuNet
hanya cuplikan kode di layouts.md; tidak ada tracking pembicara
aktif; smoothing hanya prosedur [perlu-verifikasi]; split-bagi-dua
masih [draft]. Skrip ini:

  1. Deteksi wajah dengan YuNet (OpenCV FaceDetectorYN, model
     face_detection_yunet_2023mar.onnx, lisensi MIT).
     PERANGKAP: di cv2 5.1.0 confidence ada di elemen TERAKHIR baris
     hasil (indeks 14) — membaca f[4] memberi koordinat landmark
     (271,6 pada uji Lena), BUKAN skor [teruji].
  2. Tracking pembicara aktif: sampel 1 fps, pilih wajah utama
     (skor tertinggi x luas), haluskan dengan EMA (alpha 0,35) +
     batasi kecepatan pan (maks 200 px/dtk di koordinat sumber)
     supaya crop tidak goyang.
  3. Render layout: vertical-crop (crop mengikuti track yang sudah
     dihaluskan, per segmen 2-3 dtk), v3-split, blur-bg, pip, dan
     split-bagi-dua (dua panel 1080x960 — D8 Opsi 1).
  4. split-bagi-dua otomatis: 2 klaster wajah (kiri/kanan) -> satu
     panel per pembicara; 1 wajah -> panel atas close-up pembicara,
     panel bawah crop konteks/B-roll (aturan satu pembicara di
     layouts.md §3.1). Bila tidak ada wajah -> fallback crop manual
     (--top-crop/--bot-crop) atau error yang jelas.

Model YuNet TIDAK ada di repo (227 KB, unduh sekali):
  curl -L -o face_detection_yunet_2023mar.onnx \\
    https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx
  Letakkan di $YUNET_MODEL atau ~/.cache/clip-agent-skills/.

Status: [teruji] 4 Des 2026 — Lena 512x512: 1 wajah skor 0,909;
  B1 Speed GTA 6 (frame t=5): facecam kiri-bawah x=224 y=663 w=114
  h=156 skor 0,937 (konsisten dengan fallback layouts.md §1.2);
  A3 Robyn Grant t=60-75 & 285-330: 1 wajah tengah skor 0,92-0,95.
  Uji split-bagi-dua klip podcast nyata (A3): lihat
  references/hook-pacing-reframe.md §4 — label [draft] tetap
  menunggu persetujuan reviewer.

Pakai:
  python3 reframe.py --input clip.mp4 --mode v3-split --out v3.mp4
  python3 reframe.py --input clip.mp4 --mode split-bagi-dua \\
      --top-crop 1215:1080:366:0 --bot-crop 1215:1080:0:0 --out s2.mp4
  python3 reframe.py --input clip.mp4 --mode vertical-crop \\
      --track-out track.json --out vcrop.mp4
"""
import argparse
import json
import math
import os
import subprocess
import sys

MODEL_URL = ("https://github.com/opencv/opencv_zoo/raw/main/models/"
             "face_detection_yunet/face_detection_yunet_2023mar.onnx")
EMA_ALPHA = 0.35
MAX_PAN_PX_PER_S = 200.0


def find_model(explicit=None):
    """Cari model YuNet: argumen -> $YUNET_MODEL -> cache -> None."""
    cands = []
    if explicit:
        cands.append(explicit)
    if os.environ.get("YUNET_MODEL"):
        cands.append(os.environ["YUNET_MODEL"])
    cands.append(os.path.expanduser(
        "~/.cache/clip-agent-skills/face_detection_yunet_2023mar.onnx"))
    cands.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                              "models", "face_detection_yunet_2023mar.onnx"))
    for c in cands:
        if c and os.path.exists(c):
            return c
    return None


def load_detector(model_path):
    import cv2
    if not model_path or not os.path.exists(model_path):
        raise FileNotFoundError(
            f"Model YuNet tidak ditemukan: {model_path or '(tidak ada)'}. "
            f"Unduh dulu: curl -L -o face_detection_yunet_2023mar.onnx "
            f"{MODEL_URL}")
    return cv2


def detect_faces(cv2, image, model_path, score_thresh=0.7):
    """[(x, y, w, h, score)] — score = elemen TERAKHIR baris (indeks 14)."""
    h, w = image.shape[:2]
    det = cv2.FaceDetectorYN_create(model_path, "", (w, h),
                                    score_thresh, 0.3, 5000)
    _, faces = det.detect(image)
    out = []
    if faces is None:
        return out
    for row in faces:
        x, y, fw, fh = (float(v) for v in row[:4])
        score = float(row[-1])  # PERANGKAP: indeks 14 di cv2 5.1.0
        out.append({"x": x, "y": y, "w": fw, "h": fh, "score": score})
    return out


def pick_main_face(faces):
    """Wajah utama: skor tertinggi, seri -> luas terbesar."""
    if not faces:
        return None
    return max(faces, key=lambda f: (f["score"], f["w"] * f["h"]))


def pick_facecam(faces, frame_h):
    """Facecam v3: wajah terbesar di paruh bawah frame; bila tidak ada,
    wajah terbesar keseluruhan (fallback)."""
    if not faces:
        return None
    lower = [f for f in faces if f["y"] + f["h"] / 2 > frame_h * 0.4]
    pool = lower if lower else faces
    return max(pool, key=lambda f: f["w"] * f["h"])


def ema_smooth(points, alpha=EMA_ALPHA):
    """Haluskan [(t, x, y)] dengan EMA; None (tidak terdeteksi) membawa
    nilai terakhir ke depan. Mengembalikan [(t, x, y)] yang dihaluskan."""
    out, cur = [], None
    for t, x, y in points:
        if x is None:
            out.append((t, cur[0] if cur else None, cur[1] if cur else None))
            continue
        if cur is None:
            cur = (x, y)
        else:
            cur = (alpha * x + (1 - alpha) * cur[0],
                   alpha * y + (1 - alpha) * cur[1])
        out.append((t, cur[0], cur[1]))
    return out


def limit_pan_speed(points, max_px_per_s=MAX_PAN_PX_PER_S):
    """Batasi kecepatan pan: pergerakan antar sampel tidak boleh
    melebihi max_px_per_s * dt. Mengembalikan [(t, x, y)] yang dibatasi."""
    out, prev = [], None
    for t, x, y in points:
        if x is None or prev is None:
            out.append((t, x, y))
            if x is not None:
                prev = (t, x, y)
            continue
        dt = max(0.001, t - prev[0])
        max_step = max_px_per_s * dt
        dx, dy = x - prev[1], y - prev[2]
        dist = math.hypot(dx, dy)
        if dist > max_step:
            scale = max_step / dist
            x, y = prev[1] + dx * scale, prev[2] + dy * scale
        out.append((t, x, y))
        prev = (t, x, y)
    return out


def face_crop(face, frame_w, frame_h, out_w, out_h, pad=2.2):
    """Crop W:H:X:Y (format 'w:h:x:y') di sekitar wajah, aspek = out.

    Lebar crop = lebar wajah * pad, tinggi mengikuti aspek out;
    dipusatkan di wajah, dijepit ke dalam frame.
    """
    aspect = out_w / out_h
    cw = int(face["w"] * pad)
    ch = int(cw / aspect)
    ch = min(ch, frame_h)
    cw = int(ch * aspect)
    cx = face["x"] + face["w"] / 2
    cy = face["y"] + face["h"] / 2
    x = int(max(0, min(frame_w - cw, cx - cw / 2)))
    y = int(max(0, min(frame_h - ch, cy - ch / 2)))
    return f"{cw}:{ch}:{x}:{y}"


def cluster_speakers(faces_by_time, x_gap=300):
    """Kelompokkan wajah per posisi-x (pembicara kiri vs kanan).

    Mengembalikan list klaster, tiap klaster = {"cx": rata-rata x tengah,
    "faces": [...]}. 1 klaster = 1 pembicara; 2+ = multi-pembicara.
    """
    clusters = []
    for f in faces_by_time:
        cx = f["x"] + f["w"] / 2
        hit = None
        for c in clusters:
            if abs(c["cx"] - cx) < x_gap:
                hit = c
                break
        if hit is None:
            clusters.append({"cx": cx, "faces": [f]})
        else:
            hit["faces"].append(f)
            hit["cx"] = sum(g["x"] + g["w"] / 2 for g in hit["faces"]) / len(hit["faces"])
    return sorted(clusters, key=lambda c: c["cx"])


def sample_track(video_path, model_path, sample_fps=1.0):
    """Track wajah utama per sampel: [(t, x, y, w, h, score) | None]."""
    import cv2
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise RuntimeError(f"tidak bisa membuka video: {video_path}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    step = max(1, int(round(fps / sample_fps)))
    track, idx = [], 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        if idx % step == 0:
            t = idx / fps
            faces = detect_faces(cv2, frame, model_path)
            main = pick_main_face(faces)
            track.append({"t": round(t, 3),
                          "face": main,
                          "all": faces})
        idx += 1
    cap.release()
    return track


def ffprobe_info(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height,r_frame_rate",
         "-show_entries", "format=duration", "-of", "json", path],
        capture_output=True, text=True, check=True)
    info = json.loads(out.stdout)
    s = info["streams"][0]
    num, den = s["r_frame_rate"].split("/")
    return {"w": int(s["width"]), "h": int(s["height"]),
            "fps": float(num) / float(den),
            "duration": float(info["format"]["duration"])}


def v3_filter(face_crop_str):
    return ("[0:v]split[g][f];[g]split[gb][gf];"
            "[gb]scale=1080:1240:force_original_aspect_ratio=increase,"
            "crop=1080:1240,gblur=sigma=30[bg];"
            "[gf]scale=1080:607[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2[game];"
            f"[f]crop={face_crop_str},scale=1080:680[face];"
            "[game][face]vstack,format=yuv420p[v]")


def blur_bg_filter():
    return ("[0:v]split[bg][fg];"
            "[bg]scale=1080:1920:force_original_aspect_ratio=increase,"
            "crop=1080:1920,gblur=sigma=40[bg2];"
            "[fg]scale=1080:607[fg2];"
            "[bg2][fg2]overlay=(W-w)/2:(H-h)/2,format=yuv420p[v]")


def pip_filter(face_crop_str):
    return ("[0:v]split[g][f];"
            "[g]scale=1080:1920:force_original_aspect_ratio=increase,"
            "crop=1080:1920[game];"
            f"[f]crop={face_crop_str},scale=480:270[face];"
            "[game][face]overlay=W-w-40:H-h-40,format=yuv420p[v]")


def split_bagi_dua_filter(top_crop_str, bot_crop_str):
    return ("[0:v]split[a][b];"
            f"[a]crop={top_crop_str},scale=1080:960[top];"
            f"[b]crop={bot_crop_str},scale=1080:960[bot];"
            "[top][bot]vstack,drawbox=x=0:y=958:w=1080:h=4:"
            "color=black@0.5:t=fill,format=yuv420p[v]")


def render_single_filter(input_path, filt, out_path):
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", input_path,
         "-filter_complex", filt, "-map", "[v]", "-map", "0:a",
         "-c:v", "libx264", "-preset", "fast", "-pix_fmt", "yuv420p",
         "-c:a", "aac", out_path], check=True)
    return out_path


def render_vertical_crop_tracked(input_path, track, info, out_path,
                                 seg_len=2.5):
    """Vertical-crop mengikuti track yang sudah dihaluskan.

    Klip dipotong per segmen `seg_len` dtk; tiap segmen memakai crop-x
    dari median posisi wajah terhalus di segmen itu (prosedur
    layouts.md §2.1 — tanpa ini, x lompat-lompat dan video bergetar).
    Segmen dirangkai concat (hard cut di batas segmen).
    """
    duration, frame_w, frame_h = info["duration"], info["w"], info["h"]
    crop_w, crop_h = 608, 1080
    points = [(p["t"], p["face"]["x"] + p["face"]["w"] / 2
               if p["face"] else None,
               p["face"]["y"] + p["face"]["h"] / 2 if p["face"] else None)
              for p in track]
    smooth = limit_pan_speed(ema_smooth(points))
    segments, t = [], 0.0
    while t < duration - 0.05:
        e = min(duration, t + seg_len)
        xs = [x for tt, x, _ in smooth if x is not None and t <= tt < e]
        cx = sorted(xs)[len(xs) // 2] if xs else frame_w / 2
        x = int(max(0, min(frame_w - crop_w, cx - crop_w / 2)))
        segments.append((round(t, 3), round(e, 3), x))
        t = e
    n = len(segments)
    parts = [f"[0:v]split={n}" + "".join(f"[sv{i}]" for i in range(n)),
             f"[0:a]asplit={n}" + "".join(f"[sa{i}]" for i in range(n))]
    for i, (s, e, x) in enumerate(segments):
        parts.append(
            f"[sv{i}]trim=start={s}:end={e},setpts=PTS-STARTPTS,"
            f"crop={crop_w}:{crop_h}:{x}:0,scale=1080:1920,"
            f"format=yuv420p[v{i}];"
            f"[sa{i}]atrim=start={s}:end={e},asetpts=PTS-STARTPTS[a{i}]")
    joins = "".join(f"[v{i}][a{i}]" for i in range(n))
    filt = ";".join(parts) + f";{joins}concat=n={n}:v=1:a=1[v][a]"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", input_path,
         "-filter_complex", filt, "-map", "[v]", "-map", "[a]",
         "-c:v", "libx264", "-preset", "fast", "-pix_fmt", "yuv420p",
         "-c:a", "aac", out_path], check=True)
    return out_path, segments


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", required=True)
    ap.add_argument("--mode", required=True,
                    choices=["vertical-crop", "v3-split", "blur-bg", "pip",
                             "split-bagi-dua"])
    ap.add_argument("--model", default=None, help="Path model YuNet .onnx")
    ap.add_argument("--face-crop", default=None,
                    help="Crop facecam manual W:H:X:Y (v3-split/pip)")
    ap.add_argument("--crop-x", type=int, default=None,
                    help="Crop-x manual (vertical-crop tanpa tracking)")
    ap.add_argument("--top-crop", default=None, help="Crop panel atas W:H:X:Y")
    ap.add_argument("--bot-crop", default=None, help="Crop panel bawah W:H:X:Y")
    ap.add_argument("--sample-fps", type=float, default=1.0)
    ap.add_argument("--track-out", default=None, help="JSON track wajah")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    info = ffprobe_info(args.input)
    model = find_model(args.model)
    track = None
    if args.mode in ("vertical-crop", "v3-split", "pip", "split-bagi-dua"):
        need_detect = ((args.mode == "vertical-crop" and args.crop_x is None) or
                       (args.mode in ("v3-split", "pip") and not args.face_crop) or
                       (args.mode == "split-bagi-dua" and
                        not (args.top_crop and args.bot_crop)))
        if need_detect:
            if not model:
                print("GAGAL: mode ini butuh deteksi wajah tapi model YuNet "
                      "tidak ditemukan. " + (f"Unduh: curl -L -o "
                      "face_detection_yunet_2023mar.onnx " + MODEL_URL),
                      file=sys.stderr)
                return 2
            import cv2
            track = sample_track(args.input, model, args.sample_fps)
            if args.track_out:
                with open(args.track_out, "w", encoding="utf-8") as f:
                    json.dump({"model": model, "track": track,
                               "info": info}, f, ensure_ascii=False, indent=2,
                              default=str)
            print(f"track: {len(track)} sampel, "
                  f"{sum(1 for p in track if p['face'])} berwajah",
                  file=sys.stderr)

    if args.mode == "blur-bg":
        render_single_filter(args.input, blur_bg_filter(), args.out)
    elif args.mode == "v3-split":
        if args.face_crop:
            fc = args.face_crop
        else:
            faces = [p["face"] for p in track if p["face"]]
            # Facecam = posisi median wajah di paruh bawah (statis).
            lower = [f for f in faces
                     if f["y"] + f["h"] / 2 > info["h"] * 0.4]
            pool = lower if lower else faces
            if not pool:
                print("GAGAL: tidak ada wajah terdeteksi — pakai "
                      "--face-crop manual (lihat layouts.md §1.2)",
                      file=sys.stderr)
                return 2
            med = sorted(pool, key=lambda f: f["x"])[len(pool) // 2]
            fc = face_crop(med, info["w"], info["h"], 858, 540)
            print(f"facecam terdeteksi: {med} -> crop {fc}", file=sys.stderr)
        render_single_filter(args.input, v3_filter(fc), args.out)
    elif args.mode == "pip":
        if args.face_crop:
            fc = args.face_crop
        else:
            faces = [p["face"] for p in track if p["face"]]
            if not faces:
                print("GAGAL: tidak ada wajah terdeteksi — pakai "
                      "--face-crop manual", file=sys.stderr)
                return 2
            med = sorted(faces, key=lambda f: f["x"])[len(faces) // 2]
            fc = face_crop(med, info["w"], info["h"], 858, 540)
        render_single_filter(args.input, pip_filter(fc), args.out)
    elif args.mode == "split-bagi-dua":
        if args.top_crop and args.bot_crop:
            top, bot = args.top_crop, args.bot_crop
        else:
            all_faces = [f for p in track for f in p["all"]]
            clusters = cluster_speakers(all_faces)
            if len(clusters) >= 2:
                top_f = max(clusters[0]["faces"],
                            key=lambda f: f["score"])
                bot_f = max(clusters[1]["faces"],
                            key=lambda f: f["score"])
                top = face_crop(top_f, info["w"], info["h"], 1080, 960)
                bot = face_crop(bot_f, info["w"], info["h"], 1080, 960)
                print(f"split-bagi-dua: 2 pembicara "
                      f"(cx {clusters[0]['cx']:.0f} / {clusters[1]['cx']:.0f})",
                      file=sys.stderr)
            elif len(clusters) == 1:
                f1 = max(clusters[0]["faces"], key=lambda f: f["score"])
                top = face_crop(f1, info["w"], info["h"], 1080, 960)
                # Panel bawah: crop konteks — geser horizontal dari wajah
                # (B-roll / tangan / objek), aspek sama.
                cx = f1["x"] + f1["w"] / 2
                bw, bh = 1215, 1080
                bx = int(max(0, min(info["w"] - bw,
                                    cx + 500 - bw / 2)))
                if abs(bx + bw / 2 - cx) < 200:  # terlalu dekat: geser kiri
                    bx = int(max(0, cx - 500 - bw / 2))
                bot = f"{bw}:{bh}:{bx}:0"
                print(f"split-bagi-dua: 1 pembicara (cx {cx:.0f}) — "
                      f"atas close-up, bawah crop konteks {bot}",
                      file=sys.stderr)
            else:
                print("GAGAL: tidak ada wajah — pakai --top-crop/--bot-crop "
                      "manual", file=sys.stderr)
                return 2
        render_single_filter(args.input,
                             split_bagi_dua_filter(top, bot), args.out)
    elif args.mode == "vertical-crop":
        if args.crop_x is not None:
            filt = (f"[0:v]crop=608:1080:{args.crop_x}:0,scale=1080:1920,"
                    "format=yuv420p[v]")
            render_single_filter(args.input, filt, args.out)
        else:
            _, segments = render_vertical_crop_tracked(
                args.input, track, info, args.out)
            print(f"vertical-crop tracked: {len(segments)} segmen",
                  file=sys.stderr)
    print(f"OK: {args.out} (mode={args.mode})", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
