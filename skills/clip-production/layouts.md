# Layout Klip — Referensi Template ffmpeg

Referensi layout untuk klip vertikal 1080x1920. Dipakai bersama
[`SKILL.md`](SKILL.md) (pipeline render) dan
[`../youtube-clipping/SKILL.md`](../youtube-clipping/SKILL.md)
(riset momen → `moments.json`).

Aturan umum:

- **Posisi facecam BERBEDA tiap video — selalu cek frame dulu**
  sebelum menentukan crop `[dari-repo]`.
- **Subtitle:** semua angka caption hanya ada di
  [`../../references/caption-preset.md`](../../references/caption-preset.md)
  (PlayRes 1080x1920, FontSize=88 px nyata, preset Shorts-only /
  cross-post). Jangan tulis angka caption di file ini.
- Setiap layout di bawah ini = template ffmpeg berparameter +
  hasil yang diharapkan. Parameter dalam huruf besar
  (`$FACE_X`, `$FACE_Y`, `$CROP_X`) diisi per klip.

> Label fakta: `[teruji]` = dijalankan/diukur sendiri (4 Des 2026,
> ffmpeg 8.1.2, input sintetis); `[dari-repo]` = klaim lama, belum
> diuji ulang; `[perlu-verifikasi]` = belum bisa dipastikan.

## Decision tree — kapan pakai layout apa

Jawab dari atas ke bawah; berhenti di jawaban YA pertama.

1. **Apakah videonya 16:9 dan TIDAK ada facecam/subjek yang harus
   di-crop?** (mis. gameplay polos, presentasi, video landscape)
   → YA: **blur-bg** (§4) atau **gameplay-penuh + facecam kecil**
   bila ada facecam (§5).
2. **Apakah ada facecam (wajah streamer di sudut frame)?**
   → YA: **v3 split** (§1).
3. **Apakah isinya orang BICARA / gaya podcast (bukan gameplay)?**
   → YA: **split-bagi-dua [draft — perlu uji klip podcast nyata]**
   (§3).
4. **Apakah ini video produksi tanpa facecam (challenge, vlog)?**
   → YA: **vertical crop** (§2).
5. **Ragu?** Cek frame dulu: ada wajah di sudut = v3; wajah
   memenuhi frame = vertical crop / split-bagi-dua; tidak ada wajah
   = blur-bg.

| Konten | Layout | Alasan |
|---|---|---|
| Stream dengan facecam | **v3 split** | Gameplay + wajah streamer sama-sama terlihat. |
| Video produksi tanpa facecam | **vertical crop** | Tidak ada facecam; crop vertikal mengikuti subjek. |
| Seseorang BICARA / gaya podcast | **split-bagi-dua [draft]** | Orang yang bicara harus tampil penuh. |
| Konten 16:9 (tanpa facecam dominan) | **blur-bg** | Frame penuh terlihat, tanpa crop. |
| Gameplay penuh + reaksi kecil | **gameplay-penuh + facecam kecil** | Gameplay jadi fokus, wajah tetap ada. |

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

## 3. Split Bagi Dua — bicara / podcast **[draft — perlu uji klip podcast nyata]**

> **Status draft di setiap penyebutan: [draft — perlu uji klip
> podcast nyata].** Layout ini BUKAN aturan final. Definisi di bawah
> adalah **Opsi 1 (rekomendasi audit)**: dua panel 1080x960
> atas+bawah, masing-masing full-width, pembicara tampil penuh.
> Jangan jadikan patokan final sebelum 1 klip podcast nyata diuji
> dan disetujui reviewer.

**Aturan format (keputusan pemilik channel) `[dari-repo]`:**
untuk klip di mana seseorang sedang **BICARA / gaya podcast**
(BUKAN stream facecam gameplay): **JANGAN** pakai split
gameplay-atas / facecam-bawah. Pakai format **"split bagi dua"**
(bagi dua horizontal atas+bawah) supaya orang yang bicara tampil
penuh. Berlaku untuk **klip MASA DEPAN saja** — klip yang sudah jadi
dibiarkan.

