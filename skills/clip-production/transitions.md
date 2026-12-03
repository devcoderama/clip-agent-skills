# Transisi Klip — Katalog + Resep Teruji

Transisi yang bikin klip terasa "AI-edited" (halus, profesional): **bukan
transisi yang paling ramai, tapi yang paling pas di momennya** — halus,
cepat, dan selaras dengan beat/audio.

> **Aturan tertinggi:** kebijakan campaign dan platform SELALU menang
> atas taktik growth. Untuk campaign Whop, transisi adalah edit VISUAL —
> boleh dipakai selama: audio live tetap dipertahankan, on-screen text
> wajib tetap terbaca, dan tidak ada watermark tambahan. Detail kebijakan:
> [`../../references/policies.md`](../../references/policies.md).
>
> Label fakta: `[teruji]` = dijalankan/diukur sendiri (4 Des 2026,
> ffmpeg 8.1.2, input sintetis `testsrc` 270x480 + `sine` 440 Hz,
> kecuali disebut lain); `[dari-repo]` = klaim lama, belum diuji ulang;
> `[perlu-verifikasi]` = belum bisa dipastikan.

## Prinsip

1. **Transisi mengikuti beat, bukan asal potong.** Potongan terjadi di
   ketukan musik / akhir kalimat / momen punchline — bukan di tengah kata.
2. **Transisi itu pendek.** 0,2–0,4 detik. Lebih dari 0,5 detik terasa
   lambat untuk Shorts/Reels.
3. **Satu gaya per video.** Pilih 2–3 transisi andalan, pakai konsisten
   sepanjang klip. Jangan campur 8 gaya sekaligus.
4. **Transisi menyembunyikan potongan, bukan memamerkannya.** Penonton
   harus merasakan energinya, bukan memperhatikan efeknya.
5. **Suara ikut transisi.** Whoosh/SFX pendek di tiap transisi bikin
   efeknya terasa 2x lebih halus (lihat §SFX).

## Aturan kepadatan + "potong" vs "transisi"

- **Maks 1 transisi per ±5 detik; hard cut adalah default.**
  2–3 gaya saja per video. Kalau transisi terasa "norak" di review —
  buang, ganti dengan potongan bersih (hard cut). Hard cut yang tepat
  waktu selalu lebih baik daripada transisi yang salah tempat.
- **"Potong tiap 1–2 detik" ≠ "1 transisi per ~5 detik".**
  *Potongan* (cut) adalah pergantian gambar — klip retention tinggi
  memang memotong tiap 1–2 detik (pattern interrupt: potongan, zoom,
  teks, B-roll). *Transisi* adalah EFEK yang menjembatani potongan
  (crossfade, whip pan, flash). Sebagian besar potongan memakai
  **hard cut** (tanpa efek); hanya ~1 dari 3–5 potongan yang diberi
  efek transisi. Jangan memberi efek di tiap potongan — videonya
  malah terasa murahan.

## Matriks transisi → emosi / tipe konten → kapan dilarang

| Transisi | Rasa / emosi | Cocok untuk | DILARANG saat |
|---|---|---|---|
| Zoom punch-in | Energi naik, fokus ke momen | Semua klip (paling sering dipakai) | Momen butuh ketenangan / duka |
| Zoom punch-out | Napas, ganti topik | Semua klip | Di tengah kalimat |
| Whip pan / slide | Cepat, dinamis | Fakta listicle, podcast, split bagi dua | Audio live yang harus utuh terdengar tanpa jeda |
| Flash (putih) | Hentakan, beat drop | Musik/live, klip challenge viral | Berurutan rapat (risiko photosensitive / norak); menutupi teks wajib campaign |
| Dip to black | Emosional, jeda | Mumford/Ella (live), momen sedih/serius | Terlalu sering (klip jadi terasa putus-putus) |
| Crossfade / dissolve | Halus, mengalir | Fakta listicle, live, scene nyambung | Potongan yang butuh energi / punch |
| Speed ramp | Dramatis, sinematik | Sport, klip challenge viral, COD | Audio live (pitch/tempo berubah) — kecuali segmen sangat pendek |
| Blur in/out | Modern, bersih | Semua klip | Wajah/subjek harus tetap tajam terbaca |
| Shake (impact) | Hentakan keras | Gaming, "MATI!", gol, ledakan | Durasi >0,2 dtk; klip tenang; teks sedang dibaca |
| Glitch / RGB split | Energik, Gen Z | Fakta listicle, meme, momen kocak | Konten serius / emosional; campaign yang menuntut teks bersih |
| Circle open / iris | Klasik, fokus | Pembuka klip, reveal | Tengah klip (terasa kuno) |
| Spin | Playful | Antar-fakta (hemat — maks 1x/klip) | Lebih dari 1x per klip |

