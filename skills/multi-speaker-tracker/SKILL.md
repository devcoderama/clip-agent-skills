---
name: multi-speaker-tracker
description: "Face tracking multi-speaker untuk klip vertikal 1080x1920 dari video podcast / ngobrol 2+ orang: YuNet sampling 5 fps, klaster pembicara, crop-x kontinu dengan snap-on-cut, mode single terpusat vs split saat bicara barengan, transisi hard cut, caption ASS + SFX whoosh; pakai saat membuat klip podcast dua orang atau lebih dari sumber horizontal."
version: 3.0.2
last_verified: 2026-12-04
expires: 2027-03-04
---

# Multi-Speaker Tracker — Face Tracking Podcast 2+ Orang

> Tracker untuk mengubah video podcast / ngobrol 2+ orang (horizontal) menjadi klip vertikal **1080x1920**: muka pembicara aktif selalu di tengah layar, layar terbelah saat dua orang bicara barengan, dan kembali ke layar tunggal lewat tracking saat satu orang selesai. Resep di skill ini **[teruji]** lewat 7 iterasi pada satu jendela podcast 30 detik (2 pembicara, dinilai pemilik repo 65 → 70): tiap angka di bawah adalah angka yang diukur, bukan perkiraan. Tidak ada yang menjamin FYP/viral — yang dijamin hanya angka teknis yang terukur.

## 1. Tujuan

Satu perintah mengubah window podcast menjadi video vertikal yang enak ditonton: kamera diam (tidak goyang saat kepala geleng/angguk/ketawa), muka di tengah, split yang benar saat bicara barengan, transisi yang bersih, caption yang tidak menutupi muka, dan SFX yang tidak menutupi dialog. Keluaran: klip `1080x1920` + ASS + laporan smoothness/centering + `plan.npz` (untuk SFX + QA).

## 2. Kapan dipakai

**Pakai saat:** video podcast / talkshow / ngobrol 2+ orang yang mau dipotong jadi klip vertikal; pembicara duduk berdampingan atau bergantian bicara; ada momen dua orang bicara barengan (tertawa, menimpali, debat singkat).
**Jangan pakai saat:** 1 pembicara saja (pakai `vertical-crop` di skill `ffmpeg-cut-export` — tracker 2 orang tidak menambah apa-apa); sumber sudah vertikal; klip musik non-vokal / statis (butuh gerakan zoom/pan/cut, bukan tracking wajah); facecam gameplay (pakai layout `v3-split` di skill `ffmpeg-cut-export`).

## 3. Prasyarat

| Tool | Versi / kondisi | Keterangan |
|---|---|---|
| Python | 3.12 | `PYTHONPATH` ke user-site (lihat §14) [teruji] |
| OpenCV + YuNet | `face_detection_yunet_2023mar.onnx` (MIT) | Dicari `reframe.find_model()` dari skill `clip-production` (cache / repo) [teruji] |
| numpy | apa pun yang cocok dengan OpenCV | Dipakai di semua rantai crop [teruji] |
| ffmpeg + ffprobe | 8.1.2 | Burn caption, mix SFX, loudnorm [teruji] |
| faster-whisper | 1.2.1 | `words.json` untuk timing caption (skill `whisper-subtitles`) [teruji] |
| SFX | Openverse, lisensi CC0 | Cari via skill `openverse-audio` (§9) [teruji] |
| RAM / disk | 7,7 GB / home disk | Render satu per satu; `/tmp` tmpfs 512 MB — JANGAN output ke `/tmp` [teruji] |

## 4. Cara kerja

1. **Sampling wajah** — YuNet tiap 0,2 dtk (5 fps) di seluruh window; tiap deteksi = `(cx, cy, w, h)` [teruji].
2. **Klaster pembicara** — deteksi dikelompokkan by center-x (`x_gap` 200 px); **greedy assignment** (satu wajah hanya untuk satu klaster — tanpa ini, satu wajah yang sama dihitung dua klaster dan split jadi palsu) [teruji].
3. **Pembicara aktif** — aktivitas mulut per pembicara via optical flow Farneback di daerah mulut; ganti pembicara hanya bila pembicara lain **>1,3× lebih aktif selama 0,8 dtk** (histeresis — tanpa ini, tracker bolak-balik tiap anggukan) [teruji].
4. **Rantai crop** — target cx → median filter → dead zone → EMA → pan-cap → snap-on-cut (§5) → render per frame dengan OpenCV [teruji].
5. **Mode** — single (crop 608x1080, muka di tengah) vs split (atas+bawah 1080x960, tiap muka di tengah panelnya) (§6) [teruji].
6. **Caption + SFX + loudnorm** — ASS dibakar, SFX di-mix di timestamp perpindahan mode, loudnorm 2-pass (§8–§10) [teruji].

