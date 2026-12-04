# Render + Assembly Pipeline

Detail perintah render HyperFrames dan cara segmen hasil render digabung
ke footage klip. Angka di sini teruji 4 Des 2026 (hyperframes 0.10.11,
Node 24.22.1, ffmpeg/ffprobe 8.1.2, RAM 7,7 GB, tanpa GPU).

## Perintah CLI yang dipakai di pipeline ini

| Perintah | Fungsi |
|---|---|
| `hyperframes doctor` | Cek prasyarat: versi, Node, CPU, RAM, disk, FFmpeg, Chrome [teruji] |
| `hyperframes init <dir> --resolution portrait --non-interactive --skip-skills` | Scaffold proyek vertikal tanpa prompt dan tanpa pasang skill resmi [teruji] |
| `hyperframes browser ensure` | Cari / unduh Chrome Headless Shell untuk render lokal [teruji] |
| `hyperframes browser path` | Cetak path executable Chrome [perlu-verifikasi] |
| `hyperframes check` | Gate: lint + runtime + layout + motion + contrast [teruji] |
| `hyperframes snapshot --at 0,1,3,5` | PNG frame + contact-sheet untuk review visual [teruji] |
| `hyperframes render` | Render komposisi ke MP4 (lihat flag di bawah) [teruji] |
| `hyperframes lint` | Lint saja (tanpa runtime/layout check) [perlu-verifikasi] |
| `hyperframes timeline --json` | Daftar klip + waktu absolut per file [perlu-verifikasi] |

Perintah lain (preview Studio, `publish`, `cloud`, `lambda`, `figma`,
`capture`, `transcribe`, `tts`) TIDAK dipakai pipeline ini — preview
cukup via `snapshot`; tidak ada login HeyGen, tidak ada cloud render.

## Flag render yang relevan

| Flag | Default | Catatan pipeline |
|---|---|---|
| `--output, -o` | `renders/<project>_<tanggal>.<ext>` | Selalu isi eksplisit |
| `--composition, -c` | `index.html` | Render file komposisi lain; sub-komposisi `<template>` harus direferensikan dari `index.html` via `data-composition-src` |
| `--format` | `mp4` | `mp4`, `webm`, `mov`, `gif`, `png-sequence`, `hls`. WebM/MOV membawa transparansi (overlay alpha) |
| `--fps, -f` | `data-fps` root, bila tidak ada 30 | 1–240; pipeline ini 30 |
| `--quality, -q` | `looks` | `draft` (iterasi), `looks` (CRF 16), `delivery` (= `high`), `standard`, `high` |
| `--crf` | dari `--quality` | Override CRF MP4/WebM 0–51; jangan campur dengan `--video-bitrate` |
| `--resolution` | ukuran komposisi | Preset via `deviceScaleFactor`; rasio aspek harus sama |
| `--workers, -w` | auto | 1–24; pipeline ini **1** (RAM ketat; tiap worker ≈ 256 MB) |
| `--low-memory-mode` | auto di RAM ≤ 8 GB | Profil aman: 1 worker, screenshot capture, tanpa kalibrasi worker |
| `--frames-cache-dir` | `<tmpdir>/hyperframes-extract-cache-<uid>` | **Wajib arahkan ke disk home** di VM ini (`/tmp` tmpfs 512 MB) |
| `--start`, `--end` | seluruh film | Render sebagian detik sebagai klip yang mulai dari 0 |
| `--variables` / `--variables-file` | — | Override variabel komposisi (batch render judul sama, teks beda) |
| `--batch` | — | Satu output per baris variabel, dari array JSON |
| `--strict` / `--strict-all` | off | Gagal pada error lint / error + warning |
| `--docker` | off | Render di Docker untuk output deterministik [perlu-verifikasi — Docker tidak ada di VM ini] |
| `--debug` | off | Simpan intermediate + diagnostik di `.debug` |

Timeout render (bila gagal di tengah): `--browser-timeout` (detik,
default 60, halaman tak kunjung load), `--player-ready-timeout` (ms,
default 45000, `window.__hf` tak kunjung siap), `--protocol-timeout`
(ms, default 300000, satu panggilan CDP menggantung — naikkan di host
RAM ≤ 8 GB). Ketiga batas ini punya env fallback dalam milidetik
(`PRODUCER_PAGE_NAVIGATION_TIMEOUT_MS`, `PRODUCER_PLAYER_READY_TIMEOUT_MS`,
`PRODUCER_PUPPETEER_PROTOCOL_TIMEOUT_MS`).

