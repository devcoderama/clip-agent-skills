# (d) Overlay grafik — notifikasi, emoji, ikon, panah, pin

> Induk: [`../SKILL.md`](../SKILL.md) (prinsip, matriks keputusan, indeks).
> Label fakta: `[teruji]` = dijalankan/diukur sendiri; `[dari-repo]` = klaim
> lama, belum diuji ulang; `[perlu-verifikasi]` = belum bisa dipastikan.

## Tujuan

Elemen grafik kecil yang muncul di atas video untuk menegaskan satu
momen: notifikasi (hati/like), emoji, ikon (kaca pembesar, kubus, crop),
panah, pin lokasi. Muncul dengan pop-in (spring), hilang setelah 1–2 detik.

## Kapan dipakai

Saat narasi menyebut angka/reaksi ("banyak yang like", "ini
lokasinya", "perhatikan ini"). Jangan lebih dari 1–2 overlay dalam satu
scene — layar cepat penuh.

## Kapan TIDAK dipakai

- Lebih dari 1–2 overlay per scene — layar penuh dan penonton tidak tahu
  harus melihat yang mana.
- Overlay menutupi wajah, caption, atau on-screen text wajib campaign.
- Emoji sebagai `drawtext` di ffmpeg bila butuh emoji BERWARNA — di banyak
  build, `drawtext` tidak merender emoji berwarna (lihat Perangkap).

## Input yang dibutuhkan

- Ikon PNG (hati, pin, panah, kaca pembesar, dsb.) — transparan, lisensi jelas.
- Emoji sebagai PNG (bukan teks) bila dibuat di ffmpeg.

## Langkah

### APA

Elemen grafik kecil yang muncul di atas video untuk menegaskan satu
momen: notifikasi (hati/like), emoji, ikon (kaca pembesar, kubus, crop),
panah, pin lokasi. Muncul dengan pop-in (spring), hilang setelah 1–2 detik.

### CONTOH (dari video referensi)

Ref 1 (podcast): pin lokasi + ikon orang + panah putus-putus di
atas peta. Ref 2 (marksoy): notifikasi hati MERAH (ala notifikasi like
Instagram) muncul bersamaan dengan caption "CHASING LIKES". Ref 4 (Gaku
Lange): ikon lingkaran melayang — kaca pembesar, kubus 3D, crop — sebagai
metafora visual; piringan vinyl berputar sebagai overlay lingkaran.

### Remotion

Elemen absolut + pop-in `spring` + goyang sinus kecil
(`rotate(sin(frame*0.2)*3)`); ikon melayang = `translateY` sinus naik-turun
terus; vinyl = div lingkaran dengan `rotate(frame*2)` (putar terus).
[dari-repo]

### ffmpeg

Overlay PNG ikon di rentang waktu tertentu. Emoji sebagai teks:
`drawtext` butuh font emoji (Noto Color Emoji) dan di banyak build TIDAK
merender emoji berwarna — lebih aman pakai PNG emoji.

Status resep: [teruji] — perintah di bawah dijalankan 4 Des 2026 pada input
sintetis (testsrc 270x480, ffmpeg 8.1.2) dengan JPG sebagai pengganti PNG
ikon; pola `scale` + `overlay` + `enable='between(...)'` render sukses.

```bash
ffmpeg -i in.mp4 -i heart.png -filter_complex "[1:v]scale=160:160[icon];[0:v][icon]overlay=W-200:200:enable='between(t,3,5)'[v]" -map "[v]" -c:a copy out.mp4
```

## Biaya / efort

- Rendah — satu overlay PNG per momen; menyiapkan set ikon PNG adalah
  pekerjaan satu kali (pakai ulang di semua video).

## Risiko visual

- Ikon terlalu besar (>~200px di frame 1080 lebar) → mendominasi layar.
- Ikon menutupi caption atau wajah — posisikan di zona kosong frame.
- Emoji teks di ffmpeg tampil kotak/hitam-putih (font emoji tidak ada) —
  pakai PNG emoji.

## Output & kriteria lulus

- Overlay muncul tepat saat narasi menyebut momennya, hilang setelah 1–2
  detik, maks 1–2 per scene.
- Tidak ada overlay yang menutupi wajah/caption/teks wajib.

## Perangkap

- `drawtext` emoji berwarna di ffmpeg: jangan andalkan; uji dulu di segmen
  pendek bila tetap mau mencoba.

## Versi yang berjalan

- ffmpeg 8.1.2 [teruji] — pola overlay di atas (input sintetis, 4 Des 2026).
- Remotion 4.0.548 [teruji] — komponen `OverlayGraphic.tsx` ter-render contoh 4 Des 2026 (demo 540p, frame diperiksa; ikon SVG inline, bukan emoji).

## Referensi

- Induk: `../SKILL.md` §2 (prinsip), §3 (matriks keputusan).
- Resep pemakaian: `../recipes/musik-perform.md` (overlay grafik lingkaran).
- Referensi video: Ref 1, Ref 2, Ref 4 (`../SKILL.md` §9).
