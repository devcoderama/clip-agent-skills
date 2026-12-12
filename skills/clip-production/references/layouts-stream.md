# Layout — v3 Split + Vertical Crop (§1–§2)

> Dipecah dari `layouts.md` (12 Des 2026, file induk kepanjangan).
> Isi tidak diubah; nomor § sama seperti di file induk.

## 1. v3 Split — stream dengan facecam `[dari-repo]`

Untuk klip **stream yang ADA facecam**.

| Elemen | Spesifikasi `[dari-repo]` |
|---|---|
| Gameplay (atas) | **1080x1240 (~65%)** = frame 1920x1080 penuh di-scale ke 1080x607, dipusatkan vertikal, di atas salinan blur dari game. |
| Facecam (bawah) | **1080x680 (~35%)** = crop aspek ~1,59 dipusatkan di wajah. |
| Subtitle | Preset Shorts-only (tepi bawah y1500–1560) atau cross-post — lihat `caption-preset.md`. |

### 1.1 Deteksi facecam otomatis (ganti nilai crop manual)

Nilai `crop` manual per video DIGANTI prosedur ini. Deteksi wajah
dengan YuNet (OpenCV) `[teruji]` — diuji 4 Des 2026 pada foto uji
512x512 (Lena): 1 wajah terdeteksi, box x=207,8 y=182,5 w=145,9
h=206,9, skor 0,909. Model: `face_detection_yunet_2023mar.onnx`
(unduh dari repo `opencv/opencv_zoo`).

```python
# detect_facecam.py — cara pakai: python3 detect_facecam.py frame.png
# Output: x, y, w, h kotak wajah (koordinat frame sumber) + skor.
# Catatan: opencv-python-headless 5.1 TIDAK punya cv2.CascadeClassifier
# (modul Haar tidak ada) — pakai FaceDetectorYN (YuNet) di bawah.
import cv2, sys
img = cv2.imread(sys.argv[1])
h, w = img.shape[:2]
det = cv2.FaceDetectorYN_create("face_detection_yunet_2023mar.onnx",
                                 "", (w, h), 0.9, 0.3, 5000)
_, faces = det.detect(img)
if faces is None:
    print("TIDAK ADA WAJAH — pakai fallback manual (§1.2)")
    raise SystemExit(1)
x, y, fw, fh = faces[0][:4]
print(f"FACE_X={int(x)} FACE_Y={int(y)} FACE_W={int(fw)} FACE_H={int(fh)} "
      f"score={faces[0][14]:.3f}")
# Crop facecam aspek ~1,59 dipusatkan di wajah:
cx, cy = x + fw / 2, y + fh / 2
crop_w = int(fw * 2.2)            # wajah + bahu, aspek dijaga di bawah
crop_h = int(crop_w / 1.59)
crop_x = max(0, min(w - crop_w, int(cx - crop_w / 2)))
crop_y = max(0, min(h - crop_h, int(cy - crop_h / 2)))
print(f"CROP={crop_w}:{crop_h}:{crop_x}:{crop_y}")
```

Prosedur:

1. Ekstrak 3 frame (awal, tengah, akhir window klip).
2. Jalankan deteksi di tiap frame. Bila kotak wajah berpindah
   >100 px antar frame, ambil median posisinya (facecam statis —
   bila berpindah jauh, kemungkinan deteksinya salah).
3. Isi `$CROP` ke template §1.3, render, cek frame (§6).
4. Bila TIDAK ADA wajah terdeteksi → fallback manual (§1.2).

### 1.2 Fallback manual (bila deteksi gagal)

Contoh-contoh ini hanya titik awal — **selalu cek frame dulu**
`[dari-repo]`:

| Video (contoh lama) | Posisi facecam | Crop |
|---|---|---|
| Streamer viral — GTA 6 | kiri-bawah | `crop=858:540:0:540` |
| Streamer gaming Indonesia — game horor | kanan-bawah | `crop=858:540:1062:540` |
| Streamer gaming Indonesia — COD MW4 | kiri-bawah | `crop=858:540:0:540` |
| Streamer gaming Indonesia — Among Us 3D | kanan-bawah | `crop=858:540:1062:540` |

