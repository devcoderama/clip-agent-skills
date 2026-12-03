# Detail Cek QA Gate v0.2.0 — Referensi

> Detail yang dipindah dari `../SKILL.md` supaya SKILL.md tetap ≤280
> baris. SKILL.md adalah ringkasan operasional; file ini adalah
> catatan lengkap metode + angka validasi. Bila angka di sini berubah,
> perbarui juga baris ringkasnya di SKILL.md.
>
> Label fakta: `[teruji]` = dijalankan/diukur sendiri (4 Des 2026,
> ffmpeg 8.1.2); `[dari-repo]` = klaim lama; `[perlu-verifikasi]` =
> belum bisa dipastikan.

## 1. Definisi hitung cek (resmi v0.2.0)

Satu cek = satu nama `check` di output JSON `qa_check.py`. Pengelompokan
yang membuat angka terlihat berbeda:

- `check_container` mengeluarkan 5 nama: `audio_codec`, `durasi`,
  `resolusi`, `codec_pixfmt`, `fps`.
- `check_true_peak_and_clipping` mengeluarkan 2 nama: `true_peak`,
  `clipping`.
- 9 cek lain masing-masing 1 nama: `blackdetect`, `freezedetect`,
  `silencedetect`, `loudness`, `caption_ass`, `moments_json`,
  `contact_sheet`, ditambah 6 baru v0.2.0: `caption_pixels`,
  `caption_readability`, `ui_overlay`, `hook_auto`, `pacing`,
  `compliance`.

Run lengkap v2 = **14 nama** (bukan 16 seperti disebut prompt v3 —
diverifikasi empiris 4 Des 2026, dan cocok dengan "PASS 14/14" di
`docs/TESTING.md` §3.1). Run lengkap v3 = **20 nama** (14 lama + 6 baru).
Cek yang inputnya tidak diberikan tetap dikeluarkan sebagai `SKIP`,
bukan hilang — kecuali `contact_sheet` bila `--no-contact-sheet`.
`total_checks` di JSON = jumlah nama cek.

## 2. Metode ukur piksel caption (BUKAN OCR)

Tesseract TIDAK ada di VM ini (dicek 4 Des 2026: tidak ada biner),
jadi huruf tidak dibaca — yang diukur adalah posisi dan kontras.
Metode ambang luma `[teruji]`:

- Piksel kandidat = piksel terang (luma >200) yang punya piksel gelap
  (luma <60) dalam radius 6 px — itu outline hitam caption
  (tebal ~12 px, lihat `caption-preset.md` §4).
- Pencarian dipersempit ke band sekitar estimasi ASS (bukan seluruh
  frame) supaya objek terang lain tidak ikut terhitung.
- Baris dengan ≥25 piksel kandidat per baris dikelompokkan (jeda ≤3
  baris); grup yang total pikselnya <25% grup terbesar dibuang sebagai
  artefak halo outline di latar ramai.
- Tepi bawah yang dilaporkan = baris glyph terbawah, TERMASUK descender
  (huruf g/j/p/q/y).
- Kontras = max(rasio glyph/latar, rasio latar/outline) — teks terbaca
  bila glyph ATAU outline-nya menonjol dari latar.
- Semua y dikembalikan dalam ruang 1080x1920 (diskalakan bila video
  bukan 1080x1920, mis. 540x960 di tes).

Angka validasi `[teruji]`:

- Caption cross-post di atas testsrc 1080x1920: terukur y1221–1222
  (tanpa descender), y1240 (dengan descender `g` pada "oke lanjut
  lagi gas") — batas y1248, lolos tipis tapi lolos.
- Caption shorts-only: terukur y1544 (batas y1600).
- Kontrol tanpa caption: tidak ada grup terdeteksi (WARN, bukan FAIL).
- Tinggi cap estimasi = FontSize x 0,49 (88 -> 43 px; 48 -> 26 px,
  "terlalu kecil" — lihat `caption-preset.md` §4).

Yang SENGAJA tidak dilakukan: langkah isi (fill) dari tepi glyph —
diuji dan DITOLAK karena memperluas halo outline di bawah glyph
(event ber-descender terukur y1255, bukan y1240 yang benar).

Syarat: caption harus sudah di-burn ke video (render
`clip-production` membakar ASS). Bila belum, `caption_pixels` = WARN
dan hanya estimasi ASS yang berlaku; `ui_overlay` jatuh ke estimasi
ASS (lebar zona aman x120–888, hanya posisi vertikal yang diperiksa).

## 3. Zona UI platform (mock overlay)

Zona dalam ruang 1080x1920 (sumber: `RESEARCH-2026-12.md` §1.2).
Kolom tombol memakai pengukuran ORGANIK (TikTok kanan ~140 px,
Shorts kanan ~135 px) — template iklan TikTok lebih ketat (kolom
x780–960); chunk caption standar repo (4 kata, FontSize 88, berakhir
~x881) menyentuh kolom template itu tapi TIDAK menabrak tombol
organik, dan gerbang ini memeriksa postingan organik. Overlay
`--platform auto` memakai TikTok (paling ketat: kolom tombol +
caption bawah y1260).

| Platform | Atas | Tombol kanan | Bawah |
|---|---|---|---|
| Shorts | y0–221 | x945–1080, y600–1620 | judul y1603–1776, tab bar y1824–1920 |
| TikTok | y0–240 | x940–1080, y840–1560 | caption y1260–1586, nav y1800–1920 |
| Reels | y0–269 | x960–1080, y900–1600 | y1500–1920 `[perlu-verifikasi]` |

Zona digambar dengan `drawbox` (tanpa `drawtext` — path font
mengandung `:` yang merusak parsing `filter_complex`) dan diskalakan
ke ukuran frame video (zona dalam ruang 1080x1920; video 540x960
diskala 0,5 — tanpa skala, kotak jatuh di luar frame dan overlay
kosong).