### 3.1 Spesifikasi draft (Opsi 1) [draft — perlu uji klip podcast nyata]

| Elemen | Spesifikasi draft |
|---|---|
| Panel atas | **1080x960** — pembicara 1, full-width, tampil penuh (kepala s.d. dada). |
| Panel bawah | **1080x960** — pembicara 2, full-width, tampil penuh. |
| Pemisah | Garis tipis (4 px, hitam 50% atau putih 30%) di y=960. |
| Caption | Di **panel bawah**, preset **cross-post** (tepi bawah ≤1248 — lihat `caption-preset.md`). Caption tidak boleh menutup mulut pembicara bawah. |
| Satu pembicara saja | Panel atas = pembicara (1080x960), panel bawah = reaksi / B-roll / teks hook — atau dua panel orang yang sama dari angle berbeda. |
| Audio | Audio live utuh (campaign Whop); tanpa musik pengganti. |

### 3.2 Template ffmpeg (draft)

`status: teruji` (di sintetis) `[teruji]` — diuji 4 Des 2026 pada
input sintetis 1920x1080 5 dtk (panel atas = kiri frame, panel bawah
= kanan frame sebagai pengganti dua pembicara) → output **1080x1920,
5,015 dtk**; kedua panel terisi konten berbeda (mean luma panel atas
123,1 vs bawah 129,6). **Hasil di klip podcast nyata masih
[perlu-verifikasi].**

```bash
# $TOP_CROP / $BOT_CROP = crop tiap pembicara, mis. "960:1080:0:0" dan "960:1080:960:0"
ffmpeg -y -i in.mp4 -filter_complex \
"[0:v]split[a][b]; \
 [a]crop=$TOP_CROP,scale=1080:960[top]; \
 [b]crop=$BOT_CROP,scale=1080:960[bot]; \
 [top][bot]vstack,drawbox=x=0:y=958:w=1080:h=4:color=black@0.5:t=fill,format=yuv420p[v]" \
-map "[v]" -map 0:a -c:v libx264 -c:a aac split2.mp4
```

- Bila sumbernya DUA file video (satu per pembicara), ganti
  `[0:v]split[a][b]` dengan dua input `-i p1.mp4 -i p2.mp4` dan
  `[0:v]...[top];[1:v]...[bot]`.
- **Hasil yang diharapkan (sintetis):** 1080x1920; dua panel sama
  besar; garis pemisah terlihat di y≈960; wajah kedua pembicara
  utuh.
- **Verifikasi sebelum dipatok:** render 1 klip podcast nyata,
  cek frame (wajah utuh? caption tidak menutup mulut? garis
  pemisah tidak mengganggu?), tonton di HP, minta reviewer
  menyetujui — baru hapus label draft.

## 4. Blur-BG — konten 16:9 + background blur

Untuk konten **16:9 yang harus tampil penuh** (tanpa crop):
frame asli fit lebar 1080 di tengah, sisanya diisi salinan blur
dari frame yang sama.

`status: teruji` `[teruji]` — diuji 4 Des 2026 pada input sintetis
1920x1080 5 dtk → output **1080x1920, 5,015 dtk**.

```bash
ffmpeg -y -i in.mp4 -filter_complex \
"[0:v]split[bg][fg]; \
 [bg]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=40[bg2]; \
 [fg]scale=1080:607[fg2]; \
 [bg2][fg2]overlay=(W-w)/2:(H-h)/2,format=yuv420p[v]" \
-map "[v]" -map 0:a -c:v libx264 -c:a aac blurbg.mp4
```

- `scale=1080:607` = frame 16:9 fit lebar 1080 (607 = 1080×9/16).
  Ganti 607 bila sumber bukan 16:9 (mis. 4:3 → 810).
- `gblur=sigma=40` — naikkan bila background masih terlalu tajam,
  turunkan bila terlalu "berkabut".
- **Hasil yang diharapkan:** 1080x1920; konten utuh tanpa crop;
  tidak ada bar hitam polos (terisi blur).
- **Verifikasi:** `ffprobe` resolusi; cek frame — konten tidak
  terpotong, background blur tidak mengganggu keterbacaan.

