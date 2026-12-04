#!/usr/bin/env python3
"""smooth_track_v7.py — tracker v7: "HOOK NAIK + SNAP-ON-CUT" (perbaiki v6).

Keputusan pemilik repo (15:27 WIB): "Bangun v7 (benerin hook + centering) dulu."
Dua fokus v7:
  (1) HOOK (di ASS, bukan di script ini): "DULU DIPANGGIL CIPENG,
      PAK." menutupi mata/mulut pemuda panel ATAS selama 55 frame
      (t<3,5 dtk) saat split — hook MarginV 300 (y280-420) jatuh di
      wajah panel atas (pusat ~y480). Perbaikan: PINDAH hook ke atas
      sekali, MarginV 300 -> 60 (teks ~y60-180). Dipilih opsi (b)
      "pindah ke atas" (bukan (a) sembunyikan saat split — hook
      0-3,0 dtk hampir seluruhnya di split 0,4-3,2 dtk, jadi
      disembunyikan = hook hampir tidak pernah tampil; bukan (c)
      kecilkan + celah — tidak ada celah antar panel). Bukti posisi:
      wajah panel atas paling tinggi y_top=204 px (t=0,68, YuNet di
      final v6, 0 frame y_top<200) — hook y60-180 bersih ~24 px.
      Verifikasi 0 frame tabrakan wajah-hook dilakukan terpisah.
  (2) SNAP-ON-CUT (di script ini): centering v5/v6 REGRESI (track
      mean ~137 px, dalam ±40 px ~17-19%) karena EMA 0,05 + dead
      zone 25 + delay median ~0,38 dtk — crop telat ~0,5-0,8 dtk
      mengejar wajah setelah POTONGAN KAMERA (t=5 wajah masih ~260 px
      ke kanan; panel bawah t=8,2-9,04 wajah di tepi kanan, nyaris
      kepotong). Perbaikan: bila target cx LOMPAT >120 px antar frame
      berturut-turut (tanda potongan kamera) DENGAN pembicara aktif
      yang SAMA, crop LANGSUNG LOMPAT ke target baru (snap, tanpa
      EMA/dead zone/pan-cap) lalu TAHAN selama setengah jendela median
      (9 frame) selagi median mengejar. Snap bertepatan dengan cut
      sumber -> penonton tidak merasa loncat. Ganti pembicara TETAP
      pan halus (snap HANYA bila pembicara sama — perpindahan yang
      penonton ikuti harus halus). Diterapkan ke pusat single DAN
      pusat panel split (keduanya; panel: snap bila cx ATAU cy panel
      lompat >120 px — panel berbasis rank, tanpa syarat pembicara).
      Ambang 120 px (diuji 100/120/150 offline dari data v6 — 100 dan
      120 menangkap 14 cut yang sama, 150 kehilangan 2 cut 142-143 px;
      dipakai 120).
  (3) DIPERTAHANKAN dari v6: median filter 0,75 dtk, EMA 0,05, dead
      zone 25 px, pan-cap 15 px/frame, sampling wajah 5 fps + anchor
      klaster [591, 818], aktivitas RATE (thresh 2,5), hard cut
      trans_s=0, SFX 14x (di-mix belakangan), split + histeresis +
      min_single_s 1,0, gate per-frame, zoom cap 1,02/EMA 0,02,
      caption MarginV 135 (tepi bawah y~1785, 0 frame nutupin muka).

Pakai:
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
    """Muat smooth_track.py (v1) sebagai modul untuk fungsi reuse."""
    import importlib.util
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "smooth_track.py")
    spec = importlib.util.spec_from_file_location("smooth_track_mod", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def build_person_tracks(st, samples, x_gap=200, min_presence=0.4,
                        anchor_cx=None):
    """Klaster wajah jadi ORANG (semua klaster dipertahankan).

    Berbeda dari v1 (x_gap 300 + batasi 2 klaster): x_gap 200 memisahkan
    pemuda (~640) dan UNION WELL (~900); semua klaster dipertahankan
    supaya tiap orang punya track + aktivitas sendiri (perlu untuk
    centering yang benar + deteksi bicara barengan).
    Klaster dengan kehadiran < min_presence (fraksi sampel berwajah)
    dibuang — itu false positive tepi frame (mis. cx~121 / ~1087 yang
    hanya muncul 13-21% sampel).

    v6 — anchor_cx: bila diberikan (daftar cx, mis. [591, 818] dari
    v5), LEWATI clustering dan pakai pusat itu sebagai klaster.
    Alasan: clustering sensitif terhadap distribusi sampel — di 5 fps
    pusat bergeser ke [511, 759] (vs [591, 818] di 2 fps) sehingga
    wajah pemuda (~640) pindah klaster dan atribusi aktivitas
    (mode/switch) berubah total, padahal jendelanya SAMA dan orangnya
    SAMA. Anchor memastikan pengelompokan orang identik dengan v5
    (yang sudah dinilai pemilik repo 70/100); posisi 5 fps tetap dipakai
    untuk trajektori + median filter. Kembalikan (clusters, tracks).
    """
    reframe = st.load_reframe()
    all_faces = [f for s in samples for f in s["faces"]]
    if not all_faces:
        return [], {}
    if anchor_cx:
        # v6: pakai pusat klaster v5 (jendela + orang SAMA) — lewati
        # clustering agar pengelompokan orang identik dengan v5.
        clusters = [{"cx": float(cx)} for cx in sorted(anchor_cx)]
        print(f"anchor klaster: {[round(c['cx']) for c in clusters]} "
              f"(dari v5, bukan hasil clustering 5fps)",
              file=sys.stderr)
    else:
        clusters = reframe.cluster_speakers(all_faces, x_gap=x_gap)
        clusters = sorted(clusters, key=lambda c: c["cx"])
    # Hitung kehadiran per klaster (fraksi sampel yang punya wajah di
    # klaster itu) lalu buang yang jarang muncul.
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
    # Penugasan wajah -> klaster secara GREEDY per sampel: tiap wajah
    # ke klaster terdekat, satu wajah max satu klaster. TANPA batas
    # x_gap keras — wajah terdekat selalu dipilih walau di luar x_gap.
    # Ini memperbaiki target yang salah karena wajah ter-reject saat
    # camera cut / close-up (wajah pembicara bisa >200 px dari cx
    # klaster global, mis. pemuda t=9 yang 202 px dari cx 591).
    # Greedy by jarak memastikan tiap wajah ke klaster terdekatnya,
    # jadi tidak ada double-tracking (satu wajah dua klaster).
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
    """Aktivitas mulut per pembicara per sampel, DINORMALISASI PER DETIK (v6).

    Sama seperti st.compute_activities (Farneback flow di daerah mulut,
    deviasi dari gerakan kepala global), TAPI tiap nilai dibagi dt
    (detik) antara dua frame yang dipakai — aktivitas menjadi RATE
    (per detik), bukan per langkah sampel. Alasan: flow sebanding
    dengan dt — di 5 fps (dt 0,2 dtk) aktivitas mentah ~0,4x nilai
    2 fps (dt 0,5 dtk), sehingga speak-thresh absolut v5 (1,0) akan
    mematikan deteksi split. Dengan rate, skala aktivitas sebanding
    antar sample-rate dan speak-thresh 2,0 setara thresh 1,0 di v5.
    Bila wajah hilang sesaat, dt = t - t_prev_berwajah (bisa > 1 fps).
    Kembalikan {id: [rate per sampel]}.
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
    """Cy wajah orang cid pada waktu t (interpolasi linear antar sampel)."""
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
    """Haluskan seri target: DEAD ZONE + EMA + pan-cap (v3, kamera DIEM).

    Bila target bergerak < dead_zone_px dari posisi sekarang, TAHAN
    (tidak bergerak sama sekali) — kamera diam saat anggukan/geser
    kecil. Hanya bergerak bila target benar-benar pindah. EMA alpha
    kecil (0,08) membuat gerakan yang terjadi pun pelan. Pan-cap
    membatasi langkah per frame.
    Kembalikan array yang sudah dihaluskan (panjang sama).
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
    """Median filter jendela ganjil `win` (v5: filter osilasi kepala).

    Osilasi cepat (nod/shake/laugh ~2-4 Hz, periode 0,25-0,5 dtk)
    terfilter habis karena dalam jendela 0,75 dtk ada 1,5-3 siklus
    dan median jatuh di tengah ayunan. STEP (ganti pembicara /
    potongan kamera) DIPERTAHANKAN: untuk step, median beralih tepat
    di step (mayoritas jendela sudah di sisi baru) — tidak seperti
    moving average yang membuat ramp. Tepi di-pad dengan nilai tepi.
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
    """Rantai smoothing v5 (median -> dead zone -> EMA -> pan-cap)
    + SNAP-ON-CUT (v7).

    cut_frames = indeks frame tempat SNAP terjadi (potongan kamera):
    di frame itu `cur` langsung = target mentah (tanpa EMA/dead zone/
    pan-cap), lalu DITAHAN selama `hold_frames` frame berikutnya
    selagi median filter mengejar (median butuh ~setengah jendela
    untuk berbalik ke sisi baru — tanpa hold, EMA akan menarik `cur`
    kembali ke nilai median lama). Snap bertepatan dengan cut sumber
    -> penonton tidak merasa loncat. `cut_frames` dihitung pemanggil
    dari target mentah (lompatan > ambang + pembicara sama untuk
    single; lompatan cx/cy panel untuk split). Tanpa cut_frames,
    rantai ini identik dengan v5/v6 (dipakai untuk perbandingan
    centering sebelum-vs-sesudah snap).
    Kembalikan array yang sudah dihaluskan.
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
            # SNAP-ON-CUT (v7): lompat langsung ke target mentah
            # pasca-cut (nilai wajah nyata di shot baru), lalu tahan
            # selagi median mengejar.
            cur = target[i]
            hold_until = i + hold_frames
            out[i] = cur
            continue
        if i < hold_until:
            # Tahan diam — kamera DIEM selagi median berbalik.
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
    """Frame tempat target mentah LOMPAT > thresh_px antar frame.

    raw = seri target mentah per frame (cut-aware step). same_mask =
    boolean per frame (opsional): True bila frame ini boleh di-snap
    (untuk single: pembicara aktif sama dengan frame sebelumnya —
    ganti pembicara TETAP pan halus, jangan di-snap). Kembalikan
    list indeks frame (frame KE-2 dari lompatan = nilai baru).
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
    """Jumlah wajah YuNet PER FRAME pada seluruh video (v5: gate split).

    Satu pass sekuensial (baca frame berurutan, deteksi tiap frame).
    Kembalikan np.array int (panjang = jumlah frame). Dipakai untuk
    memajukan keluar-split tepat ke frame saat wajah kedua hilang
    (perbaiki ekor split f395 v4 — grid sampel 0,5 dtk terlalu kasar).
    """
    import cv2
    import numpy as np
    reframe = st.load_reframe()
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise RuntimeError(f"tidak bisa membuka video: {video_path}")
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
    """Nilai wajah (cx/cy) pada waktu t TANPA interpolasi melintasi cut (v3).

    tr = [(t, face|None)], get_val(face) -> float. Bila dua sampel nyata
    berurutan lompat > cut_thresh px, itu potongan kamera — JANGAN
    interpolasi di antaranya (pakai nilai sampel yang lebih dekat
    waktunya, step). Bila tidak ada lompatan, interpolasi linear biasa.
    Ini memperbaiki target yang salah di v2 (mis. t=5: target 619 vs
    wajah nyata 703 karena interpolasi melintasi cut).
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
    # Ada potongan antara rt[j] dan rt[j+1]?
    if abs(rv[j + 1] - rv[j]) > cut_thresh:
        # Potongan — pakai sampel yang lebih dekat waktunya (step).
        if (t - rt[j]) <= (rt[j + 1] - t):
            return float(rv[j])
        return float(rv[j + 1])
    return float(np.interp(t, rt, rv))


def face_cx_cy_cutaware(tracks, cid, t, cut_thresh=120.0):
    """(cx, cy) wajah orang cid pada waktu t, cut-aware (v3)."""
    tr = tracks[cid]
    cx = face_val_cutaware(
        tr, t, lambda f: f["x"] + f["w"] / 2, cut_thresh)
    cy = face_val_cutaware(
        tr, t, lambda f: f["y"] + f["h"] / 2, cut_thresh)
    return cx, cy


def active_person_series(clusters, acts_smooth, sample_times,
                         switch_confirm_s=0.8, margin=1.3):
    """Orang aktif per sampel dengan histeresis (generalisasi v1 ke N orang).

    Pindah hanya bila orang lain lebih aktif (x margin) secara konsisten
    selama switch_confirm_s. Kembalikan (active_ids, switches).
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
    """Mode SINGLE/SPLIT per sampel dengan histeresis.

    Bicara = aktivitas mulut halus > speak_thresh. Masuk SPLIT bila >=2
    orang bicara selama split_enter_s; keluar ke SINGLE bila <2 bicara
    selama split_exit_s. Kembalikan (mode, mode_changes, speaking_count)
    — mode = ['single'/'split' per sampel], mode_changes = [(t, dari, ke)].

    v3: minimum durasi single (min_single_s) — run 'single' yang lebih
    pendek dari itu (dan diapit split di kedua sisi) digabung menjadi
    'split'. Mencegah toggling cepat (v2: jeda single 0,48 dtk di
    t=15,84-16,32 < durasi transisi 0,5 dtk -> dua transisi tumpang
    tindih, ghosting lebih lama). Hanya run interior yang digabung;
    run single di awal/akhir klip dibiarkan.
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
    # v3: gabungkan run single interior yang lebih pendek dari
    # min_single_s menjadi split, lalu hitung ulang changes.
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
    """Alpha transisi (v4): 0 = single penuh, 1 = split penuh.

    Ramp linear selama trans_s di sekitar tiap perubahan mode.
    trans_s <= 0 -> hard cut (alpha biner langsung dari mode_f).
    Dipakai build_v5_plan dan render-ulang dari plan yang didump
    (tiap kandidat boleh punya trans_s sendiri).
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
    """Rencana per frame: mode, alpha transisi, pusat crop, zoom.

    SINGLE: pusat = cx wajah orang aktif (interpolasi), MEDIAN FILTER
      0,75 dtk -> DEAD ZONE 25 px -> EMA 0,05 -> pan-cap 15 px/frame.
      Crop 405x720 (720p) -> 1080x1920. Median filter membuang osilasi
      kepala (geleng/angguk/ketawa ~2-4 Hz) sehingga crop diam di
      POSISI DASAR orang; step (ganti pembicara / cut) dipertahankan
      median (bukan moving average). Dead zone + EMA pelan membuat
      gerakan yang lolos pun stabil. Inisialisasi crop-x = target
      frame pertama (median).
    SPLIT: panel ATAS = orang bicara cx terkecil, BAWAH = cx terbesar.
      Tiap panel crop 540x480 berpusat (cx, cy) wajahnya -> 1080x960.
      Pusat panel juga median-filter + dead zone + EMA (kamera diem
      juga di split). Zoom per panel dari aktivitas orangnya.
    Transisi: HARD CUT (trans_s=0, alpha biner) — terbersih di v4.
    Gate split PER-FRAME (v5): setelah gate 2-dari-3 sampel, tiap
      transisi split->single dimajukan ke frame pertama dengan 3
      frame berturut-turut <2 wajah (YuNet per frame) — ekor split
      f395 v4 hilang.
    Kembalikan dict rencana + metrik (centering, mode, pan, still,
    osilasi, perbandingan jendela median).
    """
    import numpy as np
    fps, dur, fw, fh = info["fps"], info["duration"], info["w"], info["h"]
    crop_w = int(round(fh * OUT_W / OUT_H))
    n = int(math.ceil(dur * fps))
    ids = [c["id"] for c in clusters]
    stimes = np.asarray(sample_times, dtype=float)

    # --- target cx/cy per frame per orang (cut-aware) ---
    def face_at(cid, t):
        # Cut-aware (v3): JANGAN interpolasi melintasi potongan kamera.
        # Bila dua sampel nyata lompat >120 px, itu cut — pakai nilai
        # sampel terdekat (step), bukan nilai tengah hasil interpolasi
        # (v2: target 619 padahal wajah nyata 703).
        cx, cy = face_cx_cy_cutaware(tracks, cid, t)
        return cx, cy

    # --- aktivitas halus per orang, interpolasi per frame ---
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
    # Gate split pada jumlah wajah NYATA per frame (v3): bila sampel
    # terdekat hanya punya <2 wajah, paksa single — tidak bisa split
    # kalau cuma 1 orang di layar (v2 masalah #4: t=5 mode split tapi
    # video close-up 1 wajah -> dua panel Praz). Gate ini hanya
    # memaksa split->single (tidak pernah menciptakan split), jadi aman.
    # Robust: mayoritas 2-dari-3 sampel (j-1, j, j+1) — 1 sampel
    # false-positive YuNet (mis. helm biru dikira wajah) tidak lagi
    # meloloskan split di close-up 1 orang (t=16 v3 awal: Praz 3x).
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
            print(f"gate wajah: {gated} frame split -> single "
                  f"(mayoritas 2-dari-3 sampel <2 wajah)",
                  file=sys.stderr)
    # Gate split PER-FRAME (v5): YuNet tiap frame pada seluruh
    # jendela, lalu tiap transisi split->single dimajukan ke frame
    # pertama dengan 3 frame berturut-turut <2 wajah — tepat saat
    # wajah kedua hilang dari layar (perbaiki ekor split f395 v4:
    # grid sampel 0,5 dtk membuat split keluar 0,3 dtk terlambat,
    # Praz tampil di dua panel). Hanya memajukan keluar-split (tidak
    # pernah menunda), dan hanya di dalam blok split yang sama
    # (jendela mundur maks 1,2 dtk). Bila tidak ada frame <2 wajah
    # di jendela, transisi tetap di tempat semula.
    if video_path and model_path:
        face_counts = None
        try:
            counts = per_frame_face_counts(st, video_path, model_path)
            face_counts = counts
            print(f"gate per-frame: {len(counts)} frame dideteksi, "
                  f"wajah/frame min {int(counts.min())} "
                  f"maks {int(counts.max())}", file=sys.stderr)
        except Exception as e:
            print(f"gate per-frame GAGAL ({e}) — pakai gate "
                  f"2-dari-3 saja", file=sys.stderr)
            counts = None
        if counts is not None and len(counts) == n:
            moved = []
            i = 1
            while i < n:
                if mode_f[i - 1] == "split" and mode_f[i] == "single":
                    # Awal blok split ini (scan mundur).
                    blk_start = i - 1
                    while blk_start > 0 and mode_f[blk_start - 1] == "split":
                        blk_start -= 1
                    lo = max(blk_start, i - int(round(1.2 * fps)))
                    # Frame pertama dengan 3 berturut-turut <2 wajah.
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
                print(f"gate per-frame: {len(moved)} keluar-split "
                      f"dimajukan (frame): "
                      f"{[(a, b) for a, b in moved]}", file=sys.stderr)
    # Alpha: 0 = single penuh, 1 = split penuh. Ramp linear selama
    # trans_s di sekitar tiap perubahan mode (v4: compute_alpha —
    # trans_s 0 = hard cut). change_frames dipakai juga di bawah
    # (jendela settle) — hitung di sini, sekali.
    change_frames = []
    for i in range(1, n):
        if mode_f[i] != mode_f[i - 1]:
            change_frames.append((i, mode_f[i]))
    alpha = compute_alpha(mode_f, change_frames, n, fps, trans_s)

    # --- pusat single: MEDIAN FILTER + DEAD ZONE + EMA + pan-cap ---
    target_c = np.zeros(n, dtype=float)
    for i in range(n):
        t = i / fps
        j = int(np.searchsorted(sample_times, t, side="right")) - 1
        j = max(0, min(len(active_ids) - 1, j))
        cid = active_ids[j]
        cx, _ = face_at(cid, t)
        target_c[i] = cx if cx is not None else fw / 2
    # MEDIAN FILTER (v5) pada target SEBELUM dead zone/EMA: buang
    # osilasi kepala (geleng/angguk/ketawa ~2-4 Hz) — crop ikut
    # POSISI DASAR orang. Step (ganti pembicara / cut) dipertahankan
    # median. Lalu dead zone 25 px (tahan bila target masih dekat —
    # kamera DIAM), EMA 0,05 (pelan + stabil), pan-cap 15.
    median_win = max(1, int(round(median_window_s * fps)))
    if median_win % 2 == 0:
        median_win += 1
    target_med = median_filter(target_c, median_win)
    # --- SNAP-ON-CUT (v7): pusat single ---
    # Pembicara aktif per frame (untuk syarat "pembicara sama").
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
    hold_frames = median_win // 2  # median butuh ~setengah jendela
    # untuk berbalik ke sisi baru; selama itu crop DITAHAN.
    smooth_c = smooth_chain(target_c, median_win, ema_alpha,
                            dead_zone_px, pan_cap_px,
                            cut_frames=cut_single,
                            hold_frames=hold_frames)
    # Rantai TANPA snap (v6) — untuk perbandingan centering
    # sebelum-vs-sesudah snap pada data yang sama.
    smooth_c_nosnap = smooth_chain(target_c, median_win, ema_alpha,
                                   dead_zone_px, pan_cap_px)
    if cut_single:
        print(f"snap-on-cut single: {len(cut_single)} cut "
              f"(ambang {snap_thresh_px:.0f} px): "
              f"{[(f, round(f / fps, 2)) for f in cut_single]}",
              file=sys.stderr)
    # --- bukti filter osilasi (v5): seberapa besar osilasi yang ---
    # dibuang median + perbandingan jendela 0,75 vs 0,5 dtk pada
    # rantai yang sama (tanpa render ulang). Residual = target mentah
    # minus target median = ayunan kepala yang terfilter.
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
    # Perbandingan jendela: rantai yang sama dengan median 0,5 dtk.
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
    # Metrik rantai 0,5 dtk (untuk perbandingan — crop-x dihitung
    # dari smooth_c_05 dengan zoom yang sama seperti rantai utama;
    # zoom_s dihitung di bawah, jadi bandingkan langkah pusat saja).
    d_05 = np.abs(np.diff(smooth_c_05))
    osc_stats["chain_05s"] = {
        "mean_step_px_per_frame": float(d_05.mean()),
        "max_step_px_per_frame": float(d_05.max()),
        "frames_step_gt_10px": int((d_05 > 10).sum()),
        "still_pct": float((d_05 == 0).mean() * 100),
    }
    # Zoom single dari aktivitas orang aktif.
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

    # --- panel split: 2 orang bicara teratas (by aktivitas), kiri=atas ---
    # Per frame, pilih 2 orang dengan aktivitas tertinggi.
    top_cx = np.zeros(n, dtype=float)
    top_cy = np.zeros(n, dtype=float)
    bot_cx = np.zeros(n, dtype=float)
    bot_cy = np.zeros(n, dtype=float)
    zoom_top = np.ones(n, dtype=float)
    zoom_bot = np.ones(n, dtype=float)
    for i in range(n):
        t = i / fps
        # 2 orang teratas by aktivitas saat ini
        ranked = sorted(ids, key=lambda cid: act_f[cid][i], reverse=True)[:2]
        if len(ranked) < 2:
            # Fallback: pakai 2 klaster pertama (bila hanya 1 orang).
            ranked = (ranked + ids)[:2] if ids else [0, 0]
        # Urutkan by cx: kecil -> ATAS, besar -> BAWAH.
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
            # Zoom per panel dihitung terpisah (EMA per panel).
            pass  # diisi di bawah (butuh loop berurutan)
    # Haluskan pusat panel split (v5): MEDIAN FILTER + dead zone +
    # EMA — panel tidak goyang saat kepala geleng/angguk/ketawa
    # (osilasi yang sama seperti di single). Pakai rantai yang sama
    # seperti pusat single (median jendela sama, EMA 0,05, dead zone
    # 25 px, pan-cap 15). Tanpa ini, panel mengikuti posisi wajah
    # mentah per frame -> goyang.
    # v7 — SNAP-ON-CUT untuk panel: panel berbasis rank cx (bukan
    # orang tetap), jadi snap bila cx ATAU cy panel itu lompat
    # > ambang (potongan kamera; pertukaran rank juga diskontinuitas
    # yang lebih baik di-snap daripada panel saling melintas).
    # Simpan seri mentah dulu (cut dihitung dari seri mentah).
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
        print(f"snap-on-cut panel: atas {len(cut_top)} cut "
              f"{[(f, round(f / fps, 2)) for f in cut_top]}, "
              f"bawah {len(cut_bot)} cut "
              f"{[(f, round(f / fps, 2)) for f in cut_bot]}",
              file=sys.stderr)
    # Zoom per panel (EMA berurutan).
    if zoom_max and zoom_max > 1.0:
        zt_cur, zb_cur = 1.0, 1.0
        for i in range(n):
            # aktivitas orang panel atas/bawah saat ini (by cx rank)
            # dipakai pendekatan: zoom dari aktivitas tertinggi kedua orang
            # (panel atas = orang kiri, bawah = orang kanan) — hitung dari
            # act_f orang yang bersangkutan via pair yang sama.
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

    # --- metrik ---
    # Crop-x single (untuk statistik pan).
    eff_w = crop_w / zoom_s
    crop_x_s = np.clip(smooth_c - eff_w / 2, 0, fw - eff_w)
    d = np.abs(np.diff(crop_x_s))
    # v7 — langkah PAN diukur TANPA langkah snap: lompatan snap
    # (crop melompat ke target baru tepat di cut sumber) BUKAN
    # goyangan — penonton tidak merasakannya sebagai loncat.
    # Langkah snap = langkah MASUK ke frame snap (d[f-1]).
    snap_step_mask = np.zeros(len(d), dtype=bool)
    for f in cut_single:
        if 0 < f <= len(d):
            snap_step_mask[f - 1] = True
    d_pan = d[~snap_step_mask] if (~snap_step_mask).any() else d
    snap_jumps = [float(abs(smooth_c[f] - smooth_c[f - 1]))
                  for f in cut_single if 0 < f < n]
    # v3 — "waktu kamera diem": fraksi frame di mana pusat crop
    # (smooth_c) TIDAK BERGERAK SAMA SEKALI dari frame sebelumnya
    # (dead zone menahan posisi persis). Diukur pada frame SINGLE
    # (kamera tunggal yang ditampilkan) dan keseluruhan. Target
    # >60% frame diem.
    dc = np.abs(np.diff(smooth_c))
    single_mask_all = np.asarray(mode_f) == "single"
    still_single = (dc == 0) & single_mask_all[1:]
    still_all = (dc == 0)
    still_pct_single = float(still_single.mean() * 100) \
        if still_single.size else 0.0
    still_pct_all = float(still_all.mean() * 100) \
        if still_all.size else 0.0
    # Centering: jarak cx wajah orang aktif (output px) vs tengah (540),
    # hanya di frame SINGLE yang sudah settle (di luar masa pan: bukan
    # 0,5 dtk setelah ganti pembicara / ganti mode).
    switch_frames = set()
    for (t, a, b) in []:
        pass
    # Frame settle: bukan dalam 1,0 dtk setelah switch pembicara atau
    # perubahan mode. 1,0 dtk (bukan 0,5) karena pan-cap 15 px/frame
    # butuh ~1,1 dtk untuk menempuh pan ~394 px antar pembicara; frame
    # di dalam masa pan belum settle dan tidak dihitung di metrik.
    settle_mask = np.ones(n, dtype=bool)
    for i in range(1, n):
        if active_ids[min(i, len(active_ids) - 1)] != active_ids[max(0, min(i - 1, len(active_ids) - 1))]:
            pass
    # Tandai jendela 1,0 dtk setelah tiap switch (pembicara & mode).
    def mark_unsettle(frame_list):
        for f in frame_list:
            lo = max(0, f)
            hi = min(n, f + int(round(1.0 * fps)))
            settle_mask[lo:hi] = False
    # Switch pembicara (dari active_ids per sampel -> frame).
    prev = active_ids[0] if active_ids else None
    for si, cid in enumerate(active_ids):
        if cid != prev:
            mark_unsettle([int(round(sample_times[si] * fps))])
            prev = cid
    for (cf, _) in change_frames:
        mark_unsettle([cf])
    # Error centering (output px): |face_cx - pusat_crop| * skala.
    # v7: hitung untuk rantai SNAP dan TANPA SNAP (perbandingan
    # sebelum-vs-sesudah pada data yang sama).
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
    # Durasi mode.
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
    """Tempel src_panel (1080x960) ke dst (1080x1920) pada offset
    vertikal y_off. Menangani clipping bila panel sebagian di luar
    layar (saat slide masuk/keluar)."""
    h, w = src_panel.shape[:2]
    y0 = max(0, y_off)
    y1 = min(OUT_H, y_off + h)
    if y1 <= y0:
        return
    sy0 = y0 - y_off
    sy1 = y1 - y_off
    dst[y0:y1, 0:w] = src_panel[sy0:sy1, 0:w]


