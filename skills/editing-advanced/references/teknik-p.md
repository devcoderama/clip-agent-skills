# (p) SFX yang sesuai konten (matched SFX) — bunyi yang maknanya cocok dengan momen

> Induk: [`../SKILL.md`](../SKILL.md) (prinsip, matriks keputusan, indeks).
>
> **Beda dari teknik (o):** (o) = bunyi PINDAH scene, (p) = bunyi ISI momen.
> Keduanya boleh ada di video yang sama — SFX transisi di batas scene,
> SFX momen di dalam scene.
>
> Label fakta: `[teruji]` = dijalankan/diukur sendiri; `[dari-repo]` = klaim
> lama, belum diuji ulang; `[perlu-verifikasi]` = belum bisa dipastikan.

## Tujuan

SFX yang dipilih karena MAKNANYA cocok dengan teks/animasi yang
sedang tampil di layar — bukan sekadar bunyi transisi. SFX memperkuat
emosi/makna momen itu.

## Kapan dipakai

Di momen kunci saja — kemunculan elemen besar, punchline,
perubahan emosi. JANGAN di setiap kata (nanti jadi berisik dan SFX
kehilangan makna).

## Kapan TIDAK dipakai

- Di setiap kata — hanya momen kunci (kemunculan elemen besar, punchline,
  perubahan emosi). Kalau semua berbunyi, tidak ada yang menonjol.
- SFX yang emosinya salah (mis. whoosh untuk momen sedih, ding untuk momen
  seram) — SFX yang salah LEBIH BURUK daripada tidak ada SFX.
- Dua SFX ditumpuk di satu momen (error + pop bersamaan = berisik) — satu
  momen = satu SFX.
- SFX yang tidak nempel ke frame kejadian (telat / terlalu awal) —
  penempatan frame-exact wajib: cek frame persis momennya, satu suara
  per event — lihat `teknik-o.md` § "Penempatan frame-exact (sfx-sync)".

## Input yang dibutuhkan

- Daftar momen kunci + emosi tiap momen + timestamp kemunculan elemen
  (dari konstanta timing komponen, BUKAN dari batas scene).
- File SFX (Freesound / Pixabay) atau sintesis ffmpeg di bawah.

## Langkah

### APA

SFX yang dipilih karena MAKNANYA cocok dengan teks/animasi yang
sedang tampil di layar — bukan sekadar bunyi transisi. SFX memperkuat
emosi/makna momen itu. Contoh nyata (review reviewer, video Gen Z v3):
saat tengkorak raksasa muncul dengan efek glitch di scene "EMOJI KETAWA
GEN Z", kasih sound kayak **sound error** (bunyi error komputer / sting
horor) — bunyi yang "salah" untuk momen yang "salah". Reviewer: "tambahin
sound efek kayak sound error kalo ada teks atau animasi kayak gitu dengan
sound yang sesuai pasti mantap" — dan skor naik 78 → jalan ke 80 (lihat
`../SKILL.md` §8.1). Ini BUKAN SFX transisi — transisi adalah bunyi pindah
scene (teknik (o)); ini adalah bunyi ISI momen.

### Tabel pemetaan momen → SFX (contoh nyata dari video Gen Z + umum)

| Momen di layar | SFX | Durasi | Catatan |
|---|---|---|---|
| Tengkorak / glitch / momen seram | Error sting (dua nada) / sting horor pendek | ~0,3 dtk | Contoh Gen Z F2: tengkorak muncul → error sound. |
| "BOOMER!" (ejekan) | Error buzz / record scratch / "bruh" (komedi) | ~0,3 dtk | Nada "salah" = ejekan terasa. |
| Angka besar muncul ("70%") | Pop / cash register / ding | ~0,15 dtk | Angka harus "berbunyi" saat muncul. |
| "2X" / kecepatan | Fast-forward whoosh / chipmunk | ~0,5 dtk | Bunyi ngebut = rasa ngebut. |
| Notifikasi HP / telepon | Notification ding / ringtone pendek | ~0,3 dtk | Bunyi yang penonton kenal dari HP sendiri. |
| +999 / like | Heart pop / sparkle | ~0,2 dtk | Ringan, manis — jangan thump berat. |
| Teks kunci muncul (pill) | Pop lembut / typewriter tick | ~0,1 dtk | Satu tick per pill, bukan per kata. |
| Momen "salah" / plot twist | Record scratch / trombone sedih (womp) | ~0,25–0,6 dtk | Scratch = "tunggu dulu"; womp = "gagal". |