**JANGAN dipakai di klip Whop:** transisi yang menutup audio live,
menutupi on-screen text wajib, atau menambah watermark.
**JANGAN dipakai berlebihan:** spin + glitch + flash dalam satu klip = norak.

## Katalog resep ffmpeg

Setiap resep di bawah ini punya: perintah lengkap, penjelasan parameter,
**hasil yang diharapkan**, cara verifikasi, dan `status`.

### 1. Scene-to-scene: `xfade` + `acrossfade` — TIDAK BERUBAH

`status: teruji` `[teruji]` — satu-satunya resep transisi lama yang
benar tanpa perbaikan. Diuji 4 Des 2026: dua segmen 10 dtk →
**video 19,700 dtk / audio 19,715 dtk** (harapan 10+10−0,3 = 19,7;
selisih 15 ms = 1 frame audio — normal).

```bash
ffmpeg -i seg1.mp4 -i seg2.mp4 -filter_complex \
"[0:v][1:v]xfade=transition=fade:duration=0.3:offset=9.7,format=yuv420p[v]; \
 [0:a][1:a]acrossfade=d=0.3[a]" \
-map "[v]" -map "[a]" -c:v libx264 -c:a aac out.mp4
```

- `offset` = detik saat transisi MULAI (di segmen pertama, harus
  **< durasi segmen pertama**). `duration` = lama transisi.
- **PERINGATAN — margin 1 frame [teruji 4 Des 2026]:** `offset`
  + `duration` TIDAK BOLEH melewati durasi *frame-rounded* segmen
  pertama. Durasi nominal (mis. 0,918 dtk) dibulatkan trim ke grid
  frame (55 frame @60fps = 0,9167 dtk); bila akhir transisi melewati
  durasi aktual walau <1 frame, `xfade` MEMBUANG segmen pertama —
  teruji di klip nyata B1 60fps (rantai 2 xfade tanpa margin: video
  7,03 dtk vs audio 10,09 dtk). Aturan: `offset` ≤ durasi_aktual −
  `duration` − 1/fps; `remove_deadair.py` menerapkan ini otomatis
  (offset = total − durasi − 1/fps, acrossfade d = durasi + 1/fps).
- **Syarat:** kedua input harus sama fps dan resolusi; `acrossfade d`
  harus = durasi `xfade`.
- **Audio:** selalu pasangkan `xfade` dengan `acrossfade` (d sama)
  supaya audio tidak putus kasar.
- Ganti `transition=` sesuai katalog: `fade` (crossfade),
  `wipeleft`/`wiperight` (whip pan), `slideleft`/`slideright` (slide),
  `smoothleft`/`smoothright` (slide halus), `circleopen` (iris),
  `dissolve`, `pixelize` (glitch-ish), `fadeblack` (dip to black),
  `fadewhite` (flash putih), `hblur` (blur).
  Daftar lengkap: `fade`, `wipeleft`, `wiperight`, `wipeup`,
  `wipedown`, `slideleft`, `slideright`, `slideup`, `slidedown`,
  `smoothleft`, `smoothright`, `smoothup`, `smoothdown`,
  `circlecrop`, `rectcrop`, `circleopen`, `circleclose`, `horzopen`,
  `horzclose`, `vertopen`, `vertclose`, `diagbl`, `diagbr`, `diagtl`,
  `diagtr`, `hlslice`, `hrslice`, `vuslice`, `vdslice`, `dissolve`,
  `pixelize`, `radial`, `hblur`, `fadeblack`, `fadewhite`.
  Varian selain `fade` belum diuji satu per satu `[dari-repo]`.
- **Hasil yang diharapkan:** durasi total = dur1 + dur2 − duration
  xfade (video dan audio sama, selisih ≤1 frame).
- **Verifikasi:** `ffprobe -show_entries stream=duration` pada
  video dan audio; bandingkan dengan hitungan di atas.

