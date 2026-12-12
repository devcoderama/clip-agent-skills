# Hook, Pacing & Reframe — Mesin §5.2 (v3)

> Detail Langkah 2/4/6 dari [`SKILL.md`](../SKILL.md): hook reorder,
> hapus dead air, auto-punch, reframe/tracking, dan loop ending.
> Ditulis 4 Des 2026 (Fase 2, §5.2).
>
> Label fakta: `[teruji]` = dijalankan/diukur sendiri;
> `[dari-repo]` = klaim lama, belum diuji ulang;
> `[perlu-verifikasi]` = belum bisa dipastikan.

## 1. Hook reorder — `scripts/hook_reorder.py` `[teruji]`

**Masalah (G2):** cold open / reorder hook hanya instruksi teks di
v2; tidak ada eksekusi. Skrip ini memindahkan jendela hook ke detik
0–3 (`[hook][awal-sampai-hook][sisa]`) via trim + filter `concat`
satu pass (video+audio dipotong dengan rentang yang sama).

**Keputusan reorder:** reorder hanya bila hook mulai setelah 3 dtk
DAN (bila ada skor) `hook_score` > skor pembuka. Jendela hook:
eksplisit (`--hook-start/--hook-end`) atau otomatis dari `words.json`
(jendela 3 dtk dengan kata terbanyak — proxy energi; skor hook
semantik milik `score_hook.py` di `fyp-strategy`).

**Teks hook:** `--hook-text` + `--ass-out` menulis event ASS 0–3 dtk
(style Hook via `make_ass.py`). Posisi teks hook — **[teruji] di klip
nyata B1** (Speed GTA 6, render v3-split 1080x1920, ukur via selisih
frame dengan/ tanpa ASS):

| | Tepi atas teks (y) | Putusan |
|---|---|---|
| MarginV=200 (lama) | **213–283** | DI ATAS safe zone cross-post (y288) — SALAH, jangan kembalikan |
| **MarginV=300 (kini)** | **313–383** | Di dalam safe zone y288–1248 ✓ |
| Caption Default (cross-post) | 1170–1234 | ≤1248 ✓ |

**Bukti uji `[teruji]`:**

- Sintetis 12 dtk (segmen warna merah/hijau/biru): hook 8–11 dtk
  pindah ke depan — frame t=1 biru, t=5 merah; durasi 12,00 dtk
  tetap; selisih durasi video vs audio ≤1 frame.
- Klip nyata B1 12 dtk (52 dtk sumber, 60fps): hook 8–11 dtk,
  durasi 12,00 dtk tetap, A/V ≤1 frame.
- **Perangkap:** concat-demuxer per segmen (re-encode lalu `-c copy`)
  mengakumulasi priming AAC — 3 segmen memberi selisih A/V 0,046 dtk
  (>1 frame). Perbaiki ke filter `concat` satu pass (encode sekali):
  selisih ≤0,02 dtk. Jangan kembali ke concat-demuxer.

```bash
python3 scripts/hook_reorder.py --input clip.mp4 --moments moments.json \
  --moment-index 0 --words words.json --out clip_hook.mp4 \
  --plan-out plan.json --hook-text "TEKS HOOK" --ass-out hook.ass
```

## 2. Hapus dead air — `scripts/remove_deadair.py` `[teruji]`

Deteksi diam via `silencedetect` (noise=-40dB, d=0,5 — resep
`[teruji]` v2) + filler dari `words.json` ("eee", "anu", "um", "eh",
"hmm"). Jeda dramatis dipertahankan via `--keep START:END` atau
field `keep_ranges`/`dramatic_pauses` di `moments.json`. Potong
dengan rantai `xfade` (video) + `acrossfade` (audio) — keduanya
memendekkan total sama besar, syarat lulus **A/V sync ≤1 frame**.

**Perangkap xfade — margin 1 frame [teruji]:** `offset` + `duration`
TIDAK BOLEH melewati durasi *frame-rounded* segmen pertama. Durasi
nominal (mis. 0,918 dtk) dibulatkan trim ke grid frame (55 frame
@60fps = 0,9167 dtk); bila akhir transisi melewati durasi aktual
walau <1 frame, `xfade` MEMBUANG segmen pertama. Teruji di B1 60fps
(tanpa margin: video 7,03 dtk vs audio 10,09 dtk). Perbaikan:
`offset` = total − durasi − 1/fps; acrossfade d = durasi + 1/fps.
Perangkap yang sama dicatat di [`../transitions.md`](../transitions.md) §1.

**Bukti uji `[teruji]`:**

| Uji | Hasil |
|---|---|
| Sintetis 10 dtk, diam 3–5 dtk | 1 potongan; 10,00 → 7,95 dtk (harapan 7,95); A/V 0,000 dtk |
| Sintetis 60fps, segmen pertama 0,918 dtk (regresi bug B1) | A/V ≤1 frame |
| Klip nyata B1 12 dtk, 60fps | 2 potongan (0,918–2,184 + 4,377–4,981); 12,00 → 10,07 dtk (harapan 10,06); **A/V 0,011 dtk** |
| Jeda dramatis `--keep 3.0:5.0` | Tidak dipotong, durasi tetap 10,00 dtk |
| Filler "eee" 4,0–4,6 dtk | 1 potongan; A/V ≤1 frame |

