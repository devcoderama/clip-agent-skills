# (e) Blur-untuk-fokus

> Induk: [`../SKILL.md`](../SKILL.md) (prinsip, matriks keputusan, indeks).
> Label fakta: `[teruji]` = dijalankan/diukur sendiri; `[dari-repo]` = klaim
> lama, belum diuji ulang; `[perlu-verifikasi]` = belum bisa dipastikan.

## Tujuan

Background/subjek di-blur sementara satu elemen (kata, wajah, objek)
tetap tajam di depan. Otak penonton langsung tahu ke mana harus melihat.

## Kapan dipakai

Saat kata kunci muncul (kinetic typography di atas subjek yang
di-blur), atau saat ingin menyembunyikan detail background yang mengganggu.

## Kapan TIDAK dipakai

- Blur di seluruh klip (bukan hanya momen kata kunci) — video terlihat
  rusak / gagal fokus.
- Blur menutupi aksi yang justru harus terlihat (gerakan tangan, objek yang
  dibahas narasi).
- Di campaign Whop bila blur menutupi on-screen text wajib.

## Input yang dibutuhkan

- Kata kunci + timestamp kemunculannya.
- Nilai blur (sigma) — mulai dari 8, sesuaikan dari frame render.

## Langkah

### APA

Background/subjek di-blur sementara satu elemen (kata, wajah, objek)
tetap tajam di depan. Otak penonton langsung tahu ke mana harus melihat.

### CONTOH (dari video referensi)

Ref 2 (marksoy): speaker di-blur, kata "INCORPORATE" tajam besar
di depannya.

### Remotion

`filter: blur(Xpx)` pada layer background, X di-`interpolate`
0→8 saat kata kunci muncul; kata kunci di div terpisah (tidak ikut blur).
[dari-repo]

### ffmpeg

`gblur` pada video, lalu `drawtext` kata kunci tajam di atasnya.
Blur hanya sebagian frame: split + crop + `gblur` + overlay kembali.

Status resep: [teruji] — perintah di bawah dijalankan 4 Des 2026 pada input
sintetis (testsrc 270x480 + sine, ffmpeg 8.1.2) dengan font DejaVu sebagai
pengganti Anton; render sukses, video ter-blur dan teks tajam di atasnya.

```bash
ffmpeg -i in.mp4 -filter_complex "[0:v]gblur=sigma=8[blurred];[blurred]drawtext=text='INCORPORATE':fontfile=/path/Anton-Regular.ttf:fontsize=140:fontcolor=white:borderw=5:bordercolor=black:x=(w-text_w)/2:y=(h-text_h)/2[v]" -map "[v]" -c:a copy out.mp4
```

## Resep kombinasi

- Blur + kinetic typography (teknik (a)): kata raksasa di atas subjek yang
  di-blur — kombinasi standar untuk pernyataan kunci di podcast
  (`../recipes/podcast-talking-head.md`).

## Biaya / efort

- Rendah — satu filter `gblur` / satu properti CSS.

## Risiko visual

- Sigma terlalu besar (>12) → subjek tidak bisa dikenali lagi, penonton
  mengira video rusak.
- Blur tanpa kata kunci di depannya → tidak ada "fokus" yang dituju; blur
  jadi sekadar video buram.
- Blur sebagian frame di ffmpeg (split+crop+overlay) rawan garis sambungan
  terlihat — uji di frame render.

## Output & kriteria lulus

- Kata kunci tajam dan terbaca; background cukup blur untuk tidak
  mengalihkan perhatian tapi masih dikenali.
- Blur hanya di momen kata kunci (0,5–2 detik), bukan sepanjang klip.

## Perangkap

- Lupa mengembalikan blur ke 0 setelah kata kunci hilang — blur "bocor" ke
  segmen berikutnya.

## Versi yang berjalan

- ffmpeg 8.1.2 [teruji] — perintah di atas (input sintetis, 4 Des 2026).
- Remotion 4.0.548 [teruji] — komponen `BlurFocus.tsx` ter-render contoh 4 Des 2026 (demo 540p, frame diperiksa; kata panjang butuh keywordSize kecil).

## Referensi

- Induk: `../SKILL.md` §2 (prinsip), §3 (matriks keputusan).
- Resep pemakaian: `../recipes/podcast-talking-head.md`.
- Referensi video: Ref 2 (`../SKILL.md` §9).
