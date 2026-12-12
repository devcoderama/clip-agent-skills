#!/usr/bin/env python3
"""reframe.py — YuNet face detection + active-speaker tracking + layouts.

Problem (UPGRADE-PLAN G4, PARTIALLY-CLOSED): YuNet facecam detection
was only a code snippet in layouts.md; no active-speaker tracking;
smoothing was only a [perlu-verifikasi] procedure; split-bagi-dua
still [draft]. This script:

  1. Detects faces with YuNet (OpenCV FaceDetectorYN, model
     face_detection_yunet_2023mar.onnx, MIT license).
     TRAP: in cv2 5.1.0 confidence is the LAST element of the result
     row (index 14) — reading f[4] gives a landmark coordinate
     (271.6 in the Lena test), NOT the score [teruji].
  2. Active-speaker tracking: sample 1 fps, pick the main face
     (highest score x area), smooth with EMA (alpha 0.35) +
     limit pan speed (max 200 px/s in source coordinates)
     so the crop does not jitter.
  3. Renders layouts: vertical-crop (crop follows the smoothed
     track, per 2-3 s segment), v3-split, blur-bg, pip, and
     split-bagi-dua (two 1080x960 panels — D8 Option 1).
  4. Automatic split-bagi-dua: 2 face clusters (left/right) -> one
     panel per speaker; 1 face -> top panel speaker close-up,
     bottom panel context/B-roll crop (one-speaker rule in
     layouts.md §3.1). No faces -> manual-crop fallback
     (--top-crop/--bot-crop) or a clear error.

The YuNet model is NOT in the repo (227 KB, download once):
  curl -L -o face_detection_yunet_2023mar.onnx \\
    https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx
  Put it at $YUNET_MODEL or ~/.cache/clip-agent-skills/.

Status: [teruji] 4 Dec 2026 — Lena 512x512: 1 face, score 0.909;
  B1 Speed GTA 6 (frame t=5): bottom-left facecam x=224 y=663 w=114
  h=156 score 0.937 (consistent with the layouts.md §1.2 fallback);
  A3 Robyn Grant t=60-75 & 285-330: 1 center face, score 0.92-0.95.
  Real podcast-clip split-bagi-dua test (A3): see
  references/hook-pacing-reframe.md §4 — the [draft] label still
  awaits reviewer approval.

Usage:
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
    """Find the YuNet model: argument -> $YUNET_MODEL -> cache -> None."""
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
            f"YuNet model not found: {model_path or '(none)'}. "
            f"Download first: curl -L -o face_detection_yunet_2023mar.onnx "
            f"{MODEL_URL}")
    return cv2


def detect_faces(cv2, image, model_path, score_thresh=0.7):
    """[(x, y, w, h, score)] — score = LAST row element (index 14)."""
    h, w = image.shape[:2]
    det = cv2.FaceDetectorYN_create(model_path, "", (w, h),
                                    score_thresh, 0.3, 5000)
    _, faces = det.detect(image)
    out = []
    if faces is None:
        return out
    for row in faces:
        x, y, fw, fh = (float(v) for v in row[:4])
        score = float(row[-1])  # TRAP: index 14 in cv2 5.1.0
        out.append({"x": x, "y": y, "w": fw, "h": fh, "score": score})
    return out


def pick_main_face(faces):
    """Main face: highest score, tie -> largest area."""
    if not faces:
        return None
    return max(faces, key=lambda f: (f["score"], f["w"] * f["h"]))


def pick_facecam(faces, frame_h):
    """v3 facecam: largest face in the lower frame half; if none,
    the largest face overall (fallback)."""
    if not faces:
        return None
    lower = [f for f in faces if f["y"] + f["h"] / 2 > frame_h * 0.4]
    pool = lower if lower else faces
    return max(pool, key=lambda f: f["w"] * f["h"])


def ema_smooth(points, alpha=EMA_ALPHA):
    """Smooth [(t, x, y)] with EMA; None (not detected) carries the
    last value forward. Returns the smoothed [(t, x, y)]."""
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
    """Limit pan speed: movement between samples must not
    exceed max_px_per_s * dt. Returns the limited [(t, x, y)]."""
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
    """Crop W:H:X:Y ('w:h:x:y' format) around the face, aspect = out.

    Crop width = face width * pad, height follows the out aspect;
    centered on the face, clamped inside the frame.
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
    """Group faces by x position (left vs right speaker).

    Returns a cluster list, each cluster = {"cx": mean center x,
    "faces": [...]}. 1 cluster = 1 speaker; 2+ = multi-speaker.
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
    """Main-face track per sample: [(t, x, y, w, h, score) | None]."""
    import cv2
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise RuntimeError(f"cannot open video: {video_path}")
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
    """Vertical-crop following the smoothed track.

    The clip is cut into `seg_len` s segments; each uses the crop-x
    from the median smoothed face position in that segment (procedure
    layouts.md §2.1 — without this, x jumps around and video jitters).
    Segments are concat-joined (hard cut at segment boundaries).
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
    ap.add_argument("--model", default=None, help="YuNet .onnx model path")
    ap.add_argument("--face-crop", default=None,
                    help="Manual facecam crop W:H:X:Y (v3-split/pip)")
    ap.add_argument("--crop-x", type=int, default=None,
                    help="Manual crop-x (vertical-crop without tracking)")
    ap.add_argument("--top-crop", default=None, help="Top panel crop W:H:X:Y")
    ap.add_argument("--bot-crop", default=None, help="Bottom panel crop W:H:X:Y")
    ap.add_argument("--sample-fps", type=float, default=1.0)
    ap.add_argument("--track-out", default=None, help="Face track JSON")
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
                print("FAILED: this mode needs face detection but the YuNet model "
                      "was not found. " + (f"Download: curl -L -o "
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
            print(f"track: {len(track)} samples, "
                  f"{sum(1 for p in track if p['face'])} with faces",
                  file=sys.stderr)

    if args.mode == "blur-bg":
        render_single_filter(args.input, blur_bg_filter(), args.out)
    elif args.mode == "v3-split":
        if args.face_crop:
            fc = args.face_crop
        else:
            faces = [p["face"] for p in track if p["face"]]
            # Facecam = median face position in the lower half (static).
            lower = [f for f in faces
                     if f["y"] + f["h"] / 2 > info["h"] * 0.4]
            pool = lower if lower else faces
            if not pool:
                print("FAILED: no face detected — use a manual "
                      "--face-crop (see layouts.md §1.2)",
                      file=sys.stderr)
                return 2
            med = sorted(pool, key=lambda f: f["x"])[len(pool) // 2]
            fc = face_crop(med, info["w"], info["h"], 858, 540)
            print(f"facecam detected: {med} -> crop {fc}", file=sys.stderr)
        render_single_filter(args.input, v3_filter(fc), args.out)
    elif args.mode == "pip":
        if args.face_crop:
            fc = args.face_crop
        else:
            faces = [p["face"] for p in track if p["face"]]
            if not faces:
                print("FAILED: no face detected — use a manual "
                      "--face-crop", file=sys.stderr)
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
                print(f"split-bagi-dua: 2 speakers "
                      f"(cx {clusters[0]['cx']:.0f} / {clusters[1]['cx']:.0f})",
                      file=sys.stderr)
            elif len(clusters) == 1:
                f1 = max(clusters[0]["faces"], key=lambda f: f["score"])
                top = face_crop(f1, info["w"], info["h"], 1080, 960)
                # Bottom panel: context crop — shifted horizontally from the face
                # (B-roll / hands / objects), same aspect.
                cx = f1["x"] + f1["w"] / 2
                bw, bh = 1215, 1080
                bx = int(max(0, min(info["w"] - bw,
                                    cx + 500 - bw / 2)))
                if abs(bx + bw / 2 - cx) < 200:  # too close: shift left
                    bx = int(max(0, cx - 500 - bw / 2))
                bot = f"{bw}:{bh}:{bx}:0"
                print(f"split-bagi-dua: 1 speaker (cx {cx:.0f}) — "
                      f"top close-up, bottom context crop {bot}",
                      file=sys.stderr)
            else:
                print("FAILED: no faces — use manual --top-crop/--bot-crop",
                      file=sys.stderr)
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
            print(f"vertical-crop tracked: {len(segments)} segments",
                  file=sys.stderr)
    print(f"OK: {args.out} (mode={args.mode})", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
