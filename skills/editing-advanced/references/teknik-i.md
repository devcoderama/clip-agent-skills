# (i) Matchcut split screen — gerakan menyambung melintasi split

> Induk: [`../SKILL.md`](../SKILL.md) (prinsip, matriks keputusan, indeks).
> Label fakta: `[teruji]` = dijalankan/diukur sendiri; `[dari-repo]` = klaim
> lama, belum diuji ulang; `[perlu-verifikasi]` = belum bisa dipastikan.

## Tujuan

Dua adegan berbeda ditampilkan berdampingan (split screen), dan
GERAKAN yang sama berlanjut dari satu sisi ke sisi lain — seolah-olah satu
gerakan yang sama terjadi di dua dunia.

## Kapan dipakai

Perbandingan (dulu vs sekarang, dua orang, dua tempat), atau
transisi antar adegan yang temanya berhubungan.

## Kapan TIDAK dipakai

- Gerakan kedua klip TIDAK selaras (arah/kecepatan beda) — matchcut gagal
  dan terlihat seperti dua video tempel acak. Kalau gerakannya tidak
  selaras, JANGAN dipaksakan: ganti whip pan atau hard cut
  (`../SKILL.md` §7).
- Split menutupi caption atau wajah — tiap sisi hanya setengah lebar frame.

## Input yang dibutuhkan

- Dua klip dengan gerakan searah di titik potong (pilih momennya dulu —
  gerakan menyambung adalah soal PEMILIHAN momen, bukan filter).

## Langkah

### APA

Dua adegan berbeda ditampilkan berdampingan (split screen), dan
GERAKAN yang sama berlanjut dari satu sisi ke sisi lain — seolah-olah satu
gerakan yang sama terjadi di dua dunia.

### CONTOH (dari video referensi)

Ref 4 (Gaku Lange): contoh iklan Nike — tendangan bola (sepak
bola) menyambung menjadi lompatan (basket), gerakan berlanjut melintasi garis
split.

### Remotion

Dua `<Video>`/`<Img>` berdampingan (`display: flex`), garis
pembatas dianimasikan; kunci = timing gerakan di kedua klip harus SELARAS —
pilih momen yang gerakannya mirip. [dari-repo]

### ffmpeg

`hstack` dua klip yang masing-masing di-scale setengah lebar.
Gerakan menyambung = soal PEMILIHAN momen (dua klip harus punya gerakan
searah di titik potong). Tidak ada filter yang bisa "memperbaiki" gerakan
yang tidak selaras.

Status resep: [teruji] — perintah di bawah dijalankan 4 Des 2026 pada input
sintetis (dua testsrc 270x480, ffmpeg 8.1.2, di-scale ke 135x480 per sisi);
render sukses. Keselarasan gerakan pada footage nyata [perlu-verifikasi]
(soal pemilihan momen, bukan filter).

```bash
ffmpeg -i clipA.mp4 -i clipB.mp4 -filter_complex "[0:v]scale=540:1920[left];[1:v]scale=540:1920[right];[left][right]hstack=inputs=2[v]" -map "[v]" -c:a aac out.mp4
```

## Biaya / efort

- Sedang — pekerjaan utamanya adalah MENCARI dua momen dengan gerakan
  selaras (menonton + menandai), bukan filternya.
- Tinggi bila gerakan tidak selaras dan tetap dipaksakan (hasilnya tetap
  jelek — jangan).

## Risiko visual

- Gerakan tidak selaras → penonton merasakan "patahan" di garis split.
- Dua audio bersamaan → berisik; pilih SATU audio (biasanya klip yang
  gerakannya "mendarat") atau mute salah satunya.
- Garis split di tengah memotong wajah/subjek — atur crop tiap sisi supaya
  subjek tidak terpotong garis.

## Output & kriteria lulus

- Gerakan terlihat menyambung melintasi garis split saat ditonton normal
  (cek di kecepatan normal, bukan frame-by-frame saja).
- Tidak ada subjek yang terpotong garis split; audio tunggal dan jelas.

## Perangkap

- Mengira ada filter yang bisa "memperbaiki" gerakan tidak selaras — tidak
  ada.

## Versi yang berjalan

- ffmpeg 8.1.2 [teruji] — perintah `hstack` di atas (input sintetis,
  4 Des 2026).
- Remotion 4.0.548 [dari-repo] — contoh dua `<Video>` berdampingan di atas
  belum di-render ulang di refactor ini [perlu-verifikasi].

## Referensi

- Induk: `../SKILL.md` §2 (prinsip), §3 (matriks keputusan), §7 (batasan
  matchcut).
- Referensi video: Ref 4 (`../SKILL.md` §9).
