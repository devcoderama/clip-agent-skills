---
name: ffmpeg-cut-export
description: "Cookbook FFmpeg untuk cut dan export klip vertikal 1080x1920: potong/trim, scale/crop lima layout, encode H.264 + AAC, verifikasi ffprobe, dan loudnorm EBU R128; pakai saat memotong atau mengekspor klip dari pipeline clip-production."
version: 3.0.1
last_verified: 2026-12-04
expires: 2027-03-04
---

# FFmpeg Cut & Export — Cookbook Potong dan Ekspor Klip

> Cookbook perintah FFmpeg untuk **cut & export** klip vertikal **1080x1920, H.264 + AAC** dari pipeline `clip-production`. Perintah di sini diambil dari script pipeline repo (`render_clip.sh`, `loudnorm.sh`) atau dijalankan sendiri di VM ini (ffmpeg 8.1.2, CPU-only). Tidak ada teknik di skill ini yang menjamin performa platform apa pun — yang dijamin hanya angka teknis yang terukur (resolusi, durasi, loudness).

## 1. Tujuan

Memotong sumber menjadi klip bersih, mengubahnya ke layout vertikal, mengekspornya dengan preset encoding repo, dan memverifikasi hasilnya dengan `ffprobe` — tanpa menebak flag, tanpa merusak sinkronisasi subtitle, dan tanpa mengulang kegagalan yang sudah terdokumentasi (subtitle bergeser, loudnorm divergen, muxer salah tebak).

## 2. Kapan dipakai

**Pakai saat:** memotong window klip dari sumber; mengekstrak audio untuk transkripsi/Whisper; mengubah klip 16:9 menjadi vertikal 1080x1920 (salah satu dari lima layout §6); mengekspor klip final (CRF atau bitrate); menormalisasi loudness ke -14 LUFS; menggabungkan segmen (hook reorder, hapus dead air).
**Jangan pakai saat:** download sumber (skill `yt-dlp-download`); transkripsi kata (skill `whisper-subtitles`); render motion graphics Remotion (skill `remotion-shorts`); upload/publikasi (skill `whop-clip-ship`).

## 3. Prasyarat

| Tool | Versi / kondisi | Keterangan |
|---|---|---|
| ffmpeg + ffprobe | **8.1.2** | `last_verified: 2026-12-04` [teruji] |
| CPU | Tanpa GPU | VM ini CPU-only — semua encode `libx264` [teruji] |
| RAM | 7,7 GB | Render satu per satu; cek `free -m` dulu (§11) |
| Disk output | Home disk | `/tmp` tmpfs hanya 512 MB — JANGAN output ke `/tmp` (§11) |

## 4. Aturan seeking — baca dulu sebelum perintah apa pun

**Output seeking (`-ss` SETELAH `-i`) tidak me-reset timestamp**, sehingga filter `subtitles`/`ass` membaca waktu sumber, bukan waktu klip — subtitle bergeser [dari-repo]. Prosedur yang benar, dua langkah: **1. Pre-trim** sumber ke file bersih (boleh pakai input seeking, §5.1) — tanpa filter subtitle. **2. Render dari file bersih itu TANPA seeking**, dengan ASS berbasis waktu 0 (kata pertama di t=0 klip) [dari-repo]. Bukti repo: render ASS PlayRes eksplisit pada file pre-trim — teks muncul di frame t=2 dtk (window dialog 1–4 dtk) [dari-repo]. **Jangan pernah** menambahkan `-ss` pada perintah render/layout (§6) atau pada perintah loudnorm (§9).

## 5. Potong / trim

### 5.1 Pre-trim video — input seeking + re-encode

`-ss` SEBELUM `-i` = input seeking (cepat; dengan re-encode, timestamp output bersih dari 0). Selalu re-encode — jangan `-c copy` untuk pre-trim (potongan bisa mulai di luar keyframe dan timestamp tetap kotor). Perintah pre-trim [teruji]:
```bash
# [teruji] — B1 final.mp4 (10,4 dtk, 60fps) -> 5,0 dtk dari t=2
ffmpeg -y -v error -ss 2 -t 5 -i final.mp4 \
  -c:v libx264 -crf 18 -preset fast \
  -c:a aac -b:a 384k -ar 48000 trim.mp4
```