### Volume — sama subtilnya dengan SFX transisi

~-18 sampai -12 dB di bawah narasi. SFX momen memperkuat, BUKAN menutupi
narasi.

### Sumber SFX

1. **Freesound** (freesound.org) — cari "error", "horror sting",
   "record scratch", "cash register", "notification". Pakai link file
   langsung.
2. **Pixabay sound effects** (pixabay.com/sound-effects) — gratis, tanpa
   login. Catatan: Pixabay pernah DIBLOKIR Cloudflare 403 dari VM (saat
   mengerjakan Gen Z v3) — kalau 403, pakai Freesound atau sintesis.
3. **Fallback: sintesis dengan ffmpeg** — perintah di bawah sudah DIUJI
   sampai me-render. Kualitasnya cukup untuk momen singkat; kalau mau
   bunyi yang lebih kaya (mis. error Windows asli), pakai file SFX asli.

Status resep sintesis: [teruji] — ketiga perintah di bawah dijalankan
4 Des 2026 (ffmpeg 8.1.2, input `lavfi`); semua me-render WAV dengan benar.

```bash
# error sound — dua nada sine berurutan: 660 Hz (0,15 dtk) lalu 520 Hz (0,15 dtk), total 0,3 dtk
ffmpeg -y -f lavfi -i "sine=frequency=660:duration=0.15" -f lavfi -i "sine=frequency=520:duration=0.15" -filter_complex "[0:a]volume=0.5[a1];[1:a]adelay=150|150,volume=0.5[a2];[a1][a2]amix=inputs=2:normalize=0,afade=t=out:st=0.2:d=0.1" error.wav
# pop — burst sine 700 Hz + fade keluar cepat (0,12 dtk) — sama seperti teknik (o)
ffmpeg -y -f lavfi -i "sine=frequency=700:duration=0.12" -af "afade=t=out:st=0.04:d=0.08,volume=0.5" pop.wav
# record scratch — noise burst pendek 0,25 dtk, bandpass tinggi + fade cepat
ffmpeg -y -f lavfi -i "anoisesrc=color=white:duration=0.25" -af "bandpass=f=2500:width_type=h:width=800,afade=t=in:st=0:d=0.02,afade=t=out:st=0.15:d=0.1,volume=0.5" scratch.wav
```

### Mencampur — sama seperti teknik (o), bedanya timestamp

SFX dicampur post-render dengan `adelay` + `amix` + `loudnorm`. Bedanya:
timestamp SFX momen didapat dari **konstanta timing komponen (saat elemen
muncul)**, BUKAN dari batas scene. Contoh: error sound di t=2,0 dtk
(tengkorak muncul), scratch di t=3,5 dtk.

Status resep mixing: [teruji] — pola di bawah dijalankan 4 Des 2026
(ffmpeg 8.1.2) pada klip sintetis 3 detik dengan SFX di t=1,0 / 2,0 dtk;
render sukses, `volumedetect` max_volume -9,6 dB (tidak ada clipping).
Timestamp 2,0 / 3,5 dtk pada contoh di bawah adalah CONTOH (sesuaikan
dengan kemunculan elemen di videomu).

```bash
ffmpeg -y -i video-narasi.mp4 -i error.wav -i scratch.wav -filter_complex "[1:a]adelay=2000|2000,volume=0.25[e1];[2:a]adelay=3500|3500,volume=0.25[s1];[0:a][e1][s1]amix=inputs=3:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[a]" -map 0:v -map "[a]" -c:v copy -c:a aac out.mp4
```

