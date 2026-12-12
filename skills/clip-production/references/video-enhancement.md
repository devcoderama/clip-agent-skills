# Menjernihkan Video Tanpa Membesarkan File — Preset ffmpeg CPU

> Riset 12 Des 2026 (karyawan DeepSeek + uji render kepala peneliti
> di VM ini, ffmpeg 8.1.2). Konteks: render CPU-only tanpa GPU,
> output Shorts 1080x1920, sumber campaign sering buram/kompresi
> berat, YouTube me-re-encode semua upload. Penjernihan adalah
> higiene produksi, BUKAN strategi reach — klip stuck tidak sembuh
> karena lebih jernih (lihat `fyp-strategy/references/youtube-algorithm.md`).
>
> Label fakta: `[teruji]` = dijalankan/diukur sendiri 12 Des 2026;
> `[perlu-verifikasi]` = belum diuji.

## 1. Urutan filter chain (sharpen selalu terakhir)

```text
deblock → denoise (hqdn3d) → deband → scale lanczos → cas/unsharp
```

Sharpen sebelum denoise menguatkan noise; scale sebelum denoise
memperbesar artefak. Parameter aman:

| Filter | Parameter | Catatan |
|---|---|---|
| `cas` | `cas=0.3` s.d. `cas=0.5` | Default. Contrast-adaptive, jarang halo |
| `unsharp` | `unsharp=5:5:0.8:5:5:0.0` | Alternatif cas, luma saja; >1.2 = halo tepi teks. Jangan cas+unsharp sekaligus |
| `hqdn3d` | `hqdn3d=1.5:1.5:6:6` | Denoise ringan; temporal >8 = wajah plastik |
| `deband` | `deband=range=16:1thr=0.02:2thr=0.02:3thr=0.02` | Sintaks posisi `deband=1:64:16:16` SALAH (1thr maks 0.5) `[teruji]` — pakai nama parameter |
| `deblock` | `deblock=filter=weak:block=4` | Artefak blok sumber ≤720p |
| scale | `scale=1080:1920:flags=lanczos` | Jangan bicubic untuk teks/caption |
| `nlmeans` | — | Dilarang produksi harian: jauh lebih lambat di CPU |

## 2. Preset per kondisi sumber

Klasifikasi sumber SEBELUM render. Semua preset: `yuv420p`,
x264 profile high, audio AAC (loudness -14 LUFS diatur tahap
loudnorm terpisah, jangan disentuh di sini). Caption ASS dibakar
SETELAH chain penjernih (sharpen tidak boleh menyentuh teks
karaoke — halo di tepi huruf).

**(a) Sumber HD bersih (≥1080p, tanpa artefak)** — default `[perlu-verifikasi]` di sumber campaign nyata:

```bash
ffmpeg -i in.mp4 -vf "scale=1080:1920:flags=lanczos,cas=0.3,format=yuv420p" \
  -c:v libx264 -crf 19 -preset medium -profile:v high -c:a aac -b:a 192k out.mp4
```

**(b) Buram ringan (720p, soft, tanpa blok)** `[teruji]` jalan di uji §2, `[perlu-verifikasi]` di sumber 720p nyata:

```bash
ffmpeg -i in.mp4 -vf "hqdn3d=1.5:1.5:6:6,scale=1080:1920:flags=lanczos,cas=0.5,format=yuv420p" \
  -c:v libx264 -crf 19 -preset medium -profile:v high -c:a aac -b:a 192k out.mp4
```

**(c) Buram berat / artefak blok (≤720p hasil download)** `[teruji]` jalan di uji §2, `[perlu-verifikasi]` di sumber rusak nyata:

```bash
ffmpeg -i in.mp4 -vf "deblock=filter=weak:block=4,hqdn3d=2:2:6:6,deband=range=16:1thr=0.02:2thr=0.02:3thr=0.02,scale=1080:1920:flags=lanczos,cas=0.4,format=yuv420p" \
  -c:v libx264 -crf 18 -preset medium -profile:v high -c:a aac -b:a 192k out.mp4
```

