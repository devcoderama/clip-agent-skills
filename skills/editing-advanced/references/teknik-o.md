# (o) SFX transisi — sound effect di SETIAP ganti scene

> Induk: [`../SKILL.md`](../SKILL.md) (prinsip, matriks keputusan, indeks).
>
> **Batas dengan `transitions.md`:** file ini = KAPAN pakai + emosi + tabel
> pemetaan + sintesis + mixing post-render. Katalog transisi + ducking +
> pemeriksaan clipping ada di
> [`../../clip-production/transitions.md`](../../clip-production/transitions.md)
> § "Suara transisi (SFX)" — jangan duplikasi resep mixing di dua tempat.
>
> Label fakta: `[teruji]` = dijalankan/diukur sendiri; `[dari-repo]` = klaim
> lama, belum diuji ulang; `[perlu-verifikasi]` = belum bisa dipastikan.

## Tujuan

Setiap ganti scene/transisi diberi sound effect yang cocok dengan
jenis transisinya. Bukan hiasan — SFX adalah yang membuat potongan cepat
terasa "mulus" dan disengaja, bukan kasar. Review reviewer mengonfirmasi:
"setiap ganti transisi di kasih sound efek lebih bagus tuh" — dan skor
video naik setelah SFX ditambahkan (lihat `../SKILL.md` §8.1).

## Kapan dipakai

Di SETIAP transisi — bukan hanya beberapa. Kalau ada 8 scene,
ada 7 transisi, berarti ada 7 SFX. Transisi tanpa suara terasa "kering"
(prinsip §1.6 di `../SKILL.md` §2).

## Kapan TIDAK dipakai

- Transisi yang memang harus hening (jeda dramatis yang disengaja) — SFX
  di situ merusak keheningan.
- SFX menutupi audio live campaign — SFX boleh, ASALKAN audio live tidak
  ditutupi (sama seperti teknik (n)).
- Dua SFX berbeda untuk transisi yang sama jenisnya secara berurutan —
  konsistensi lebih penting daripada variasi (satu jenis SFX per jenis
  transisi).

## Input yang dibutuhkan

- Daftar transisi + jenisnya + timestamp batas scene.
- File SFX (Pixabay / Freesound) atau sintesis ffmpeg di bawah.

## Langkah

### APA

Setiap ganti scene/transisi diberi sound effect yang cocok dengan
jenis transisinya. Bukan hiasan — SFX adalah yang membuat potongan cepat
terasa "mulus" dan disengaja, bukan kasar.

### Tabel pemetaan (satu jenis SFX per jenis transisi, konsisten di seluruh video)

| Transisi | SFX | Durasi | Catatan |
|---|---|---|---|
| Whip pan / slide | Whoosh (desis naik) | ~0,5 dtk | Paling umum — pakai di mayoritas transisi. |
| Punch / circle / iris | Pop (letup pendek) | ~0,12 dtk | Tajam, tepat di titik potong. |
| Blur crossfade | Swoosh (desis lembut, panjang) | ~0,8 dtk | Lebih halus dari whoosh — cocok untuk transisi lembut. |
| Dip / fade ke hitam | Thump lembut (dengung rendah) | ~0,25 dtk | Jangan pakai whoosh di fade — terlalu keras untuk momen tenang. |
| Sebelum punchline | Riser (nada naik) | ~0,6 dtk | Membangun ketegangan 0,6 dtk sebelum punchline. |
| Di punchline | Hit / thump | ~0,25 dtk | Titik impak — bareng dengan flash/angka besar. |

### Volume — subtil, di bawah narasi

SFX mempertegas transisi, BUKAN menutupi narasi. Target: SFX ~-18 sampai
-12 dB DI BAWAH level narasi. Di ffmpeg: `volume=0.2–0.3` per SFX (di
contoh mixing di bawah). Di Remotion: `volume={0.25–0.35}`. Kalau SFX
terdengar lebih keras dari narasi, turunkan — bukan naikkan narasi.

### Sumber SFX

1. **Pixabay sound effects** (pixabay.com/sound-effects) — gratis, tanpa
   login, link CDN langsung — download via curl. Cari "whoosh", "pop",
   "swoosh", "thump", "riser".
