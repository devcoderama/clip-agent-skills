# (n) Sound design — whoosh / riser / hit di tiap perubahan

> Induk: [`../SKILL.md`](../SKILL.md) (prinsip, matriks keputusan, indeks).
> Label fakta: `[teruji]` = dijalankan/diukur sendiri; `[dari-repo]` = klaim
> lama, belum diuji ulang; `[perlu-verifikasi]` = belum bisa dipastikan.

## Tujuan

Setiap perubahan visual besar disertai SFX pendek: whoosh (geser),
riser (naik, sebelum punchline), hit/impact (di titik punchline). Tanpa SFX,
potongan cepat terasa "kering" dan kasar.

## Kapan dipakai

Di tiap transisi, tiap kemunculan teks raksasa, tiap takeover,
tiap angka besar.

## Kapan TIDAK dipakai

- SFX menutupi narasi atau audio live campaign — SFX SELALU di bawah audio
  utama (target ~-18 sampai -12 dB di bawah narasi; volume 0.2–0.3 di
  ffmpeg, 0.25–0.35 di Remotion).
- SFX di tiap kata (bukan tiap perubahan besar) — itu wilayah teknik (p)
  yang dibatasi hanya momen kunci; SFX di semua kata = berisik.

## Input yang dibutuhkan

- Daftar titik perubahan besar + timestamp-nya (batas scene / kemunculan
  teks raksasa / takeover).
- File SFX (Pixabay / Freesound) atau sintesis ffmpeg (teknik (o)).

## Langkah

### APA

Setiap perubahan visual besar disertai SFX pendek: whoosh (geser),
riser (naik, sebelum punchline), hit/impact (di titik punchline).

### CONTOH (dari video referensi)

Semua 4 video referensi memakai SFX di titik potong — tanpa SFX,
potongan cepat terasa "kering" dan kasar.

### Detail lengkap (tabel + mixing)

Tabel SFX per transisi + resep `amix`/`adelay`: lihat
`../../clip-production/transitions.md` § "Suara transisi (SFX)" — itu
katalog + mixing-nya (satu sumber kebenaran untuk resep mixing; file ini
tidak menduplikasinya). Aturan yang sama berlaku di sini: SFX hanya di
titik transisi (0,2 dtk), volume di bawah audio utama. Untuk campaign Whop
(audio live): SFX boleh, ASALKAN audio live tidak ditutupi.

Perintah sintesis SFX (whoosh/pop/swoosh/thump/riser) + contoh mixing
post-render lengkap ada di [`teknik-o.md`](teknik-o.md) — pakai file itu
bila butuh membuat SFX sendiri tanpa file eksternal.

### Remotion

SFX sebagai `<Audio src={staticFile("whoosh.mp3")}
startFrom={transitionFrame} volume={0.35} />`. [dari-repo]

## Biaya / efort

- Rendah bila file SFX sudah ada (satu `<Audio>` / satu `adelay` per titik).
- Sedang bila SFX harus disintesis (lihat teknik (o) — 5 perintah, sekali
  jalan, pakai ulang).

## Risiko visual (risiko audio)

- SFX lebih keras dari narasi → penonton tidak mendengar kata kunci;
  turunkan SFX, bukan naikkan narasi.
- SFX yang sama untuk semua jenis perubahan → penonton merasakan
  pengulangan; satu jenis SFX per jenis transisi (lihat teknik (o)).
- SFX telat 0,2 detik dari visual → terasa salah; timing PERSIS di titik
  perubahan.

## Output & kriteria lulus

- Setiap perubahan visual besar punya SFX; narasi tetap jelas di semua
  titik; `volumedetect` max_volume < 0 dB (tidak ada clipping).
- SFX tidak menutupi audio live (campaign Whop).

## Perangkap

- Menambahkan SFX tapi lupa mengecek clipping — selalu ukur
  `volumedetect` pada mix final dengan narasi (bukan pada mix uji hening;
  lihat catatan teknik (p)).

## Versi yang berjalan

- ffmpeg 8.1.2 [teruji] — sintesis + mixing SFX diuji lewat teknik (o)
  (input sintetis, 4 Des 2026; lihat `teknik-o.md`).
- Remotion 4.0.548 [dari-repo] — contoh `<Audio>` di atas belum di-render
  ulang di refactor ini [perlu-verifikasi].

## Referensi

- Induk: `../SKILL.md` §2 (prinsip 6), §3 (matriks keputusan).
- Katalog + mixing SFX: `../../clip-production/transitions.md`
  § "Suara transisi (SFX)".
- Sintesis + mixing lengkap: `teknik-o.md`; SFX momen: `teknik-p.md`.
- Referensi video: Ref 1–4 (`../SKILL.md` §9).