### 2. Zoom punch-in (di dalam satu segmen, di momen kunci)

`status: teruji` (di sintetis) + `[perlu-verifikasi]` di footage nyata.

**Resep dipertahankan** — tapi dengan label jujur: klaim "zoompan `d=1`
jitter/patah-patah" **TIDAK ter-reproduksi di input sintetis**
`[teruji]`. Diuji 4 Des 2026 (juga di AUDIT §3.3): trim 2 dtk →
**60 frame / 2,000 dtk / 30 fps — tepat**; zoom naik halus dan
monoton; frame-diff MAD rata-rata 2,07, maks 6,53 (tanpa lonjakan).
Jitter mungkin hanya muncul di footage nyata (gerakan cepat / 60fps /
sumber panjang) — itu yang masih `[perlu-verifikasi]`.

```bash
ffmpeg -i seg.mp4 -vf \
"trim=start=10:end=12,setpts=PTS-STARTPTS, \
 zoompan=z='min(1+0.1*on/60,1.1)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30" \
-c:v libx264 -c:a copy punch.mp4
```

- `on` = nomor frame output; `1+0.1*on/60` = zoom naik 10% selama
  60 frame (2 detik @30fps). `min(...,1.1)` = berhenti di 1.10.
- Untuk punch-in CEPAT (0,3 dtk = 9 frame): ganti `on/60` jadi `on/9`
  dan `1.1` jadi `1.08`.
- Resep memakai `trim=start=10:end=12` — asumsi klip >12 dtk;
  sesuaikan dengan segmenmu.
- **Rekomendasi utama (lebih aman):** punch-in di **Remotion**
  (spring — lihat [`examples/Transitions.tsx`](examples/Transitions.tsx),
  komponen `PunchIn`) atau potong segmen lalu `scale` + `crop`
  statis (zoom tetap, tanpa animasi). Pakai `zoompan` hanya bila
  kedua alternatif itu tidak bisa — dan **uji dulu di segmen pendek**
  sebelum render penuh.
- **Hasil yang diharapkan:** frame count = durasi × fps; zoom naik
  monoton tanpa loncatan.
- **Verifikasi:** `ffprobe -count_frames` + ukur frame-diff MAD
  antar frame berurutan (lonjakan >3x rata-rata = jitter).

### 3. Speed ramp (slow-mo di momen kunci) — DIPERBAIKI (bug audio)

`status: teruji` `[teruji]`

**BUG LAMA (jangan pakai resep lama):** `trim` di `-vf` hanya memotong
VIDEO; audio lewat `-af` tanpa `atrim` tetap penuh. Uji 4 Des 2026
(juga AUDIT §3.5): slow-mo 0.5x tanpa `atrim` → **video 1,97 dtk vs
audio 19,99 dtk** — file jadi ~20 dtk, desync total. Saat segmen ini
dirangkai ke klip, semua yang sesudahnya bergeser.

**Resep benar — tambah `atrim` + `asetpts` di rantai audio:**

status: teruji `[teruji]`
```bash
# Segmen 2-3 detik jadi slow-mo 0.5x (durasi jadi ~2 detik)
ffmpeg -i seg.mp4 -vf \
"trim=start=2:end=3,setpts=PTS-STARTPTS,setpts=2*PTS" \
-af "atrim=start=2:end=3,asetpts=PTS-STARTPTS,atempo=0.5" \
-c:v libx264 -c:a aac slow.mp4
```

status: teruji `[teruji]`
```bash
# Segmen 2-4 detik jadi cepat 2x (durasi jadi ~1 detik)
ffmpeg -i seg.mp4 -vf \
"trim=start=2:end=4,setpts=PTS-STARTPTS,setpts=0.5*PTS" \
-af "atrim=start=2:end=4,asetpts=PTS-STARTPTS,atempo=2.0" \
-c:v libx264 -c:a aac fast.mp4
```

- `setpts=2*PTS` = video 0.5x (lambat); `setpts=0.5*PTS` = video 2x
  (cepat). `atempo` harus sama faktornya dengan video.
- Kalau audio tidak boleh berubah (live music), **jangan** pakai
  `atempo` — potong audio terpisah atau biarkan audio jalan normal
  dan hanya video yang slow-mo (sinkronisasi akan bergeser — hanya
  untuk momen sangat pendek).
