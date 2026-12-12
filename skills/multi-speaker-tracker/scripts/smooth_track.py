#!/usr/bin/env python3
"""smooth_track.py — SMOOTH speaker tracking + multi-speaker for podcasts.

Improvement over reframe.py render_vertical_crop_tracked(), which jumps around:
  Old problem: 1 fps samples -> 2,5 s segments -> ONE fixed crop-x
  per segment (median) -> crop-x CHANGES ABRUPTLY every 2,5 s (hard cut).
  EMA only smooths VALUES between segments, not the transitions.
  Multi-speaker problem: pick_main_face sticks to one person / jumps.

New approach (this script):
  1. Sample ALL speakers' faces (YuNet) at sample_fps (default 2 fps).
  2. Cluster faces by x-position (left/right) -> each cluster = 1 speaker.
  3. Mouth activity per speaker: optical flow (Farneback) in the mouth
     region; activity = local flow deviation from global head motion
     (median flow). Speaking speaker -> mouth moves -> high activity;
     listening speaker -> still -> low activity.
  4. Active speaker with hysteresis: switch only if the other speaker is
     consistently more active (margin) for `switch_confirm` s.
  5. CONTINUOUS per-frame crop-x: target = active speaker cx (interpolated
     between samples) -> per-frame EMA (small alpha, ~0,5 s time constant)
     -> speaker-change pans become slow motion (~1-1,5 s), not cuts.
     No segments, no hard cuts.
  6. Render per frame with OpenCV: 608x1080 crop at the smoothed crop-x,
     resize 1080x1920. Output is silent video (audio merged later by
     ffmpeg during caption burn-in, following the A1 tracked recipe).

Usage:
  PYTHONPATH=$HOME/.local/lib/python3.12/site-packages python3 smooth_track.py \\
      --input window.mp4 --out tracked_smooth.mp4 \\
      --track-out track_smooth.json --report-out smoothness.json

Status: [new] 4 Dec 2026 — built for a 2-person podcast test (BXhDWwFWKT0
  blocked by YouTube; initial validation on 1-person A1 Ton + multi-face Mumford).
  v2 (4 Dec 2026, 13:1x WIB): + PAN SPEED CAP (--pan-cap-px, ~15
  px/frame) + per-expression ZOOM PULSE (--zoom-max 1,06, EMA alpha 0,05,
  from active-speaker mouth activity) + crop initialization = first-frame
  target (fixes the v1 start transient).
"""
import argparse
import json
import math
import os
import subprocess
import sys

CROP_W, CROP_H = 608, 1080
OUT_W, OUT_H = 1080, 1920


def load_reframe():
    """Load repo reframe.py functions as a module (detect_faces, cluster).

    Change from the tested version (working copy): reframe.py is searched
    RELATIVE to the repo first (skills/multi-speaker-tracker/scripts/
    -> ../../clip-production/scripts/reframe.py), then falls back to the
    old workspace path. Without this, the script only runs on machines
    where the repo is cloned to ~/workspace/clip-agent-skills.
    """
    import importlib.util
    here = os.path.dirname(os.path.abspath(__file__))
    candidates = [
        os.path.join(here, "..", "..", "clip-production", "scripts",
                     "reframe.py"),
        os.path.expanduser(
            "~/workspace/clip-agent-skills/skills/clip-production/scripts/"
            "reframe.py"),
    ]
    for repo in candidates:
        if os.path.exists(repo):
            break
    else:
        repo = candidates[0]
    spec = importlib.util.spec_from_file_location("reframe_mod", repo)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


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


def mouth_region(face):
    """Mouth-region box from the face bounding box (lower face).

    Mouth is roughly at y + 0,62*h to y + 0,92*h, x + 0,22*w to x + 0,78*w.
    Returns (x0, y0, x1, y1) in frame pixel coordinates.
    """
    x, y, w, h = face["x"], face["y"], face["w"], face["h"]
    return (int(x + 0.22 * w), int(y + 0.62 * h),
            int(x + 0.78 * w), int(y + 0.92 * h))