- **Verifikasi** [dari-repo]: `silencedetect` pada mix uji (base hening)
  membuktikan penempatan TEPAT — bunyi hanya di 2,00–2,30 dtk (error,
  0,3 dtk) dan 3,50–3,75 dtk (scratch, 0,25 dtk), hening di antaranya.
  Dengan narasi hadir, `volumedetect` max_volume -9,2 dB = tidak ada
  clipping. Angka-angka itu dari pengujian repo lama, belum diulang di
  refactor ini. Cek yang sama di video sendiri: max_volume harus < 0 dB,
  narasi tetap jelas.
- **Catatan jujur:** pada mix uji ber-base hening, `loudnorm` menaikkan
  max_volume sampai -0,0 dB (artefak normalisasi atas file yang hampir
  hening) — ukur clipping SELALU pada mix final dengan narasi, bukan
  pada mix uji hening.

### Aturan

- Satu momen = satu SFX. Jangan ditumpuk (error + pop bersamaan = berisik).
- Timing PERSIS saat visual muncul (frame yang sama) — SFX yang telat
  0,2 detik terasa salah.
- SFX harus cocok EMOSI momennya. SFX yang salah (mis. whoosh untuk momen
  sedih, ding untuk momen seram) LEBIH BURUK daripada tidak ada SFX.
- Jangan pakai SFX di SETIAP kata — hanya di momen kunci (kemunculan
  elemen besar, punchline, perubahan emosi). Kalau semua berbunyi, tidak
  ada yang menonjol.
- Bedakan dari SFX transisi (o): (o) = bunyi PINDAH scene, (p) = bunyi ISI
  momen. Keduanya boleh ada di video yang sama — SFX transisi di batas
  scene, SFX momen di dalam scene.
- Untuk campaign Whop (audio live): SFX momen boleh, ASALKAN audio live
  tidak ditutupi (sama seperti teknik (n) + (o)).

### Remotion

BISA pakai `<Audio>` seperti teknik (n) — tapi LEBIH BAIK
campur di ffmpeg setelah render (lihat di atas). Timestamp momen sudah
pasti dari konstanta timing komponen, jadi mixing ffmpeg-nya langsung.
[dari-repo]

## Biaya / efort

- Rendah — sintesis 3 SFX sekali jalan, mixing post-render hitungan detik;
  tidak perlu re-render video.

## Risiko visual (risiko audio)

- SFX momen yang emosinya salah merusak momen lebih parah daripada
  ketiadaan SFX — uji dengan menonton tanpa melihat tabel (apakah bunyinya
  "terasa benar"?).
- SFX sintesis (error dua nada sine) terdengar sederhana dibanding error
  Windows asli — untuk momen kunci video final, pakai file SFX asli bila ada.
- `loudnorm` pada mix uji hening menaikkan max_volume ke ~0 dB (artefak) —
  jangan panik; ukur pada mix final dengan narasi.

## Output & kriteria lulus

- Satu SFX per momen kunci, timing PERSIS di frame kemunculan elemen,
  emosi cocok, volume subtil, max_volume < 0 dB pada mix final.
- Tidak ada SFX di tiap kata; penonton bisa menyebutkan bunyi tiap momen
  kunci setelah menonton sekali.

## Perangkap

- Mencampur SFX momen dengan timestamp batas scene (itu wilayah teknik
  (o)) — timestamp momen = saat elemen muncul di dalam scene.

## Versi yang berjalan

- ffmpeg 8.1.2 [teruji] — sintesis 3 SFX + pola mixing (input sintetis,
  4 Des 2026; max_volume -9,6 dB pada mix uji). Nilai `silencedetect` /
  `volumedetect` lama (-9,2 dB) [dari-repo].
- Remotion 4.0.548 [dari-repo] — contoh `<Audio>` di atas belum di-render
  ulang di refactor ini [perlu-verifikasi].

## Referensi

- Induk: `../SKILL.md` §2 (prinsip 6), §3 (matriks keputusan), §8.1 (anekdot).
- SFX transisi (beda dari momen): `teknik-o.md`; sound design umum:
  `teknik-n.md`.
- Katalog + ducking + clipping:
  `../../clip-production/transitions.md` § "Suara transisi (SFX)".
- Referensi video: Ref 1–4 (`../SKILL.md` §9).
