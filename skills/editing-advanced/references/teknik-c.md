# (c) B-roll cutaway + full-screen takeover (termasuk takeover tekstur)

> Induk: [`../SKILL.md`](../SKILL.md) (prinsip, matriks keputusan, indeks).
> Label fakta: `[teruji]` = dijalankan/diukur sendiri; `[dari-repo]` = klaim
> lama, belum diuji ulang; `[perlu-verifikasi]` = belum bisa dipastikan.

## Tujuan

Saat narasi menyebut sesuatu, layar memotong ke visual yang
mengilustrasikannya (cutaway) — atau visual itu mengambil alih SELURUH layar
(takeover) selama 1–2 detik, lalu kembali ke subjek utama. Setiap kata
penting dapat visual.

## Kapan dipakai

Setiap kata benda/konsep yang bisa divisualkan. Takeover dipakai
di momen paling penting (angka besar, perubahan topik, beat drop).

## Kapan TIDAK dipakai

- Takeover full-screen di tengah perform musik / campaign Whop — tengah
  perform = performer yang tampil, bukan efek (takeover hanya di
  intro/outro; lihat `../recipes/musik-perform.md`).
- B-roll yang tidak berhubungan dengan kata yang diucapkan — penonton
  merasakan "gambar tempel acak" dan kehilangan kepercayaan pada narasi.
- B-roll berlisensi tidak jelas — cek lisensi tiap gambar/footage sebelum
  dipakai (`../../../references/policies.md` §4).

## Input yang dibutuhkan

- B-roll / gambar / tekstur yang relevan dengan kata yang diucapkan
  (lisensi jelas; simpan sumbernya).
- Timestamp kata kunci dari transkrip word-level.

## Langkah

### APA

Saat narasi menyebut sesuatu, layar memotong ke visual yang
mengilustrasikannya (cutaway) — atau visual itu mengambil alih SELURUH layar
(takeover) selama 1–2 detik, lalu kembali ke subjek utama.

### CONTOH (dari video referensi)

Ref 1 (podcast): B-roll peta + pin lokasi + ikon orang + panah
putus-putus (mengilustrasikan "lokasi"); wanita menulis catatan; grup siswa.
Ref 2 (marksoy): takeover full-screen background angka/huruf matriks oranye.
Ref 3 (marksoy): takeover full-screen tekstur koran.

### Remotion

Tampilkan `<Img>` B-roll hanya di rentang frame tertentu
(`isInRange`), dengan zoom spring; takeover tekstur = div `backgroundImage`
tekstur + opacity 1 selama 30–60 frame, lalu fade out. [dari-repo]

### ffmpeg

Cutaway = ganti segmen dengan B-roll lalu sambung pakai `xfade`
(lihat `../../clip-production/transitions.md` §1 — resep `xfade` teruji);
takeover tekstur = overlay gambar tekstur full-screen di rentang waktu
tertentu.

Status resep: [teruji] — perintah takeover di bawah dijalankan 4 Des 2026
pada input sintetis (testsrc 270x480, ffmpeg 8.1.2); render sukses, overlay
hanya aktif di jendela `between(t,1,2)` sesuai `enable`.

```bash
ffmpeg -i in.mp4 -i texture.jpg -filter_complex "[1:v]scale=1080:1920,format=yuv420p[tex];[0:v][tex]overlay=0:0:enable='between(t,5,6)'[v]" -map "[v]" -c:a copy out.mp4
```

## Resep kombinasi

- Takeover + SFX momen (teknik (p)): takeover di angka besar + pop/ding
  tepat saat takeover muncul.
- Cutaway + caption dinamis (teknik (l)): B-roll jalan, caption pindah ke
  zona yang tidak menutupi B-roll.

## Biaya / efort

- Sedang — butuh kurasi B-roll per kata (mencari/menyiapkan gambar yang
  benar-benar relevan adalah pekerjaan utamanya, bukan filternya).
- Takeover tekstur: rendah — satu overlay gambar.

## Risiko visual

- B-roll tidak relevan → penonton bingung ("kenapa tiba-tiba ada gambar
  ini?").
- Takeover terlalu lama (>2 detik) → penonton lupa subjek utamanya.
- Ganti gambar = ganti gambar yang benar-benar berbeda (aturan lapangan);
  zoom/crop ulang foto yang sama TIDAK dihitung ganti scene.

## Output & kriteria lulus

- Setiap kata benda/konsep penting punya visual yang cocok di frame yang
  sama dengan kata itu diucapkan (sinkron A/V).
- Takeover 1–2 detik, lalu kembali ke subjek utama tanpa frame hitam/pecah.

## Perangkap

- Memakai B-roll stok generik yang sama di semua video — konten terasa
  template dan berisiko dinilai tidak orisinal (lihat
  `../../../references/policies.md` §1).

## Versi yang berjalan

- ffmpeg 8.1.2 [teruji] — perintah takeover di atas (input sintetis,
  4 Des 2026). Resep cutaway `xfade` teruji di `transitions.md` (audit §3.4).
- Remotion 4.0.548 [dari-repo] — contoh `<Img>` + `isInRange` di atas belum
  di-render ulang di refactor ini [perlu-verifikasi].

## Referensi

- Induk: `../SKILL.md` §2 (prinsip), §3 (matriks keputusan).
- Transisi penyambung: `../../clip-production/transitions.md` §1 (`xfade`).
- Resep pemakaian: `../recipes/fakta-listicle.md`, `../recipes/podcast-talking-head.md`.
- Referensi video: Ref 1, Ref 2, Ref 3 (`../SKILL.md` §9).