- Speed ramp yang terasa "AI": cepat (1.5x) → normal → slow-mo (0.5x)
  di momen kunci, lalu kembali normal. Rangkai 3 segmen dengan `xfade`
  di antaranya.
- **Hasil yang diharapkan:** slow-mo 0.5x: video 1,967 dtk +
  audio 1,972 dtk (terukur 4 Des 2026); cepat 2x: video 1,066 dtk +
  audio 1,000 dtk. Selisih ±1–2 frame dari hitungan = rounding batas
  trim, bukan bug.
- **Verifikasi:** `ffprobe -show_entries stream=duration` — durasi
  video dan audio harus sama (±0,05 dtk). Bila audio jauh lebih
  panjang, `atrim` ketinggalan.

### 4. Flash putih / dip to black (di titik beat) — DIPERBAIKI TOTAL

`status: teruji` `[teruji]`

**RESEP LAMA DIBUANG — BUG [teruji]:**

```bash
# JANGAN PAKAI — resep ini SALAH (didokumentasikan sebagai contoh bug)
# fade=t=in:st=5:d=0.075:color=white,fade=t=out:st=5.075:d=0.075:color=white
```

Hasil uji: luma **255 (putih murni) di SEMUA frame t<5 dan t>5,15** —
video putih 9,87 dtk dari 10 dtk; konten hanya terlihat ~0,13 dtk.
Dip-to-black pola yang sama (luma 0 di mana-mana kecuali ~8 frame).

**PENYEBAB:** `fade=t=in` berarti "mulai dari warna fade, lalu muncul
ke video" — SEBELUM `st`, frame ADALAH warna fade. `fade=t=out`
berarti "dari video menuju warna fade" — SESUDAH `st+d`, frame ADALAH
warna fade. Dua fade berurutan = video hanya hidup di celah 0,07–0,15
dtk di antaranya.

**Resep benar — `drawbox` + `enable='between(...)'`:**

status: teruji `[teruji]`
```bash
# Flash putih 0,15 detik di detik ke-5
ffmpeg -i in.mp4 -vf \
"drawbox=x=0:y=0:w=iw:h=ih:color=white:t=fill:enable='between(t,5,5.15)'" \
-c:a copy out.mp4
```

status: teruji `[teruji]`
```bash
# Dip to black 0,3 detik di detik ke-8
ffmpeg -i in.mp4 -vf \
"drawbox=x=0:y=0:w=iw:h=ih:color=black:t=fill:enable='between(t,8,8.3)'" \
-c:a copy out.mp4
```

- `drawbox ... t=fill` menutup seluruh frame dengan warna; `enable`
  membatasinya hanya ke jendela waktu. Di luar jendela, frame tidak
  disentuh sama sekali.
- **Hasil yang diharapkan (terukur 4 Des 2026):** flash — luma normal
  ~127–128 di luar jendela, **255 hanya frame 150–152** (t=5,00–5,07);
  dip — luma **0 hanya frame 240–249** (t=8,00–8,30), normal ~127
  di luar jendela.
- **Verifikasi:** decode ke rawvideo + hitung luma rata-rata per frame
  (skrip ukur: `ffmpeg -i out.mp4 -f rawvideo -pix_fmt gray -` +
  numpy). Luma harus normal di luar jendela, ekstrem hanya di dalam
  jendela.
- Taruh TEPAT di beat / di momen punchline (cek waveform audio atau
  transkrip).
- Alternatif Remotion: komponen `Flash` di
  [`examples/Transitions.tsx`](examples/Transitions.tsx).

### 5. Shake (impact, 0,2 detik) — DIPERBAIKI (segmentasi)

`status: teruji` `[teruji]`

**ONE-LINER LAMA DIBUANG — BUG [teruji]:**

```bash
# JANGAN PAKAI — resep ini SALAH (didokumentasikan sebagai contoh bug)
# crop=iw-20:ih-20:10+10*sin(2*PI*t*25):10+10*cos(2*PI*t*25)
```

Hasil uji: output **250x460 dari input 270x480** (resolusi mengecil —
crop tanpa `scale` kembali) DAN efek berlaku untuk **seluruh klip**
(tanpa batas waktu).

**Resep benar — segmentasi + `crop`+`scale` di dalam segmen:**