def mouth_activity(cv2, gray_prev, gray_cur, face_prev, face_cur):
    """Mouth activity: local flow deviation from global head motion.

    Computes Farneback flow in the mouth region (box from face_cur, cut to
    the same size in both frames by shifting with the face-box movement).
    Activity = mean |flow - median_flow| (magnitude of deviation from
    uniform head motion). 0 if only the head moves uniformly; large if the
    mouth/jaw moves on its own.
    Returns float >= 0.
    """
    import numpy as np
    if gray_prev is None or gray_cur is None:
        return 0.0
    x0, y0, x1, y1 = mouth_region(face_cur)
    # Shift the box to the prev frame following face movement (so patches
    # align; residual deviation = mouth motion, not head motion).
    dx = int(round(face_cur["x"] - face_prev["x"]))
    dy = int(round(face_cur["y"] - face_prev["y"]))
    px0, py0, px1, py1 = x0 - dx, y0 - dy, x1 - dx, y1 - dy
    H, W = gray_cur.shape[:2]
    # Clamp inside the frame; if the box leaves the frame, activity is 0.
    if (x0 < 0 or y0 < 0 or x1 > W or y1 > H or
            px0 < 0 or py0 < 0 or px1 > W or py1 > H or
            x1 - x0 < 8 or y1 - y0 < 8):
        return 0.0
    patch_prev = gray_prev[py0:py1, px0:px1]
    patch_cur = gray_cur[y0:y1, x0:x1]
    if patch_prev.shape != patch_cur.shape or patch_prev.size == 0:
        return 0.0
    flow = cv2.calcOpticalFlowFarneback(
        patch_prev, patch_cur, None, 0.5, 3, 15, 3, 5, 1.2, 0)
    # Median flow = global motion (head); deviation = local motion.
    med = np.median(flow.reshape(-1, 2), axis=0)
    dev = flow - med
    mag = np.sqrt((dev ** 2).sum(axis=2))
    return float(mag.mean())