def _scale_center(frame, scale):
    """Skala frame di sekitar pusat, crop kembali ke ukuran asal (v4)."""
    import cv2
    h, w = frame.shape[:2]
    nw, nh = max(2, int(round(w * scale))), max(2, int(round(h * scale)))
    resized = cv2.resize(frame, (nw, nh), interpolation=cv2.INTER_LINEAR)
    x0 = (nw - w) // 2
    y0 = (nh - h) // 2
    return resized[y0:y0 + h, x0:x0 + w]


def _zoomblur_blend(out_view, in_view, p):
    """Transisi zoom-blur (v4): crossfade + scale punch + blur ringan.

    p = progress transisi 0..1. View keluar membesar 1,0 -> 1,05,
    view masuk mengecil 1,05 -> 1,0 — mata membaca "pindah kamera",
    bukan dissolve. Blur (sigma maks 3) memuncak di tengah transisi
    dan nol di ujung — frame settle tetap bersih.
    """
    import cv2
    import math
    punch = math.sin(math.pi * p)  # 0 di ujung, 1 di tengah
    out_s = _scale_center(out_view, 1.0 + 0.05 * p)
    in_s = _scale_center(in_view, 1.05 - 0.05 * p)
    if punch > 0.05:
        sigma = 3.0 * punch
        out_s = cv2.GaussianBlur(out_s, (0, 0), sigma)
        in_s = cv2.GaussianBlur(in_s, (0, 0), sigma)
    return cv2.addWeighted(out_s, 1.0 - p, in_s, p, 0)