status: teruji `[teruji]`
```bash
# 1. Potong 3 segmen: sebelum (0-3), shake (3-3.2), sesudah (3.2-10)
ffmpeg -y -v error -i in.mp4 -vf "trim=start=0:end=3,setpts=PTS-STARTPTS" \
  -af "atrim=start=0:end=3,asetpts=PTS-STARTPTS" -c:v libx264 -c:a aac segA.mp4
ffmpeg -y -v error -i in.mp4 -vf "trim=start=3:end=3.2,setpts=PTS-STARTPTS,crop=iw-20:ih-20:10+10*sin(2*PI*t*25):10+10*cos(2*PI*t*25),scale=270:480" \
  -af "atrim=start=3:end=3.2,asetpts=PTS-STARTPTS" -c:v libx264 -c:a aac segB.mp4
ffmpeg -y -v error -i in.mp4 -vf "trim=start=3.2:end=10,setpts=PTS-STARTPTS" \
  -af "atrim=start=3.2:end=10,asetpts=PTS-STARTPTS" -c:v libx264 -c:a aac segC.mp4
# 2. Rangkai kembali
printf "file 'segA.mp4'\nfile 'segB.mp4'\nfile 'segC.mp4'\n" > concat.txt
ffmpeg -y -v error -f concat -safe 0 -i concat.txt -c copy shake.mp4
```

- `crop` mengecilkan frame 20 px lalu `scale` mengembalikannya ke
  ukuran asli — resolusi output tetap.
- Pembatasan waktu lewat **segmentasi** (potong → efek → rangkai),
  BUKAN lewat `enable` — lihat peringatan di bawah.
- **Hasil yang diharapkan (terukur 4 Des 2026):** output tetap
  **270x480**, durasi 10,02 dtk; luma di jendela shake sedikit
  berbeda dari sumber (124,8 vs ~127 — isi bergeser, wajar).
- **Verifikasi:** `ffprobe` resolusi + durasi; cek frame di dalam
  dan di luar jendela (di luar jendela gambar harus identik dengan
  sumber).

**PERINGATAN — dua jalan pintas yang GAGAL, jangan ditulis:**

- `enable` pada `crop` **GAGAL** di ffmpeg 8.1.2 `[teruji]`:
  `Timeline ('enable' option) not supported with filter 'crop'`,
  exit error. Filter `crop` tidak mendukung timeline.
- Varian `offset × between()` **DITOLAK** `[teruji]`: jalan (exit 0)
  tapi MAD vs sumber ~31 di SEMUA frame (juga di luar jendela) —
  crop (0,0) + scale = zoom statis 8% sepanjang klip + lompatan di
  batas jendela. Bukan perbaikan bersih.
- Hanya untuk momen SANGAT pendek (0,15–0,2 dtk). Shake di sepanjang
  klip = bikin pusing.
- Alternatif yang lebih terkontrol: komponen `Shake` di
  [`examples/Transitions.tsx`](examples/Transitions.tsx).

## SFX kit — sintesis + mixing

### Sintesis SFX dengan ffmpeg (bisa dibuat ulang, tanpa file eksternal)

`status: teruji` `[teruji]` — semua file di bawah dibuat dan diukur
4 Des 2026 (`volumedetect`: mean/max dB). Sumber SFX bebas lisensi
tetap boleh dipakai (YouTube Audio Library, Pixabay, Freesound — cek
lisensi per file); sintesis di sini untuk saat tidak ada file SFX.

```bash
# Riser (whoosh naik, 0,5 dtk) — sweep sine 300 -> 2300 Hz
ffmpeg -y -v error -f lavfi -i "aevalsrc=sin(2*PI*(300+2000*t)*t):d=0.5" \
  -af "volume=0.5,afade=t=in:st=0:d=0.4,afade=t=out:st=0.35:d=0.15" riser.wav
# Terukur: durasi 0,500 dtk, mean -14,7 dB, max -7,2 dB
```

status: teruji `[teruji]`
```bash
# Whoosh (0,3 dtk) — white noise + bandpass + fade in/out
ffmpeg -y -v error -f lavfi -i "anoisesrc=color=white:d=0.3" \
  -af "bandpass=f=1000:width_type=h:width=4,volume=8.0,afade=t=in:st=0:d=0.12,afade=t=out:st=0.18:d=0.12" whoosh.wav
# Terukur: durasi 0,300 dtk, mean -24,9 dB, max -16,2 dB
# PERINGATAN: whoosh SANGAT sensitif terhadap gain — versi volume=0.6
# terukur max -42,4 dB (nyaris tak terdengar). Selalu cek volumedetect
# dan naikkan volume= bila max < -20 dB.
```