2. **Freesound** (freesound.org) — gratis, pakai link file langsung.
3. **Fallback: sintesis dengan ffmpeg** — kalau tidak ada file SFX, buat
   sendiri (perintah di bawah; kualitasnya cukup untuk transisi; kalau mau
   whoosh dengan sweep frekuensi beneran, pakai file SFX asli (filter
   `bandpass` / `lowpass` ffmpeg TIDAK menerima sweep frekuensi — `t` bukan
   variabel yang valid di opsi `f`)).

Status resep sintesis: [teruji] — kelima perintah di bawah dijalankan
4 Des 2026 (ffmpeg 8.1.2, input `lavfi`); semua me-render WAV dengan
benar.

```bash
# whoosh — noise + bandpass tetap + fade masuk/keluar (0,5 dtk)
ffmpeg -y -f lavfi -i "anoisesrc=color=white:duration=0.5" -af "bandpass=f=1200:width_type=h:width=300,afade=t=in:st=0:d=0.08,afade=t=out:st=0.3:d=0.2,volume=0.4" whoosh.wav
# pop — burst sine pendek + fade keluar cepat (0,12 dtk)
ffmpeg -y -f lavfi -i "sine=frequency=700:duration=0.12" -af "afade=t=out:st=0.04:d=0.08,volume=0.5" pop.wav
# swoosh — noise + bandpass rendah, lebih panjang + lembut (0,8 dtk)
ffmpeg -y -f lavfi -i "anoisesrc=color=white:duration=0.8" -af "bandpass=f=900:width_type=h:width=400,afade=t=in:st=0:d=0.2,afade=t=out:st=0.5:d=0.3,volume=0.3" swoosh.wav
# thump — sine rendah 120 Hz + fade (0,25 dtk)
ffmpeg -y -f lavfi -i "sine=frequency=120:duration=0.25" -af "afade=t=in:st=0:d=0.02,afade=t=out:st=0.12:d=0.13,volume=0.6" thump.wav
# riser — chirp naik (frekuensi 300 Hz → ~2700 Hz) via aevalsrc (0,6 dtk)
ffmpeg -y -f lavfi -i "aevalsrc=sin(2*PI*(300*t+2000*t*t)):s=48000:d=0.6" -af "afade=t=in:st=0:d=0.1,afade=t=out:st=0.35:d=0.25,volume=0.35" riser.wav
```

### Mencampur — post-render, TANPA re-render video

SFX dicampur ke video yang SUDAH jadi (narasi + gambar sudah final) dengan
`adelay` (menempatkan tiap SFX di timestamp batas scene) + `amix` +
`loudnorm`. Kalau SFX salah/tidak pas, cukup ulangi mixing ini (detik) —
tidak perlu re-render video (menit). Contoh: transisi di t=5,0 / 12,3 /
20,1 dtk.

Status resep mixing: [teruji] — pola `adelay` + `amix` + `loudnorm` di bawah
dijalankan 4 Des 2026 (ffmpeg 8.1.2) pada klip sintetis 3 detik dengan SFX
di t=1,0 / 2,0 / 2,5 dtk; durasi output utuh, render sukses. Timestamp
5,0 / 12,3 / 20,1 dtk pada contoh di bawah adalah CONTOH (sesuaikan dengan
batas scene videomu sendiri).

```bash
ffmpeg -y -i video-narasi.mp4 -i whoosh.wav -i pop.wav -i swoosh.wav -filter_complex "[1:a]adelay=5000|5000,volume=0.25[w1];[2:a]adelay=12300|12300,volume=0.25[p1];[3:a]adelay=20100|20100,volume=0.25[w2];[0:a][w1][p1][w2]amix=inputs=4:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[a]" -map 0:v -map "[a]" -c:v copy -c:a aac out.mp4
```

- `adelay` dalam milidetik, satu nilai per channel dipisah `|` (stereo →
  `5000|5000`, mono → `5000`). ffmpeg menangani beda sample rate /
  mono-stereo otomatis.
- `-c:v copy` = video TIDAK di-encode ulang (cepat, tanpa penurunan
  kualitas). `loudnorm` menormalkan hasil akhir dan mencegah clipping.
- **Verifikasi** [dari-repo]: `silencedetect` pada hasil mixing membuktikan
  SFX tepat di timestamp (suara hanya di 5,0 / 12,3 / 20,1 dtk, hening di
  antaranya); `volumedetect` max_volume -10,2 dB = tidak ada clipping.
  Angka-angka itu dari pengujian repo lama, belum diulang di refactor ini.
  Cek yang sama di video sendiri: `volumedetect` max_volume harus < 0 dB,
  dan narasi harus tetap jelas di semua titik.

