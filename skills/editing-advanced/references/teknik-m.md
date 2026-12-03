# (m) Color grading per-segmen

> Induk: [`../SKILL.md`](../SKILL.md) (prinsip, matriks keputusan, indeks).
> Label fakta: `[teruji]` = dijalankan/diukur sendiri; `[dari-repo]` = klaim
> lama, belum diuji ulang; `[perlu-verifikasi]` = belum bisa dipastikan.

## Tujuan

Setiap segmen/fakta punya grade warna sendiri (lebih hangat, lebih
dingin, lebih jenuh, lebih merah) — penonton merasakan pergantian segmen
bahkan sebelum membaca teksnya.

## Kapan dipakai

Pergantian fakta/topik, BEFORE vs AFTER, momen emosional
(hangat = nyaman, dingin = serius, merah = marah/urgent).

## Kapan TIDAK dipakai

- Grade mengubah warna kulit performer sampai aneh (terutama klip musik /
  campaign Whop — lihat `../recipes/musik-perform.md`).
- Grade berbeda-beda di dalam SATU segmen tanpa alasan — grade menandai
  pergantian segmen, bukan hiasan acak.
- Grade terlalu kuat (saturasi >~1,4) → video terlihat seperti filter
  Instagram yang salah pilih.

## Input yang dibutuhkan

- Emosi / suhu tiap segmen (hangat / dingin / netral / merah-urgent).
- Nilai grade per segmen (lihat contoh di bawah).

## Langkah

### APA

Setiap segmen/fakta punya grade warna sendiri (lebih hangat, lebih
dingin, lebih jenuh, lebih merah) — penonton merasakan pergantian segmen
bahkan sebelum membaca teksnya.

### CONTOH (dari video referensi)

Ref 2 (marksoy): sisi AFTER lebih hangat/merah dibanding
BEFORE. Ref 3 (marksoy): background ilustrasi berubah warna mengikuti kata.

### Remotion

Filter CSS per segmen — `saturate` / `hue-rotate` /
`brightness` di-`interpolate` saat transisi antar segmen; atau overlay warna
dengan `mixBlendMode: "overlay"` + opacity 0.15–0.25. [dari-repo]

### ffmpeg

`colorbalance` + `eq` per segmen (potong dulu), lalu rangkai
dengan `xfade`. Hangat/merah: `colorbalance=rs=0.15:gs=0.02:bs=-0.12,
eq=saturation=1.25:brightness=0.03`. Dingin: `colorbalance=rs=-0.10:bs=0.12,
eq=saturation=0.9`.

Status resep: [teruji] — perintah hangat di bawah dijalankan 4 Des 2026
pada input sintetis (testsrc 270x480, ffmpeg 8.1.2); render sukses.
Varian dingin di bawah BELUM dijalankan di refactor ini [perlu-verifikasi].

```bash
ffmpeg -i in.mp4 -vf "colorbalance=rs=0.15:gs=0.02:bs=-0.12,eq=saturation=1.25:brightness=0.03" -c:a copy out.mp4
```

## Biaya / efort

- Rendah — satu filter per segmen; pekerjaan utamanya adalah memutuskan
  grade tiap segmen secara konsisten (satu "bahasa warna" per video).

## Risiko visual

- Grade tidak konsisten (segmen 1 hangat, segmen 2 hangat juga tapi beda
  nilai) → pergantian segmen tidak terasa.
- Kulit jadi oranye/merah tidak wajar — cek frame wajah tiap segmen.
- Grade + overlay warna (`mixBlendMode`) ditumpuk → warna "pecah" / clipping
  di area terang.

## Output & kriteria lulus

- Tiap pergantian segmen terasa dari warna sebelum membaca teks (cek dengan
  menonton tanpa suara, 2x kecepatan).
- Warna kulit tetap wajar di semua segmen (cek frame wajah).

## Perangkap

- Mengubah grade di tengah kalimat (bukan di batas segmen) — penonton
  merasakan "kedip warna" tanpa alasan.

## Versi yang berjalan

- ffmpeg 8.1.2 [teruji] — resep hangat di atas (input sintetis, 4 Des 2026);
  resep dingin [perlu-verifikasi].
- Remotion 4.0.548 [dari-repo] — contoh filter CSS di atas belum di-render
  ulang di refactor ini [perlu-verifikasi].

## Referensi

- Induk: `../SKILL.md` §2 (prinsip), §3 (matriks keputusan).
- Resep pemakaian: `../recipes/fakta-listicle.md` (grading beda per fakta),
  `../recipes/musik-perform.md` (grading hangat di chorus).
- Referensi video: Ref 2, Ref 3 (`../SKILL.md` §9).