status: teruji `[teruji]`
```bash
# Hit / thump (0,3 dtk) — sine 90 Hz decay cepat
ffmpeg -y -v error -f lavfi -i "sine=frequency=90:duration=0.3" \
  -af "volume=0.9,afade=t=out:st=0:d=0.3" hit.wav
# Terukur: durasi 0,300 dtk, mean -26,8 dB, max -19,1 dB
```

status: teruji `[teruji]`
```bash
# Pop (0,08 dtk) — sine 800 Hz sangat pendek
ffmpeg -y -v error -f lavfi -i "sine=frequency=800:duration=0.08" \
  -af "volume=0.7,afade=t=out:st=0:d=0.08" pop.wav
# Terukur: durasi 0,080 dtk, mean -28,9 dB, max -21,2 dB
```

| Transisi | SFX | File sintesis | Durasi |
|---|---|---|---|
| Whip pan / slide | Whoosh | `whoosh.wav` | 0,2–0,3 dtk |
| Zoom punch-in | Whoosh naik / riser pendek | `riser.wav` | 0,2 dtk |
| Flash | Hit / impact | `hit.wav` | 0,1 dtk |
| Dip to black | Suara turun / low thud | `hit.wav` (volume lebih kecil) | 0,3 dtk |
| Speed ramp | Riser + hit di titik slow-mo | `riser.wav` + `hit.wav` | 0,5 dtk |
| Glitch | Glitch zap | `pop.wav` | 0,15 dtk |

### Mixing: SFX di bawah dialog (ducking) + cek clipping

**Resep utama — volume envelope (deterministis)** `status: teruji`
`[teruji]`. SFX ditaruh di detik yang diketahui (mis. t=2,0–2,3),
dialog diturunkan ke 0,35x (−9,1 dB) hanya selama SFX:

```bash
# Dialog ducked 0.35x selama SFX (t=2.0-2.3) + whoosh di t=2.0
ffmpeg -y -v error -i video.mp4 -i whoosh.wav -filter_complex \
"[0:a]volume='if(between(t,2,2.3),0.35,1)':eval=frame[duck]; \
 [1:a]adelay=2000|2000,apad[fx]; \
 [duck][fx]amix=inputs=2:duration=first:normalize=0[a]" \
-map 0:v -map "[a]" -c:v copy -c:a aac out.mp4
```

- `eval=frame` = ekspresi dievaluasi per frame audio; `between(t,2,2.3)`
  = jendela SFX. Ganti angka 2 / 2.3 dengan waktu transisi dan 0.35
  dengan kedalaman ducking (0,35 = dialog −9,1 dB di bawah SFX).
- `adelay=2000|2000` = tunda SFX 2000 ms (stereo: satu nilai per
  channel — samakan channel input dulu bila sumber mono, lihat
  catatan di bawah). `apad` mencegah `sidechaincompress`/`amix`
  terpotong di akhir SFX.
- **Hasil yang diharapkan (terukur 4 Des 2026):** durasi output
  5,000 dtk (sama dengan sumber); dialog −21,1 dB di luar jendela →
  **−30,2 dB di dalam jendela** (diukur via decode PCM + RMS per
  jendela 0,1 dtk); max campuran −11,0 dB (tanpa clipping).
- **Verifikasi ducking — JANGAN pakai `volumedetect` + `-ss`/`-to`**
  (terukur memberi angka menyesatkan, mis. −23,6 dB untuk segmen yang
  sebenarnya −30,2 dB). Decode ke PCM lalu hitung RMS per jendela
  (Python + numpy) atau pakai `astats` per segmen.

**Alternatif — `sidechaincompress` (otomatis, tapi lambat)**
`status: teruji` (dengan caveat) `[teruji]`:

```bash
ffmpeg -y -v error -i video.mp4 -i whoosh.wav -filter_complex \
"[1:a]adelay=2000|2000,apad[fx]; \
 [0:a][fx]sidechaincompress=threshold=0.02:ratio=10:attack=5:release=100[duck]; \
 [duck][fx]amix=inputs=2:duration=first:normalize=0[a]" \
-map 0:v -map "[a]" -c:v copy -c:a aac out.mp4
```

