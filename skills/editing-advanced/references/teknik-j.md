# (j) Freeze frame — bekukan + overlay (rotoscope sederhana)

> Induk: [`../SKILL.md`](../SKILL.md) (prinsip, matriks keputusan, indeks).
> Label fakta: `[teruji]` = dijalankan/diukur sendiri; `[dari-repo]` = klaim
> lama, belum diuji ulang; `[perlu-verifikasi]` = belum bisa dipastikan.

## Tujuan

Bekukan SATU frame dari video, lalu overlay-kan frame beku itu di
atas klip lain — membuat penonton berhenti dan menganalisis detail. Versi
sederhana dari "freeze frame rotoscope".

## Kapan dipakai

Momen yang harus dianalisis penonton (detail kecil, ekspresi,
kesalahan, Easter egg), atau sebagai jeda dramatis sebelum punchline.

## Kapan TIDAK dipakai

- Dua klip TIDAK dari sudut yang sama persis — kalau sudutnya beda,
  efeknya tidak terasa "beku", hanya seperti gambar tempel.
- Freeze terlalu lama (>3 detik) tanpa panah/lingkaran penunjuk — penonton
  mengira video macet (freeze = diam; diam >3 detik = scroll).
- Freeze dipakai berulang kali dalam satu video — sekali per video sudah
  cukup sebagai penanda "perhatikan ini".

## Input yang dibutuhkan

- Frame yang akan dibekukan (nomor frame / timestamp momen kunci).
- Klip kedua dari sudut yang sama persis (syarat Ref 4).

## Langkah

### APA

Bekukan SATU frame dari video, lalu overlay-kan frame beku itu di
atas klip lain — membuat penonton berhenti dan menganalisis detail. Versi
sederhana dari "freeze frame rotoscope".

### CONTOH (dari video referensi)

Ref 4 (Gaku Lange) — tren #1 "FREEZE FRAME ROTOSCOPE": bekukan
satu frame, overlay di atas klip lain yang diambil dari sudut yang SAMA persis.

### Remotion

Frame beku = gambar hasil ekstrak (`ffmpeg select`), tampil
sebagai `<Img>` dengan scale spring (0.9→1) + sedikit rotasi + `borderRadius`
+ `boxShadow`, di atas video yang jalan. Tambahkan panah/lingkaran di atas
frame beku untuk menunjuk detailnya. [dari-repo]

### ffmpeg

Ekstrak frame (`select='eq(n\,150)'`), lalu overlay di rentang
waktu tertentu. Syarat Ref 4: kedua klip HARUS dari sudut yang sama persis —
kalau sudutnya beda, efeknya tidak terasa "beku", hanya seperti gambar tempel.

Status resep: [teruji] — kedua perintah di bawah dijalankan 4 Des 2026 pada
input sintetis (testsrc 270x480, ffmpeg 8.1.2); ekstrak frame + overlay
`between(t,1,2)` render sukses.

```bash
ffmpeg -i in.mp4 -vf "select='eq(n\,150)'" -frames:v 1 freeze.jpg
ffmpeg -i clip2.mp4 -i freeze.jpg -filter_complex "[1:v]scale=864:1536[fr];[0:v][fr]overlay=(W-w)/2:(H-h)/2:enable='between(t,2,5)'[v]" -map "[v]" -c:a copy out.mp4
```

## Biaya / efort

- Rendah — ekstrak 1 frame + 1 overlay. Syarat sudut sama adalah yang
  mahal (butuh footage yang memang diambil dari sudut sama).

## Risiko visual

- Sudut beda → terlihat seperti gambar tempel, bukan "beku".
- Frame beku terlalu kecil di layar → detail yang ditunjuk tidak terbaca;
  skala freeze 864x1536 (80% lebar frame) adalah titik awal.
- Freeze tanpa penunjuk (panah/lingkaran) → penonton tidak tahu detail mana
  yang harus dilihat.

## Output & kriteria lulus

- Frame beku tampil 1–3 detik dengan panah/lingkaran menunjuk detailnya.
- Penonton bisa mengenali bahwa ini frame beku dari klip yang sama (sudut
  sama persis).

## Perangkap

- Memakai freeze frame sebagai pengganti rotoscope penuh — ini versi
  SEDERHANA; masking objek frame-by-frame tetap butuh After Effects
  (`../SKILL.md` §7).

## Versi yang berjalan

- ffmpeg 8.1.2 [teruji] — kedua perintah di atas (input sintetis,
  4 Des 2026).
- Remotion 4.0.548 [teruji] — komponen `FreezeFrame.tsx` ter-render contoh 4 Des 2026 (demo 540p, frame diperiksa; panah + caption terbaca).

## Referensi

- Induk: `../SKILL.md` §2 (prinsip), §3 (matriks keputusan), §7 (batasan
  rotoscope).
- Referensi video: Ref 4 (`../SKILL.md` §9).
