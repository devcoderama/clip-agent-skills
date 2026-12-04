#!/usr/bin/env python3
"""upload_package.py — hasilkan upload_package/ per klip.

Isi paket (lihat references/upload-package.md):
  video.mp4, cover.jpg (frame terbaik — dipilih otomatis dari frame
  ekspresi/aksi puncak, bukan frame datar), metadata.json per
  platform (judul, caption, hashtag), checklist.md, dan opsional
  loop.mp4 (varian loop ending).

Ditulis sebagai fungsi bersih + CLI kecil supaya clipkit.py (Wave C,
orkestrator) bisa mengimpornya: build_package(...) mengembalikan
dict ringkasan; pick_cover_frame(...) dan build_metadata(...)
bisa dipakai terpisah.

Status: [teruji] 4 Des 2026 — video sintetis 12 dtk: paket lengkap
  (video + cover 1080x1920 + metadata.json valid + checklist),
  cover terpilih bukan frame datar (std luma >10, varians Laplacian
  tertinggi di antara kandidat). Uji klip nyata: lihat
  references/upload-package.md (dicatat koordinator di TESTING.md).

Pakai:
  python3 upload_package.py --video clip_final.mp4 \\
      --moments moments.json --moment-index 0 \\
      --out-dir upload_package/speed-gta6-01 \\
      [--words words.json] [--title "..."] [--hashtags "#a,#b"] \\
      [--platforms youtube,tiktok,instagram] [--loop loop.mp4]
"""
import argparse
import json
import os
import shutil
import subprocess
import sys

import cv2
import numpy as np

DEFAULT_SCHEDULE = "19:00"
CHECKLIST_ITEMS = [
    "qa_check.py PASS + contact sheet diperiksa.",
    "Hook terlihat di detik 0-3; teks hook terbaca tanpa suara.",
    "Caption tidak menutup wajah/mulut; tidak ketutup UI platform.",
    "Judul/caption/hashtag sesuai isi (tidak menyesatkan).",
    "YouTube Studio: channel target benar (nama + ID dicek).",
    'Instagram: "Share to Facebook" MATI per Reel.',
    "Jadwal posting tercatat (07:00 / 19:00 WIB atau eksperimen).",
    "Setelah terbit: verifikasi di halaman publik (video muter "
    "normal, judul + deskripsi + hashtag tampil).",
]


def ffprobe_info(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "stream=width,height", "-show_entries", "format=duration",
         "-of", "json", path], capture_output=True, text=True, check=True)
    info = json.loads(out.stdout)
    s = info["streams"][0]
    return {"width": int(s["width"]), "height": int(s["height"]),
            "duration": float(info["format"]["duration"])}


def frame_sharpness(gray):
    """Varians Laplacian — ketajaman frame (tinggi = tajam)."""
    return float(cv2.Laplacian(gray, cv2.CV_64F).var())


def frame_is_flat(gray, min_std=10.0, min_mean=20.0):
    """Frame datar/hitam: std luma rendah atau mean sangat gelap."""
    return float(gray.std()) < min_std or float(gray.mean()) < min_mean


def candidate_times(duration, emphasis_times):
    """Kandidat detik cover: momen penekanan + 25/50/75% durasi."""
    cands = sorted(set([round(t, 2) for t in emphasis_times] +
                       [round(duration * f, 2) for f in (0.25, 0.5, 0.75)]))
    return [t for t in cands if 0 <= t < duration]


def pick_cover_frame(video_path, times, out_path, model_path=None):
    """Pilih frame terbaik dari kandidat detik `times`.

    Skor = ketajaman (varians Laplacian) + bonus 500 bila ada wajah
    (YuNet, bila model tersedia). Frame datar/hitam ditolak.
    Mengembalikan (detik_terpilih, skor, info_frame) atau None bila
    semua kandidat datar (fallback: tengah durasi, tanpa bonus).
    """
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise RuntimeError(f"tidak bisa membuka video: {video_path}")
    det = None
    if model_path and os.path.exists(model_path):
        h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        det = cv2.FaceDetectorYN_create(model_path, "", (w, h), 0.7, 0.3, 5000)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    best = None
    for t in times:
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(t * fps))
        ok, frame = cap.read()
        if not ok or frame is None:
            continue
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        if frame_is_flat(gray):
            continue
        score = frame_sharpness(gray)
        n_faces = 0
        if det is not None:
            _, faces = det.detect(frame)
            n_faces = 0 if faces is None else len(faces)
            score += 500.0 * n_faces
        if best is None or score > best[1]:
            best = (t, score, frame.copy(), n_faces)
    cap.release()
    if best is None:
        return None
    t, score, frame, n_faces = best
    cv2.imwrite(out_path, frame)
    return {"time": t, "score": round(score, 1), "faces": n_faces,
            "path": out_path}


