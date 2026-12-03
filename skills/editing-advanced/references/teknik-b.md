# (b) Pill caption — caption kecil dalam pill

> Induk: [`../SKILL.md`](../SKILL.md) (prinsip, matriks keputusan, indeks).
> Label fakta: `[teruji]` = dijalankan/diukur sendiri; `[dari-repo]` = klaim
> lama, belum diuji ulang; `[perlu-verifikasi]` = belum bisa dipastikan.

## Tujuan

Frasa pendek (2–4 kata) di dalam pill (kotak membulat) — background gelap,
teks putih. Lebih "nempel" daripada caption biasa dan terbaca dalam 0,5 detik.

## Kapan dipakai

Frasa yang harus diingat (kutipan, istilah, punchline pendek), atau saat
caption karaoke penuh terlalu ramai di layar.

## Kapan TIDAK dipakai

- Untuk kalimat panjang (>4 kata) — pill jadi terlalu lebar dan menutupi
  layar.
- Bersamaan dengan kinetic typography kata raksasa di layar yang sama —
  dua elemen teks besar berebut perhatian.
- Di video storytelling visual-kaya — pill menutupi visual (lihat
  `storytelling-3d.md` §7.7).

## Input yang dibutuhkan

- Frasa pendek (2–4 kata).
- Font Montserrat ExtraBold; background pill `rgba(0,0,0,0.85)`.

## Langkah

### APA

Frasa pendek (2–4 kata) di dalam pill (kotak membulat) — background
gelap, teks putih. Lebih "nempel" daripada caption biasa dan terbaca dalam
0,5 detik.

### CONTOH (dari video referensi)

Ref 2 (marksoy): pill hitam teks putih berisi "A BITCH TO"
muncul di atas speaker.

### Remotion

Div `background: rgba(0,0,0,0.85)`, `borderRadius: 999`,
`padding: 12px 28px`, font Montserrat ExtraBold 44px, pop-in dengan `spring`.
[dari-repo]

### ffmpeg

`drawtext` dengan `box=1:boxcolor=black@0.85:boxborderw=24`
(pill kasar — sudutnya kotak, bukan membulat; pill benar-benar membulat
hanya bisa di Remotion via `borderRadius`, atau overlay PNG pill siap-pakai).

Status resep: [teruji] — perintah di bawah dijalankan 4 Des 2026 pada input
sintetis (testsrc 270x480 + sine, ffmpeg 8.1.2) dengan font DejaVu sebagai
pengganti Montserrat; render sukses.

```bash
ffmpeg -i in.mp4 -vf "drawtext=text='A BITCH TO':fontfile=/path/Montserrat-ExtraBold.ttf:fontsize=48:fontcolor=white:box=1:boxcolor=black@0.85:boxborderw=24:x=(w-text_w)/2:y=h*0.62" -c:a copy out.mp4
```

## Biaya / efort

- Remotion: rendah — satu div, 5 menit.
- ffmpeg: rendah — satu `drawtext`; tapi pill membulat TIDAK bisa (sudut
  kotak) — bila butuh membulat, buat PNG pill siap-pakai atau pakai Remotion.

## Risiko visual

- Pill ffmpeg bersudut kotak → terasa kaku dibanding pill Remotion; jangan
  klaim "pill membulat" bila dibuat di ffmpeg.
- Pill terlalu besar / terlalu lama di layar (>2 detik) → menutupi aksi.
- `boxborderw` terlalu kecil → teks menempel ke tepi pill, susah dibaca.

## Output & kriteria lulus

- Frasa terbaca dalam 0,5 detik; pill hilang setelah 1–2 detik.
- Pill tidak menutupi wajah atau teks penting lain di layar.

## Perangkap

- Pill dipakai untuk setiap kalimat — pill kehilangan fungsi penanda dan
  layar jadi penuh kotak hitam.

## Versi yang berjalan

- ffmpeg 8.1.2 [teruji] — perintah di atas (input sintetis, 4 Des 2026).
- Remotion 4.0.548 [teruji] — komponen `PillCaption.tsx` ter-render contoh 4 Des 2026 (demo 540p, frame diperiksa).

## Referensi

- Induk: `../SKILL.md` §2 (prinsip), §3 (matriks keputusan).
- Resep pemakaian: `../recipes/fakta-listicle.md` (kartu intro per fakta),
  `../recipes/podcast-talking-head.md`, `storytelling-3d.md` §8 (CTA).
- Referensi video: Ref 2 (`../SKILL.md` §9).