## 5. Rantai crop — parameter teruji (inti skill ini)

Urutan rantai TIDAK boleh dibalik: median dulu (buang osilasi), lalu dead zone, lalu EMA, lalu pan-cap, lalu snap. Angka di bawah adalah hasil 7 iterasi (v1–v7), bukan tebakan.

| Langkah | Nilai teruji | Kenapa angka itu |
|---|---|---|
| Sampling wajah | **5 fps** (tiap 0,2 dtk) | 2 fps TIDAK melihat osilasi kepala 2–4 Hz (geleng/angguk/ketawa) — filter median tidak punya apa-apa untuk dibuang [teruji] |
| Klaster | `x_gap` **200 px**, anchor cx | 300 px menggabungkan 2 orang yang duduk dekat (jarak 260 px); anchor (cx kedua pembicara, diukur dari pass pertama) menahan klaster agar tidak bergeser saat sampling 5 fps [teruji] |
| Median filter | jendela **0,75 dtk (19 frame)** pada target cx | Membuang osilasi cepat (nod/shake/laugh) tapi MEMPERTAHANKAN step (ganti pembicara / cut) — crop mengikuti posisi dasar orang, bukan goyangan kepala [teruji] |
| Dead zone | **25 px** | Abaikan gerakan muka <25 px — kamera DIAM saat anggukan/geser kecil; hanya pan bila wajah benar-benar pindah [teruji] |
| EMA | alpha **0,05** | Ikut pelan + stabil. Alpha 0,50 (v2) respons cepat tapi jitter — rata-rata lompatan naik 3,77 → 5,20 px/frame [teruji] |
| Pan-cap | **15 px/frame** | Batas kecepatan pan — lompatan maks <20 px/frame, 0 frame >20 px sejak v2 [teruji] |
| Snap-on-cut | lompat target **>120 px** → crop LANGSUNG lompat + hold 9 frame | Potongan kamera di sumber = target lompat mendadak; snap bertepatan dengan cut sehingga penonton tidak merasa loncat. Ambang 120 px: 100 dan 120 menangkap 14 cut yang sama; 150 kehilangan 2 cut nyata (142–143 px) [teruji] |
| Zoom pulse | cap **1,02**, EMA **0,02** | Animasi ekspresi halus mengikuti aktivitas mulut; cap 1,06 (v2) terasa goyang; 1,02 nyaris tak terasa tapi tetap hidup [teruji] |

Aturan snap (penting): snap HANYA bila pembicara aktif TIDAK berganti — ganti pembicara tetap pan halus (itu perpindahan yang penonton ikuti). Panel split: snap bila cx ATAU cy panel lompat >120 px (panel berbasis ranking, tanpa syarat pembicara). Tanpa hold 9 frame setelah snap, EMA menarik crop kembali ke nilai median lama [teruji].

Efek terukur snap-on-cut (v6 → v7, data sama): centering track mean **136,9 → 48,8 px (−64%)**, dalam ±40 px **19,4% → 60,4%**; mean step **3,09 → 1,31 px/frame (−58%)**; frame single yang benar-benar diam **28% → 55%** [teruji].

## 6. Mode single vs split