def build_metadata(clip_id, moment, duration, platforms, title=None,
                   hashtags=None, schedule=DEFAULT_SCHEDULE,
                   description=None):
    """metadata.json per platform (lihat references/upload-package.md §3)."""
    title = title or moment.get("hook") or moment.get("alasan") or clip_id
    title = str(title)[:100]  # batas judul YouTube 100 karakter
    hashtags = hashtags or []
    desc = description or title
    meta = {"clip_id": clip_id, "video": "video.mp4", "cover": "cover.jpg",
            "duration_sec": round(duration, 2), "platforms": {}}
    if "youtube" in platforms:
        meta["platforms"]["youtube"] = {
            "title": title, "description": desc,
            "hashtags": hashtags, "playlist": None,
            "schedule_wib": schedule}
    if "tiktok" in platforms:
        meta["platforms"]["tiktok"] = {
            "caption": desc, "hashtags": hashtags,
            "schedule_wib": schedule}
    if "instagram" in platforms:
        meta["platforms"]["instagram"] = {
            "caption": desc, "hashtags": hashtags,
            "share_to_facebook": False, "schedule_wib": schedule}
    return meta


def build_checklist():
    return "# Checklist sebelum posting\n\n" + "\n".join(
        f"- [ ] {item}" for item in CHECKLIST_ITEMS) + "\n"


def build_package(video_path, out_dir, clip_id, moment, duration,
                  platforms=("youtube", "tiktok", "instagram"),
                  emphasis_times=(), title=None, hashtags=None,
                  schedule=DEFAULT_SCHEDULE, description=None,
                  model_path=None, loop_video=None):
    """Bangun upload_package/<clip_id>/; kembalikan dict ringkasan."""
    os.makedirs(out_dir, exist_ok=True)
    video_out = os.path.join(out_dir, "video.mp4")
    shutil.copyfile(video_path, video_out)
    cover_out = os.path.join(out_dir, "cover.jpg")
    times = candidate_times(duration, emphasis_times)
    cover = pick_cover_frame(video_path, times, cover_out, model_path)
    if cover is None:  # semua kandidat datar — pakai tengah, tanpa skor
        mid = round(duration / 2, 2)
        cover = pick_cover_frame(video_path, [mid], cover_out, None)
        if cover is None:
            raise RuntimeError("gagal mengekstrak cover: tidak ada frame "
                               "terbaca dari video")
        cover["note"] = "fallback: semua kandidat awal datar"
    meta = build_metadata(clip_id, moment, duration, platforms, title,
                          hashtags, schedule, description)
    meta_path = os.path.join(out_dir, "metadata.json")
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    checklist_path = os.path.join(out_dir, "checklist.md")
    with open(checklist_path, "w", encoding="utf-8") as f:
        f.write(build_checklist())
    files = ["video.mp4", "cover.jpg", "metadata.json", "checklist.md"]
    if loop_video and os.path.exists(loop_video):
        shutil.copyfile(loop_video, os.path.join(out_dir, "loop.mp4"))
        files.append("loop.mp4")
    return {"out_dir": out_dir, "clip_id": clip_id, "files": files,
            "cover": cover, "platforms": list(platforms),
            "metadata": meta_path}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--video", required=True)
    ap.add_argument("--moments", required=True)
    ap.add_argument("--moment-index", type=int, default=0)
    ap.add_argument("--clip-id", default=None)
    ap.add_argument("--words", default=None,
                    help="words.json (momen penekanan -> kandidat cover)")
    ap.add_argument("--emphasis", default=None,
                    help="Detik penekanan, dipisah koma (alternatif --words)")
    ap.add_argument("--title", default=None)
    ap.add_argument("--description", default=None)
    ap.add_argument("--hashtags", default=None,
                    help="Hashtag dipisah koma, mis. '#a,#b'")
    ap.add_argument("--platforms", default="youtube,tiktok,instagram")
    ap.add_argument("--schedule", default=DEFAULT_SCHEDULE)
    ap.add_argument("--model", default=None, help="Model YuNet .onnx")
    ap.add_argument("--loop", default=None, help="Video varian loop ending")
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()

    with open(args.moments, encoding="utf-8") as f:
        moment = json.load(f)["moments"][args.moment_index]
    info = ffprobe_info(args.video)
    emphasis = []
    if args.emphasis:
        emphasis = [float(x) for x in args.emphasis.split(",") if x.strip()]
    elif args.words:
        with open(args.words, encoding="utf-8") as f:
            wdata = json.load(f)
        words = [w for s in wdata.get("segments", [])
                 for w in s.get("words", [])]
        emphasis = [(w["start"] + w["end"]) / 2 for w in words[::4]]
    hashtags = ([h.strip() for h in args.hashtags.split(",") if h.strip()]
                if args.hashtags else [])
    platforms = [p.strip() for p in args.platforms.split(",") if p.strip()]
    clip_id = args.clip_id or os.path.splitext(
        os.path.basename(args.video))[0]
    summary = build_package(
        args.video, args.out_dir, clip_id, moment, info["duration"],
        platforms, emphasis, args.title, hashtags, args.schedule,
        args.description, args.model, args.loop)
    print(f"OK: {args.out_dir} — {summary['files']}; "
          f"cover t={summary['cover']['time']} dtk "
          f"(skor {summary['cover']['score']}, "
          f"{summary['cover']['faces']} wajah)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