def sample_speakers(video_path, model_path, sample_fps=2.0):
    """Sample ALL faces + a gray frame per sample.

    Returns a sample list: {"t", "faces": [face...], "gray": frame_gray}.
    Gray frames are kept only for samples (not all frames) to save
    memory; optical flow is computed between consecutive samples.
    """
    import cv2
    reframe = load_reframe()
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise RuntimeError(f"cannot open video: {video_path}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    step = max(1, int(round(fps / sample_fps)))
    samples, idx = [], 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        if idx % step == 0:
            t = idx / fps
            faces = reframe.detect_faces(cv2, frame, model_path)
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            samples.append({"t": round(t, 3), "faces": faces, "gray": gray})
        idx += 1
    cap.release()
    return samples, fps


def build_speaker_tracks(samples, x_gap=300):
    """Cluster faces into speakers; each speaker = track [(t, face|None)].

    Clustering uses reframe.cluster_speakers logic (by x-position).
    For each sample, each cluster gets the face whose x-center is closest
    to the cluster cx (if within x_gap); otherwise None.
    Returns (clusters, tracks) — clusters = [{"cx", "id"}], tracks =
    {id: [(t, face|None)]}.
    """
    import numpy as np
    reframe = load_reframe()
    all_faces = [f for s in samples for f in s["faces"]]
    if not all_faces:
        return [], {}
    clusters = reframe.cluster_speakers(all_faces, x_gap=x_gap)
    # Limit to the 2 largest speakers (if more, small ones merge into the
    # nearest — 2-person podcast; small clusters are usually false positives).
    clusters = sorted(clusters, key=lambda c: len(c["faces"]), reverse=True)[:2]
    clusters = sorted(clusters, key=lambda c: c["cx"])
    for i, c in enumerate(clusters):
        c["id"] = i
    tracks = {c["id"]: [] for c in clusters}
    for s in samples:
        for c in clusters:
            best, best_d = None, None
            for f in s["faces"]:
                cx = f["x"] + f["w"] / 2
                d = abs(cx - c["cx"])
                if d < x_gap and (best_d is None or d < best_d):
                    best, best_d = f, d
            tracks[c["id"]].append((s["t"], best))
    return clusters, tracks


def compute_activities(cv2, samples, clusters, tracks):
    """Mouth activity per speaker per sample.

    Returns {id: [activity per sample]}. Activity is computed from flow
    between consecutive samples (gray frames stored in samples).
    """
    import numpy as np
    acts = {c["id"]: [] for c in clusters}
    # Time -> gray frame map.
    gray_by_t = {s["t"]: s["gray"] for s in samples}
    for cid, tr in tracks.items():
        prev_face, prev_gray, prev_t = None, None, None
        for (t, face) in tr:
            gray = gray_by_t[t]
            if face is None or prev_face is None or prev_gray is None:
                acts[cid].append(0.0)
            else:
                a = mouth_activity(cv2, prev_gray, gray, prev_face, face)
                acts[cid].append(a)
            if face is not None:
                prev_face, prev_gray, prev_t = face, gray, t
            # If the face briefly disappears, prev stays the last faced sample
            # (not reset) so flow still computes when it reappears.
    return acts


def smooth_series(values, window=3):
    """Moving average (odd window) to smooth activity."""
    import numpy as np
    v = np.asarray(values, dtype=float)
    if len(v) < window:
        return v.tolist()
    pad = window // 2
    vp = np.pad(v, pad, mode="edge")
    ker = np.ones(window) / window
    return np.convolve(vp, ker, mode="valid").tolist()


def active_speaker_series(clusters, acts_smooth, sample_times,
                          switch_confirm_s=0.8, margin=1.3):
    """Active speaker per sample with hysteresis.

    Switches only if the other speaker is more active (x margin)
    consistently for switch_confirm_s. Returns (active_ids, switches)
    — switches = [(t, from_id, to_id)].
    """
    import numpy as np
    ids = [c["id"] for c in clusters]
    if len(ids) == 1:
        return [ids[0]] * len(sample_times), []
    if len(ids) == 0:
        return [], []
    a0 = np.asarray(acts_smooth[ids[0]], dtype=float)
    a1 = np.asarray(acts_smooth[ids[1]], dtype=float)
    # Samples per second (to compute how many samples = switch_confirm_s).
    dt = (sample_times[1] - sample_times[0]) if len(sample_times) > 1 else 0.5
    need = max(1, int(round(switch_confirm_s / max(dt, 1e-6))))
    # Initial speaker = the one with greater total activity.
    active = ids[0] if a0.sum() >= a1.sum() else ids[1]
    out, switches = [], []
    pending, pending_target = 0, None
    for i in range(len(sample_times)):
        # Who is more active right now (with margin)?
        if active == ids[0]:
            other_better = a1[i] > margin * max(a0[i], 1e-6) and a1[i] > 0.05
            target = ids[1]
        else:
            other_better = a0[i] > margin * max(a1[i], 1e-6) and a0[i] > 0.05
            target = ids[0]
        if other_better:
            if pending_target == target:
                pending += 1
            else:
                pending, pending_target = 1, target
            if pending >= need:
                switches.append((sample_times[i], active, target))
                active = target
                pending, pending_target = 0, None
        else:
            pending, pending_target = 0, None
        out.append(active)
    return out, switches


def speaker_cx_at(tracks, cid, t):
    """Face cx of speaker cid at time t (linear interpolation between samples).

    Returns None if there is no face near t.
    """
    import numpy as np
    tr = tracks[cid]
    ts = np.array([p[0] for p in tr], dtype=float)
    cxs = np.array([(p[1]["x"] + p[1]["w"] / 2) if p[1] else np.nan
                    for p in tr], dtype=float)
    if np.all(np.isnan(cxs)):
        return None
    # Fill NaN (face missing) by interpolation / nearest-value carry.
    good = ~np.isnan(cxs)
    if good.sum() == 0:
        return None
    cxs_f = np.interp(ts, ts[good], cxs[good])
    if t <= ts[0]:
        return float(cxs_f[0])
    if t >= ts[-1]:
        return float(cxs_f[-1])
    return float(np.interp(t, ts, cxs_f))


def build_crop_trajectory(info, tracks, active_ids, sample_times,
                         ema_alpha=0.08, crop_w=None, pan_cap_px=0.0,
                         acts_smooth=None, zoom_max=1.0,
                         zoom_ema_alpha=0.05, zoom_ref=2.5):
    """Per-frame crop-x (continuous, smooth) + per-expression zoom pulse (v2).

    Per-frame target = active speaker cx (interpolated) -> per-frame EMA
    (small alpha) -> PAN SPEED CAP (v2): |crop-center delta| clamped to
    pan_cap_px/frame (0 = unlimited) -> clamp to [0, frame_w - crop_w].
    Returns (crop_x_per_frame, target_per_frame, zoom_per_frame, meta)
    — meta holds statistics. Crop width follows the output aspect (1080:1920)
    from source height: crop_w = frame_h * 1080/1920 (608 at 1080p,
    405 at 720p).

    Zoom pulse (v2): zoom = 1 + (zoom_max - 1) * min(active-speaker
    mouth activity / zoom_ref, 1), EMA-smoothed (zoom_ema_alpha).
    Animated speech/laughter -> zoom in (crop shrinks); calm -> back to
    1,00. Clamped to max 1,08 to stay subtle. Zoom changes the effective
    crop width (crop_w / zoom) at render time.
    """
    import numpy as np
    fps, dur, fw, fh = info["fps"], info["duration"], info["w"], info["h"]
    if crop_w is None:
        crop_w = int(round(fh * OUT_W / OUT_H))
    n = int(math.ceil(dur * fps))
    # Per-frame target cx (active speaker interpolated between samples).
    target = np.zeros(n, dtype=float)
    active_per_frame = np.zeros(n, dtype=int)
    for i in range(n):
        t = i / fps
        # Active speaker at t (carry the nearest earlier sample value).
        j = int(np.searchsorted(sample_times, t, side="right")) - 1
        j = max(0, min(len(active_ids) - 1, j))
        cid = active_ids[j]
        active_per_frame[i] = cid
        cx = speaker_cx_at(tracks, cid, t)
        if cx is None:
            # No face: use frame center.
            cx = fw / 2
        target[i] = cx
    # Per-frame EMA (causal, no anticipation). Initialization = first-frame
    # target (not frame center) so there is no start transient —
    # the crop starts centered on the first active speaker.
    smooth = np.zeros(n, dtype=float)
    cur = target[0]
    for i in range(n):
        cur = ema_alpha * target[i] + (1 - ema_alpha) * cur
        smooth[i] = cur
    # PAN SPEED CAP (v2): clamp crop-center change per frame.
    if pan_cap_px and pan_cap_px > 0:
        capped = np.zeros(n, dtype=float)
        capped[0] = smooth[0]
        for i in range(1, n):
            d = smooth[i] - capped[i - 1]
            if d > pan_cap_px:
                d = pan_cap_px
            elif d < -pan_cap_px:
                d = -pan_cap_px
            capped[i] = capped[i - 1] + d
        smooth = capped
    # Zoom pulse (v2) from active-speaker mouth activity (interpolate
    # smoothed activity between samples, then EMA).
    zoom = np.ones(n, dtype=float)
    if zoom_max and zoom_max > 1.0 and acts_smooth:
        ids = list(acts_smooth.keys())
        # Smoothed activity per speaker as a per-sample array.
        act_arr = {}
        for cid in ids:
            act_arr[cid] = np.asarray(acts_smooth[cid], dtype=float)
        st = np.asarray(sample_times, dtype=float)
        zcur = 1.0
        for i in range(n):
            t = i / fps
            cid = int(active_per_frame[i])
            if cid in act_arr:
                a = float(np.interp(t, st, act_arr[cid]))
            else:
                a = 0.0
            norm = min(max(a / zoom_ref, 0.0), 1.0)
            zt = 1.0 + (zoom_max - 1.0) * norm
            zcur = zoom_ema_alpha * zt + (1 - zoom_ema_alpha) * zcur
            zoom[i] = min(zcur, 1.08)
    # Crop-x from center (clamped). Effective crop width = crop_w / zoom.
    eff_w = crop_w / zoom
    crop_x = np.clip(smooth - eff_w / 2, 0, fw - eff_w)
    # Smoothness statistics.
    d = np.abs(np.diff(crop_x))
    meta = {
        "n_frames": n, "fps": fps, "duration": dur,
        "max_step_px_per_frame": float(d.max()) if len(d) else 0.0,
        "mean_step_px_per_frame": float(d.mean()) if len(d) else 0.0,
        "frames_step_gt_10px": int((d > 10).sum()),
        "frames_step_gt_20px": int((d > 20).sum()),
        "crop_x_min": float(crop_x.min()), "crop_x_max": float(crop_x.max()),
        "pan_cap_px_per_frame": float(pan_cap_px) if pan_cap_px else 0.0,
        "zoom_min": float(zoom.min()), "zoom_max_used": float(zoom.max()),
        "zoom_mean": float(zoom.mean()),
    }
    return crop_x, target, zoom, meta


def render_smooth(input_path, crop_x, info, out_path, crop_w=None,
                  zoom=None):
    """Render the vertical crop per frame with OpenCV (silent video).

    crop_w/crop_h follow source height (output aspect 1080:1920):
    crop_h = frame_h, crop_w = frame_h * 1080/1920.
    Zoom (v2): if zoom_per_frame is given, effective crop width/height are
    crop_w/zoom and crop_h/zoom, centered on the crop center (crop_x +
    crop_w/2) — zoom in = crop shrinks. Crop is clamped inside the frame;
    vertically centered if there is leftover space (zoom > 1).
    """
    import cv2
    fh = info["h"]
    if crop_w is None:
        crop_w = int(round(fh * OUT_W / OUT_H))
    crop_h = fh
    cap = cv2.VideoCapture(input_path)
    if not cap.isOpened():
        raise RuntimeError(f"cannot open video: {input_path}")
    fps = info["fps"]
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    vw = cv2.VideoWriter(out_path, fourcc, fps, (OUT_W, OUT_H))
    if not vw.isOpened():
        cap.release()
        raise RuntimeError(f"cannot open writer: {out_path}")
    n = len(crop_x)
    i = 0
    while i < n:
        ok, frame = cap.read()
        if not ok:
            break
        z = float(zoom[i]) if zoom is not None else 1.0
        z = max(1.0, z)
        cw = crop_w / z
        ch = crop_h / z
        # Crop center (from left crop_x + half the base width).
        cx = crop_x[i] + crop_w / 2
        x = int(round(cx - cw / 2))
        y = int(round((fh - ch) / 2))
        x = max(0, min(info["w"] - int(round(cw)), x))
        y = max(0, min(info["h"] - int(round(ch)), y))
        w_i, h_i = int(round(cw)), int(round(ch))
        crop = frame[y:y + h_i, x:x + w_i]
        out = cv2.resize(crop, (OUT_W, OUT_H), interpolation=cv2.INTER_LINEAR)
        vw.write(out)
        i += 1
    cap.release()
    vw.release()
    return i


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", required=True)
    ap.add_argument("--model", default=None)
    ap.add_argument("--sample-fps", type=float, default=2.0)
    ap.add_argument("--ema-alpha", type=float, default=0.08,
                    help="Per-frame EMA alpha (0,08 ~ 0,5 s time constant "
                         "at 25 fps; smaller = smoother/slower)")
    ap.add_argument("--switch-confirm", type=float, default=0.8,
                    help="Seconds a new speaker must stay consistently more active "
                         "before switching")
    ap.add_argument("--switch-margin", type=float, default=1.3,
                    help="Other-vs-active speaker activity ratio required to switch")
    ap.add_argument("--x-gap", type=float, default=300.0,
                    help="Minimum x distance between speaker clusters")
    ap.add_argument("--pan-cap-px", type=float, default=0.0,
                    help="v2: crop-center pan speed cap in px/frame "
                         "(0 = unlimited; ~15 = ~394 px pan takes ~26 frames)")
    ap.add_argument("--zoom-max", type=float, default=1.0,
                    help="v2: max per-expression zoom pulse (1,0 = no "
                         "zoom; 1,06 = max 6%% zoom in)")
    ap.add_argument("--zoom-ema-alpha", type=float, default=0.05,
                    help="v2: zoom EMA alpha (smaller = smoother zoom changes)")
    ap.add_argument("--zoom-ref", type=float, default=2.5,
                    help="v2: mouth activity that maps to full zoom")
    ap.add_argument("--out", required=True, help="Silent vertical output video")
    ap.add_argument("--track-out", default=None, help="Track + activity JSON")
    ap.add_argument("--report-out", default=None, help="Smoothness report JSON")
    args = ap.parse_args()

    import cv2
    reframe = load_reframe()
    model = reframe.find_model(args.model)
    if not model:
        print("FAILED: YuNet model not found.", file=sys.stderr)
        return 2
    info = ffprobe_info(args.input)
    print(f"input: {info['w']}x{info['h']} {info['fps']:.2f}fps "
          f"{info['duration']:.2f} s", file=sys.stderr)

    # 1. Sample faces + frames.
    samples, _ = sample_speakers(args.input, model, args.sample_fps)
    n_face = sum(1 for s in samples if s["faces"])
    print(f"samples: {len(samples)} (1/{args.sample_fps} s), "
          f"{n_face} with faces", file=sys.stderr)
    if not samples or n_face == 0:
        print("FAILED: no faces detected.", file=sys.stderr)
        return 2

    # 2. Speaker clusters + per-speaker tracks.
    clusters, tracks = build_speaker_tracks(samples, x_gap=args.x_gap)
    print(f"speakers detected: {len(clusters)} "
          f"(cx: {[round(c['cx']) for c in clusters]})", file=sys.stderr)
    for c in clusters:
        got = sum(1 for _, f in tracks[c["id"]] if f)
        print(f"  speaker {c['id']}: cx~{c['cx']:.0f}, "
              f"{got}/{len(tracks[c['id']])} samples with faces", file=sys.stderr)

    # 3. Mouth activity + active speaker.
    sample_times = [s["t"] for s in samples]
    acts = compute_activities(cv2, samples, clusters, tracks)
    acts_s = {cid: smooth_series(v, window=3) for cid, v in acts.items()}
    for cid in acts:
        import numpy as np
        print(f"  speaker {cid} activity: mean "
              f"{np.mean(acts[cid]):.3f}, max {np.max(acts[cid]):.3f}",
              file=sys.stderr)
    active_ids, switches = active_speaker_series(
        clusters, acts_s, sample_times,
        switch_confirm_s=args.switch_confirm, margin=args.switch_margin)
    print(f"active speaker: {len(switches)} switches: "
          f"{[(round(t, 1), a, b) for t, a, b in switches]}", file=sys.stderr)

    # 4. Per-frame crop-x trajectory (smooth) + zoom pulse (v2).
    crop_x, target, zoom, meta = build_crop_trajectory(
        info, tracks, active_ids, sample_times,
        ema_alpha=args.ema_alpha, pan_cap_px=args.pan_cap_px,
        acts_smooth=acts_s, zoom_max=args.zoom_max,
        zoom_ema_alpha=args.zoom_ema_alpha, zoom_ref=args.zoom_ref)
    print(f"smoothness: max step {meta['max_step_px_per_frame']:.1f} px/frame, "
          f"mean {meta['mean_step_px_per_frame']:.2f} px/frame, "
          f"frames >10px: {meta['frames_step_gt_10px']}, "
          f"frames >20px: {meta['frames_step_gt_20px']}", file=sys.stderr)
    if args.zoom_max > 1.0:
        print(f"zoom: min {meta['zoom_min']:.3f}, max {meta['zoom_max_used']:.3f}, "
              f"mean {meta['zoom_mean']:.3f}", file=sys.stderr)

    # 5. Render.
    n_written = render_smooth(args.input, crop_x, info, args.out, zoom=zoom)
    print(f"render: {n_written} frames -> {args.out}", file=sys.stderr)

    # 6. Save track + report.
    if args.track_out:
        out = {"input": args.input, "info": info,
               "sample_fps": args.sample_fps,
               "ema_alpha": args.ema_alpha,
               "switch_confirm_s": args.switch_confirm,
               "switch_margin": args.switch_margin,
               "pan_cap_px": args.pan_cap_px,
               "zoom_max": args.zoom_max,
               "zoom_ema_alpha": args.zoom_ema_alpha,
               "zoom_ref": args.zoom_ref,
               "clusters": [{"id": c["id"], "cx": c["cx"],
                             "n_faces": len(c["faces"])} for c in clusters],
               "sample_times": sample_times,
               "active_ids": active_ids,
               "switches": [{"t": t, "from": a, "to": b}
                            for t, a, b in switches],
               "activities": {str(k): v for k, v in acts.items()},
               "activities_smooth": {str(k): v for k, v in acts_s.items()},
               "crop_x_per_frame": [round(float(x), 1) for x in crop_x],
               "target_per_frame": [round(float(x), 1) for x in target],
               "zoom_per_frame": [round(float(z), 4) for z in zoom]}
        with open(args.track_out, "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=2)
        print(f"track: {args.track_out}", file=sys.stderr)
    if args.report_out:
        rep = dict(meta)
        rep["clusters"] = [{"id": c["id"], "cx": round(c["cx"], 1)}
                           for c in clusters]
        rep["switches"] = [{"t": round(t, 2), "from": a, "to": b}
                           for t, a, b in switches]
        rep["active_ids"] = active_ids
        rep["zoom_min"] = meta["zoom_min"]
        rep["zoom_max_used"] = meta["zoom_max_used"]
        rep["zoom_mean"] = meta["zoom_mean"]
        with open(args.report_out, "w", encoding="utf-8") as f:
            json.dump(rep, f, ensure_ascii=False, indent=2)
        print(f"report: {args.report_out}", file=sys.stderr)
    print("OK", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