| Aturan | Nilai teruji |
|---|---|
| Masuk split | KEDUA pembicara aktivitas mulut tinggi selama **≥0,5 dtk** → split [teruji] |
| Keluar split | Salah satu diam selama **≥0,8 dtk** → kembali single lewat **pan halus** (bukan potongan) ke tengah muka yang tersisa [teruji] |
| Minimum durasi single | **1,0 dtk** — tanpa ini, mode bolak-balik cepat (jeda single 0,48 dtk < durasi transisi) [teruji] |
| Gate jumlah wajah | **Per-frame** (bukan grid 0,5 dtk) — bila frame saat itu hanya ada 1 wajah nyata, paksa single seketika; tanpa ini, ekor split menampilkan 1 orang di dua panel (~0,3 dtk) [teruji] |
| Layout split | Atas + bawah, masing-masing **1080x960**; crop per panel 540x480; tiap muka di tengah panelnya; pusat panel ikut rantai crop yang sama (median + EMA + snap) [teruji] |

Siklus yang benar: single (tracking) → split (bicara barengan) → single (tracking, pan halus kembali). Semua transisi mode pakai hard cut (§7); pan-nya sendiri yang halus, bukan transisinya.

## 7. Transisi — hard cut saja

Transisi mode (single ↔ split) WAJIB **hard cut** (`trans_s=0`, alpha biner). Tiga kandidat lain SEMUA diuji di v4 dan SEMUA berartefak [teruji]:

| Kandidat | Hasil uji frame mid-transisi |
|---|---|
| Slide 0,25 dtk + easing | Masih 3 susun (tiga komposisi terlihat bersamaan) di kedua arah |
| Crossfade 0,2 dtk | Ghosting / wajah ganda di kedua arah |
| Zoom-blur (scale 1,05 + blur) | **PALING BURUK** — ghosting berat, wajah 3× transparan bertumpuk. **Jangan dicoba lagi** untuk transisi ini: dissolve apa pun menggandakan wajah karena kedua view berisi orang yang sama |
| **Hard cut** | **BERSIH di semua frame cek** — tiap frame satu komposisi jelas. Ini gaya ganti kamera ala TV |

Whoosh di tiap cut membuat perpindahan terasa disengaja, bukan patah (§9).

## 8. Caption + hook — posisi yang terbukti

Preset caption: **Montserrat ExtraBold, ALL CAPS, FontSize 88** (hook FontSize 100). Timing kata dari `words.json` (skill `whisper-subtitles`); teks caption dari naskah, bukan dari Whisper [teruji].

| Teks | Posisi teruji | JANGAN |
|---|---|---|
| Caption dialog | **MarginV 135** — tepi bawah **y~1770–1780** | MarginV 360 (tepi bawah y~1560): menutupi dagu/mulut pembicara panel BAWAH saat split (pusat panel bawah y~1440, wajah sampai ~y1680) [teruji] |
| Hook (3 dtk pertama) | **MarginV 60** — teks **y~60–180**, di atas kepala | MarginV 300 (y~280–420): menutupi mata/mulut panel atas saat split — 55 frame di v6 [teruji] |

Verifikasi posisi (wajib): deteksi wajah (YuNet) di SEMUA frame final; hitung frame di mana bbox wajah bertabrakan dengan pita caption (y1700–1800) dan pita hook (y40–200, t<3,5 dtk). Target **0 frame nyata** (bbox persegi melebih-lebihkan — cek visual frame yang ter-flag: bila glif tidak menyentuh piksel wajah, itu false positive) [teruji]. v7: caption 0 frame nyata, hook 0 frame nyata.

## 9. SFX — 14×, whoosh CC0

SFX di tiap perpindahan mode / ganti pembicara — total **14×** per klip 30 dtk (komposisi berubah sesuai jumlah switch: v7 = 4 masuk split + 4 keluar + 6 ganti pembicara) [teruji]:

| SFX | Kapan | File (contoh teruji) |
|---|---|---|
| Whoosh masuk split | Tiap masuk split | "Swipe Whoosh" qubodup, CC0, ~−22 LUFS |
| Whoosh keluar split | Tiap keluar split | Whoosh yang sama, di-reverse, ~−22 LUFS |
| Swoosh lembut | Tiap ganti pembicara (mode single) | "swoosh wind 09" qubodup, CC0, 0,186 dtk, dilembutkan −12 dB (peak −11 dB) |

Cari + unduh via skill `openverse-audio` (API Openverse, tanpa key; `source=freesound` + `length=shortest`; **skip** lisensi ND; BY/BY-SA butuh atribusi di deskripsi). Normalisasi tiap SFX ~**−22 LUFS** — TIDAK BOLEH menutupi dialog [teruji]. Verifikasi: hitung event SFX di mix DAN di audio final (residu vs dialog) — target 14/14 di kedua lapis [teruji].

