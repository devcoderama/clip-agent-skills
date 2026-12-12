# Katalog Gaya Subtitle — Ala CapCut, Dipetakan ke libass

> Riset 12 Des 2026 (karyawan DeepSeek + uji render kepala peneliti).
> Angka dasar (PlayRes, FontSize, MarginV, outline) TIDAK didefinisikan
> ulang di sini — satu sumber kebenaran tetap
> [`../../../references/caption-preset.md`](../../../references/caption-preset.md).
> File ini hanya memilih gaya di atas preset itu.
>
> Label fakta: `[teruji]` = dirender/diukur sendiri 12 Des 2026;
> `[perlu-verifikasi]` = belum diuji di klip nyata.

## 1. Fondasi teknis (tidak bisa ditawar)

- **Tag `\t` DILARANG.** Di libass pipeline ini `\t` rusak (sticky:
  mewarnai semua kata sesudah tag, bertahan melewati waktunya)
  `[teruji]` di produksi. Semua animasi = event Dialogue terpisah
  per langkah, atau override statis per event.
- **Arsitektur karaoke:** satu event Dialogue per kata, baris penuh
  tampil di tiap event, hanya kata aktif berubah warna via
  `{\1c&H0000FFFF&}` (kuning; format ASS `&HAABBGGRR` — hati-hati,
  `&H00E1FFFF` itu kuning pucat nyaris putih, BUKAN kuning).
  Tepat satu kata kuning per frame — aturan pemilik, diverifikasi
  frame. Untuk musik boleh chunk 2–3 kata per event (kata aktif =
  kata terakhir chunk), tetap satu kata kuning.
- **Pop kata aktif tanpa `\t` `[teruji]`:** tambahkan
  `\fscx112\fscy112` hanya pada kata aktif di event-nya, reset
  `\fscx100\fscy100` sesudahnya. Uji render 12 Des 2026 (ffmpeg
  8.1.2, frame t=0,5/1,5): tepat satu kata kuning, membesar,
  tanpa sticky ke kata lain. Biaya 0 event tambahan.
- **Kotak highlight (BorderStyle=3) `[teruji]`:** kotak opak
  mengikuti SELURUH teks event. Karena event karaoke berisi baris
  penuh, kotak akan menutupi sebaris penuh — BUKAN satu kata.
  Kotak per kata hanya benar bila event hanya berisi kata/chunk
  aktif (gaya chunk musik, atau event kata tunggal dengan `\pos`
  terhitung). Jangan pasang BorderStyle=3 di style baris penuh.
- **Emoji DILARANG di ASS.** Risiko tofu/kotak kosong di libass
  tanpa font emoji yang cocok. Ganti kata/tanda baca.
- **Posisi:** ikut preset — MarginV 360 (Shorts-only, tepi bawah
  glyph ~y1535) atau 672 (cross-post, ≤y1248). Usulan riset
  MarginV 420–500 ditolak: angka preset sudah diukur `[teruji]`,
  angka riset konsensus kreator tanpa pengukuran.
- **Font gratis yang tersedia di VM:** Montserrat ExtraBold/Black,
  Anton, Poppins ExtraBold/Black, Archivo Black, Bangers, Bebas
  Neue, Lilita One, Luckiest Guy, Permanent Marker, Righteous,
  Titan One (semua OFL/gratis). Jangan usulkan font berbayar.

## 2. Katalog gaya

Style di bawah memakai format V4+ lengkap sesuai caption-preset
(FontSize 88, outline 12, alignment 2, MarginL/R 40). Ganti MarginV
360↔672 mengikuti preset platform.

### Gaya 1 — Kuning Klasik (default jualan viral)

Untuk: Karomah, Milkow, Teh Pucuk, Secret Clean. Gaya klip
25 rb views — baseline, jangan diganti tanpa data A/B.

```text
Style: Default,Montserrat ExtraBold,88,&H00FFFFFF,&H0000FFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,12,0,2,40,40,360,1
Dialogue: 0,0:00:03.00,0:00:03.40,Default,,0,0,0,,SUSU {\1c&H0000FFFF&}KAMBING{\1c&H00FFFFFF&} VIRAL
```