## Render di VM ini (teruji)

```bash
# [teruji] — dari direktori proyek; TMPDIR + frames-cache di disk home, bukan /tmp
TMPDIR="$PWD/.tmp" HYPERFRAMES_NO_UPDATE_CHECK=1 HYPERFRAMES_SKIP_SKILLS=1 \
  npx --yes hyperframes@0.10.11 render --quality looks --workers 1 --low-memory-mode \
  --frames-cache-dir "$PWD/.frames-cache" -o out/burn-title.mp4
```

Hasil contoh `burn-title` (6 dtk, 1080x1920, 30 fps): 704,7 KB, render
23–28 detik, capture software GL (`BeginFrame did not run` — capture
screenshot, lebih lambat tapi benar). `HYPERFRAMES_NO_UPDATE_CHECK=1`
mematikan cek update latar; `HYPERFRAMES_SKIP_SKILLS=1` mematikan
peringatan skill hilang — keduanya supaya run tanpa prompt/telemetri.

**Kegagalan pertama yang ditemui [teruji]:** render mati `Low disk space`
(0,3 GB bebas di `/tmp`) walau `--frames-cache-dir` sudah di disk home —
CLI masih memakai temp sistem untuk sebagian file. Perbaikannya adalah
`TMPDIR` di atas, bukan membersihkan `/tmp` saja.

**Chrome:** `hyperframes browser ensure` mengunduh Chrome Headless Shell
(158.0.8127.88, ke `~/.cache/hyperframes/chrome/`) dan menolak bila
`~/.cache` atau `~` masih group-writable — perbaiki dengan
`chmod go-w ~/.cache ~` [teruji]. Playwright chromium yang sudah ada di
mesin TIDAK dipakai CLI (lokasi cache-nya ditolak karena permission yang
sama); jangan andalkan itu.

## Verifikasi output

```bash
# [teruji]
ffprobe -v error -select_streams v:0 \
  -show_entries stream=codec_name,width,height,avg_frame_rate,nb_frames \
  -show_entries format=duration -of default=noprint_wrappers=1 out/burn-title.mp4
```

Target: H.264, 1080x1920, 30 fps, durasi = `data-duration` root (contoh:
180 frame / 6,000000 dtk). Periksa juga strip frame (ffmpeg `select` +
`tile`) — tiap frame kunci harus lolos: tanpa frame hitam, teks tidak
terpotong, animasi berubah antar frame.

## Assembly: segmen judul + footage + loudness dua-pass

Segmen HyperFrames umumnya bisu; audio dipasang saat assembly. Urutan
`scripts/assemble-with-title.sh` [teruji]:

1. Judul diberi trek senyap (`anullsrc`) agar `concat` video+audio bisa
   jalan — `concat` butuh kedua input punya trek audio.
2. `concat` judul + footage (keduanya wajib 1080x1920, 30 fps, H.264 +
   AAC; bila footage beda, samakan dulu dengan `clip-production`).
3. Loudnorm **dua-pass** ke -14 LUFS / TP -1 dBTP / LRA 11: pass 1 ukur
   (`measured_I/TP/LRA/thresh`), pass 2 terapkan dari hasil ukur, lalu
   ukur ulang file hasil.

Bukti [teruji, 4 Des 2026]: rakitan 12,0 dtk (judul 6 dtk + footage uji
6 dtk, sine 440 Hz) → **input_i -14,00 LUFS, input_tp -12,8 dBTP**
(≤ -1 lolos), H.264 + AAC 1080x1920 30 fps.

**Jangan satu-pass:** `loudnorm` satu-pass (`linear=true`) pada file yang
sama memberi output_i **-20,22 LUFS** — separuh file senyap menarik
rata-rata integrated ke bawah. Satu-pass hanya benar bila seluruh file
berisi audio; untuk rakitan berisi segmen bisu, dua-pass wajib.

## Yang sengaja TIDAK dipakai dari skill resmi

- `npx hyperframes events --skill=hyperframes` (usage note + telemetri
  akun di awal skill) — pipeline lokal tidak membutuhkannya.
- `hyperframes auth login` / HeyGen cloud render / `usage` — semua render
  lokal, tanpa akun.
- `npx skills add heygen-com/hyperframes` — memasang 9 skill resmi ke
  `~/.claude/skills/`; pipeline ini memakai skill adaptasi ini saja.
  Perintah itu tetap jalan bila seseorang mau membaca skill resmi utuh
  [perlu-verifikasi di VM ini].