def render_v4(input_path, plan, info, out_path, trans_mode="slide",
              trans_ease=False):
    """Render v4: single / split / transisi, per frame (OpenCV).

    SINGLE (alpha=0): crop 405x720 (zoom) berpusat smooth_c -> 1080x1920.
    SPLIT (alpha=1): 2 panel 1080x960; panel atas crop 540x480 di
      (top_cx, top_cy), bawah di (bot_cx, bot_cy) -> tiap 1080x960.
    Transisi (0<alpha<1) — v4, empat kandidat (trans_s ~0,2-0,25 dtk):
      "slide": panel geser vertikal (v3), + trans_ease = smoothstep
        pada posisi slide (masuk-keluar mulus, fase 3-susun lebih cepat).
      "zoomblur": crossfade + scale punch 5% + blur ringan (sigma<=3).
      "xfade": crossfade polos (v2, tapi trans_s pendek 0,2 dtk).
      "cut": hard cut sesuai mode frame ini (trans_s=0 -> alpha biner).
    Kembalikan jumlah frame yang ditulis.
    """
    import cv2
    import numpy as np
    fh, fw = info["h"], info["w"]
    crop_w = plan["crop_w"]
    cap = cv2.VideoCapture(input_path)
    if not cap.isOpened():
        raise RuntimeError(f"tidak bisa membuka video: {input_path}")
    fps = info["fps"]
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    vw = cv2.VideoWriter(out_path, fourcc, fps, (OUT_W, OUT_H))
    if not vw.isOpened():
        cap.release()
        raise RuntimeError(f"tidak bisa membuka writer: {out_path}")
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
            # SLIDE (v3/v4): single di bawah; panel ATAS geser turun
            # dari atas, panel BAWAH geser naik dari bawah. Tanpa
            # blending. v4: trans_ease = smoothstep pada posisi slide
            # (masuk-keluar mulus, fase 3-susun lewat lebih cepat).
            out = single.copy()
            ae = a * a * (3.0 - 2.0 * a) if trans_ease else a
            top_y = int(round(-PANEL_H * (1.0 - ae)))
            _blit_panel(out, split[0:PANEL_H], top_y)
            bot_y = int(round(PANEL_H + PANEL_H * (1.0 - ae)))
            _blit_panel(out, split[PANEL_H:OUT_H], bot_y)
            vw.write(out)
        elif trans_mode == "zoomblur":
            # ZOOM-BLUR (v4): crossfade + scale punch + blur ringan.
            # Mata membaca "pindah kamera", bukan dissolve.
            entering = plan["mode_f"][i] == "split"
            p = a if entering else 1.0 - a
            if entering:
                out_v, in_v = single, split
            else:
                out_v, in_v = split, single
            vw.write(_zoomblur_blend(out_v, in_v, p))
        elif trans_mode == "cut":
            # HARD CUT (v4): tulis sesuai mode frame ini (tanpa ramp).
            vw.write(split if plan["mode_f"][i] == "split" else single)
        else:
            # xfade (seperti v2; v4 pakai trans_s pendek 0,2 dtk).
            blended = cv2.addWeighted(single, 1.0 - a, split, a, 0)
            vw.write(blended)
        n_written += 1
        i += 1
    cap.release()
    vw.release()
    return n_written
    return i