Perangkap SFX: **loudnorm single-pass GAGAL untuk SFX <0,4 dtk** (`input_i −inf`, file tidak berubah) — normalisasi swoosh pendek SECARA MANUAL via `volume=-12dB` berbasis `volumedetect`, bukan via loudnorm [teruji].

## 10. Loudnorm — 2-pass + alimiter

Target: **−14 LUFS integrated, true peak ≤ −1,0 dBTP** (target kerja repo, lihat skill `ffmpeg-cut-export` §9 untuk tangga fallback) [teruji]. Dua pelajaran dari v6/v7: (1) loudnorm saja TIDAK memotong puncak SFX yang sudah ada — bila puncak SFX tumpang tindih (mis. masuk + switch berdekatan), tambah **`alimiter=−1,5 dB`** setelah loudnorm agar TP lolos (v7: TP −0,88 → −1,13) [teruji]; (2) mix SFX pakai `amix normalize=0` — default `normalize=1` menekan seluruh mix (v6: −19,14 LUFS) [teruji].

## 11. Hasil v1→v7 — bukti (jendela podcast 30 dtk yang sama)

| Metrik | v1 | v2 | v3 | v4 | v5 | v6 | **v7** |
|---|---|---|---|---|---|---|---|
| Skor pemilik repo | 65 | 67 | 69 | 70 | 70 | — (langsung v7) | **?** |
| Smoothness — lompatan MAKS (px/frame) | 31,1 | 15,1 | 15,0 | 15,03 | 15,01 | 14,98 | **15,05** (di luar snap; maks termasuk snap 331 = lompatan cut yang disengaja) |
| Smoothness — mean step (px/frame) | 3,77 | 5,20 | 3,84 | 3,84 | 3,15 | 3,09 | **1,31** |
| Smoothness — frame >10 px | 77 | 183 | 117 | 117 | 49 | 44 | **37** |
| Smoothness — frame >20 px | 13 | 0 | 0 | 0 | 0 | 0 | **0** |
| Kamera diem — % frame single diem | — | — | 36% | 36,4% | 33,6% | 28,0% | **55%** (70% keseluruhan) |
| Centering (track) — mean / dalam ±40 px | ? | 37,0 px / 86,9% | 109,2 px / 29% | 109,2 px / 28,8% | 137,3 px / 17,1% | 136,9 px / 19,4% | **48,8 px / 60,4%** |
| Split — durasi | 0 dtk | 7,68 dtk | 6,24 dtk | 6,24 dtk | 5,88 dtk | 7,36 dtk | **7,36 dtk (4 blok)** |
| Zoom — maks / mean | ? | 1,056 / 1,034 | 1,016 / 1,011 | 1,016 / 1,011 | 1,016 / 1,011 | 1,020 / 1,018 | **1,020 / 1,018** |
| Loudness | −14,3 LUFS | −14,25 | −14,25 | −14,24 | −14,24, TP −1,44 | −14,25, TP −1,42 | **−14,22 LUFS, TP −1,13** |
| Caption nutupin muka (nyata) | — | — | — | — | ya (panel bawah) | 0 frame | **0 frame** |
| Hook nutupin muka (nyata) | — | — | — | — | — | 55 frame | **0 frame** |
| SFX — jumlah | — | 6× | 5× | 14× | 14× | 14× | **14×** |

Pelajaran tiap versi (ringkas): v1 = satu crop-x per segmen 2,5 dtk → hard cut tiap segmen (loncat 144 px/frame); v2 = EMA 0,50 + pan-cap + zoom + SFX (centering bagus, tapi jitter naik); v3 = dead zone + EMA 0,08 + zoom halus (kamera diem, centering regresi); v4 = hard cut + SFX 14× (transisi bersih); v5 = median filter + gate per-frame (osilasi kepala difilter, ekor split beres); v6 = sampling 5 fps + caption bawah (caption beres, hook masih nutupin muka); v7 = snap-on-cut + hook atas (centering + hook beres).