```bash
python3 scripts/remove_deadair.py --input clip.mp4 --out clip_tight.mp4 \
  --report-out report.json [--words words.json] [--keep 12.0:14.5]
```

## 3. Auto-punch — `scripts/auto_punch.py` `[teruji]` (sintetis)

Zoom punch-in / pattern interrupt pada kata penekanan: energi suara
per kata (RMS WAV 16 kHz mono) + kata kunci Indonesia ("banget",
"gila", "parah", "luar", "paling", "terbaik", "jangan", "wajib",
"gratis", "rahasia", "pecah", "gokil", "sumpah", "wow", "hebat",
"menang", "gol", "pertama", "terakhir"). Pemilihan punch: greedy
dari energi tertinggi, **jarak minimal 5 dtk** (maks 1 gaya transisi
per ±5 dtk — [`../transitions.md`](../transitions.md)).

**HANYA resep teruji:** zoom STATIS (crop 90% tengah + scale kembali
— rekomendasi utama `transitions.md` §2; `zoompan d=1` masih
`[perlu-verifikasi]` di footage nyata) + opsional flash `drawbox`
0,15 dtk (§4). Shake TIDAK dipakai di sini (hanya via segmentasi §5,
momen impact sangat pendek).

**Bukti uji `[teruji]` (sintetis 12 dtk):** 1 punch di 4,3 dtk (kata
"GILA"/"banget"); durasi 12,00 → 12,00 dtk; frame di jendela punch
ter-zoom (MAD vs sumber **28,47**), di luar jendela identik (MAD
**0,10**) — rasio 276x.

**Yang masih `[perlu-verifikasi]`:** punch di footage nyata
(butuh `words.json` dari transkripsi Whisper klip nyata — belum
dijalankan di Fase 2 ini karena RAM ketat; uji di Fase 3 dengan
transkrip B1/A3).

```bash
python3 scripts/auto_punch.py --input clip.mp4 --words words.json \
  --out clip_punch.mp4 --report-out punch.json [--flash]
```

## 4. Reframe — `scripts/reframe.py` `[teruji]`

Deteksi wajah YuNet (OpenCV `FaceDetectorYN`, model
`face_detection_yunet_2023mar.onnx`, lisensi MIT, 227 KB — unduh
sekali, TIDAK ada di repo):

```bash
curl -L -o face_detection_yunet_2023mar.onnx \
  https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx
```

**Perangkap YuNet [teruji]:** di cv2 5.1.0, confidence ada di elemen
TERAKHIR baris hasil (indeks 14), bukan `f[4]` — membaca `f[4]`
memberi koordinat landmark (271,6 pada uji Lena), BUKAN skor.
`reframe.py` membaca `row[-1]`.

**Tracking pembicara aktif:** sampel 1 fps → wajah utama (skor
tertinggi, seri → luas terbesar) → haluskan EMA (alpha 0,35) →
batasi kecepatan pan (maks 200 px/dtk di koordinat sumber) supaya
crop tidak goyang. `vertical-crop` memakai track yang dihaluskan
per segmen 2–3 dtk (median x per segmen — prosedur `layouts.md` §2.1).

**Mode:** `vertical-crop` (tracked / `--crop-x` manual), `v3-split`
(facecam = wajah terbesar di paruh bawah, posisi median),
`blur-bg`, `pip`, `split-bagi-dua` (dua panel 1080x960, garis
pemisah y=958). `split-bagi-dua` otomatis: 2 klaster wajah (kiri/
kanan) → satu panel per pembicara; 1 wajah → atas close-up
pembicara, bawah crop konteks/B-roll (aturan satu pembicara di
`layouts.md` §3.1).

**Bukti uji `[teruji]`:**

| Uji | Hasil |
|---|---|
| Lena 512×512 (riset §4.4) | 1 wajah, skor 0,909, 0,09 dtk |
| B1 Speed GTA 6, frame t=5 | Facecam kiri-bawah x=224 y=663 w=114 h=156 skor **0,937** (konsisten dengan fallback `layouts.md` §1.2 `crop=858:540:0:540`); wajah kedua (Kai, kanan) skor 0,912 |
| A3 Robyn Grant — scan wajah tiap 1 dtk | Wajah di 60, 66–68, 285, 295, 315, 320, 330 dtk (skor 0,92–0,96); selingan B-roll tanpa wajah di antaranya |
| **Split-bagi-dua A3 nyata, window 65–70 dtk** | Output 1080x1920, 5,00 dtk; 3/5 sampel berwajah; panel atas/bawah berbeda (mean luma beda >1); garis pemisah lebih gelap dari konten tetangga; wajah terdeteksi ulang di panel atas (skor >0,7) |
| Sintetis: `blur-bg`, `split-bagi-dua` | 1080x1920; garis pemisah di atas sumber putih: strip y958–962 mean ~127 (hitam 50% di atas putih) |