Bukti smoke test T1: durasi terukur **5,000000 dtk** (target 5,0). `-t` = durasi klip, bukan titik akhir; untuk titik akhir pakai `-to` sebagai pengganti `-t` [perlu-verifikasi].

### 5.2 Ekstrak audio untuk transkripsi — decode, JANGAN `-c copy`

Whisper butuh **16 kHz mono**. Ekstrak dengan decode penuh — `-c copy` menyalin codec asli (mis. Opus) tanpa resample dan merusak timing kata. Untuk audio saja, tambah `-vn`. Perintah ekstraksi [dari-repo]:
```bash
# [dari-repo] — resep pipeline-detail.md §3; pola yang sama teruji di T4
ffmpeg -ss 5 -t 5 -i final.mp4 -ac 1 -ar 16000 audio-16k.wav
```

Bukti smoke test T4 (C2, 5 dtk): **16000 Hz, 1 kanal, 5,000000 dtk**.

## 6. Scale / crop — lima layout repo

Pola umum [dari-repo]: `scale=W:H:force_original_aspect_ratio=increase,crop=W:H` — scale sampai sisi terkecil memenuhi target, lalu crop sisanya; tanpa distorsi rasio, tanpa bilah hitam. Selalu tutup rantai video dengan `format=yuv420p`.

| Layout | Kapan | Filtergraph (ringkas) | Status |
|---|---|---|---|
| `v3-split` | Gameplay + facecam (default) | Blur sigma 30 + face `crop=858:540:0:540`, `scale=1080:680`, `vstack` | [teruji] T3 |
| `vertical-crop` | 1 pembicara | `crop=608:1080:656:0,scale=1080:1920` | [teruji] T2 |
| `split-bagi-dua` | 2 orang berdampingan | Atas `crop=960:1080:0:0`, bawah `crop=960:1080:960:0`, tiap `scale=1080:960`, `vstack` + garis `drawbox` | [dari-repo] |
| `blur-bg` | Satu sumber, latar blur | Blur sigma 40 + foreground `scale=1080:607` di tengah | [dari-repo] |
| `pip` | Facecam kecil pojok | Gameplay penuh + face `scale=480:270`, `overlay=W-w-40:H-h-40` | [dari-repo] |

Filtergraph lengkap: `references/layouts-cheat.md`. Pemakaian `render_clip.sh` repo (input SUDAH pre-trim, tanpa seeking) [dari-repo]:
```bash
# [dari-repo] — render_clip.sh, layout v3-split + ASS
./render_clip.sh --input clip_trim.mp4 --layout v3-split \
  --face-crop 858:540:0:540 --ass clip.ass --output clip_final.mp4
```

### 6.1 vertical-crop langsung

`CROP_X` default 656 — geser untuk mengikuti pembicara. Perintah [teruji]:
```bash
# [teruji] — T2: pre-trim B1 -> 1080x1920, h264, yuv420p, 5,013 dtk
ffmpeg -y -v error -i trim.mp4 \
  -vf "crop=608:1080:656:0,scale=1080:1920,format=yuv420p" \
  -c:v libx264 -crf 18 -preset fast -c:a aac -b:a 384k -ar 48000 \
  -movflags +faststart vertical.mp4
```

Pelajaran layout (penilaian 4 Des 2026): split-bagi-dua HANYA untuk 2 orang berdampingan; 1 pembicara -> vertical-crop; klip musik non-vokal yang visualnya statis butuh gerakan (zoom/pan/cut), bukan sekadar crop.

### 6.2 v3-split langsung

Perintah [teruji]:
```bash
# [teruji] — T3: pre-trim B1 -> 1080x1920, 5,013 dtk
ffmpeg -y -v error -i trim.mp4 -filter_complex \
  "[0:v]split[g][f];[g]split[gb][gf];[gb]scale=1080:1240:force_original_aspect_ratio=increase,crop=1080:1240,gblur=sigma=30[bg];[gf]scale=1080:607[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2[game];[f]crop=858:540:0:540,scale=1080:680[face];[game][face]vstack,format=yuv420p[v]" \
  -map "[v]" -map 0:a -c:v libx264 -crf 18 -preset fast -profile:v high \
  -pix_fmt yuv420p -c:a aac -b:a 384k -ar 48000 -movflags +faststart v3split.mp4
```