- **Caveat [teruji]:** deteksi RMS `sidechaincompress` bereaksi
  LAMBAT — sidechain 1 dtk yang di-delay ke t=2 hanya menurunkan
  dialog ~1,5 dB (dari −24,1 ke −25,6 dB), sementara sidechain yang
  aktif sejak t=0 menurunkan 13,7 dB. Untuk SFX pendek (0,2–0,3 dtk)
  ducking-nya nyaris tidak terasa. Pakai resep volume-envelope di
  atas untuk SFX pendek; `sidechaincompress` hanya untuk musik latar
  panjang yang terus-menerus.
- **Perangkap `adelay` pada mono [teruji]:** `adelay=2000|2000`
  pada input MONO berperilaku aneh (sinyal bocor sebelum tunda,
  level berubah). Samakan channel dulu
  (`aformat=channel_layouts=stereo`) atau pakai satu nilai
  `adelay=2000` untuk mono. Klip final umumnya stereo — cek
  `ffprobe` channel sebelum mixing.

**Pemeriksaan clipping (wajib setelah mixing)** `status: teruji`
`[teruji]`:

```bash
ffmpeg -v info -i out.mp4 -af volumedetect -f null - 2>&1 | grep -E "mean_volume|max_volume"
```

- `max_volume` harus ≤ −1 dB (target true peak ≤ −1 dBTP setelah
  `loudnorm`). Bila max mendekati 0 dB, turunkan `volume=` SFX atau
  jalankan `scripts/loudnorm.sh`.
- **Untuk campaign Whop:** SFX boleh ditambahkan ASALKAN audio live
  tidak ditutupi — SFX hanya di titik transisi (0,2 dtk), volume di
  bawah audio live. Jangan pernah ganti audio live dengan musik.

## Batas dengan editing-advanced

File ini = **katalog transisi + resep + SFX mixing**.
[`../editing-advanced/SKILL.md`](../editing-advanced/SKILL.md) =
**kapan pakai tiap teknik + emosi + kombinasi per jenis video**
(teknik a–p, storytelling 3D, matriks keputusan). Jangan duplikasi
resep dari sana ke sini atau sebaliknya — tautkan saja.

Teknik visual lanjutan (kinetic typography, pill caption, B-roll
takeover, overlay grafik, kartu 3D miring, cutout + background
ilustrasi, mockup UI, matchcut split screen, freeze frame, grow
effect, caption posisi dinamis) ada di `editing-advanced`.

**Posisi caption:** angka "minimal 350px di atas bawah frame" di versi
lama file ini SUDAH DIHAPUS — satu sumber kebenaran posisi caption
adalah
[`../../references/caption-preset.md`](../../references/caption-preset.md)
(Shorts-only tepi bawah y1500–1560; cross-post ≤1248).

## Resep Remotion

Resep Remotion (slide, punch-in spring, blur, flash, shake) dipindah
ke file contoh yang bisa di-render:
[`examples/Transitions.tsx`](examples/Transitions.tsx)
(komponen `Transition`, `PunchIn`, `Shake`, `Flash` — lengkap dengan
import; status `[dari-repo]`, belum diuji render).

## Checklist sebelum render

- [ ] Transisi ditaruh di beat / akhir kalimat / punchline — bukan di tengah kata.
- [ ] Durasi tiap transisi 0,2–0,4 detik (flash 0,1–0,15; dip to black 0,3).
- [ ] Maksimal 1 transisi per ~5 detik; 2–3 gaya saja per video; hard cut sebagai default.
- [ ] Audio live tetap utuh (campaign Whop); SFX hanya di titik transisi, volume di bawah audio live.
- [ ] On-screen text wajib tetap terbaca selama transisi (Mumford/Ella).
- [ ] Verifikasi frame di tiap transisi (frame sebelum, tengah, sesudah) — tidak ada frame hitam/pecah/teks terpotong.
- [ ] Verifikasi durasi A/V (speed ramp) dan luma (flash/dip) sesuai §1–§5.
- [ ] Cek clipping setelah mixing (`volumedetect` max ≤ −1 dB).
- [ ] Kalau transisi terasa "norak" di review — buang, ganti dengan potongan bersih (hard cut).
