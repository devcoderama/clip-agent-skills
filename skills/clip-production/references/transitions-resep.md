# Transisi — Katalog Resep ffmpeg

> Dipecah dari `transitions.md` (12 Des 2026, file induk kepanjangan).
> Isi tidak diubah; nomor § sama seperti di file induk.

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
  (spring — lihat [`examples/Transitions.tsx`](../examples/Transitions.tsx),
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
  [`examples/Transitions.tsx`](../examples/Transitions.tsx).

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
  [`examples/Transitions.tsx`](../examples/Transitions.tsx).
