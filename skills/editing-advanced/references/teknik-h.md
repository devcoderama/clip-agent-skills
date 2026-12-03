# (h) Mockup UI — klip di dalam HP / YouTube / Pinterest

> Induk: [`../SKILL.md`](../SKILL.md) (prinsip, matriks keputusan, indeks).
> Label fakta: `[teruji]` = dijalankan/diukur sendiri; `[dari-repo]` = klaim
> lama, belum diuji ulang; `[perlu-verifikasi]` = belum bisa dipastikan.

## Tujuan

Klip ditampilkan di dalam UI PALSU: layar HP (iOS photo viewer),
halaman YouTube (dengan judul + tombol like), atau pin Pinterest — lengkap
dengan tombol back/pause/share/heart/delete dan filmstrip thumbnail di bawah.

## Kapan dipakai

Saat ingin penonton merasa "ini konten yang sedang dilihat di
aplikasi", atau saat membandingkan tampilan di platform yang berbeda.

## Kapan TIDAK dipakai

- Mockup UI menutupi isi klip yang justru harus terlihat (wajah, teks
  kunci, aksi) — UI adalah bingkai, bukan isi.
- UI palsu yang meniru tombol/platform secara menyesatkan (mis. jumlah like
  palsu yang diklaim asli) — lihat larangan etika di `../SKILL.md` dan
  `../../../references/policies.md` §5.
- Di campaign Whop bila UI palsu menutupi on-screen text wajib.

## Input yang dibutuhkan

- Klip yang akan dimasukkan ke dalam mockup.
- Desain UI: di Remotion dibangun dari div; di ffmpeg butuh PNG frame UI
  siap-pakai (digambar dulu).

## Langkah

### APA

Klip ditampilkan di dalam UI PALSU: layar HP (iOS photo viewer),
halaman YouTube (dengan judul + tombol like), atau pin Pinterest — lengkap
dengan tombol back/pause/share/heart/delete dan filmstrip thumbnail di bawah.

### CONTOH (dari video referensi)

Ref 4 (Gaku Lange): klip di dalam UI iOS photo viewer, halaman
YouTube, dan pin Pinterest — lengkap dengan tombol + filmstrip thumbnail.

### Remotion

Bangun chrome UI dari div — bar atas (tombol back, judul),
area video, bar bawah (heart, share, delete), filmstrip (baris thumbnail
kecil, `display: flex, gap: 8`, tiap thumb 90x120 `borderRadius: 8`).
Semua elemen UI adalah div/emoji — mudah dan presisi. [dari-repo]

### ffmpeg

Overlay PNG frame UI siap-pakai di atas video (UI-nya harus
digambar dulu sebagai PNG — jauh lebih mudah dibuat sebagai div di Remotion).

Status resep: [teruji] — pola `scale` + `overlay` full-screen di bawah sama
dengan pola overlay yang diuji 4 Des 2026 pada input sintetis (ffmpeg 8.1.2,
render sukses). File `ui-frame.png` adalah input pengguna (harus digambar
dulu) — hasil dengan UI nyata [perlu-verifikasi].

```bash
ffmpeg -i clip.mp4 -i ui-frame.png -filter_complex "[1:v]scale=1080:1920[ui];[0:v][ui]overlay=0:0[v]" -map "[v]" -c:a copy out.mp4
```

## Biaya / efort

- Remotion: sedang — membangun chrome UI dari div (satu kali, pakai ulang).
- ffmpeg: tinggi — UI harus digambar sebagai PNG dulu; overlay-nya sendiri
  rendah.

## Risiko visual

- UI palsu terlalu ramai → klip di dalamnya jadi kecil dan tidak terbaca.
- Tombol UI palsu dikira tombol asli oleh penonton (mis. tombol like palsu
  dikira jumlah like asli) — beri konteks yang jelas, jangan menyesatkan.
- Filmstrip thumbnail memakai gambar berlisensi tidak jelas — cek lisensi.

## Output & kriteria lulus

- Klip di dalam mockup tetap terbaca (wajah + caption tidak ketutup chrome UI).
- UI konsisten dengan platform yang ditiru (tombol di tempat yang wajar).

## Perangkap

- Membuat mockup UI di ffmpeg dari nol — buang waktu; Remotion adalah
  jalur yang disarankan untuk teknik ini.

## Versi yang berjalan

- ffmpeg 8.1.2 [teruji] — pola overlay (input sintetis, 4 Des 2026);
  hasil dengan `ui-frame.png` nyata [perlu-verifikasi].
- Remotion 4.0.548 [dari-repo] — contoh div chrome UI di atas belum
  di-render ulang di refactor ini [perlu-verifikasi].

## Referensi

- Induk: `../SKILL.md` §2 (prinsip), §3 (matriks keputusan).
- Resep pemakaian: `../recipes/fakta-listicle.md` (CTA mockup UI).
- Referensi video: Ref 4 (`../SKILL.md` §9).