## 7. Encode — CRF vs bitrate

| Preset | Video | Audio | Pakai saat |
|---|---|---|---|
| `crf` (default) | CRF 18, preset `fast`, `-profile:v high` | AAC 384k, 48 kHz | Default — kualitas per frame stabil; ukuran mengikuti kompleksitas |
| `bitrate` | `-b:v 8M` (fps ≤30) / `12M` (fps >30), `-maxrate` = bitrate, `-bufsize` = 2× bitrate | AAC 384k, 48 kHz | Butuh ukuran/bitrate terkontrol (angka resmi YouTube) |

Keduanya selalu memakai: `-pix_fmt yuv420p`, `-movflags +faststart` (moov di depan — streaming langsung mulai), dan flag colorspace bt709 [teruji]. Angka bitrate dari halaman resmi YouTube (https://support.google.com/youtube/answer/1722171) [dari-repo].

### 7.1 Perangkap colorspace — flag CLI diabaikan

ffmpeg 8.1.2 MENGABAIKAN `-color_primaries` / `-color_trc` (stream tetap `unknown`). Yang bekerja untuk libx264 [teruji]:
```bash
# [teruji] — ketiganya tercatat bt709 di ffprobe (repo: encoding.md §1)
-x264-params "colorprim=bt709:transfer=bt709:colormatrix=bt709"
```

`-colorspace bt709` tetap dipakai (berfungsi); flag CLI dipertahankan untuk encoder HW. Selalu verifikasi dengan ffprobe (§8), jangan percaya flag sudah diteruskan.

### 7.2 Encode bitrate

Perintah [teruji]:
```bash
# [teruji] — T7: 60fps -> 12M; bitrate video terukur 12.899.502 bps
ffmpeg -y -v error -i trim.mp4 \
  -vf "crop=608:1080:656:0,scale=1080:1920,format=yuv420p" \
  -c:v libx264 -preset fast -b:v 12M -maxrate 12M -bufsize 24M -profile:v high \
  -pix_fmt yuv420p -c:a aac -b:a 384k -ar 48000 -movflags +faststart bitrate.mp4
```

Bitrate terukur 12,9 Mbps sedikit di atas target 12M (VBR + muxing) — ini angka ukur, bukan kegagalan; bila batas platform ketat, turunkan `-b:v` / `-maxrate` dan ukur ulang.

### 7.3 Tanpa GPU — hwaccel hanya fallback [dari-repo]

`render_clip.sh --hwaccel auto` memeriksa encoder yang benar-benar ada (`ffmpeg -encoders`): `h264_nvenc` / `h264_vaapi` / `h264_qsv` bila ADA, jatuh kembali ke `libx264` bila tidak. VM ini CPU-only — daftar `ffmpeg -hwaccels` hanya compile-in, bukan perangkat yang tersedia. Jangan memaksa `-c:v h264_nvenc` tanpa GPU [perlu-verifikasi].

## 8. Verifikasi output dengan ffprobe

Jangan klaim export lolos sebelum angka ini dibaca. Perintah [teruji]:
```bash
# [teruji] — dipakai di semua tes smoke test (T1–T3, T7)
ffprobe -v error -select_streams v:0 \
  -show_entries stream=width,height,codec_name,r_frame_rate,pix_fmt \
  -show_entries format=duration -of default=nw=1 clip_final.mp4
ffprobe -v error -select_streams a:0 \
  -show_entries stream=codec_name,sample_rate,channels -of default=nw=1 clip_final.mp4
```

| Cek | Target klip vertikal |
|---|---|
| Resolusi | 1080x1920 |
| Codec video | h264, `pix_fmt` yuv420p |
| Frame rate | Sesuai sumber (B1: 60fps; C2: 29,97fps) |
| Durasi | Sesuai `-t` ±0,15 dtk (T1: 5,000000; T2/T3: 5,013000) |
| Audio | aac, 48000 Hz, 2 kanal (atau 16000 Hz mono untuk Whisper, §5.2) |
| Faststart | moov sebelum mdat — cek dengan `ffprobe -v trace` bila ragu [perlu-verifikasi] |

## 9. Loudnorm — two-pass + fallback

Target kerja repo: **-14 LUFS integrated, true peak ≤ -1 dBTP, LRA 11** — target kerja praktik umum, BUKAN spek resmi TikTok/IG. Verifikasi yang ditegakkan: I terukur dalam **±2 LU** dari target, TP terukur **≤ -1,0 dBTP**. Detail + angka temuan B1: `references/loudnorm-notes.md`. Perintah script repo [dari-repo]:
```bash
# [dari-repo] — loudnorm.sh: two-pass, verifikasi, fallback otomatis
./loudnorm.sh --input clip.mp4 --output clip_norm.mp4 --target -14 --tp -1.5
```

Alur script: pass 1 ukur (`print_format=json`) -> pass 2 terapkan dengan `measured_I/TP/LRA/thresh`, `offset`, `linear=true`, video disalin (`-c:v copy`) -> verifikasi -> bila gagal, fallback (§9.2). Bukti smoke test T5 (trim 5 dtk C2, `--tp -1,5`, jalur two-pass): input I=-15,63 LUFS, TP=-2,45 dBTP -> output terukur ulang **I=-13,71 LUFS, TP=-1,47 dBTP** — lolos (I ±2 LU, TP ≤ -1,0).

### 9.1 AAC menaikkan true peak ~0,3 dB [teruji]

loudnorm `--tp -1` -> TP terukur -0,73 dBTP; `--tp -1,5` -> TP terukur -1,17 dBTP. Aturan: **set `--tp` 0,5 dB di bawah batas yang dibutuhkan** (mis. `--tp -1,5` untuk batas -1,0 dBTP). `--tp` adalah setelan limiter, BUKAN batas verifikasi.

### 9.2 Tangga fallback — two-pass divergen pada input yang sudah keras [teruji]

Temuan B1 4 Des 2026 (input I=-16,14 LUFS, TP=-0,17 dBTP): TP terukur NAIK saat `--tp` diturunkan — -1,5 -> -0,88; -2,5 -> -0,82; -3,5 -> +0,63; -4,5 -> +0,79 (meleset 5,3 dB); 4x retry gagal semua. Single-pass (tanpa `measured_*`/`offset`) pada file yang sama LULUS: `--tp -1,5` -> I=-14,63, TP=-1,20 — tapi `--tp -1` GAGAL (TP=-0,82). **Single-pass TIDAK monotonik terhadap `--tp`.** Tangga yang andal: (1) two-pass pada `--tp` yang diminta; (2) bila verifikasi gagal -> single-pass pada `--tp` yang sama; (3) bila masih gagal -> single-pass sekali lagi pada `--tp - 0,5 dB`; (4) bila ketiganya gagal -> exit 1, panggil ulang dengan `--tp` lebih rendah. Jangan retry tanpa batas. Fallback HANYA bila verifikasi two-pass gagal — two-pass tetap default (teruji pada input normal: -35,76 LUFS -> -14,01 LUFS).

### 9.3 Perangkap nama file temp [teruji]

Nama temp fallback HARUS punya ekstensi container yang dikenal ffmpeg: `${OUT%.*}.singlepass.tmp.${OUT##*.}`. Nama `${OUT}.singlepass.tmp` (tanpa ekstensi) membuat ffmpeg gagal memilih muxer — perbaikan dari kegagalan nyata.

## 10. Concat — filter, bukan demuxer

Menggabungkan segmen (mis. hook reorder: `[hook][awal][sisa]`) pakai **filter `concat` satu pass** (encode sekali) [dari-repo]. JANGAN concat-demuxer per segmen (re-encode lalu `-c copy`): priming AAC terakumulasi — 3 segmen memberi selisih A/V 0,046 dtk (>1 frame). Filter concat: selisih ≤0,02 dtk [dari-repo]. Perintah [teruji]:
```bash
# [teruji] — T6: 2 segmen lavfi 2 dtk -> 4,000000 dtk, satu encode
ffmpeg -y -v error -f lavfi -i "testsrc2=size=640x360:rate=30:duration=2" \
  -f lavfi -i "sine=frequency=440:duration=2" \
  -f lavfi -i "testsrc2=size=640x360:rate=30:duration=2" \
  -f lavfi -i "sine=frequency=880:duration=2" \
  -filter_complex "[0:v][1:a][2:v][3:a]concat=n=2:v=1:a=1[v][a]" \
  -map "[v]" -map "[a]" -c:v libx264 -crf 18 -preset fast -pix_fmt yuv420p \
  -c:a aac -b:a 128k gabung.mp4
```

## 11. Perangkap lingkungan

| Gejala | Penyebab | Perbaikan | Status |
|---|---|---|---|
| Output gagal / disk penuh di tengah render | `/tmp` tmpfs 512 MB | Output SELALU ke home disk (mis. `~/workspace/v3.0.1-work/ffmpeg/`), bukan `/tmp` | [teruji] |
| Render mati / rusak tengah jalan | Service restart membunuh proses foreground | Render lama detached: `nohup ... > render.log 2>&1 &` | [dari-repo] |
| Shell sendiri mati saat kill proses | `pkill -f <pattern>` — pattern ada di command line sendiri | Kill by PID (`kill <pid>`), jangan `pkill -f` pola sendiri | [dari-repo] |
| Encode gagal "encoder not found" | Memaksa `h264_nvenc` tanpa GPU | Biarkan fallback `libx264` (§7.3) | [dari-repo] |
| Render lambat / OOM | RAM 7,7 GB, render + Whisper + QA bersamaan | Satu pekerjaan berat per waktu; cek `free -m` sebelum render | [dari-repo] |
| Subtitle bergeser setelah render | Output seeking sebelum filter `ass` | Pre-trim dulu, render tanpa seeking (§4) | [dari-repo] |
| Muxer gagal tebak format (loudnorm fallback) | Temp tanpa ekstensi | `${OUT%.*}.singlepass.tmp.${OUT##*.}` (§9.3) | [teruji] |

## 12. Smoke test

`scripts/smoke-test.sh` menjalankan T1–T7 di atas pada fixture nyata dan memverifikasi tiap output dengan ffprobe. Perintah jalan [teruji]:
```bash
# [teruji] — 4 Des 2026: 7 lolos, 0 gagal, 1 dilewati; exit 0
bash scripts/smoke-test.sh ~/workspace/v3.0.1-work/ffmpeg
```

Hasil 4 Des 2026 (log: `~/workspace/v3.0.1-work/ffmpeg/smoke-test.log`): T1 pre-trim 5,000000 dtk; T2 vertical-crop 1080x1920 h264 yuv420p; T3 v3-split 1080x1920, 5,013 dtk; T4 audio 16000 Hz mono; T5 loudnorm two-pass I=-13,71, TP=-1,47; T6 concat 4,000000 dtk; T7 bitrate terukur 12.899.502 bps. T0 dilewati: fixture A1 `a1-1080p.mp4` rusak (`moov atom not found`) — B1/C2 dipakai sebagai gantinya. Catatan: file A1 yang diperbaiki (`test-fixed-a1.mp4`, 25fps, 29,802 dtk) ada di folder yang sama tapi BUKAN fixture tugas ini [perlu-verifikasi].

## 13. Referensi

- `references/layouts-cheat.md` — filtergraph lengkap lima layout.
- `references/loudnorm-notes.md` — two-pass, temuan B1, tangga `--tp`.
- `scripts/smoke-test.sh` — smoke test T0–T7 (fixture B1/C2 + lavfi).
- Perintah render + loudnorm hidup di repo: `clip-production/scripts/` (`render_clip.sh`, `loudnorm.sh`) — skill ini hanya cookbook-nya.

## 14. Yang tidak boleh dilakukan

- Jangan pakai output seeking (`-ss` setelah `-i`) sebelum filter subtitle — pre-trim dulu (§4).
- Jangan `-c copy` untuk pre-trim atau ekstraksi audio 16 kHz.
- Jangan output ke `/tmp` (tmpfs 512 MB).
- Jangan memaksa encoder HW tanpa GPU; jangan `pkill -f` pola sendiri.
- Jangan klaim angka tanpa `ffprobe` — durasi, resolusi, dan loudness harus terukur, bukan diperkirakan.
- Jangan melewati verifikasi loudnorm (I ±2 LU, TP ≤ -1,0 dBTP) sebelum export dianggap selesai.