### 1.3 Template ffmpeg v3

`status: teruji` `[teruji]` — diuji 4 Des 2026 pada input sintetis
1920x1080 5 dtk → output **1080x1920, 5,015 dtk**; panel gameplay
dan facecam terisi konten berbeda.

```bash
# $FACE_CROP = "858:540:$FACE_X:$FACE_Y" dari §1.1 / §1.2
ffmpeg -y -i in.mp4 -filter_complex \
"[0:v]split[g][f];[g]split[gb][gf]; \
 [gb]scale=1080:1240:force_original_aspect_ratio=increase,crop=1080:1240,gblur=sigma=30[bg]; \
 [gf]scale=1080:607[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2[game]; \
 [f]crop=$FACE_CROP,scale=1080:680[face]; \
 [game][face]vstack,format=yuv420p[v]" \
-map "[v]" -map 0:a -c:v libx264 -c:a aac v3.mp4
```

- `gblur=sigma=30` pada background (salinan game yang diperbesar).
  **Optimasi render v3 `[dari-repo]`:** preset `fast` + blur di
  resolusi seperempat (540x620) lalu scale up; jalankan render
  detached (`nohup`) — lihat `SKILL.md` §4 Langkah 6.
- **Hasil yang diharapkan:** 1080x1920; gameplay 1080x1240 di atas,
  facecam 1080x680 di bawah; wajah tidak terpotong; tidak ada bar
  hitam di sisi.
- **Verifikasi:** `ffprobe` resolusi; ekstrak frame tengah, cek
  wajah utuh + gameplay terbaca.

## 2. Vertical Crop — video produksi tanpa facecam

Untuk video **produksi tanpa facecam** (contoh: kreator challenge
viral). Crop vertikal mengikuti subjek — `x` dipilih **per klip
setelah cek frame** `[dari-repo]`.

### 2.1 Reframe subjek (ganti satu `x` tetap)

Satu nilai `x` untuk seluruh klip hanya benar bila subjek diam.
Prosedur reframe `[perlu-verifikasi]` (belum diuji di klip nyata):

1. Ekstrak 1 frame per detik window klip.
2. Tentukan pusat subjek per frame (deteksi wajah §1.1 bila ada
   orang; bila tidak ada wajah, tentukan manual dari frame).
3. Haluskan dengan rata-rata bergerak 3 frame (smoothing — tanpa
   ini, `x` lompat-lompat dan video bergetar).
4. Potong klip per segmen 2–3 dtk dengan `x` per segmen, rangkai
   dengan `xfade` 0,1 dtk atau hard cut di batas segmen.

### 2.2 Template ffmpeg

`status: teruji` `[teruji]` — diuji 4 Des 2026: crop 608x1080
x=656 → output **1080x1920**.

```bash
# $CROP_X = posisi horizontal subjek (cek frame dulu)
ffmpeg -y -i in.mp4 -vf \
"crop=608:1080:$CROP_X:0,scale=1080:1920,format=yuv420p" \
-c:v libx264 -c:a aac vcrop.mp4
```

- Subtitle di **BAWAH** (preset caption, bukan angka di sini).
- **Hasil yang diharapkan:** 1080x1920; subjek di tengah horizontal;
  tidak ada bar hitam; tidak ada bagian penting terpotong.
- **Verifikasi:** ekstrak frame awal/tengah/akhir — subjek harus
  tetap di frame di ketiganya.

### 2.3 Contoh nilai x (setelah cek frame) `[dari-repo]`

| Klip (contoh lama) | x |
|---|---|
| Klip challenge — Grocery | 1200 |
| Klip challenge — Cheetah v2 | 656 |
| Klip challenge — Neymar setup | 656 |
| Klip challenge — Neymar finale | 750 |

Contoh di atas adalah **fallback manual** — prosedur §2.1 yang
utama bila subjek bergerak.
