# (l) Caption posisi dinamis + safe zone

> Induk: [`../SKILL.md`](../SKILL.md) (prinsip, matriks keputusan, indeks).
>
> **Satu sumber kebenaran untuk angka caption:**
> [`../clip-production/references/caption-preset.md`](../../clip-production/references/caption-preset.md)
> + preset dua varian di
> [`../../../references/platform-specs.md`](../../../references/platform-specs.md)
> §2.4. Angka di file ini MENGIKUTI kedua sumber itu; bila berbeda, preset
> yang menang.
>
> Label fakta: `[teruji]` = dijalankan/diukur sendiri; `[dari-repo]` = klaim
> lama, belum diuji ulang; `[perlu-verifikasi]` = belum bisa dipastikan.

## Tujuan

Caption kata-per-kata yang POSISINYA BERPINDAH mengikuti aksi —
kadang di atas, kadang tengah-bawah — supaya tidak pernah menutupi visual
penting. Plus aturan safe zone: caption JANGAN di strip bawah tempat judul
video muncul.

## Kapan dipakai

Selalu. Ini bukan hiasan — ini yang menentukan apakah penonton
bisa membaca caption DAN melihat aksinya sekaligus.

## Kapan TIDAK dipakai

- Teknik ini tidak pernah "tidak dipakai" — yang berubah hanya PRESET-nya:
  Shorts-only bila klip HANYA tayang di YouTube Shorts, cross-post bila
  tayang di >1 platform (lihat § Preset di bawah). Jangan memakai preset
  Shorts-only untuk klip cross-post.

## Input yang dibutuhkan

- Preset caption yang dipakai (Shorts-only atau cross-post — lihat
  `../../../references/platform-specs.md` §2.4).
- Screenshot HP / frame render untuk verifikasi posisi (metode lingkaran
  hijau di bawah).

## Langkah

### APA

Caption kata-per-kata yang POSISINYA BERPINDAH mengikuti aksi —
kadang di atas, kadang tengah-bawah — supaya tidak pernah menutupi visual
penting. Plus aturan safe zone: caption JANGAN di strip bawah tempat judul
video Shorts muncul.

### CONTOH (dari video referensi)

Ref 4 (Gaku Lange): caption putih bold + outline hitam yang
posisinya berpindah-pindah mengikuti aksi. Pelajaran dari review video fakta
listicle: caption yang ditaruh terlalu bawah KETUTUP judul/deskripsi/nama
channel di UI Shorts (screenshot reviewer: caption "BARU DEWASA DI UMUR 150"
tertutup teks judul).

### Preset caption (satu sumber kebenaran)

| Preset | Tepi bawah caption | Pakai saat |
|---|---|---|
| **Shorts-only** | y1500–1560 (PASS s.d. 1600; judul Shorts ~y1620) | Klip HANYA tayang di YouTube Shorts |
| **Cross-post** | y≤1248 | Klip tayang di >1 platform (TikTok/Reels/Shorts) |

Detail lengkap (font Montserrat ExtraBold, ASS PlayRes 1080x1920 eksplisit,
nilai per preset): lihat
[`../clip-production/references/caption-preset.md`](../../clip-production/references/caption-preset.md)
dan `../../../references/platform-specs.md` §2.4 + `../../../config.example.yaml`
(bagian `caption`).

> **Konflik yang dicatat jujur:** zona Shorts-only (y1500–1560) konsisten
> dengan pengukuran ORGANIK Shorts `[teruji — metode lingkaran hijau]`, tapi
> MELANGGAR safe zone template iklan Google (aman hanya s.d. y1248). Untuk
> cross-post, caption di y1500–1560 masih lolos tipis di TikTok organik
> (aman s.d. y1586) tapi GAGAL di template iklan TikTok (aman s.d. y1260).
> Default = cross-post bila klip tayang di >1 platform.

> **Catatan angka lama (diselaraskan, bukan dihapus):** aturan lama menulis
> "tepi bawah y≈1500–1560 (~360–420px dari bawah frame)" dan "mulai dari
> MarginV=350" — angka-angka itu adalah NILAI PRESET SHORTS-ONLY di atas,
> bukan aturan terpisah. Jangan memakai "360–420px" atau "MarginV=350"
> sebagai angka sendiri; pakai preset (tautan di atas). Quirk libass
> (FontSize/MarginV diskalakan ~6,67x di video 1920p bila PlayRes tidak
> eksplisit) tetap berlaku sebagai PENJELASAN mengapa preset memakai
> PlayResX=1080/PlayResY=1920 eksplisit [dari-repo]; uji ASS PlayRes
> eksplisit → FontSize = piksel nyata masih [perlu-verifikasi] (audit §11.2).