**Status `split-bagi-dua` [draft — perlu uji klip podcast nyata]:**
bukti di atas MENUTUP uji teknis di 1 klip podcast nyata (A3, 1
pembicara — panel bawah = crop konteks, bukan pembicara kedua).
Label `[draft]` TETAP sampai reviewer menyetujui — dan dua hal
masih terbuka: (a) kasus 2 pembicara berdampingan belum teruji di
footage nyata (tidak ada fixture podcast 2-orang; A1 belum
diunduh); (b) penilaian "pembicara tampil penuh" oleh reviewer.

```bash
python3 scripts/reframe.py --input clip.mp4 --mode v3-split --out v3.mp4
python3 scripts/reframe.py --input clip.mp4 --mode split-bagi-dua \
  --top-crop 1215:1080:366:0 --bot-crop 1215:1080:0:0 --out s2.mp4
```

## 5. Loop ending — `scripts/loop_ending.py` `[teruji]`

Akhir menyambung ke awal (RESEARCH §3.1: "loop close" — frame akhir
mengalir kembali ke frame awal agar platform me-replay).

- **Mode `crossfade` (default):** 0,5 dtk terakhir di-crossfade
  (`xfade` + `acrossfade`) ke 0,5 dtk pertama. Durasi total TIDAK
  berubah (minus 1 frame — margin keamanan, lihat §2). Bukti
  `[teruji]` (sintetis 12 dtk): durasi 12,00 → 12,00 dtk; jarak
  piksel frame-terakhir vs frame-pertama (MAD) **7,2 → 3,1**;
  luma sambungan 124,0 (normal, tanpa frame hitam).
- **Mode `closing-line`:** kartu penutup hitam + kalimat (drawtext)
  1,5 dtk di akhir; durasi +1,5 dtk. Bukti `[teruji]` (sintetis
  10 dtk): durasi 10,00 → 11,50 dtk; kartu terbaca (luma mean <60,
  teks putih max >200).

```bash
python3 scripts/loop_ending.py --input clip.mp4 --mode crossfade --out loop.mp4
python3 scripts/loop_ending.py --input clip.mp4 --mode closing-line \
  --text "TONTON LAGI DARI AWAL" --out loop.mp4
```

## 6. Aturan pacing, SFX, loop (riset 12 Des 2026)

Sintesis karyawan DeepSeek ditinjau kepala peneliti; angka vendor
`[perlu-verifikasi]`, bukan ambang resmi YouTube. Durasi minimum
campaign selalu menang — klip terasa panjang diatasi pacing lebih
rapat, bukan memotong di bawah minimum.

| Kategori | Interval visual change | Cut total (25–30 dtk) |
|---|---|---|
| Jualan/produk (Karomah, Milkow, Secret Clean) | 2–3 dtk | 8–12 |
| Event keramaian (Miranda, Teh Pucuk) | 1,5–2 dtk | 12–18 |
| Musik/religi (Nada Doaku) | ikut beat, 2–4 dtk | 6–10 |
| Whop English (Ella/Mumford) | 2–3 dtk | 8–12 |

- **Punch-in** 110–120%, maks 1x per 5–7 dtk, hanya di kata
  klaim/emosi; jangan digabung whoosh di cut yang sama (dobel
  stimulus). Di atas 125% terlihat digital-zoom norak di sumber
  kompresi ganda.
- **Whoosh/SFX** hanya di cut pergantian scene/topik, maks 3–4x
  per klip 30 dtk, **12–18 dB di bawah dialog**. Whoosh sejajar
  dialog menutupi kata pertama chunk berikut; whoosh di semua cut
  terdengar template AI dan menggerus nilai tambah. Resep SFX:
  [`transitions-sfx.md`](transitions-sfx.md).
- **Dialog di speaker HP:** high-pass 80–100 Hz + kompresi 3:1
  sebelum loudnorm -14 LUFS/TP ≤ -1,0. Master lebih keras dari
  -14 LUFS sia-sia (YouTube normalisasi balik). Cek di speaker HP
  sungguhan, bukan hanya headphone.
- **Loop narasi:** tulis hook + penutup sebagai SATU kalimat yang
  terbelah ending→opening (penonton tidak sadar restart), plus
  visual match cut frame akhir≈awal. Target APV ≥100%; pola klip
  Karomah 131,4% `[teruji]` data operasi. Teknik render loop: §5.
- **Dead air:** potong semua jeda >0,5 dtk di konten jualan/
  narasi (total jeda non-fungsional maks 1,5 dtk/klip 30 dtk).
  Jeda dramatis sah hanya setelah klaim kuat, maks 1 dtk, visual
  tetap bergerak. Musik/religi: jeda adalah ritme, potong hanya
  filler verbal. Alat: §2 `remove_deadair.py`.
- **Caption:** chunk 2–4 kata, kata kuning jatuh di kata bermuatan
  (angka, nama produk, kata sifat), bukan kata fungsi. Gaya +
  spesifikasi ASS: [`subtitle-styles.md`](subtitle-styles.md).
