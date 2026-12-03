# (a) Kinetic typography — kata raksasa + font campuran

> Induk: [`../SKILL.md`](../SKILL.md) (prinsip, matriks keputusan, indeks).
> Label fakta: `[teruji]` = dijalankan/diukur sendiri; `[dari-repo]` = klaim
> lama, belum diuji ulang; `[perlu-verifikasi]` = belum bisa dipastikan.

## Tujuan

Kata/kalimat kunci ditampilkan BESAR (sering memenuhi lebar frame), bergerak
masuk dengan spring/zoom, dan kata yang berbeda memakai font yang berbeda —
supaya punchline, angka, atau pernyataan kunci mustahil dilewatkan penonton
yang menonton tanpa suara.

## Kapan dipakai

Punchline, angka/statistik, pernyataan yang harus diingat penonton. Paling
kuat di hook (3 detik pertama) dan di tiap pergantian fakta.

## Kapan TIDAK dipakai

- Di video storytelling visual-kaya (3D/ilustrasi detail) — teks raksasa
  menutupi visual yang membawa cerita; pakai teks minimal saja (lihat
  `storytelling-3d.md` §7.7).
- Di tengah perform musik / campaign Whop bila teks raksasa menutupi wajah
  performer atau on-screen text wajib.
- Untuk setiap kata (bukan hanya kata kunci) — kata raksasa kehilangan
  makna bila muncul terus-menerus.

## Input yang dibutuhkan

- Kata kunci per segmen (1–3 kata, bukan kalimat panjang).
- Font: Anton (kata raksasa), font script (Caveat / Dancing Script — tambahkan
  ke `public/`), Montserrat ExtraBold (karaoke). Warna kontras untuk kata
  kunci, mis. `#FF3B30`.

## Langkah

### APA

Kata/kalimat kunci ditampilkan BESAR (sering memenuhi lebar frame),
bergerak masuk dengan spring/zoom, dan kata yang berbeda memakai font yang
berbeda. Kata kunci diberi warna kontras.

### CONTOH (dari video referensi)

Ref 2 (marksoy): kata bertumpuk raksasa "QUALITY / QUANTITY"
(dengan underline); kata "INCORPORATE" besar di atas speaker yang di-blur.
Ref 3 (marksoy): font CAMPURAN — "stays" sans bold, "consistent" script
miring; kata kunci "their" berwarna merah.

### Remotion

Kata masuk dengan `spring` (scale 0.6→1, opacity 0→1); tiap kata boleh beda
`fontFamily`/`color` — mis. Anton 160px untuk kata raksasa, font script
(Caveat / Dancing Script, tambahkan ke `public/`) untuk kata miring,
`color: "#FF3B30"` hanya untuk kata kunci. [dari-repo]

### ffmpeg

`drawtext` per kata (ganti `fontfile` + `fontsize` + `fontcolor` per kata;
`borderw` + `bordercolor=black` untuk outline). Font script = pilih file
font italic-nya langsung (drawtext tidak punya opsi italic).

Status resep: [teruji] — perintah di bawah dijalankan 4 Des 2026 pada input
sintetis (testsrc 270x480 + sine, ffmpeg 8.1.2) dengan font DejaVu sebagai
pengganti Anton; render sukses, filter `drawtext` valid. Ganti `fontfile`
dengan file font kamu sendiri.

```bash
ffmpeg -i in.mp4 -vf "drawtext=text='QUALITY':fontfile=/path/Anton-Regular.ttf:fontsize=180:fontcolor=white:borderw=6:bordercolor=black:x=(w-text_w)/2:y=(h-text_h)/2-100,drawtext=text='QUANTITY':fontfile=/path/Anton-Regular.ttf:fontsize=180:fontcolor=white:borderw=6:bordercolor=black:x=(w-text_w)/2:y=(h-text_h)/2+100" -c:a copy out.mp4
```

## Biaya / efort

- Remotion: rendah — div + `spring`, 10–15 menit per kata kunci bila
  konstanta timing sudah ada.
- ffmpeg: sedang — satu `drawtext` per kata; posisi `y` harus dihitung manual
  per kata (mudah salah tumpuk bila kata panjang).

## Risiko visual

- Kata terlalu besar → terpotong di tepi frame (cek `x=(w-text_w)/2` dan
  panjang kata; kata >2 baris pecah jadi 2 baris).
- Font campuran yang terlalu banyak (3+ font dalam satu layar) → terlihat
  norak; batas 2 font per layar.
- Kata raksasa menutupi wajah/subjek — turunkan ukuran atau pindahkan ke
  zona kosong frame.

## Output & kriteria lulus

- Kata kunci terbaca penuh dalam 0,5 detik pertama kemunculannya (cek frame
  render).
- Kata kunci tidak terpotong, tidak menutupi wajah, dan hanya muncul di
  momen kunci (hook, pergantian fakta, angka).

## Perangkap

- Memakai kinetic typography untuk kalimat panjang (bukan kata kunci) —
  penonton tidak sempat membaca.
- Warna kontras dipakai untuk semua kata — warna kunci kehilangan fungsi
  penanda.

## Versi yang berjalan

- ffmpeg 8.1.2 [teruji] — perintah di atas (input sintetis, 4 Des 2026).
- Remotion 4.0.548 [dari-repo] — contoh `spring` di atas belum di-render
  ulang di refactor ini [perlu-verifikasi].

## Referensi

- Induk: `../SKILL.md` §2 (prinsip), §3 (matriks keputusan).
- Resep pemakaian: `../recipes/fakta-listicle.md`, `../recipes/podcast-talking-head.md`.
- Referensi video: Ref 2, Ref 3 (`../SKILL.md` §9).