### Penempatan frame-exact (sfx-sync) `[perlu-verifikasi]`

SFX yang telat, kekencangan, atau numpuk adalah cacat paling umum di
video yang diedit AI agent — agent jago motion graphic tapi SFX-nya
sering tidak nempel ke gambar (Reel @dikawbo, Des 2026: pola
`sfx-sync`). Aturan eksplisitnya:

1. **Catat tiap kejadian dulu** — judul muncul, tombol diklik, angka
   muncul, scene berganti — sebelum menaruh suara apa pun.
2. **Cek frame persisnya** — SFX ditaruh TEPAT di frame kejadian itu
   (bukan "sekitar" detiknya). Satu transisi/event = **1 suara**; jangan
   tumpuk dua SFX di satu momen (lihat juga teknik (p): satu momen =
   satu SFX).
3. **Volume pas** — di bawah narasi (target §Volume di atas); SFX yang
   kekencangan menutupi narasi = gagal.
4. **Verifikasi terdengar + tidak double-mix** — dengarkan hasil akhir:
   tiap SFX harus terdengar jelas di frame-nya dan TIDAK ada dua SFX
   yang sama menumpuk (double-mix). Untuk whoosh, verifikasi difference
   signal seperti di `../clip-production/SKILL.md` Langkah 6: SFX hanya
   ada di timestamp-nya, hening di antaranya.

Sumber SFX tambahan: `openverse-audio` (API Openverse — SFX asli
berlisensi terbuka; patuhi aturan lisensi §3 skill itu untuk proyek
monetisasi) atau sintesis ffmpeg di atas.

### Aturan

- SFX di SETIAP transisi (bukan hanya beberapa). Satu jenis SFX per jenis
  transisi — jangan acak (whip selalu whoosh, punch selalu pop).
- Jangan pakai SFX yang sama dua kali berturut-turut untuk transisi yang
  berbeda jenis — penonton merasakan pengulangan.
- Untuk campaign Whop (audio live): SFX boleh, ASALKAN audio live tidak
  ditutupi (sama seperti teknik (n)).

### Remotion

BISA pakai `<Audio>` seperti teknik (n) — tapi LEBIH BAIK campur di ffmpeg
setelah render (lihat di atas). Kalau SFX sudah final sebelum render dan
tidak akan diubah, `<Audio>` di Remotion boleh dipakai. [dari-repo]

## Biaya / efort

- Rendah — sintesis 5 SFX sekali jalan (±1 menit), mixing post-render
  hitungan detik per percobaan; tidak perlu re-render video.

## Risiko visual (risiko audio)

- SFX sintesis terdengar "tipis" dibanding file SFX asli (terutama whoosh
  tanpa sweep frekuensi) — untuk video final, pakai file SFX asli bila ada.
- `loudnorm` pada mix uji yang hampir hening menaikkan max_volume sampai
  ~0 dB (artefak normalisasi) — ukur clipping SELALU pada mix final
  dengan narasi, bukan pada mix uji hening (lihat teknik (p)).
- SFX telat dari titik potong → transisi terasa "kering" lagi.

## Output & kriteria lulus

- SFX di tiap transisi, jenis konsisten per jenis transisi, volume subtil.
- `volumedetect` max_volume < 0 dB pada mix final; narasi jelas di semua
  titik; durasi output = durasi video (tidak molor karena audio SFX).

## Perangkap

- Mencampur SFX SEBELUM video final (di dalam render Remotion) — kalau SFX
  salah, harus re-render video (menit). Campur post-render di ffmpeg.

## Versi yang berjalan

- ffmpeg 8.1.2 [teruji] — sintesis 5 SFX + pola mixing (input sintetis,
  4 Des 2026). Nilai `silencedetect`/`volumedetect` lama (-10,2 dB)
  [dari-repo].
- Remotion 4.0.548 [dari-repo] — contoh `<Audio>` di atas belum di-render
  ulang di refactor ini [perlu-verifikasi].

## Referensi

- Induk: `../SKILL.md` §2 (prinsip 6), §3 (matriks keputusan), §8.1 (anekdot).
- Katalog + ducking + clipping:
  `../../clip-production/transitions.md` § "Suara transisi (SFX)".
- SFX momen (beda dari transisi): `teknik-p.md`.
- Referensi video: Ref 1–4 (`../SKILL.md` §9).