### Aturan posisi FINAL (preset Shorts-only, frame 1080x1920) — zona "tangan"

- **Tepi bawah caption y≈1500–1560.** Ini zona tengah-bawah frame — di
  bawah wajah/dada subjek, di atas judul Shorts. Tiga syarat: (a) tidak
  menutupi wajah/badan subjek (wajah umumnya di 2/3 atas frame); (b)
  tidak menyentuh overlay judul/deskripsi Shorts (mulai ~y1620 — jaga jarak
  ≥~50px); (c) tidak lebih tinggi dari y1450 (terlalu tinggi = menutupi
  gambar lagi).
- Kalau aksi sedang di bawah (tangan/objek di zona caption), pindahkan
  caption ke ATAS (y≈200–400) untuk segmen itu saja.
- Kalau memakai caption tengah (Ref 5), lihat alternatif di bawah — zona
  tengah butuh komposisi ruang kosong, bukan sekadar posisi.
- **Preset cross-post:** semua angka di atas diganti tepi bawah y≤1248
  (lihat preset) — zona "tangan" tidak berlaku untuk cross-post.

### Alternatif: caption tengah + komposisi ruang kosong (Ref 5)

Caption tidak harus di bawah — Ref 5 (WarStoriesID) meletakkan karaoke di
TENGAH vertikal frame. Kuncinya bukan "naik/turun", tapi KOMPOSISI: visual
sengaja dibuat dengan RUANG KOSONG di tengah (mis. tanah oranye polos),
karakter di atas/bawah, dan caption duduk di ruang kosong itu. Kalau memakai
cara ini, rencanakan zona caption DULU saat mengomposisi scene (foto atau
3D), baru tempatkan subjek di luar zona itu. Caption tengah cocok untuk
video storytelling (lihat `storytelling-3d.md` §7.3) — untuk listicle yang
subjeknya memenuhi frame, tetap pakai posisi dinamis + safe zone di atas.

### ATURAN KARAOKE — kata aktif HANYA berubah warna

Tanpa blink, tanpa pop-in scale, tanpa animasi apa pun pada kata. Bukti
Ref 5: kata aktif berwarna (cyan "LUBANG", pink "TETAP"/"GAS"/"KECIL", merah
"DARI"/"CURIGA", hijau "ADA", kuning "DIMASUKI"), kata lain putih, outline
hitam, ALL CAPS, 2–3 kata per baris, rata tengah — hanya warna yang berubah
saat kata diucapkan. Review lapangan mengonfirmasi: karaoke yang BERKEDIP
saat ganti warna (pop-in scale + ganti warna bersamaan) bikin mata sakit dan
membingungkan — hapus kedipnya, cukup ganti warna. Warna aktif boleh
bersiklus (kuning→cyan→pink→lime), tapi perubahannya harus instan/halus,
bukan kedip.

### Metode lingkaran hijau — cara tercepat mengunci posisi caption

Jangan tebak-tebak "naik/turun berapa px" — minta reviewer menandai posisi
yang dia mau LANGSUNG di screenshot HP (lingkaran/corak di area yang
diinginkan), lalu terjemahkan posisi screenshot ke koordinat frame. Dua
putaran revisi posisi (v3 hewan: caption terlalu bawah, ketutup judul →
dinaikkan ke maks y≈1400; Gen Z v1/v2: terlalu tinggi, menutupi gambar)
diselesaikan SATU screenshot: reviewer melingkari area tangan wanita
memegang HP di tengah-bawah frame — zona frame y≈1470–1720, tengah ~y1600 —
dan dari situlah aturan final di atas ditetapkan.

- Rumus: `frame_y = (screenshot_y - video_top) / video_height × 1920`
  (`video_top`/`video_height` = tepi atas + tinggi area video di
  screenshot, px screenshot).
- Contoh: screenshot HP 1080x2400, area video y=300–2220 (tinggi 1920px),
  lingkaran hijau y=1770–2020 → frame_y = (1770-300)/1920×1920 = 1470
  sampai (2020-300)/1920×1920 = 1720. (Angka contoh — ukur dari
  screenshot aslinya.)
- Setelah diterjemahkan, bulatkan ke aturan final (preset Shorts-only:
  tepi bawah 1500–1560; preset cross-post: ≤1248) dan verifikasi dari
  frame render (di bawah).

### Verifikasi posisi caption — ukur dari frame render, bukan perkiraan