Varian pop (uji A/B dulu, `[perlu-verifikasi]` di klip nyata):
kata aktif `{\1c&H0000FFFF&\fscx112\fscy112}KAMBING{\1c&H00FFFFFF&\fscx100\fscy100}`.

### Gaya 2 — Anton Tegas (event keramaian, footage terang/ramai)

Untuk: Miranda Color Corner, event. Anton sempit-tebal terbaca di
atas keramaian; kata aktif tetap kuning (aturan pemilik).

```text
Style: Default,Anton,92,&H00FFFFFF,&H0000FFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,12,0,2,40,40,360,1
```

Kotak hitam per chunk (hanya mode chunk, bukan baris penuh):
style sama dengan BorderStyle 3, Outline 10 — event hanya berisi
chunk aktif, isi kuning di dalam kotak hitam `[teruji]` render.

### Gaya 3 — Hook ALL CAPS (1–2 detik pertama, semua channel)

Montserrat ExtraBold Italic ALL CAPS, 4–7 kata, tampil penuh di
frame 1 (tanpa fade-in). Dua event = pop-in lalu settle:

```text
Style: Hook,Montserrat ExtraBold,100,&H00FFFFFF,&H0000FFFF,&H00000000,&H00000000,-1,1,0,0,100,100,0,0,1,12,0,8,40,40,300,1
Dialogue: 0,0:00:00.00,0:00:00.30,Hook,,0,0,0,,{\fscx108\fscy108}BELI SUSU MENANG EMAS
Dialogue: 0,0:00:00.30,0:00:01.60,Hook,,0,0,0,,BELI SUSU MENANG EMAS
```

Alignment 8 (atas-tengah) + MarginV 300 menaruh hook di zona atas
aman; jangan di tengah layar bila menutupi wajah/produk. Cek frame.

### Gaya 4 — Chunk Musik (Nada Doaku + ClipRush English)

Lirik per kata terasa lambat untuk musik: chunk 2–3 kata per
event mengikuti ketukan vokal, kata terakhir chunk kuning.
Tanpa pop untuk religi (fade antar chunk cukup); ClipRush boleh
pop halus gaya 1.

```text
Style: Default,Poppins ExtraBold,88,&H00FFFFFF,&H0000FFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,12,0,2,40,40,360,1
Dialogue: 0,0:00:05.00,0:00:05.90,Default,,0,0,0,,KU {\1c&H0000FFFF&}BERSYUKUR
```

ClipRush (English country): Bebas Neue 96 memberi rasa poster
country; tetap satu kata kuning. `[perlu-verifikasi]` keterbacaan
lirik Inggris cepat di Bebas — uji 1 klip sebelum adopsi.

### Gaya 5 — Beauty Outline Warna (Miranda/Secret Clean)

Kata aktif TETAP kuning (aturan pemilik). Aksen beauty dari warna
outline, bukan warna kata aktif:

```text
Style: Default,Archivo Black,86,&H00FFFFFF,&H0000FFFF,&H00964FE1,&H00000000,-1,0,0,0,100,100,0,0,1,12,0,2,40,40,360,1
```

Outline pink (`&H00964FE1` = BBGGRR untuk RGB 225,79,150).
QA wajib: outline pink di atas footage/produk pink tabrakan —
fallback outline hitam. Warna kata aktif selain kuning (pink/
cyan/hijau) = mengubah aturan pemilik, butuh keputusan pemilik
dulu, jangan eksekusi dari skill ini.

## 3. Yang ditolak

- Bounce/skew multi-langkah (3+ event/kata): ratusan event/klip,
  risiko flicker, QA manual meledak; manfaat `[perlu-verifikasi]`.
- Rotasi `\frz` per kata: terlihat seperti bug di pola viral kini.
- BorderStyle=3 di style baris penuh: kotak sebaris, bukan per kata.
- Emoji, `\t`, warna aktif selain kuning tanpa keputusan pemilik.

## 4. QA frame (wajib tiap klip)

Pause di frame tengah 3 event acak + frame pertama/terakhir:
tepat satu kata kuning; tidak ada warna sticky; caption tidak
menutupi wajah/produk; tidak masuk zona UI kanan-bawah; terbaca
di preview ukuran HP (zoom out). Gaya baru pertama kali dipakai:
render 1 klip uji + cek frame sebelum masuk produksi harian.