## 5. Gameplay Penuh + Facecam Kecil (PIP)

Untuk klip di mana **gameplay adalah fokus** dan wajah hanya reaksi
pendukung (bukan setara seperti v3).

`status: teruji` `[teruji]` — diuji 4 Des 2026 pada input sintetis
1920x1080 5 dtk → output **1080x1920**.

```bash
# Facecam kecil 480x270 di kanan-bawah, margin 40 px
ffmpeg -y -i in.mp4 -filter_complex \
"[0:v]split[g][f]; \
 [g]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920[game]; \
 [f]crop=$FACE_CROP,scale=480:270[face]; \
 [game][face]overlay=W-w-40:H-h-40,format=yuv420p[v]" \
-map "[v]" -map 0:a -c:v libx264 -c:a aac pip.mp4
```

- `$FACE_CROP` dari deteksi §1.1 / fallback §1.2.
- Ukuran facecam bisa diubah (mis. 360x202 untuk reaksi sangat
  kecil); posisi bisa kiri-bawah (`overlay=40:H-h-40`).
- Tambahkan border pada facecam bila perlu:
  `...scale=480:270,drawbox=x=0:y=0:w=480:h=270:color=white@0.8:t=4[face]`.
- **Hasil yang diharapkan:** 1080x1920; gameplay memenuhi frame;
  facecam kecil tidak menutup elemen penting gameplay (cek frame!).
- **Verifikasi:** ekstrak frame — facecam tidak menutup HUD/teks
  penting; bila menutup, pindah posisi atau kecilkan.

## 6. Layout switching — talking-head statis `[perlu-verifikasi]`

Untuk materi talking-head statis (satu orang bicara ke kamera tanpa
gerakan — mis. materi King Cello), satu layout monoton selama 30 detik
terasa membosankan. Polanya: **ganti layout mengikuti kalimat** —
split-screen (atas ilustrasi/grafis, bawah talking head), sesekali
layar penuh (talking head saja atau grafis saja) — supaya footage
statis terasa dinamis (Reel @dikawbo, Des 2026).

- **Split-screen (default):** panel atas = ilustrasi/grafis yang
  relevan dengan kalimat yang diucapkan; panel bawah = talking head.
  Pakai spesifikasi split-bagi-dua (§3) sebagai dasar.
- **Layar penuh (sesekali):** di punchline / angka kunci — talking head
  penuh atau grafis penuh, 1–3 detik, lalu kembali ke split-screen.
- **Pergantian mengikuti kalimat** (bukan timer acak) — tiap ide visual
  1–3 detik, sejalan dengan prinsip ritme di
  `../editing-advanced/SKILL.md` §2.
- **SFX ikut ganti layout** — tiap pergantian layout dapat SFX transisi
  (lihat `transitions.md` §SFX + frame-exact di
  `../editing-advanced/references/teknik-o.md`).
- Status `[perlu-verifikasi]` — pola ini diamati dari satu Reel
  referensi, belum diuji di klip King Cello nyata.

## 7. Verifikasi frame (berlaku untuk semua layout)

Sebelum upload, cek frame kunci (lihat `SKILL.md` Langkah 7):

- Awal / tengah / akhir klip: subjek/wajah terlihat, tidak
  terpotong, tidak ada frame hitam/kosong.
- Caption tidak menutup wajah/mulut pembicara dan tidak ketutup UI
  (patokan: `caption-preset.md`).
- Facecam (v3/PIP): wajah utuh; gameplay (v3/PIP/blur-bg): elemen
  penting tidak tertutup facecam atau caption.
- Bila ada frame gagal → perbaiki crop/window, render ulang.
  Jangan upload klip yang belum dicek frame-nya `[dari-repo]`.

## 8. Referensi

- [`SKILL.md`](SKILL.md) — pipeline render + QA gate.
- [`transitions.md`](transitions.md) — transisi antar segmen layout.
- [`../../references/caption-preset.md`](../../references/caption-preset.md)
  — satu sumber kebenaran preset subtitle.
- [`../../references/platform-specs.md`](../../references/platform-specs.md)
  §2 — safe zone per platform.