## 12. QA sebelum upload

Jalankan SEMUA cek ini pada `final.mp4` — satu FAIL = perbaiki dulu, jangan upload [teruji]:

| Cek | Target | Cara ukur |
|---|---|---|
| Resolusi / durasi / codec | 1080x1920, durasi sesuai window ±0,15 dtk, h264 + AAC | `ffprobe` (skill `ffmpeg-cut-export` §8) |
| Smoothness | Maks <20 px/frame (di luar snap), 0 frame >20 px, mean step ≤3,5 | `smoothness.json` dari script (§14) |
| Centering | Track mean ≤60 px, dalam ±40 px ≥50% | `track_smooth.json` (offset cx wajah vs tengah 540) |
| Overlap wajah-caption | 0 frame nyata | YuNet semua frame, pita caption y1700–1800 (§8) |
| Overlap wajah-hook | 0 frame nyata | YuNet semua frame, pita hook y40–200, t<3,5 dtk (§8) |
| Loudness | I −14 LUFS ±2, TP ≤ −1,0 dBTP | `loudnorm` ukur ulang (§10) |
| Caption y | Tepi bawah 1770–1800 | Ukur piksel terang di frame final |
| SFX | 14/14 di mix DAN audio final | Residu vs dialog (§9) |
| Visual | Frame t=5, 15, 25 + tiap frame transisi: wajah penuh, caption di bawah dagu, hook di atas kepala, tanpa ghosting/3 susun | Cek mata |

## 13. Perangkap

| Gejala | Penyebab | Perbaikan |
|---|---|---|
| Split palsu (1 orang di 2 panel) | Double-tracking: dua klaster menghitung aktivitas dari wajah yang SAMA | Greedy assignment — satu wajah hanya satu klaster (§4.2) [teruji] |
| Panel menampilkan objek tanpa wajah (v7: van 5 frame) | YuNet false positive pada objek bundar (logo) + snap mengunci nilai mentah yang salah | Validasi snap (v8, belum teruji): snap hanya bila nilai baru dikonfirmasi (median ikut melompat, atau nilai bertahan ≥3 frame), atau tolak deteksi w<70 px [perlu-verifikasi] |
| Frame goyang saat kepala geleng/angguk/ketawa | Tracker mengikuti osilasi cx 2–4 Hz | Median 0,75 dtk + sampling 5 fps (§5); JANGAN perbesar jendela median — sampling yang dinaikkan [teruji] |
| Kamera telat mengejar setelah potongan kamera | EMA lambat + dead zone (crop butuh ~0,8 dtk) | Snap-on-cut (§5) — JANGAN naikkan EMA (jitter kembali) [teruji] |
| Gerakan cepat DALAM shot masih telat (bukan cut) | Batas EMA 0,05 | EMA adaptif (v8, belum teruji) — bukan ambang snap [perlu-verifikasi] |
| Ghosting / wajah 3× saat transisi | Slide/crossfade/zoom-blur menggandakan wajah | Hard cut saja (§7) [teruji] |
| Caption nutupin muka panel bawah | MarginV 360 (y~1560) | MarginV 135 (y~1770–1780) (§8) [teruji] |
| Hook nutupin muka panel atas | MarginV 300 (y~280–420) | MarginV 60 (y~60–180) (§8) [teruji] |
| SFX hilang / terlalu pelan di final | `amix normalize=1` menekan mix; loudnorm single-pass gagal untuk SFX <0,4 dtk | `amix normalize=0`; normalisasi manual `volume=-12dB` (§9–§10) [teruji] |
| Mode bolak-balik cepat | Tanpa minimum durasi single | `min_single_s=1,0` (§6) [teruji] |
| Render mati / disk penuh | `/tmp` tmpfs 512 MB; proses foreground mati kena restart | Output ke home disk; render detached (`nohup ... &`) [teruji] |
| Shell sendiri mati saat kill proses | `pkill -f <pattern>` — pattern ada di command line sendiri | Kill by PID, jangan `pkill -f` pola sendiri [teruji] |

## 14. Script + cara jalan