Ekstrak frame di tiap segmen, ukur tepi bawah teks caption (analisis
bright-pixel: baris piksel terang terakhir dari teks).

- **Preset Shorts-only — PASS: tepi bawah 1500–1600. FAIL: >1620
  (menyentuh judul) atau <1450 (terlalu tinggi, menutupi gambar).**
- **Preset cross-post — PASS: tepi bawah ≤1248. FAIL: >1248.**
- Uji juga dengan screenshot HP: buka video di aplikasi Shorts/TikTok/
  Reels, cek apakah caption ketutup judul/deskripsi.

### Remotion

Posisi caption digerakkan konfigurasi per segmen — mis. `CAPTION_POS`
dengan `top` = posisi atas container caption, px, frame 1080x1920. Nilai
default 1330–1380 menempatkan tepi bawah caption 2 baris di y≈1500–1560
= zona final preset Shorts-only. Pengecualian saat aksi di bawah: caption
pindah ke atas untuk segmen itu saja (mis. `top: 300`). Jangan pernah set
`top` > 1450 pada preset Shorts-only — tepi bawah caption akan menyentuh
judul Shorts. Untuk preset cross-post, hitung `top` dari batas ≤1248
(lihat preset). [dari-repo]

```text
CAPTION_POS = { hook: { top: 1330 }, fact1: { top: 1350 }, fact2: { top: 300 }, cta: { top: 1330 } }
```

### ffmpeg

Posisi subtitle per segmen = render segmen terpisah dengan MarginV
berbeda, lalu rangkai dengan `xfade` (filter `subtitles` tidak bisa
ganti MarginV di tengah jalan). Caption atas: `Alignment=8` + MarginV=200.
Caption zona final (preset Shorts-only): `Alignment=2` + MarginV yang
menempatkan tepi bawah di y≈1500–1560 — nilai awal historis MarginV=350
[dari-repo], lalu UKUR dari frame render dan sesuaikan sampai masuk
rentang PASS preset (bukan angka itu sendiri). Ingat quirk libass:
FontSize DAN MarginV diskalakan ~6,67x di video 1920p bila PlayRes tidak
eksplisit — karena itu preset memakai ASS PlayResX=1080/PlayResY=1920
eksplisit (lihat preset; uji PlayRes [perlu-verifikasi]).

## Biaya / efort

- Rendah bila preset sudah dipakai dari awal — posisi caption adalah
  konfigurasi, bukan efek.
- Tinggi bila posisi caption ditebak-tebak tanpa metode lingkaran hijau
  (berputar-putar revisi naik/turun per puluhan piksel).

## Risiko visual

- Preset salah (Shorts-only dipakai untuk cross-post) → caption ketutup UI
  TikTok/Reels.
- Caption pindah posisi terlalu sering (tiap kata) → penonton pusing;
  pindah hanya saat aksi benar-benar di zona caption.
- Caption tengah tanpa ruang kosong yang direncanakan → caption menutupi
  subjek.

## Output & kriteria lulus

- Tepi bawah caption masuk rentang PASS preset yang dipakai (diukur dari
  frame render, tiap segmen).
- Caption tidak menutupi wajah, aksi, atau on-screen text wajib di segmen
  mana pun (cek screenshot HP di aplikasi tujuan).

## Perangkap

- Menebak posisi caption dari perkiraan ("naik 50px") tanpa screenshot +
  metode lingkaran hijau.
- Memakai angka lama "360–420px" / "MarginV=350" sebagai aturan sendiri —
  pakai preset (tautan di atas).

## Versi yang berjalan

- ffmpeg 8.1.2 [dari-repo] — filter `subtitles` + MarginV di atas adalah
  klaim lama; uji ASS PlayRes eksplisit [perlu-verifikasi] (audit §11.2).
- Remotion 4.0.548 [teruji] — komponen `DynamicCaption.tsx` ter-render contoh 4 Des 2026 (demo 540p, frame diperiksa; caption pindah atas saat segmen 2). Konfigurasi `CAPTION_POS` lama digantikan prop `segments`.

## Referensi

- Preset caption (satu sumber kebenaran):
  `../../clip-production/references/caption-preset.md`.
- Preset dua varian + safe zone:
  `../../../references/platform-specs.md` §2.4.
- Induk: `../SKILL.md` §2 (prinsip 3), §3 (matriks keputusan), §8.1 (anekdot
  lingkaran hijau).
- Caption tengah + ruang kosong: `storytelling-3d.md` §7.3.
- Referensi video: Ref 4, Ref 5 (`../SKILL.md` §9).