**Sumber <480p atau blok menutupi wajah: tolak sumber.** Cari
sumber lain / daur ulang edit berbeda; sharpen hanya menguatkan
kerusakan. `[perlu-verifikasi]` ambang ini heuristik produksi.

### Bukti uji `[teruji]` 12 Des 2026

Potongan 5 detik klip Karomah yang sudah jadi (1080x1920, ada
caption bakar — kasus terberat karena teks ikut di-sharpen):

| Render | Ukuran 5 dtk | vs polos | Waktu render |
|---|---|---|---|
| Polos (scale lanczos, CRF 19, preset slow) | 3,92 MB | — | — |
| Preset (b) CRF 19 slow | 4,61 MB | +18% | 44 dtk |
| Preset (c) CRF 18 slow | 6,52 MB | +66% | 61 dtk |

Pelajaran: (1) penjernihan TIDAK gratis ukuran — di sumber yang
sudah HD, preset (b)/(c) membesarkan file tanpa manfaat; pakai
sesuai klasifikasi sumber, default (a). (2) `preset slow` di VM
ini ±9–12 dtk render per detik video — untuk 10 klip/hari pakai
`preset medium` (kualitas nyaris sama di CRF sama, jauh lebih
cepat); `slow` hanya klip hero. `[perlu-verifikasi]` selisih
medium vs slow di materi campaign nyata.

## 3. Encoding untuk upload

- **x264 CRF 18–20** sweet spot upload. CRF lebih tinggi (file
  kecil) = artefak sumber diperparah re-encode YouTube; CRF <18
  membesarkan file tanpa manfaat terlihat setelah re-encode.
- **x265/AV1 ditolak untuk produksi harian:** YouTube menerima,
  tapi re-encode menghapus keuntungannya dan encode CPU jauh
  lebih lambat.
- **2-pass ditolak:** hanya untuk target ukuran persis. CRF menang
  untuk upload.
- Bitrate eksplisit tidak perlu; CRF 19 di 1080x1920 talking-head/
  produk tipikal 4–10 Mbps.

## 4. AI upscaler — tidak feasible di VM CPU-only

Real-ESRGAN/waifu2x/SwinIR di CPU: detik-per-frame. Klip 30 detik
@30fps = 900 frame = puluhan menit sampai jam per klip.
`realesr-ncnn-vulkan` butuh Vulkan/GPU yang tidak ada di VM ini.
**Dilarang di pipeline harian** (10 klip/hari). Maksimal 1–2 klip
hero/minggu bila pemilik memutuskan, dengan waktu dicatat.
Lanczos + chain §1 + eksperimen 1440p (§5) memberi sebagian besar
manfaat dengan biaya kecil.

## 5. Eksperimen upload 1440x2560 (belum default)

Folklore konsisten: sumber 1440p+ diberi bitrate encode lebih
tinggi / VP9 oleh YouTube. Tidak ada dokumen resmi 2026 yang
menjaminnya `[perlu-verifikasi]`. Biaya nyata: file ~1,5–2x,
upload ~2x lama. Uji dulu sebelum adopsi: channel campaign sama,
bergantian 1080x1920 vs 1440x2560 (scale lanczos, CRF 19), cek
codec/bitrate hasil publish (Stats for nerds) + APV 48 jam.
Jangan jadikan default dari folklore.

## 6. QA wajib sebelum upload

Freeze-frame bandingkan sebelum/sesudah di 3 titik: tepi teks
karaoke (halo → turunkan cas), wajah (plastik/wax → turunkan
hqdn3d), gradasi langit/produk (banding → deband harus
menghilangkan, bukan menambah noise). Blok sisa di area gelap
setelah preset (c) = sumber gugur (§2).

**Jangan pernah hapus+upload ulang klip yang sudah tayang hanya
karena versi baru lebih jernih** — risiko spam + membuang data
retensi. Versi jernih hanya untuk klip berikutnya atau daur ulang
edit benar-benar berbeda.