Implementasi referensi (teruji v1–v7): `scripts/smooth_track.py` (v1 — fungsi dasar + `load_reframe()`) dan `scripts/smooth_track_v7.py` (v7 final — rantai lengkap + snap-on-cut). `smooth_track_v7.py` memuat `smooth_track.py` dari folder yang sama, dan `smooth_track.py` memuat `reframe.py` dari skill `clip-production` (relatif terhadap repo dulu, fallback path workspace). Perubahan dari versi teruji: `load_reframe()` kini mencari `reframe.py` relatif terhadap repo (portabilitas); `smooth_track_v7.py` hanya disanitasi (nama pemilik repo → "pemilik repo") — logika tidak diubah.

Perintah jalan v7 [teruji] — sesuaikan path input/output dan `--anchor-cx` (cx kedua pembicara, diukur dari pass pertama):
```bash
# [teruji] — v7: window 30 dtk podcast 2 orang -> tracked 1080x1920
PYTHONPATH=$HOME/.local/lib/python3.12/site-packages python3 scripts/smooth_track_v7.py \
  --input work/window.mp4 --out work/klip-v7/tracked_smooth.mp4 \
  --track-out work/klip-v7/track_smooth.json --report-out work/klip-v7/smoothness.json \
  --sample-fps 5.0 --ema-alpha 0.05 --dead-zone-px 25 --pan-cap-px 15 --speak-thresh 2.5 \
  --anchor-cx 591 818 --snap-thresh-px 120 \
  --x-gap 200 --min-single-s 1.0 --zoom-max 1.02 --zoom-ema-alpha 0.02 \
  --trans-s 0 --trans-mode cut --median-window-s 0.75 --plan-dump work/klip-v7/plan.npz
```

Setelah tracking: transkripsi (`words.json`, skill `whisper-subtitles`) → ASS (preset §8, via `make_ass.py` skill `clip-production` + override MarginV) → burn caption + mix SFX (`--trans-s 0` sudah hard cut) → loudnorm 2-pass + `alimiter` bila perlu (§10) → QA §12. Audio window: unduh format audio saja (Opus) lalu potong lokal — JANGAN pakai audio segmen video yang korup (pernah 6,88 dtk dari 30 dtk) [teruji].

## 15. Referensi

- `scripts/smooth_track_v7.py` — tracker final (v7); `scripts/smooth_track.py` — fungsi dasar v1.
- Skill `clip-production` — `reframe.py` (YuNet `detect_faces` / `cluster_speakers` / `find_model`), `make_ass.py` (ASS), pipeline clipkit.
- Skill `whisper-subtitles` — transkripsi word-level + `words.json` untuk timing caption.
- Skill `openverse-audio` — cari + unduh SFX CC0 (whoosh) + aturan lisensi.
- Skill `ffmpeg-cut-export` — burn caption, loudnorm 2-pass + fallback, verifikasi `ffprobe`.
- Skill `clip-qa-gate` — gerbang QA sebelum upload (`qa_check.py` + rubrik).
- Dokumen uji: ringkasan v1–v7 di direktori kerja (`SUMMARY-v2.md` s.d. `SUMMARY-v7.md`) — perbandingan lengkap + frame QA per versi.

## 16. Yang tidak boleh dilakukan

- Jangan pakai `vertical-crop` statis untuk 2 pembicara — satu crop-x per segmen = hard cut tiap 2,5 dtk (cacat v1).
- Jangan naikkan EMA alpha di atas 0,08 untuk "mengejar lebih cepat" — jitter kembali (v2).
- Jangan pakai slide / crossfade / zoom-blur untuk transisi mode — semuanya berartefak (§7).
- Jangan taruh caption di MarginV 360 atau hook di MarginV 300 — keduanya menutupi muka saat split (§8).
- Jangan sampling wajah 2 fps — osilasi kepala 2–4 Hz tidak tertangkap (§5).
- Jangan percaya snap tanpa validasi pada wide shot 3+ orang — false positive (logo bundar) bisa dikunci snap (§13).
- Jangan output ke `/tmp`; jangan `pkill -f` pola sendiri; jangan klaim angka tanpa ukur (smoothness/centering/loudness harus dari file laporan, bukan perkiraan).
- Jangan klaim klip "pasti FYP" / "pasti viral" — tidak ada yang menjamin itu.
