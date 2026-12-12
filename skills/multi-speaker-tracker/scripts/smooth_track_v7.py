#!/usr/bin/env python3
"""smooth_track_v7.py — v7 tracker: "HOOK UP + SNAP-ON-CUT" (fixes v6).

Repo owner decision (15:27 WIB): "Build v7 (fix hook + centering) first."
Two v7 focuses:
  (1) HOOK (in the ASS, not this script): "DULU DIPANGGIL CIPENG,
      PAK." covered the TOP panel young man's eyes/mouth for 55 frames
      (t<3,5 s) during split — hook MarginV 300 (y280-420) landed on the
      top-panel face (center ~y480). Fix: MOVE the hook all the way up,
      MarginV 300 -> 60 (text ~y60-180). Chose option (b)
      "move up" (not (a) hide during split — the hook at
      0-3,0 s is almost entirely inside the 0,4-3,2 s split, so
      hiding it = hook almost never shows; not (c) shrink + gap —
      there is no gap between panels). Position evidence:
      highest top-panel face y_top=204 px (t=0,68, YuNet on the
      v6 final, 0 frames y_top<200) — hook y60-180 clears by ~24 px.
      Verification of 0 face-hook collision frames was done separately.
  (2) SNAP-ON-CUT (in this script): v5/v6 centering REGRESSED (track
      mean ~137 px, within ±40 px ~17-19%) due to EMA 0,05 + dead
      zone 25 + median delay ~0,38 s — crop lagged ~0,5-0,8 s
      chasing the face after a CAMERA CUT (t=5 face still ~260 px
      to the right; bottom panel t=8,2-9,04 face at the right edge, nearly
      cut off). Fix: if target cx JUMPS >120 px between consecutive
      frames (camera-cut sign) with the SAME active speaker, the crop
      JUMPS STRAIGHT to the new target (snap, no EMA/dead zone/
      pan-cap), then HOLDS for half the median window (9 frames) while
      the median catches up. The snap coincides with the source cut, so
      viewers feel no jump. Speaker changes STILL pan smoothly (snap ONLY
      when the speaker is the same — movement viewers follow must be
      smooth). Applied to the single center AND split panel centers
      (both; panels: snap if panel cx OR cy jumps >120 px — panels are
      rank-based, no speaker condition).
      Threshold 120 px (100/120/150 tested offline from v6 data — 100 and
      120 catch the same 14 cuts, 150 misses 2 cuts of 142-143 px;
      120 is used).
  (3) KEPT from v6: 0,75 s median filter, EMA 0,05, dead zone 25 px,
      pan-cap 15 px/frame, 5 fps face sampling + cluster anchor
      [591, 818], RATE activity (thresh 2,5), hard cut trans_s=0,
      SFX 14x (mixed later), split + hysteresis + min_single_s 1,0,
      per-frame gate, zoom cap 1,02/EMA 0,02, caption MarginV 135
      (bottom edge y~1785, 0 frames covering faces).

Usage:
  PYTHONPATH=$HOME/.local/lib/python3.12/site-packages python3 smooth_track_v7.py \
      --input praz-tirta-2orang/window.mp4 --out praz-tirta-2orang-v7/tracked_smooth.mp4 \
      --track-out praz-tirta-2orang-v7/track_smooth.json --report-out praz-tirta-2orang-v7/smoothness.json \
      --sample-fps 5.0 --ema-alpha 0.05 --dead-zone-px 25 --pan-cap-px 15 --speak-thresh 2.5 \
      --anchor-cx 591 818 --snap-thresh-px 120 \
      --x-gap 200 --min-single-s 1.0 --zoom-max 1.02 --zoom-ema-alpha 0.02 \
      --trans-s 0 --trans-mode cut --median-window-s 0.75 --plan-dump praz-tirta-2orang-v7/plan.npz
"""
import argparse
import json
import math
import os
import subprocess
import sys

OUT_W, OUT_H = 1080, 1920
PANEL_W, PANEL_H = 1080, 960
SPLIT_CROP_W, SPLIT_CROP_H = 540, 480