def _dump_plan(plan, path):
    """Simpan rencana per frame (npz) untuk render ulang (v4)."""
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
    """Muat rencana dari npz; alpha dihitung ulang utk trans_s ini (v4)."""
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
                    help="v6: 5,0 fps (v5: 2,0) — sampling rapat agar "
                         "median filter menangkap osilasi kepala 2-4 Hz "
                         "(geleng/angguk/ketawa)")
    ap.add_argument("--ema-alpha", type=float, default=0.05,
                    help="v5: 0,05 (v4: 0,08) — respons lebih lambat + "
                         "lebih stabil, bersama median filter")
    ap.add_argument("--median-window-s", type=float, default=0.75,
                    help="v5: jendela median filter pada target cx "
                         "(0,75 dtk = 19 frame @25fps) — buang osilasi "
                         "kepala geleng/angguk/ketawa, pertahankan step")
    ap.add_argument("--snap-thresh-px", type=float, default=120.0,
                    help="v7: ambang snap-on-cut (px) — target mentah "
                         "lompat > ini antar frame berturut-turut DENGAN "
                         "pembicara aktif sama = potongan kamera -> crop "
                         "langsung lompat ke target (tanpa EMA/dead zone/"
                         "pan-cap), lalu tahan setengah jendela median. "
                         "Ganti pembicara TETAP pan halus (tidak di-snap). "
                         "Diuji offline dari data v6: 100 dan 120 "
                         "menangkap 14 cut yang sama, 150 kehilangan 2 "
                         "cut 142-143 px — dipakai 120.")
    ap.add_argument("--switch-confirm", type=float, default=0.8)
    ap.add_argument("--switch-margin", type=float, default=1.3)
    ap.add_argument("--x-gap", type=float, default=200.0,
                    help="Jarak x minimum antar klaster orang (200 = "
                         "pemuda & UNION WELL terpisah)")
    ap.add_argument("--anchor-cx", type=float, nargs="+", default=None,
                    help="v6: pusat klaster dari v5 (mis. 591 818) — "
                         "pakai ini sebagai klaster, lewati clustering. "
                         "Menjaga pengelompokan orang identik dengan v5 "
                         "saat sampling naik ke 5fps")
    ap.add_argument("--speak-thresh", type=float, default=2.5,
                    help="v6: aktivitas mulut RATE (per detik) di atas "
                         "ini = bicara. 2,5 dipilih dari kalibrasi probe "
                         "(v5: 1,0 mentah @2fps; rate 5fps ~4x skala "
                         "mentah 2fps karena aliasing osilasi) — "
                         "menghasilkan 4 blok split (vs 5 di v5)")
    ap.add_argument("--min-presence", type=float, default=0.4,
                    help="Fraksi sampel minimum agar klaster dianggap "
                         "orang (buang false positive tepi frame)")
    ap.add_argument("--split-enter-s", type=float, default=0.5,
                    help="Detik >=2 bicara sebelum masuk mode split")
    ap.add_argument("--split-exit-s", type=float, default=0.8,
                    help="Detik <2 bicara sebelum kembali single")
    ap.add_argument("--trans-s", type=float, default=0.25,
                    help="Durasi transisi single<->split (v4: 0,2-0,25; "
                         "0 = hard cut)")
    ap.add_argument("--trans-mode", default="slide",
                    choices=["slide", "xfade", "zoomblur", "cut"],
                    help="Jenis transisi v4: slide (v3 + --trans-ease), "
                         "xfade (v2, trans_s pendek), zoomblur "
                         "(crossfade + scale punch + blur), cut (hard cut)")
    ap.add_argument("--trans-ease", action="store_true",
                    help="v4: easing smoothstep pada posisi slide")
    ap.add_argument("--plan-dump", default=None,
                    help="v4: simpan rencana per frame (npz) untuk "
                         "render ulang kandidat transisi lain")
    ap.add_argument("--plan-load", default=None,
                    help="v4: muat rencana dari npz (skip sampling + "
                         "plan, langsung render) — trans-s/trans-mode "
                         "boleh beda dari run aslinya")
    ap.add_argument("--dead-zone-px", type=float, default=25.0,
                    help="v5: 25 px (v4: 20 px) — gerakan target < ini "
                         "px dari posisi crop saat ini diabaikan — "
                         "kamera DIAM (anggukan kuat >20 px ikut "
                         "tertahan)")
    ap.add_argument("--min-single-s", type=float, default=1.0,
                    help="v3: durasi minimum mode single (gabungkan run "
                         "single interior yang lebih pendek — cegah "
                         "toggling cepat + transisi tumpang tindih)")
    ap.add_argument("--pan-cap-px", type=float, default=15.0)
    ap.add_argument("--zoom-max", type=float, default=1.02)
    ap.add_argument("--zoom-ema-alpha", type=float, default=0.02)
    ap.add_argument("--zoom-ref", type=float, default=2.5)
    ap.add_argument("--out", required=True)
    ap.add_argument("--track-out", default=None)
    ap.add_argument("--report-out", default=None)
    args = ap.parse_args()

    # v4: render-ulang dari plan yang sudah didump (skip sampling +
    # plan — trans-s / trans-mode boleh beda dari run aslinya).
    if args.plan_load:
        st = load_smooth_track()
        info = st.ffprobe_info(args.input)
        plan = _load_plan(args.plan_load, args.trans_s, info["fps"])
        print(f"plan dimuat: {args.plan_load} "
              f"(trans_s={args.trans_s}, mode={args.trans_mode})",
              file=sys.stderr)
        n_written = render_v4(args.input, plan, info, args.out,
                              trans_mode=args.trans_mode,
                              trans_ease=args.trans_ease)
        print(f"render: {n_written} frame -> {args.out}", file=sys.stderr)
        return 0

    import cv2
    st = load_smooth_track()
    reframe = st.load_reframe()
    model = reframe.find_model(args.model)
    if not model:
        print("GAGAL: model YuNet tidak ditemukan.", file=sys.stderr)
        return 2
    info = st.ffprobe_info(args.input)
    print(f"input: {info['w']}x{info['h']} {info['fps']:.2f}fps "
          f"{info['duration']:.2f} dtk", file=sys.stderr)

    # 1. Sampel wajah + frame.
    samples, _ = st.sample_speakers(args.input, model, args.sample_fps)
    n_face = sum(1 for s in samples if s["faces"])
    print(f"sampel: {len(samples)}, {n_face} berwajah", file=sys.stderr)
    if not samples or n_face == 0:
        print("GAGAL: tidak ada wajah terdeteksi.", file=sys.stderr)
        return 2

    # 2. Klaster orang + track (v6: anchor ke pusat v5 bila diminta).
    clusters, tracks = build_person_tracks(
        st, samples, x_gap=args.x_gap, min_presence=args.min_presence,
        anchor_cx=args.anchor_cx)
    print(f"orang terdeteksi: {len(clusters)} "
          f"(cx: {[round(c['cx']) for c in clusters]})", file=sys.stderr)
    for c in clusters:
        got = sum(1 for _, f in tracks[c["id"]] if f)
        print(f"  orang {c['id']}: cx~{c['cx']:.0f}, "
              f"{got}/{len(tracks[c['id']])} sampel berwajah", file=sys.stderr)

    # 3. Aktivitas mulut (RATE per detik, v6) + orang aktif + mode.
    sample_times = [s["t"] for s in samples]
    acts = compute_activities_rate(st, cv2, samples, clusters, tracks)
    # Jendela smooth ~1,5 dtk (v5: window=3 @2fps = 1,5 dtk) — di 5 fps
    # window 3 cuma 0,6 dtk (terlalu berisik); pakai ganjil terdekat
    # dari 1,5 * sample_fps (= 7 @5fps = 1,4 dtk).
    smooth_win = max(3, int(round(1.5 * args.sample_fps)))
    if smooth_win % 2 == 0:
        smooth_win += 1
    print(f"jendela smooth aktivitas: {smooth_win} sampel "
          f"({smooth_win / args.sample_fps:.1f} dtk)", file=sys.stderr)
    acts_s = {cid: st.smooth_series(v, window=smooth_win)
              for cid, v in acts.items()}
    for cid in acts:
        import numpy as np
        print(f"  aktivitas orang {cid}: mean {np.mean(acts[cid]):.3f}, "
              f"max {np.max(acts[cid]):.3f}", file=sys.stderr)
    active_ids, switches = active_person_series(
        clusters, acts_s, sample_times,
        switch_confirm_s=args.switch_confirm, margin=args.switch_margin)
    print(f"orang aktif: {len(switches)} kali pindah: "
          f"{[(round(t, 1), a, b) for t, a, b in switches]}", file=sys.stderr)
    mode, mode_changes, speaking_count = mode_series(
        clusters, acts_s, sample_times, speak_thresh=args.speak_thresh,
        split_enter_s=args.split_enter_s, split_exit_s=args.split_exit_s,
        min_single_s=args.min_single_s)
    n_split = sum(1 for m in mode if m == "split")
    _dt = (sample_times[1] - sample_times[0]) if len(sample_times) > 1 \
        else 0.5
    print(f"mode: split {n_split}/{len(mode)} sampel "
          f"({n_split * _dt:.1f} dtk), perubahan: "
          f"{[(round(t, 1), a, b) for t, a, b in mode_changes]}",
          file=sys.stderr)

    # 4. Rencana per frame (v5: median filter + gate per-frame;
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
    print(f"kehalusan: max step {meta['max_step_px_per_frame']:.1f} px/frame, "
          f"mean {meta['mean_step_px_per_frame']:.2f}, "
          f">10px: {meta['frames_step_gt_10px']}, "
          f">20px: {meta['frames_step_gt_20px']}", file=sys.stderr)
    print(f"kamera diem: {meta['still_pct_single']:.0f}% frame single "
          f"diem ({meta['frames_still_single']}/"
          f"{meta['frames_single']}), keseluruhan "
          f"{meta['still_pct_all']:.0f}%", file=sys.stderr)
    print(f"centering (settle): mean {meta['centering']['mean_px']:.1f} px, "
          f"max {meta['centering']['max_px']:.1f} px, "
          f"dalam +-40px: {meta['centering']['pct_within_40px']:.0f}% "
          f"({meta['centering']['frames_within_40px']}/"
          f"{meta['centering']['frames_settled']} frame)", file=sys.stderr)
    print(f"snap-on-cut: single {meta['n_snaps_single']} cut, "
          f"panel atas {meta['n_snaps_top']}, bawah "
          f"{meta['n_snaps_bot']} (ambang "
          f"{meta['snap_thresh_px']:.0f} px); centering TANPA snap: "
          f"mean {meta['centering_nosnap']['mean_px']:.1f} px, "
          f"dalam +-40px: "
          f"{meta['centering_nosnap']['pct_within_40px']:.0f}% "
          f"-> DENGAN snap: mean "
          f"{meta['centering']['mean_px']:.1f} px, dalam +-40px: "
          f"{meta['centering']['pct_within_40px']:.0f}%",
          file=sys.stderr)
    print(f"mode durasi: single {meta['single_seconds']:.1f} dtk, "
          f"split {meta['split_seconds']:.1f} dtk", file=sys.stderr)
    osc = meta["oscillation"]
    print(f"osilasi kepala (median {osc['median_window_s']} dtk): "
          f"resid mean {osc['resid_mean_px']:.1f} px, "
          f"max {osc['resid_max_px']:.1f} px, "
          f"p95 {osc['resid_p95_px']:.1f} px; "
          f"segmen osilasi >10px: {osc['n_osc_segments']} "
          f"{osc['osc_segments_gt10px']}", file=sys.stderr)
    c05 = osc["chain_05s"]
    print(f"jendela median 0,5 dtk (banding): resid mean "
          f"{osc['resid_mean_05s_px']:.1f} px, max "
          f"{osc['resid_max_05s_px']:.1f} px; rantai: mean step "
          f"{c05['mean_step_px_per_frame']:.2f}, max "
          f"{c05['max_step_px_per_frame']:.1f}, >10px: "
          f"{c05['frames_step_gt_10px']}, diem "
          f"{c05['still_pct']:.0f}%", file=sys.stderr)
    print(f"mode per-frame (pasca gate): "
          f"{[(c['t'], c['to']) for c in meta['mode_changes_frames']]}",
          file=sys.stderr)
    if args.zoom_max > 1.0:
        print(f"zoom: min {meta['zoom_min']:.3f}, "
              f"max {meta['zoom_max_used']:.3f}, "
              f"mean {meta['zoom_mean']:.3f}", file=sys.stderr)

    # v4: dump plan untuk render ulang kandidat transisi lain.
    if args.plan_dump:
        _dump_plan(plan, args.plan_dump)
        print(f"plan: {args.plan_dump}", file=sys.stderr)

    # 5. Render.
    n_written = render_v4(args.input, plan, info, args.out,
                          trans_mode=args.trans_mode,
                          trans_ease=args.trans_ease)
    print(f"render: {n_written} frame -> {args.out}", file=sys.stderr)

    # 6. Simpan track + laporan.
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
        print(f"laporan: {args.report_out}", file=sys.stderr)
    print("OK", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