def load_smooth_track():
    """Load smooth_track.py (v1) as a module for reused functions."""
    import importlib.util
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "smooth_track.py")
    spec = importlib.util.spec_from_file_location("smooth_track_mod", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def build_person_tracks(st, samples, x_gap=200, min_presence=0.4,
                        anchor_cx=None):
    """Cluster faces into PEOPLE (all clusters kept).

    Unlike v1 (x_gap 300 + limit 2 clusters): x_gap 200 separates the
    young man (~640) and UNION WELL (~900); all clusters are kept so
    each person has their own track + activity (needed for correct
    centering + simultaneous-speech detection).
    Clusters with presence < min_presence (fraction of faced samples)
    are dropped — those are frame-edge false positives (e.g. cx~121 / ~1087
    appearing in only 13-21% of samples).

    v6 — anchor_cx: if given (cx list, e.g. [591, 818] from v5), SKIP
    clustering and use those centers as clusters.
    Reason: clustering is sensitive to sample distribution — at 5 fps
    centers shift to [511, 759] (vs [591, 818] at 2 fps), so the young
    man's face (~640) changes cluster and activity attribution
    (mode/switch) changes completely, though the window is the SAME and
    the people are the SAME. Anchoring keeps person grouping identical to v5
    (already rated 70/100 by the repo owner); 5 fps positions are still used
    for trajectories + median filter. Returns (clusters, tracks).
    """
    reframe = st.load_reframe()
    all_faces = [f for s in samples for f in s["faces"]]
    if not all_faces:
        return [], {}
    if anchor_cx:
        # v6: use v5 cluster centers (SAME window + people) — skip
        # clustering so person grouping is identical to v5.
        clusters = [{"cx": float(cx)} for cx in sorted(anchor_cx)]
        print(f"cluster anchors: {[round(c['cx']) for c in clusters]} "
              f"(from v5, not 5fps clustering output)",
              file=sys.stderr)
    else:
        clusters = reframe.cluster_speakers(all_faces, x_gap=x_gap)
        clusters = sorted(clusters, key=lambda c: c["cx"])
    # Compute per-cluster presence (fraction of samples with a face in
    # that cluster), then drop rarely-appearing ones.
    n_samp = len(samples)
    kept = []
    for c in clusters:
        got = 0
        for s in samples:
            for f in s["faces"]:
                cx = f["x"] + f["w"] / 2
                if abs(cx - c["cx"]) < x_gap:
                    got += 1
                    break
        c["presence"] = got / max(n_samp, 1)
        if c["presence"] >= min_presence:
            kept.append(c)
    clusters = kept
    for i, c in enumerate(clusters):
        c["id"] = i
    # GREEDY face -> cluster assignment per sample: each face goes to
    # the nearest cluster, one face max one cluster. NO hard x_gap
    # limit — the nearest face is always chosen even beyond x_gap.
    # This fixes wrong targets from faces rejected at camera cuts /
    # close-ups (a speaker's face can be >200 px from the global
    # cluster cx, e.g. the young man at t=9, 202 px from cx 591).
    # Greedy-by-distance ensures each face goes to its nearest cluster,
    # so there is no double-tracking (one face, two clusters).
    tracks = {c["id"]: [] for c in clusters}
    for s in samples:
        pairs = []
        for c in clusters:
            for f in s["faces"]:
                cx = f["x"] + f["w"] / 2
                d = abs(cx - c["cx"])
                pairs.append((d, c["id"], f))
        pairs.sort(key=lambda p: p[0])
        used_face, used_cluster = set(), set()
        assign = {}
        for d, cid, f in pairs:
            fid = id(f)
            if fid in used_face or cid in used_cluster:
                continue
            used_face.add(fid)
            used_cluster.add(cid)
            assign[cid] = f
        for c in clusters:
            tracks[c["id"]].append((s["t"], assign.get(c["id"])))
    return clusters, tracks


def compute_activities_rate(st, cv2, samples, clusters, tracks):
    """Mouth activity per speaker per sample, NORMALIZED PER SECOND (v6).

    Same as st.compute_activities (Farneback flow in the mouth region,
    deviation from global head motion), BUT each value is divided by dt
    (seconds) between the two frames used — activity becomes a RATE
    (per second), not per sample step. Reason: flow scales with dt —
    at 5 fps (dt 0,2 s) raw activity is ~0,4x the 2 fps value
    (dt 0,5 s), so the absolute v5 speak-thresh (1,0) would kill
    split detection. With a rate, activity scale is comparable across
    sample rates and speak-thresh 2,0 equals thresh 1,0 in v5.
    If the face briefly disappears, dt = t - t_prev_faced (can exceed 1 fps step).
    Returns {id: [rate per sample]}.
    """
    gray_by_t = {s["t"]: s["gray"] for s in samples}
    acts = {c["id"]: [] for c in clusters}
    for cid, tr in tracks.items():
        prev_face, prev_gray, prev_t = None, None, None
        for (t, face) in tr:
            gray = gray_by_t[t]
            if face is None or prev_face is None or prev_gray is None:
                acts[cid].append(0.0)
            else:
                a = st.mouth_activity(cv2, prev_gray, gray,
                                      prev_face, face)
                dt = max(t - prev_t, 1e-3)
                acts[cid].append(a / dt)
            if face is not None:
                prev_face, prev_gray, prev_t = face, gray, t
    return acts


def speaker_cy_at(st, tracks, cid, t):
    """Face cy of person cid at time t (linear interpolation between samples)."""
    import numpy as np
    tr = tracks[cid]
    ts = np.array([p[0] for p in tr], dtype=float)
    cys = np.array([(p[1]["y"] + p[1]["h"] / 2) if p[1] else np.nan
                    for p in tr], dtype=float)
    if np.all(np.isnan(cys)):
        return None
    good = ~np.isnan(cys)
    if good.sum() == 0:
        return None
    cys_f = np.interp(ts, ts[good], cys[good])
    if t <= ts[0]:
        return float(cys_f[0])
    if t >= ts[-1]:
        return float(cys_f[-1])
    return float(np.interp(t, ts, cys_f))


def smooth_with_deadzone(target, ema_alpha, dead_zone_px, pan_cap_px=None):
    """Smooth a target series: DEAD ZONE + EMA + pan-cap (v3, STILL camera).

    If the target moves < dead_zone_px from the current position, HOLD
    (do not move at all) — camera stays still during nods/small shifts.
    Moves only when the target truly relocates. Small EMA alpha (0,08)
    makes even the motion that happens slow. Pan-cap
    limits the per-frame step.
    Returns the smoothed array (same length).
    """
    import numpy as np
    target = np.asarray(target, dtype=float)
    n = len(target)
    out = np.zeros(n, dtype=float)
    if n == 0:
        return out
    cur = target[0]
    out[0] = cur
    for i in range(1, n):
        if (dead_zone_px and dead_zone_px > 0
                and abs(target[i] - out[i - 1]) < dead_zone_px):
            out[i] = out[i - 1]
            cur = out[i - 1]
            continue
        cur = ema_alpha * target[i] + (1 - ema_alpha) * cur
        if pan_cap_px and pan_cap_px > 0:
            d = cur - out[i - 1]
            d = max(-pan_cap_px, min(pan_cap_px, d))
            cur = out[i - 1] + d
        out[i] = cur
    return out


def median_filter(arr, win):
    """Median filter with odd window `win` (v5: head-oscillation filter).

    Fast oscillation (nod/shake/laugh ~2-4 Hz, period 0,25-0,5 s) is
    fully filtered because a 0,75 s window holds 1,5-3 cycles and the
    median lands mid-swing. STEPs (speaker change / camera cut) are
    PRESERVED: for a step, the median flips exactly at the step
    (window majority already on the new side) — unlike a moving
    average, which makes a ramp. Edges are padded with edge values.
    """
    import numpy as np
    arr = np.asarray(arr, dtype=float)
    n = len(arr)
    if n == 0 or win is None or win <= 1:
        return arr.copy()
    win = int(win)
    if win % 2 == 0:
        win += 1
    half = win // 2
    padded = np.pad(arr, (half, half), mode="edge")
    out = np.zeros(n, dtype=float)
    for i in range(n):
        out[i] = np.median(padded[i:i + win])
    return out


def smooth_chain(target, median_win, ema_alpha, dead_zone_px, pan_cap_px,
                 cut_frames=None, hold_frames=0):
    """v5 smoothing chain (median -> dead zone -> EMA -> pan-cap)
    + SNAP-ON-CUT (v7).

    cut_frames = frame indices where a SNAP happens (camera cuts):
    at that frame `cur` becomes the raw target directly (no EMA/dead zone/
    pan-cap), then is HELD for the next `hold_frames` frames while
    the median filter catches up (the median needs ~half a window to
    flip to the new side — without the hold, EMA would pull `cur` back
    to the old median value). The snap coincides with the source cut, so
    viewers feel no jump. `cut_frames` is computed by the caller from
    the raw target (jump > threshold + same speaker for single; panel
    cx/cy jumps for split). Without cut_frames, this chain is
    identical to v5/v6 (used for before-vs-after-snap centering
    comparison).
    Returns the smoothed array.
    """
    import numpy as np
    target = np.asarray(target, dtype=float)
    n = len(target)
    if n == 0:
        return target.copy()
    med = median_filter(target, median_win)
    cut_set = set(int(c) for c in (cut_frames or []))
    hold_frames = int(hold_frames) if hold_frames else 0
    out = np.zeros(n, dtype=float)
    cur = med[0]
    out[0] = cur
    hold_until = -1
    for i in range(1, n):
        if i in cut_set:
            # SNAP-ON-CUT (v7): jump straight to the post-cut raw
            # target (real face value in the new shot), then hold.
            # selagi median mengejar.
            cur = target[i]
            hold_until = i + hold_frames
            out[i] = cur
            continue
        if i < hold_until:
            # Hold still — camera STAYS while the median flips.
            out[i] = cur
            continue
        if dead_zone_px and dead_zone_px > 0 and \
                abs(med[i] - cur) < dead_zone_px:
            out[i] = cur
            continue
        cur = ema_alpha * med[i] + (1 - ema_alpha) * cur
        if pan_cap_px and pan_cap_px > 0:
            d = cur - out[i - 1]
            d = max(-pan_cap_px, min(pan_cap_px, d))
            cur = out[i - 1] + d
        out[i] = cur
    return out


def detect_cut_frames(raw, thresh_px, same_mask=None):
    """Frames where the raw target JUMPS > thresh_px between frames.

    raw = per-frame raw target series (cut-aware step). same_mask =
    per-frame boolean (optional): True if this frame may snap
    (for single: active speaker same as the previous frame — speaker
    changes STILL pan smoothly, never snap). Returns a list of frame
    indices (the 2nd frame of the jump = the new value).
    """
    import numpy as np
    raw = np.asarray(raw, dtype=float)
    n = len(raw)
    cuts = []
    for i in range(1, n):
        if abs(raw[i] - raw[i - 1]) > thresh_px:
            if same_mask is not None and not same_mask[i]:
                continue
            cuts.append(i)
    return cuts


def per_frame_face_counts(st, video_path, model_path):
    """YuNet face count PER FRAME across the whole video (v5: split gate).

    One sequential pass (read frames in order, detect each frame).
    Returns an int np.array (length = frame count). Used to advance
    split exit exactly to the frame where the second face disappears
    (fixes the v4 f395 split tail — the 0,5 s sample grid is too coarse).
    """
    import cv2
    import numpy as np
    reframe = st.load_reframe()
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise RuntimeError(f"cannot open video: {video_path}")
    counts = []
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        faces = reframe.detect_faces(cv2, frame, model_path)
        counts.append(len(faces))
    cap.release()
    return np.array(counts, dtype=int)


def face_val_cutaware(tr, t, get_val, cut_thresh=120.0):
    """Face value (cx/cy) at time t WITHOUT interpolating across cuts (v3).

    tr = [(t, face|None)], get_val(face) -> float. If two consecutive real
    samples jump > cut_thresh px, that is a camera cut — do NOT
    interpolate between them (use the nearer sample's value, step).
    With no jump, plain linear interpolation.
    This fixes v2's wrong target (e.g. t=5: target 619 vs real face
    703 due to interpolation across the cut).
    """
    import numpy as np
    ts = np.array([p[0] for p in tr], dtype=float)
    vals = np.array([get_val(p[1]) if p[1] else np.nan
                     for p in tr], dtype=float)
    if np.all(np.isnan(vals)):
        return None
    good = ~np.isnan(vals)
    if good.sum() == 0:
        return None
    rt = ts[good]
    rv = vals[good]
    if len(rt) == 1:
        return float(rv[0])
    j = int(np.searchsorted(rt, t, side="right")) - 1
    if j < 0:
        return float(rv[0])
    if j >= len(rt) - 1:
        return float(rv[-1])
    # Is there a cut between rt[j] and rt[j+1]?
    if abs(rv[j + 1] - rv[j]) > cut_thresh:
        # Cut — use the nearer-in-time sample (step).
        if (t - rt[j]) <= (rt[j + 1] - t):
            return float(rv[j])
        return float(rv[j + 1])
    return float(np.interp(t, rt, rv))


def face_cx_cy_cutaware(tracks, cid, t, cut_thresh=120.0):
    """Face (cx, cy) of person cid at time t, cut-aware (v3)."""
    tr = tracks[cid]
    cx = face_val_cutaware(
        tr, t, lambda f: f["x"] + f["w"] / 2, cut_thresh)
    cy = face_val_cutaware(
        tr, t, lambda f: f["y"] + f["h"] / 2, cut_thresh)
    return cx, cy


def active_person_series(clusters, acts_smooth, sample_times,
                         switch_confirm_s=0.8, margin=1.3):
    """Active person per sample with hysteresis (v1 generalized to N people).

    Switches only if another person is consistently more active (x margin)
    for switch_confirm_s. Returns (active_ids, switches).
    """
    import numpy as np
    ids = [c["id"] for c in clusters]
    if len(ids) == 0:
        return [], []
    if len(ids) == 1:
        return [ids[0]] * len(sample_times), []
    A = {cid: np.asarray(acts_smooth[cid], dtype=float) for cid in ids}
    dt = (sample_times[1] - sample_times[0]) if len(sample_times) > 1 else 0.5
    need = max(1, int(round(switch_confirm_s / max(dt, 1e-6))))
    active = max(ids, key=lambda cid: A[cid].sum())
    out, switches = [], []
    pending, pending_target = 0, None
    for i in range(len(sample_times)):
        best_other, best_val = None, 0.0
        for cid in ids:
            if cid == active:
                continue
            if A[cid][i] > best_val:
                best_val, best_other = A[cid][i], cid
        cur_val = A[active][i]
        if (best_other is not None
                and best_val > margin * max(cur_val, 1e-6)
                and best_val > 0.05):
            if pending_target == best_other:
                pending += 1
            else:
                pending, pending_target = 1, best_other
            if pending >= need:
                switches.append((sample_times[i], active, best_other))
                active = best_other
                pending, pending_target = 0, None
        else:
            pending, pending_target = 0, None
        out.append(active)
    return out, switches


def mode_series(clusters, acts_smooth, sample_times, speak_thresh=1.0,
                split_enter_s=0.5, split_exit_s=0.8, min_single_s=1.0):
    """SINGLE/SPLIT mode per sample with hysteresis.

    Speaking = smoothed mouth activity > speak_thresh. Enter SPLIT if >=2
    people speak for split_enter_s; exit to SINGLE if <2 speak for
    split_exit_s. Returns (mode, mode_changes, speaking_count)
    — mode = ['single'/'split' per sample], mode_changes = [(t, from, to)].

    v3: minimum single duration (min_single_s) — 'single' runs shorter
    than that (and flanked by split on both sides) merge into 'split'.
    Prevents rapid toggling (v2: 0,48 s single gap at
    t=15,84-16,32 < 0,5 s transition duration -> two overlapping
    transitions, longer ghosting). Only interior runs merge; single
    runs at clip start/end are left alone.
    """
    import numpy as np
    ids = [c["id"] for c in clusters]
    A = {cid: np.asarray(acts_smooth[cid], dtype=float) for cid in ids}
    dt = (sample_times[1] - sample_times[0]) if len(sample_times) > 1 else 0.5
    need_enter = max(1, int(round(split_enter_s / max(dt, 1e-6))))
    need_exit = max(1, int(round(split_exit_s / max(dt, 1e-6))))
    n = len(sample_times)
    speaking_count = []
    for i in range(n):
        cnt = sum(1 for cid in ids if A[cid][i] > speak_thresh)
        speaking_count.append(cnt)
    mode, changes = [], []
    state = "single"
    cnt_enter, cnt_exit = 0, 0
    for i in range(n):
        if state == "single":
            if speaking_count[i] >= 2:
                cnt_enter += 1
                if cnt_enter >= need_enter:
                    changes.append((sample_times[i], "single", "split"))
                    state = "split"
                    cnt_enter = 0
            else:
                cnt_enter = 0
        else:  # split
            if speaking_count[i] < 2:
                cnt_exit += 1
                if cnt_exit >= need_exit:
                    changes.append((sample_times[i], "split", "single"))
                    state = "single"
                    cnt_exit = 0
            else:
                cnt_exit = 0
        mode.append(state)
    # v3: merge interior single runs shorter than min_single_s into
    # split, then recompute changes.
    if min_single_s and min_single_s > 0 and n > 0:
        min_n = max(1, int(round(min_single_s / max(dt, 1e-6))))
        mode = list(mode)
        i = 0
        merged = 0
        while i < n:
            if mode[i] == "single":
                j = i
                while j < n and mode[j] == "single":
                    j += 1
                if (j - i) < min_n and i > 0 and j < n:
                    for k in range(i, j):
                        mode[k] = "split"
                    merged += 1
                i = j
            else:
                i += 1
        if merged:
            changes = []
            for i in range(1, n):
                if mode[i] != mode[i - 1]:
                    changes.append((sample_times[i], mode[i - 1], mode[i]))
    return mode, changes, speaking_count


def compute_alpha(mode_f, change_frames, n, fps, trans_s=0.25):
    """Transition alpha (v4): 0 = full single, 1 = full split.

    Linear ramp over trans_s around each mode change.
    trans_s <= 0 -> hard cut (binary alpha straight from mode_f).
    Used by build_v5_plan and re-rendering from a dumped plan
    (each candidate may have its own trans_s).
    """
    import numpy as np
    alpha = np.zeros(n, dtype=float)
    if trans_s is None or trans_s <= 0:
        for i in range(n):
            alpha[i] = 1.0 if mode_f[i] == "split" else 0.0
        return alpha
    trans_n = max(1, int(round(trans_s * fps)))
    cur_a = 0.0
    for i in range(n):
        tgt = 1.0 if mode_f[i] == "split" else 0.0
        in_trans = False
        for (cf, new_mode) in change_frames:
            if cf <= i < cf + trans_n:
                frac = (i - cf + 1) / trans_n
                cur_a = frac if new_mode == "split" else 1.0 - frac
                in_trans = True
                break
        if not in_trans:
            cur_a = tgt
        alpha[i] = cur_a
    return alpha


def build_v7_plan(st, info, tracks, clusters, active_ids, mode,
                  sample_times, acts_smooth, ema_alpha=0.05,
                  pan_cap_px=15.0, zoom_max=1.02, zoom_ema_alpha=0.02,
                  zoom_ref=2.5, trans_s=0.0, dead_zone_px=25.0,
                  median_window_s=0.75, samples=None, video_path=None,
                  model_path=None, snap_thresh_px=120.0):
    """Per-frame plan: mode, transition alpha, crop center, zoom.

    SINGLE: center = active person's face cx (interpolated), MEDIAN
      FILTER 0,75 s -> DEAD ZONE 25 px -> EMA 0,05 -> pan-cap 15 px/frame.
      Crop 405x720 (720p) -> 1080x1920. The median filter removes head
      oscillation (shake/nod/laugh ~2-4 Hz) so the crop sits at the
      person's BASE POSITION; steps (speaker change / cut) are preserved
      by the median (not a moving average). Dead zone + slow EMA keep
      even the motion that passes stable. Crop-x initialization =
      first-frame target (median).
    SPLIT: TOP panel = speaking person with smallest cx, BOTTOM = largest.
      Each panel crops 540x480 centered on its face (cx, cy) -> 1080x960.
      Panel centers also get median filter + dead zone + EMA (still
      camera in split too). Per-panel zoom from that person's activity.
    Transition: HARD CUT (trans_s=0, binary alpha) — cleanest in v4.
    PER-FRAME split gate (v5): after the 2-of-3-sample gate, each
      split->single transition advances to the first frame with 3
      consecutive frames <2 faces (per-frame YuNet) — the v4 f395
      split tail is gone.
    Returns the plan dict + metrics (centering, mode, pan, still,
    oscillation, median-window comparison).
    """
    import numpy as np
    fps, dur, fw, fh = info["fps"], info["duration"], info["w"], info["h"]
    crop_w = int(round(fh * OUT_W / OUT_H))
    n = int(math.ceil(dur * fps))
    ids = [c["id"] for c in clusters]
    stimes = np.asarray(sample_times, dtype=float)

    # --- per-frame per-person target cx/cy (cut-aware) ---
    def face_at(cid, t):
        # Cut-aware (v3): do NOT interpolate across camera cuts.
        # If two real samples jump >120 px, that is a cut — use the
        # nearest sample value (step), not an interpolated midpoint
        # (v2: target 619 while the real face was 703).
        cx, cy = face_cx_cy_cutaware(tracks, cid, t)
        return cx, cy

    # --- smoothed per-person activity, interpolated per frame ---
    act_f = {}
    for cid in ids:
        act_f[cid] = np.interp(
            np.arange(n) / fps, stimes,
            np.asarray(acts_smooth[cid], dtype=float))

    # --- mode per frame + alpha transisi ---
    mode_f = []
    for i in range(n):
        t = i / fps
        j = int(np.searchsorted(sample_times, t, side="right")) - 1
        j = max(0, min(len(mode) - 1, j))
        mode_f.append(mode[j])
    # Split gate on REAL per-frame face counts (v3): if the nearest
    # sample has only <2 faces, force single — cannot split with only
    # 1 person on screen (v2 problem #4: t=5 split mode but 1-face
    # close-up video -> two Praz panels). This gate only forces
    # split->single (never creates split), so it is safe.
    # Robust: 2-of-3 sample majority (j-1, j, j+1) — 1 YuNet
    # false-positive sample (e.g. blue helmet taken for a face) no longer
    # lets split through in a 1-person close-up (early v3 t=16: Praz 3x).
    if samples is not None:
        gated = 0
        for i in range(n):
            if mode_f[i] == "split":
                t = i / fps
                j = int(np.searchsorted(sample_times, t, side="right")) - 1
                j = max(0, min(len(samples) - 1, j))
                idxs = [max(0, min(len(samples) - 1, k))
                        for k in (j - 1, j, j + 1)]
                n_two = sum(1 for k in idxs
                            if len(samples[k]["faces"]) >= 2)
                if n_two < 2:
                    mode_f[i] = "single"
                    gated += 1
        if gated:
            print(f"face gate: {gated} split frames -> single "
                  f"(2-of-3 sample majority <2 faces)",
                  file=sys.stderr)
    # PER-FRAME split gate (v5): YuNet on every frame of the whole
    # window, then each split->single transition advances to the first
    # frame with 3 consecutive frames <2 faces — exactly when the
    # second face leaves the screen (fixes the v4 f395 split tail:
    # the 0,5 s sample grid made split exit 0,3 s late, Praz shown
    # in two panels). Only advances split exit (never delays it), and
    # only within the same split block (backward window max 1,2 s).
    # If no <2-face frame exists in the window, the transition stays
    # where it was.
    if video_path and model_path:
        face_counts = None
        try:
            counts = per_frame_face_counts(st, video_path, model_path)
            face_counts = counts
            print(f"per-frame gate: {len(counts)} frames detected, "
                  f"faces/frame min {int(counts.min())} "
                  f"max {int(counts.max())}", file=sys.stderr)
        except Exception as e:
            print(f"per-frame gate FAILED ({e}) — using the "
                  f"2-of-3 gate only", file=sys.stderr)
            counts = None
        if counts is not None and len(counts) == n:
            moved = []
            i = 1
            while i < n:
                if mode_f[i - 1] == "split" and mode_f[i] == "single":
                    # Start of this split block (scan backward).
                    blk_start = i - 1
                    while blk_start > 0 and mode_f[blk_start - 1] == "split":
                        blk_start -= 1
                    lo = max(blk_start, i - int(round(1.2 * fps)))
                    # First frame with 3 consecutive <2-face frames.
                    j_found = None
                    for j in range(lo, i):
                        if (j + 2 < n and counts[j] < 2
                                and counts[j + 1] < 2
                                and counts[j + 2] < 2):
                            j_found = j
                            break
                    if j_found is not None and j_found < i:
                        for k in range(j_found, i):
                            mode_f[k] = "single"
                        moved.append((i, j_found))
                        i = j_found + 1
                        continue
                i += 1
            if moved:
                print(f"per-frame gate: {len(moved)} split exits "
                      f"advanced (frames): "
                      f"{[(a, b) for a, b in moved]}", file=sys.stderr)
    # Alpha: 0 = full single, 1 = full split. Linear ramp over
    # trans_s around each mode change (v4: compute_alpha —
    # trans_s 0 = hard cut). change_frames is also used below
    # (settle window) — compute it here, once.
    change_frames = []
    for i in range(1, n):
        if mode_f[i] != mode_f[i - 1]:
            change_frames.append((i, mode_f[i]))
    alpha = compute_alpha(mode_f, change_frames, n, fps, trans_s)

    # --- single center: MEDIAN FILTER + DEAD ZONE + EMA + pan-cap ---
    target_c = np.zeros(n, dtype=float)
    for i in range(n):
        t = i / fps
        j = int(np.searchsorted(sample_times, t, side="right")) - 1
        j = max(0, min(len(active_ids) - 1, j))
        cid = active_ids[j]
        cx, _ = face_at(cid, t)
        target_c[i] = cx if cx is not None else fw / 2
    # MEDIAN FILTER (v5) on the target BEFORE dead zone/EMA: remove
    # head oscillation (shake/nod/laugh ~2-4 Hz) — crop follows the
    # person's BASE POSITION. Steps (speaker change / cut) preserved
    # by the median. Then dead zone 25 px (hold while target is near —
    # camera STILL), EMA 0,05 (slow + stable), pan-cap 15.
    median_win = max(1, int(round(median_window_s * fps)))
    if median_win % 2 == 0:
        median_win += 1
    target_med = median_filter(target_c, median_win)
    # --- SNAP-ON-CUT (v7): single center ---
    # Active speaker per frame (for the "same speaker" condition).
    active_f = np.zeros(n, dtype=int)
    for i in range(n):
        t = i / fps
        j = int(np.searchsorted(sample_times, t, side="right")) - 1
        j = max(0, min(len(active_ids) - 1, j))
        active_f[i] = active_ids[j]
    same_speaker = np.zeros(n, dtype=bool)
    same_speaker[1:] = active_f[1:] == active_f[:-1]
    cut_single = detect_cut_frames(target_c, snap_thresh_px,
                                   same_mask=same_speaker)
    hold_frames = median_win // 2  # median needs ~half a window
    # to flip to the new side; the crop is HELD meanwhile.
    smooth_c = smooth_chain(target_c, median_win, ema_alpha,
                            dead_zone_px, pan_cap_px,
                            cut_frames=cut_single,
                            hold_frames=hold_frames)
    # Chain WITHOUT snap (v6) — for before-vs-after-snap centering
    # comparison on the same data.
    smooth_c_nosnap = smooth_chain(target_c, median_win, ema_alpha,
                                   dead_zone_px, pan_cap_px)
    if cut_single:
        print(f"snap-on-cut single: {len(cut_single)} cut "
              f"(threshold {snap_thresh_px:.0f} px): "
              f"{[(f, round(f / fps, 2)) for f in cut_single]}",
              file=sys.stderr)
    # --- oscillation-filter evidence (v5): how much oscillation the ---
    # median removes + 0,75 vs 0,5 s window comparison on the same
    # chain (no re-render). Residual = raw target minus median
    # target = filtered head swing.
    resid = np.abs(target_c - target_med)
    osc_segments = []
    _in_seg, _seg_start = False, 0
    for i in range(n):
        if resid[i] > 10.0 and not _in_seg:
            _in_seg, _seg_start = True, i
        elif resid[i] <= 10.0 and _in_seg:
            osc_segments.append((_seg_start, i - 1))
            _in_seg = False
    if _in_seg:
        osc_segments.append((_seg_start, n - 1))
    osc_segments = [(round(s / fps, 2), round(e / fps, 2),
                     round(float(resid[s:e + 1].max()), 1))
                    for (s, e) in osc_segments if e - s >= 2]
    # Window comparison: same chain with a 0,5 s median.
    win_05 = max(1, int(round(0.5 * fps)))
    if win_05 % 2 == 0:
        win_05 += 1
    smooth_c_05 = smooth_chain(target_c, win_05, ema_alpha,
                               dead_zone_px, pan_cap_px)
    target_med_05 = median_filter(target_c, win_05)
    resid_05 = np.abs(target_c - target_med_05)
    osc_stats = {
        "median_window_s": median_window_s,
        "median_window_frames": int(median_win),
        "resid_mean_px": float(resid.mean()),
        "resid_max_px": float(resid.max()),
        "resid_p95_px": float(np.percentile(resid, 95)),
        "resid_mean_05s_px": float(resid_05.mean()),
        "resid_max_05s_px": float(resid_05.max()),
        "osc_segments_gt10px": osc_segments,
        "n_osc_segments": len(osc_segments),
    }
    # 0,5 s chain metrics (for comparison — crop-x computed from
    # smooth_c_05 with the same zoom as the main chain; zoom_s is
    # computed below, so compare center steps only).
    d_05 = np.abs(np.diff(smooth_c_05))
    osc_stats["chain_05s"] = {
        "mean_step_px_per_frame": float(d_05.mean()),
        "max_step_px_per_frame": float(d_05.max()),
        "frames_step_gt_10px": int((d_05 > 10).sum()),
        "still_pct": float((d_05 == 0).mean() * 100),
    }
    # Single zoom from the active person's activity.
    zoom_s = np.ones(n, dtype=float)
    if zoom_max and zoom_max > 1.0:
        zcur = 1.0
        for i in range(n):
            t = i / fps
            j = int(np.searchsorted(sample_times, t, side="right")) - 1
            j = max(0, min(len(active_ids) - 1, j))
            cid = active_ids[j]
            a = float(act_f[cid][i]) if cid in act_f else 0.0
            norm = min(max(a / zoom_ref, 0.0), 1.0)
            zt = 1.0 + (zoom_max - 1.0) * norm
            zcur = zoom_ema_alpha * zt + (1 - zoom_ema_alpha) * zcur
            zoom_s[i] = min(zcur, zoom_max)

    # --- split panels: top 2 speaking people (by activity), left=top ---
    # Per frame, pick the 2 people with the highest activity.
    top_cx = np.zeros(n, dtype=float)
    top_cy = np.zeros(n, dtype=float)
    bot_cx = np.zeros(n, dtype=float)
    bot_cy = np.zeros(n, dtype=float)
    zoom_top = np.ones(n, dtype=float)
    zoom_bot = np.ones(n, dtype=float)
    for i in range(n):
        t = i / fps
        # Top 2 people by current activity
        ranked = sorted(ids, key=lambda cid: act_f[cid][i], reverse=True)[:2]
        if len(ranked) < 2:
            # Fallback: use the first 2 clusters (if only 1 person).
            ranked = (ranked + ids)[:2] if ids else [0, 0]
        # Sort by cx: small -> TOP, large -> BOTTOM.
        pair = []
        for cid in ranked:
            cx, cy = face_at(cid, t)
            if cx is None:
                cx, cy = fw / 2, fh / 2
            pair.append((cx, cy, cid))
        pair.sort(key=lambda p: p[0])
        (tcx, tcy, tcid), (bcx, bcy, bcid) = pair[0], pair[1]
        top_cx[i], top_cy[i] = tcx, tcy
        bot_cx[i], bot_cy[i] = bcx, bcy
        if zoom_max and zoom_max > 1.0:
            # Per-panel zoom computed separately (per-panel EMA).
            pass  # filled below (needs a sequential loop)
    # Haluskan pusat panel split (v5): MEDIAN FILTER + dead zone +
    # EMA — panels do not sway when heads shake/nod/laugh (same
    # oscillation as in single). Use the same chain as the single
    # center (same median window, EMA 0,05, dead zone 25 px,
    # pan-cap 15). Without this, panels follow raw face positions.
    # per frame -> sway.
    # v7 — SNAP-ON-CUT for panels: panels are cx-rank-based (not fixed
    # people), so snap if that panel's cx OR cy jumps > threshold
    # (camera cut; rank swaps are also discontinuities better snapped
    # than panels crossing each other).
    # Save raw series first (cuts computed from raw series).
    top_cx_raw, top_cy_raw = top_cx.copy(), top_cy.copy()
    bot_cx_raw, bot_cy_raw = bot_cx.copy(), bot_cy.copy()

    def _panel_cuts(cx_raw, cy_raw):
        cuts = set()
        for i in range(1, n):
            if (abs(cx_raw[i] - cx_raw[i - 1]) > snap_thresh_px
                    or abs(cy_raw[i] - cy_raw[i - 1]) > snap_thresh_px):
                cuts.add(i)
        return sorted(cuts)

    cut_top = _panel_cuts(top_cx_raw, top_cy_raw)
    cut_bot = _panel_cuts(bot_cx_raw, bot_cy_raw)
    top_cx = smooth_chain(top_cx_raw, median_win, ema_alpha,
                          dead_zone_px, pan_cap_px,
                          cut_frames=cut_top, hold_frames=hold_frames)
    top_cy = smooth_chain(top_cy_raw, median_win, ema_alpha,
                          dead_zone_px, pan_cap_px,
                          cut_frames=cut_top, hold_frames=hold_frames)
    bot_cx = smooth_chain(bot_cx_raw, median_win, ema_alpha,
                          dead_zone_px, pan_cap_px,
                          cut_frames=cut_bot, hold_frames=hold_frames)
    bot_cy = smooth_chain(bot_cy_raw, median_win, ema_alpha,
                          dead_zone_px, pan_cap_px,
                          cut_frames=cut_bot, hold_frames=hold_frames)
    if cut_top or cut_bot:
            print(f"snap-on-cut panels: top {len(cut_top)} cuts "
              f"{[(f, round(f / fps, 2)) for f in cut_top]}, "
              f"bottom {len(cut_bot)} cuts "
              f"{[(f, round(f / fps, 2)) for f in cut_bot]}",
              file=sys.stderr)
    # Per-panel zoom (sequential EMA).
    if zoom_max and zoom_max > 1.0:
        zt_cur, zb_cur = 1.0, 1.0
        for i in range(n):
            # current top/bottom panel people's activity (by cx rank);
            # approximation used: zoom from the higher of the two people's
            # activity (top panel = left person, bottom = right) — computed
            # from each person's act_f via the same pair.
            t = i / fps
            ranked = sorted(ids, key=lambda cid: act_f[cid][i], reverse=True)[:2]
            if len(ranked) < 2 and ids:
                ranked = (ranked + ids)[:2]
            pair = []
            for cid in ranked:
                cx, cy = face_at(cid, t)
                if cx is None:
                    cx, cy = fw / 2, fh / 2
                pair.append((cx, cy, cid))
            pair.sort(key=lambda p: p[0])
            tcid = pair[0][2]
            bcid = pair[1][2]
            at = float(act_f[tcid][i]) if tcid in act_f else 0.0
            ab = float(act_f[bcid][i]) if bcid in act_f else 0.0
            zt = 1.0 + (zoom_max - 1.0) * min(max(at / zoom_ref, 0.0), 1.0)
            zb = 1.0 + (zoom_max - 1.0) * min(max(ab / zoom_ref, 0.0), 1.0)
            zt_cur = zoom_ema_alpha * zt + (1 - zoom_ema_alpha) * zt_cur
            zb_cur = zoom_ema_alpha * zb + (1 - zoom_ema_alpha) * zb_cur
            zoom_top[i] = min(zt_cur, zoom_max)
            zoom_bot[i] = min(zb_cur, zoom_max)

    # --- metrics ---
    # Single crop-x (for pan statistics).
    eff_w = crop_w / zoom_s
    crop_x_s = np.clip(smooth_c - eff_w / 2, 0, fw - eff_w)
    d = np.abs(np.diff(crop_x_s))
    # v7 — PAN steps measured WITHOUT snap steps: a snap jump (crop
    # leaping to the new target exactly at the source cut) is NOT
    # sway — viewers do not feel it as a jump.
    # Langkah snap = langkah MASUK ke frame snap (d[f-1]).
    snap_step_mask = np.zeros(len(d), dtype=bool)
    for f in cut_single:
        if 0 < f <= len(d):
            snap_step_mask[f - 1] = True
    d_pan = d[~snap_step_mask] if (~snap_step_mask).any() else d
    snap_jumps = [float(abs(smooth_c[f] - smooth_c[f - 1]))
                  for f in cut_single if 0 < f < n]
    # v3 — "still-camera time": fraction of frames where the crop
    # center (smooth_c) does NOT MOVE AT ALL from the previous frame
    # (dead zone holds the exact position). Measured on SINGLE frames
    # (the displayed single camera) and overall. Target
    # >60% still frames.
    dc = np.abs(np.diff(smooth_c))
    single_mask_all = np.asarray(mode_f) == "single"
    still_single = (dc == 0) & single_mask_all[1:]
    still_all = (dc == 0)
    still_pct_single = float(still_single.mean() * 100) \
        if still_single.size else 0.0
    still_pct_all = float(still_all.mean() * 100) \
        if still_all.size else 0.0
    # Centering: active person's face cx distance (output px) vs center (540),
    # only on settled SINGLE frames (outside pan periods: not within
    # 0,5 s after a speaker change / mode change).
    switch_frames = set()
    for (t, a, b) in []:
        pass
    # Settled frames: not within 1,0 s after a speaker switch or mode
    # change. 1,0 s (not 0,5) because pan-cap 15 px/frame needs
    # ~1,1 s to cover a ~394 px inter-speaker pan; frames inside the
    # pan period are not settled and are excluded from the metric.
    settle_mask = np.ones(n, dtype=bool)
    for i in range(1, n):
        if active_ids[min(i, len(active_ids) - 1)] != active_ids[max(0, min(i - 1, len(active_ids) - 1))]:
            pass
    # Mark the 1,0 s window after each switch (speaker & mode).
    def mark_unsettle(frame_list):
        for f in frame_list:
            lo = max(0, f)
            hi = min(n, f + int(round(1.0 * fps)))
            settle_mask[lo:hi] = False
    # Speaker switches (from per-sample active_ids -> frames).
    prev = active_ids[0] if active_ids else None
    for si, cid in enumerate(active_ids):
        if cid != prev:
            mark_unsettle([int(round(sample_times[si] * fps))])
            prev = cid
    for (cf, _) in change_frames:
        mark_unsettle([cf])
    # Centering error (output px): |face_cx - crop_center| * scale.
    # v7: compute for SNAP and NO-SNAP chains (before-vs-after
    # comparison on the same data).
    def _centering_stats(smooth_series):
        ce_arr = np.zeros(n, dtype=float)
        for i in range(n):
            scale = OUT_W / (crop_w / zoom_s[i])
            ce_arr[i] = abs(target_c[i] - smooth_series[i]) * scale
        settled = settle_mask & (np.asarray(mode_f) == "single")
        if settled.sum() > 0:
            ce = ce_arr[settled]
            return {"mean_px": float(ce.mean()),
                    "max_px": float(ce.max()),
                    "frames_within_40px": int((ce <= 40).sum()),
                    "frames_settled": int(settled.sum()),
                    "pct_within_40px": float((ce <= 40).mean() * 100)}, \
                ce_arr
        return {"mean_px": 0.0, "max_px": 0.0,
                "frames_within_40px": 0, "frames_settled": 0,
                "pct_within_40px": 0.0}, ce_arr

    centering, center_err = _centering_stats(smooth_c)
    centering_nosnap, _ = _centering_stats(smooth_c_nosnap)
    # Mode durations.
    n_split = int(sum(1 for m in mode_f if m == "split"))
    n_single = n - n_split
    meta = {
        "n_frames": n, "fps": fps, "duration": dur,
        "max_step_px_per_frame": float(d_pan.max()) if len(d_pan) else 0.0,
        "mean_step_px_per_frame": float(d_pan.mean()) if len(d_pan) else 0.0,
        "frames_step_gt_10px": int((d_pan > 10).sum()),
        "frames_step_gt_20px": int((d_pan > 20).sum()),
        "max_step_incl_snap_px_per_frame":
            float(d.max()) if len(d) else 0.0,
        "snap_thresh_px": float(snap_thresh_px),
        "snap_frames_single": [
            {"frame": int(f), "t": round(f / fps, 2),
             "jump_px": round(float(abs(target_c[f] - target_c[f - 1])), 1),
             "target_px": round(float(target_c[f]), 1)}
            for f in cut_single],
        "snap_frames_top": [
            {"frame": int(f), "t": round(f / fps, 2)} for f in cut_top],
        "snap_frames_bot": [
            {"frame": int(f), "t": round(f / fps, 2)} for f in cut_bot],
        "snap_jumps_px": [round(j, 1) for j in snap_jumps],
        "n_snaps_single": len(cut_single),
        "n_snaps_top": len(cut_top),
        "n_snaps_bot": len(cut_bot),
        "crop_x_min": float(crop_x_s.min()),
        "crop_x_max": float(crop_x_s.max()),
        "pan_cap_px_per_frame": float(pan_cap_px) if pan_cap_px else 0.0,
        "dead_zone_px": float(dead_zone_px) if dead_zone_px else 0.0,
        "ema_alpha": float(ema_alpha),
        "median_window_s": float(median_window_s),
        "still_pct_single": still_pct_single,
        "still_pct_all": still_pct_all,
        "frames_still_single": int(still_single.sum()),
        "frames_single": int(single_mask_all[1:].sum()),
        "zoom_min": float(zoom_s.min()),
        "zoom_max_used": float(zoom_s.max()),
        "zoom_mean": float(zoom_s.mean()),
        "centering": centering,
        "centering_nosnap": centering_nosnap,
        "split_seconds": round(n_split / fps, 2),
        "single_seconds": round(n_single / fps, 2),
        "split_frames": n_split, "single_frames": n_single,
        "oscillation": osc_stats,
        "mode_changes_frames": [
            {"t": round(cf / fps, 2), "frame": int(cf), "to": m}
            for (cf, m) in change_frames],
    }
    plan = {"mode_f": mode_f, "alpha": alpha, "smooth_c": smooth_c,
            "smooth_c_nosnap": smooth_c_nosnap,
            "cut_single": cut_single, "cut_top": cut_top,
            "cut_bot": cut_bot,
            "crop_x_s": crop_x_s, "zoom_s": zoom_s,
            "top_cx": top_cx, "top_cy": top_cy,
            "bot_cx": bot_cx, "bot_cy": bot_cy,
            "zoom_top": zoom_top, "zoom_bot": zoom_bot,
            "target_c": target_c, "center_err": center_err,
            "settle_mask": settle_mask, "change_frames": change_frames,
            "crop_w": crop_w, "meta": meta,
            "face_counts": (face_counts if face_counts is not None
                            else np.array([], dtype=int))}
    return plan


def _blit_panel(dst, src_panel, y_off):
    """Paste src_panel (1080x960) onto dst (1080x1920) at vertical
    offset y_off. Handles clipping when the panel is partly off-
    screen (during slide in/out)."""
    h, w = src_panel.shape[:2]
    y0 = max(0, y_off)
    y1 = min(OUT_H, y_off + h)
    if y1 <= y0:
        return
    sy0 = y0 - y_off
    sy1 = y1 - y_off
    dst[y0:y1, 0:w] = src_panel[sy0:sy1, 0:w]


def _scale_center(frame, scale):
    """Scale frame around its center, crop back to original size (v4)."""
    import cv2
    h, w = frame.shape[:2]
    nw, nh = max(2, int(round(w * scale))), max(2, int(round(h * scale)))
    resized = cv2.resize(frame, (nw, nh), interpolation=cv2.INTER_LINEAR)
    x0 = (nw - w) // 2
    y0 = (nh - h) // 2
    return resized[y0:y0 + h, x0:x0 + w]


def _zoomblur_blend(out_view, in_view, p):
    """Zoom-blur transition (v4): crossfade + scale punch + light blur.

    p = transition progress 0..1. Outgoing view grows 1,0 -> 1,05,
    incoming view shrinks 1,05 -> 1,0 — the eye reads "camera move",
    not a dissolve. Blur (sigma max 3) peaks mid-transition and is
    zero at the ends — settled frames stay clean.
    """
    import cv2
    import math
    punch = math.sin(math.pi * p)  # 0 at ends, 1 in the middle
    out_s = _scale_center(out_view, 1.0 + 0.05 * p)
    in_s = _scale_center(in_view, 1.05 - 0.05 * p)
    if punch > 0.05:
        sigma = 3.0 * punch
        out_s = cv2.GaussianBlur(out_s, (0, 0), sigma)
        in_s = cv2.GaussianBlur(in_s, (0, 0), sigma)
    return cv2.addWeighted(out_s, 1.0 - p, in_s, p, 0)


def render_v4(input_path, plan, info, out_path, trans_mode="slide",
              trans_ease=False):
    """Render v4: single / split / transitions, per frame (OpenCV).

    SINGLE (alpha=0): 405x720 crop (zoom) centered on smooth_c -> 1080x1920.
    SPLIT (alpha=1): 2 panels 1080x960; top panel crops 540x480 at
      (top_cx, top_cy), bottom at (bot_cx, bot_cy) -> each 1080x960.
    Transitions (0<alpha<1) — v4, four candidates (trans_s ~0,2-0,25 s):
      "slide": panels slide vertically (v3), + trans_ease = smoothstep
        on slide position (smooth in/out, 3-stack phase passes faster).
      "zoomblur": crossfade + 5% scale punch + light blur (sigma<=3).
      "xfade": plain crossfade (v2, but short trans_s 0,2 s).
      "cut": hard cut per this frame's mode (trans_s=0 -> binary alpha).
    Returns the number of frames written.
    """
    import cv2
    import numpy as np
    fh, fw = info["h"], info["w"]
    crop_w = plan["crop_w"]
    cap = cv2.VideoCapture(input_path)
    if not cap.isOpened():
        raise RuntimeError(f"cannot open video: {input_path}")
    fps = info["fps"]
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    vw = cv2.VideoWriter(out_path, fourcc, fps, (OUT_W, OUT_H))
    if not vw.isOpened():
        cap.release()
        raise RuntimeError(f"cannot open writer: {out_path}")
    n = len(plan["mode_f"])
    n_written = 0
    i = 0
    while i < n:
        ok, frame = cap.read()
        if not ok:
            break
        a = float(plan["alpha"][i])
        # --- frame SINGLE ---
        z = float(plan["zoom_s"][i])
        z = max(1.0, z)
        cw = crop_w / z
        ch = fh / z
        cx = float(plan["smooth_c"][i])
        x = int(round(cx - cw / 2))
        y = int(round((fh - ch) / 2))
        x = max(0, min(fw - int(round(cw)), x))
        y = max(0, min(fh - int(round(ch)), y))
        w_i, h_i = int(round(cw)), int(round(ch))
        crop = frame[y:y + h_i, x:x + w_i]
        single = cv2.resize(crop, (OUT_W, OUT_H),
                            interpolation=cv2.INTER_LINEAR)
        if a <= 0.0:
            vw.write(single)
            n_written += 1
            i += 1
            continue
        # --- frame SPLIT ---
        split = np.zeros((OUT_H, OUT_W, 3), dtype=np.uint8)
        for (cy_c, cx_c, zm, y0) in [
                (plan["top_cy"][i], plan["top_cx"][i],
                 plan["zoom_top"][i], 0),
                (plan["bot_cy"][i], plan["bot_cx"][i],
                 plan["zoom_bot"][i], PANEL_H)]:
            zz = max(1.0, float(zm))
            pw = SPLIT_CROP_W / zz
            ph = SPLIT_CROP_H / zz
            px = int(round(float(cx_c) - pw / 2))
            py = int(round(float(cy_c) - ph / 2))
            px = max(0, min(fw - int(round(pw)), px))
            py = max(0, min(fh - int(round(ph)), py))
            pwi, phi = int(round(pw)), int(round(ph))
            pcrop = frame[py:py + phi, px:px + pwi]
            panel = cv2.resize(pcrop, (PANEL_W, PANEL_H),
                               interpolation=cv2.INTER_LINEAR)
            split[y0:y0 + PANEL_H, 0:PANEL_W] = panel
        if a >= 1.0:
            vw.write(split)
        elif trans_mode == "slide":
            # SLIDE (v3/v4): single underneath; TOP panel slides down
            # from above, BOTTOM panel slides up from below. No
            # blending. v4: trans_ease = smoothstep on slide position
            # (smooth in/out, 3-stack phase passes faster).
            out = single.copy()
            ae = a * a * (3.0 - 2.0 * a) if trans_ease else a
            top_y = int(round(-PANEL_H * (1.0 - ae)))
            _blit_panel(out, split[0:PANEL_H], top_y)
            bot_y = int(round(PANEL_H + PANEL_H * (1.0 - ae)))
            _blit_panel(out, split[PANEL_H:OUT_H], bot_y)
            vw.write(out)
        elif trans_mode == "zoomblur":
            # ZOOM-BLUR (v4): crossfade + scale punch + light blur.
            # The eye reads "camera move", not a dissolve.
            entering = plan["mode_f"][i] == "split"
            p = a if entering else 1.0 - a
            if entering:
                out_v, in_v = single, split
            else:
                out_v, in_v = split, single
            vw.write(_zoomblur_blend(out_v, in_v, p))
        elif trans_mode == "cut":
            # HARD CUT (v4): write per this frame's mode (no ramp).
            vw.write(split if plan["mode_f"][i] == "split" else single)
        else:
            # xfade (like v2; v4 uses short trans_s 0,2 s).
            blended = cv2.addWeighted(single, 1.0 - a, split, a, 0)
            vw.write(blended)
        n_written += 1
        i += 1
    cap.release()
    vw.release()
    return n_written
    return i


def _dump_plan(plan, path):
    """Save the per-frame plan (npz) for re-rendering (v4)."""
    import numpy as np
    np.savez(path,
             mode_f=np.array(plan["mode_f"]),
             alpha=np.array(plan["alpha"], dtype=float),
             smooth_c=np.array(plan["smooth_c"], dtype=float),
             crop_x_s=np.array(plan["crop_x_s"], dtype=float),
             zoom_s=np.array(plan["zoom_s"], dtype=float),
             top_cx=np.array(plan["top_cx"], dtype=float),
             top_cy=np.array(plan["top_cy"], dtype=float),
             bot_cx=np.array(plan["bot_cx"], dtype=float),
             bot_cy=np.array(plan["bot_cy"], dtype=float),
             zoom_top=np.array(plan["zoom_top"], dtype=float),
             zoom_bot=np.array(plan["zoom_bot"], dtype=float),
             target_c=np.array(plan["target_c"], dtype=float),
             center_err=np.array(plan["center_err"], dtype=float),
             settle_mask=np.array(plan["settle_mask"], dtype=bool),
             change_frames=np.array(
                 [(cf, 1 if m == "split" else 0)
                  for cf, m in plan["change_frames"]], dtype=int),
             face_counts=np.array(
                 plan.get("face_counts", []), dtype=int),
             crop_w=np.array(plan["crop_w"]),
             meta_json=np.array(json.dumps(plan["meta"])))


def _load_plan(path, trans_s, fps):
    """Load plan from npz; alpha recomputed for this trans_s (v4)."""
    import numpy as np
    d = np.load(path, allow_pickle=False)
    mode_f = [str(x) for x in d["mode_f"]]
    change_frames = [(int(cf), "split" if m == 1 else "single")
                     for cf, m in d["change_frames"]]
    n = len(mode_f)
    alpha = compute_alpha(mode_f, change_frames, n, fps, trans_s)
    plan = {"mode_f": mode_f, "alpha": alpha,
            "smooth_c": d["smooth_c"], "crop_x_s": d["crop_x_s"],
            "zoom_s": d["zoom_s"], "top_cx": d["top_cx"],
            "top_cy": d["top_cy"], "bot_cx": d["bot_cx"],
            "bot_cy": d["bot_cy"], "zoom_top": d["zoom_top"],
            "zoom_bot": d["zoom_bot"], "target_c": d["target_c"],
            "center_err": d["center_err"],
            "settle_mask": d["settle_mask"],
            "change_frames": change_frames,
            "crop_w": int(d["crop_w"]),
            "meta": json.loads(str(d["meta_json"]))}
    return plan


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", required=True)
    ap.add_argument("--model", default=None)
    ap.add_argument("--sample-fps", type=float, default=5.0,
                    help="v6: 5,0 fps (v5: 2,0) — dense sampling so the "
                         "median filter catches 2-4 Hz head oscillation "
                         "(shake/nod/laugh)")
    ap.add_argument("--ema-alpha", type=float, default=0.05,
                    help="v5: 0,05 (v4: 0,08) — slower response + "
                         "more stable, together with the median filter")
    ap.add_argument("--median-window-s", type=float, default=0.75,
                    help="v5: median-filter window on target cx "
                         "(0,75 s = 19 frames @25fps) — remove head "
                         "shake/nod/laugh oscillation, preserve steps")
    ap.add_argument("--snap-thresh-px", type=float, default=120.0,
                    help="v7: snap-on-cut threshold (px) — raw target "
                         "jumping > this between consecutive frames WITH "
                         "the same active speaker = camera cut -> crop "
                         "jumps straight to target (no EMA/dead zone/"
                         "pan-cap), then holds half the median window. "
                         "Speaker changes STILL pan smoothly (no snap). "
                         "Tested offline from v6 data: 100 and 120 "
                         "catch the same 14 cuts, 150 misses 2 cuts of "
                         "142-143 px — 120 is used.")
    ap.add_argument("--switch-confirm", type=float, default=0.8)
    ap.add_argument("--switch-margin", type=float, default=1.3)
    ap.add_argument("--x-gap", type=float, default=200.0,
                    help="Minimum x distance between person clusters (200 = "
                         "young man & UNION WELL separated)")
    ap.add_argument("--anchor-cx", type=float, nargs="+", default=None,
                    help="v6: cluster centers from v5 (e.g. 591 818) — "
                         "use these as clusters, skip clustering. "
                         "Keeps person grouping identical to v5 when "
                         "sampling rises to 5fps")
    ap.add_argument("--speak-thresh", type=float, default=2.5,
                    help="v6: mouth activity RATE (per second) above "
                         "this = speaking. 2,5 chosen from probe calibration "
                         "(v5: 1,0 raw @2fps; 5fps rate ~4x the raw 2fps "
                         "scale due to oscillation aliasing) — "
                         "yields 4 split blocks (vs 5 in v5)")
    ap.add_argument("--min-presence", type=float, default=0.4,
                    help="Minimum sample fraction for a cluster to count as a "
                         "person (drops frame-edge false positives)")
    ap.add_argument("--split-enter-s", type=float, default=0.5,
                    help="Seconds of >=2 speaking before entering split mode")
    ap.add_argument("--split-exit-s", type=float, default=0.8,
                    help="Seconds of <2 speaking before returning to single")
    ap.add_argument("--trans-s", type=float, default=0.25,
                    help="Single<->split transition duration (v4: 0,2-0,25; "
                         "0 = hard cut)")
    ap.add_argument("--trans-mode", default="slide",
                    choices=["slide", "xfade", "zoomblur", "cut"],
                    help="v4 transition type: slide (v3 + --trans-ease), "
                         "xfade (v2, short trans_s), zoomblur "
                         "(crossfade + scale punch + blur), cut (hard cut)")
    ap.add_argument("--trans-ease", action="store_true",
                    help="v4: smoothstep easing on slide position")
    ap.add_argument("--plan-dump", default=None,
                    help="v4: save per-frame plan (npz) for re-rendering "
                         "other transition candidates")
    ap.add_argument("--plan-load", default=None,
                    help="v4: load plan from npz (skip sampling + plan, "
                         "render directly) — trans-s/trans-mode may "
                         "differ from the original run")
    ap.add_argument("--dead-zone-px", type=float, default=25.0,
                    help="v5: 25 px (v4: 20 px) — target motion < this many "
                         "px from the current crop position is ignored — "
                         "camera STILL (strong nods >20 px are also "
                         "held)")
    ap.add_argument("--min-single-s", type=float, default=1.0,
                    help="v3: minimum single-mode duration (merge shorter "
                         "interior single runs — prevents rapid toggling "
                         "+ overlapping transitions)")
    ap.add_argument("--pan-cap-px", type=float, default=15.0)
    ap.add_argument("--zoom-max", type=float, default=1.02)
    ap.add_argument("--zoom-ema-alpha", type=float, default=0.02)
    ap.add_argument("--zoom-ref", type=float, default=2.5)
    ap.add_argument("--out", required=True)
    ap.add_argument("--track-out", default=None)
    ap.add_argument("--report-out", default=None)
    args = ap.parse_args()

    # v4: re-render from a dumped plan (skip sampling + plan —
    # trans-s / trans-mode may differ from the original run).
    if args.plan_load:
        st = load_smooth_track()
        info = st.ffprobe_info(args.input)
        plan = _load_plan(args.plan_load, args.trans_s, info["fps"])
        print(f"plan loaded: {args.plan_load} "
              f"(trans_s={args.trans_s}, mode={args.trans_mode})",
              file=sys.stderr)
        n_written = render_v4(args.input, plan, info, args.out,
                              trans_mode=args.trans_mode,
                              trans_ease=args.trans_ease)
        print(f"render: {n_written} frames -> {args.out}", file=sys.stderr)
        return 0

    import cv2
    st = load_smooth_track()
    reframe = st.load_reframe()
    model = reframe.find_model(args.model)
    if not model:
        print("FAILED: YuNet model not found.", file=sys.stderr)
        return 2
    info = st.ffprobe_info(args.input)
    print(f"input: {info['w']}x{info['h']} {info['fps']:.2f}fps "
          f"{info['duration']:.2f} s", file=sys.stderr)

    # 1. Sample faces + frames.
    samples, _ = st.sample_speakers(args.input, model, args.sample_fps)
    n_face = sum(1 for s in samples if s["faces"])
    print(f"samples: {len(samples)}, {n_face} with faces", file=sys.stderr)
    if not samples or n_face == 0:
        print("FAILED: no faces detected.", file=sys.stderr)
        return 2

    # 2. Person clusters + tracks (v6: anchor to v5 centers if asked).
    clusters, tracks = build_person_tracks(
        st, samples, x_gap=args.x_gap, min_presence=args.min_presence,
        anchor_cx=args.anchor_cx)
    print(f"people detected: {len(clusters)} "
          f"(cx: {[round(c['cx']) for c in clusters]})", file=sys.stderr)
    for c in clusters:
        got = sum(1 for _, f in tracks[c["id"]] if f)
        print(f"  person {c['id']}: cx~{c['cx']:.0f}, "
              f"{got}/{len(tracks[c['id']])} samples with faces", file=sys.stderr)

    # 3. Mouth activity (RATE per second, v6) + active person + mode.
    sample_times = [s["t"] for s in samples]
    acts = compute_activities_rate(st, cv2, samples, clusters, tracks)
    # Smooth window ~1,5 s (v5: window=3 @2fps = 1,5 s) — at 5 fps
    # window 3 is only 0,6 s (too noisy); use the nearest odd number
    # to 1,5 * sample_fps (= 7 @5fps = 1,4 s).
    smooth_win = max(3, int(round(1.5 * args.sample_fps)))
    if smooth_win % 2 == 0:
        smooth_win += 1
    print(f"activity smooth window: {smooth_win} samples "
          f"({smooth_win / args.sample_fps:.1f} s)", file=sys.stderr)
    acts_s = {cid: st.smooth_series(v, window=smooth_win)
              for cid, v in acts.items()}
    for cid in acts:
        import numpy as np
        print(f"  person {cid} activity: mean {np.mean(acts[cid]):.3f}, "
              f"max {np.max(acts[cid]):.3f}", file=sys.stderr)
    active_ids, switches = active_person_series(
        clusters, acts_s, sample_times,
        switch_confirm_s=args.switch_confirm, margin=args.switch_margin)
    print(f"active person: {len(switches)} switches: "
          f"{[(round(t, 1), a, b) for t, a, b in switches]}", file=sys.stderr)
    mode, mode_changes, speaking_count = mode_series(
        clusters, acts_s, sample_times, speak_thresh=args.speak_thresh,
        split_enter_s=args.split_enter_s, split_exit_s=args.split_exit_s,
        min_single_s=args.min_single_s)
    n_split = sum(1 for m in mode if m == "split")
    _dt = (sample_times[1] - sample_times[0]) if len(sample_times) > 1 \
        else 0.5
    print(f"mode: split {n_split}/{len(mode)} samples "
          f"({n_split * _dt:.1f} s), changes: "
          f"{[(round(t, 1), a, b) for t, a, b in mode_changes]}",
          file=sys.stderr)

    # 4. Per-frame plan (v5: median filter + per-frame gate;
    # v7: + snap-on-cut).
    plan = build_v7_plan(
        st, info, tracks, clusters, active_ids, mode, sample_times,
        acts_s, ema_alpha=args.ema_alpha, pan_cap_px=args.pan_cap_px,
        zoom_max=args.zoom_max, zoom_ema_alpha=args.zoom_ema_alpha,
        zoom_ref=args.zoom_ref, trans_s=args.trans_s,
        dead_zone_px=args.dead_zone_px,
        median_window_s=args.median_window_s, samples=samples,
        video_path=args.input, model_path=model,
        snap_thresh_px=args.snap_thresh_px)
    meta = plan["meta"]
    print(f"smoothness: max step {meta['max_step_px_per_frame']:.1f} px/frame, "
          f"mean {meta['mean_step_px_per_frame']:.2f}, "
          f">10px: {meta['frames_step_gt_10px']}, "
          f">20px: {meta['frames_step_gt_20px']}", file=sys.stderr)
    print(f"still camera: {meta['still_pct_single']:.0f}% of single frames "
          f"still ({meta['frames_still_single']}/"
          f"{meta['frames_single']}), overall "
          f"{meta['still_pct_all']:.0f}%", file=sys.stderr)
    print(f"centering (settle): mean {meta['centering']['mean_px']:.1f} px, "
          f"max {meta['centering']['max_px']:.1f} px, "
          f"within +-40px: {meta['centering']['pct_within_40px']:.0f}% "
          f"({meta['centering']['frames_within_40px']}/"
          f"{meta['centering']['frames_settled']} frame)", file=sys.stderr)
    print(f"snap-on-cut: single {meta['n_snaps_single']} cut, "
          f"top panel {meta['n_snaps_top']}, bottom "
          f"{meta['n_snaps_bot']} (threshold "
          f"{meta['snap_thresh_px']:.0f} px); centering WITHOUT snap: "
          f"mean {meta['centering_nosnap']['mean_px']:.1f} px, "
          f"within +-40px: "
          f"{meta['centering_nosnap']['pct_within_40px']:.0f}% "
          f"-> WITH snap: mean "
          f"{meta['centering']['mean_px']:.1f} px, within +-40px: "
          f"{meta['centering']['pct_within_40px']:.0f}%",
          file=sys.stderr)
    print(f"mode durations: single {meta['single_seconds']:.1f} s, "
          f"split {meta['split_seconds']:.1f} s", file=sys.stderr)
    osc = meta["oscillation"]
    print(f"head oscillation (median {osc['median_window_s']} s): "
          f"resid mean {osc['resid_mean_px']:.1f} px, "
          f"max {osc['resid_max_px']:.1f} px, "
          f"p95 {osc['resid_p95_px']:.1f} px; "
          f"oscillation segments >10px: {osc['n_osc_segments']} "
          f"{osc['osc_segments_gt10px']}", file=sys.stderr)
    c05 = osc["chain_05s"]
    print(f"0,5 s median window (comparison): resid mean "
          f"{osc['resid_mean_05s_px']:.1f} px, max "
          f"{osc['resid_max_05s_px']:.1f} px; chain: mean step "
          f"{c05['mean_step_px_per_frame']:.2f}, max "
          f"{c05['max_step_px_per_frame']:.1f}, >10px: "
          f"{c05['frames_step_gt_10px']}, still "
          f"{c05['still_pct']:.0f}%", file=sys.stderr)
    print(f"per-frame mode (post-gate): "
          f"{[(c['t'], c['to']) for c in meta['mode_changes_frames']]}",
          file=sys.stderr)
    if args.zoom_max > 1.0:
        print(f"zoom: min {meta['zoom_min']:.3f}, "
              f"max {meta['zoom_max_used']:.3f}, "
              f"mean {meta['zoom_mean']:.3f}", file=sys.stderr)

    # v4: dump plan for re-rendering other transition candidates.
    if args.plan_dump:
        _dump_plan(plan, args.plan_dump)
        print(f"plan: {args.plan_dump}", file=sys.stderr)

    # 5. Render.
    n_written = render_v4(args.input, plan, info, args.out,
                          trans_mode=args.trans_mode,
                          trans_ease=args.trans_ease)
    print(f"render: {n_written} frames -> {args.out}", file=sys.stderr)

    # 6. Save track + report.
    if args.track_out:
        out = {"input": args.input, "info": info,
               "sample_fps": args.sample_fps,
               "activity_rate": True,
               "smooth_window": smooth_win,
               "anchor_cx": args.anchor_cx,
               "speak_thresh_rate": args.speak_thresh,
               "ema_alpha": args.ema_alpha,
               "switch_confirm_s": args.switch_confirm,
               "switch_margin": args.switch_margin,
               "x_gap": args.x_gap,
               "speak_thresh": args.speak_thresh,
               "split_enter_s": args.split_enter_s,
               "split_exit_s": args.split_exit_s,
               "min_single_s": args.min_single_s,
               "trans_s": args.trans_s,
               "trans_mode": args.trans_mode,
               "dead_zone_px": args.dead_zone_px,
               "pan_cap_px": args.pan_cap_px,
               "zoom_max": args.zoom_max,
               "clusters": [{"id": c["id"], "cx": c["cx"],
                             "n_faces": sum(
                                 1 for _, f in tracks[c["id"]] if f)}
                            for c in clusters],
               "sample_times": sample_times,
               "active_ids": active_ids,
               "switches": [{"t": t, "from": a, "to": b}
                            for t, a, b in switches],
               "mode": mode,
               "mode_changes": [{"t": t, "from": a, "to": b}
                                for t, a, b in mode_changes],
               "mode_changes_frames":
                   plan["meta"]["mode_changes_frames"],
               "median_window_s": args.median_window_s,
               "snap_thresh_px": args.snap_thresh_px,
               "snap_frames_single": plan["meta"]["snap_frames_single"],
               "snap_frames_top": plan["meta"]["snap_frames_top"],
               "snap_frames_bot": plan["meta"]["snap_frames_bot"],
               "centering": plan["meta"]["centering"],
               "centering_nosnap": plan["meta"]["centering_nosnap"],
               "oscillation": plan["meta"]["oscillation"],
               "speaking_count": speaking_count,
               "activities": {str(k): v for k, v in acts.items()},
               "activities_smooth": {str(k): v for k, v in acts_s.items()},
               "crop_x_per_frame": [round(float(x), 1)
                                    for x in plan["crop_x_s"]],
               "target_per_frame": [round(float(x), 1)
                                    for x in plan["target_c"]],
               "zoom_per_frame": [round(float(z), 4)
                                  for z in plan["zoom_s"]],
               "alpha_per_frame": [round(float(a), 3)
                                   for a in plan["alpha"]],
               "center_err_per_frame": [round(float(e), 1)
                                        for e in plan["center_err"]]}
        with open(args.track_out, "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=2)
        print(f"track: {args.track_out}", file=sys.stderr)
    if args.report_out:
        rep = dict(meta)
        rep["clusters"] = [{"id": c["id"], "cx": round(c["cx"], 1)}
                           for c in clusters]
        rep["switches"] = [{"t": round(t, 2), "from": a, "to": b}
                           for t, a, b in switches]
        rep["mode_changes"] = [{"t": round(t, 2), "from": a, "to": b}
                               for t, a, b in mode_changes]
        rep["active_ids"] = active_ids
        rep["mode"] = mode
        with open(args.report_out, "w", encoding="utf-8") as f:
            json.dump(rep, f, ensure_ascii=False, indent=2)
        print(f"report: {args.report_out}", file=sys.stderr)
    print("OK", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
