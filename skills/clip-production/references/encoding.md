# Encoding Profesional — Preset Render Klip

> Satu sumber kebenaran angka encoding klip v3. Angka bitrate/resolusi
> dari halaman resmi YouTube (dibaca Fase 1, 4 Des 2026); target
> loudness adalah target kerja praktik umum, BUKAN spek resmi
> TikTok/IG (lihat bawah).
>
> Label fakta: `[teruji]` = dijalankan/diukur sendiri;
> `[dari-repo]` = klaim lama, belum diuji ulang;
> `[perlu-verifikasi]` = belum bisa dipastikan.

## 1. Target resmi YouTube (upload) `[teruji]`

Sumber: https://support.google.com/youtube/answer/1722171?hl=en —
`last_verified: 2026-12-04` (RESEARCH-2026-12 §1.7 #4).

| Parameter | Nilai |
|---|---|
| Container | MP4, `-movflags +faststart` (moov di depan — streaming langsung mulai) |
| Video codec | H.264 High Profile, `yuv420p` |
| Resolusi | 1080x1920 (9:16, Shorts maks 1080p) |
| Bitrate video 1080p SDR | **8 Mbps @24–30 fps / 12 Mbps @48–60 fps** |
| Audio codec | AAC-LC, 48 kHz, stereo |
| Bitrate audio | **384 kbps** |
| Colorspace | bt709 konsisten (`-colorspace bt709` + `-x264-params colorprim=bt709:transfer=bt709:colormatrix=bt709`) |
| Loudness | -14 LUFS integrated, true peak ≤ -1 dBTP (target kerja — lihat §2) |

**Perangkap colorspace [teruji]:** flag CLI `-color_primaries` /
`-color_trc` DIABAIKAN ffmpeg 8.1.2 (stream tetap `unknown` meski flag
diberi — teruji di testsrc polos). Yang bekerja untuk libx264 adalah
`-x264-params colorprim=bt709:transfer=bt709:colormatrix=bt709`
(teruji: `ffprobe` ketiganya `bt709`). `render_clip.sh` memakai
jalur itu bila encoder = libx264.

TikTok/IG organik: TIDAK ada angka bitrate resmi yang dipublikasikan
`[perlu-verifikasi]` — preset di atas dipakai untuk semua platform
karena aman di YouTube (paling ketat terdokumentasi) dan diterima
TikTok/Reels.

## 2. Loudness — target kerja, bukan spek resmi `[teruji]`

-14 LUFS adalah "preferred loudness level" YouTube; YouTube
menurunkan video yang lebih keras, tidak menaikkan yang pelan.
TikTok/IG: TIDAK ada spek publik — semua sumber menyebutnya
"common practice". Jadi: **-14 LUFS / TP ≤ -1 dBTP tetap target
kerja repo (praktik umum), BUKAN spek resmi TikTok/IG.** Jangan
tulis "resmi" di skill. (RESEARCH-2026-12 §1.7 #10.)

Jalankan `scripts/loudnorm.sh` (dua-pass EBU R128). Catatan teruji
`[teruji]` (Teh Pucuk clip 6 §7 + clip 7 §7, 8 Des 2026 — dibuktikan via
FLAC pre-encode): codec **AAC 192k menaikkan true peak ~+1,5 dB** setelah
loudnorm (bukan ~0,3 dB seperti perkiraan lama). Karena itu **JANGAN paksa
loudness lewat cap TP yang makin rendah** — cap rendah merusak loudness
dan memperparah ringing AAC. Untuk mix yang peaky, **jinakkan transien
sumbernya dulu** (turunkan volume segmen yang transient-nya tajam) baru
loudnorm. Selalu pakai `alimiter=limit=-1.5dB:level=false` + `aresample=48000`
sesudah loudnorm (lihat contoh perintah di `../konten-com/SKILL.md` §4
Langkah 3).

## 3. Preset `render_clip.sh`

`render_clip.sh --encoding {crf|bitrate} [--hwaccel {auto|none}]`
`[teruji]`:

| `--encoding` | Video | Audio | Pakai saat |
|---|---|---|---|
| `crf` (default) | CRF 18, preset `fast` (optimasi v3), `-profile:v high` | AAC 384k, 48 kHz | Default — kualitas visual per frame lebih stabil; ukuran file mengikuti kompleksitas |
| `bitrate` | `-b:v 8M` (fps ≤30) / `12M` (fps >30), `-maxrate` = bitrate, `-bufsize` = 2× bitrate | AAC 384k, 48 kHz | Perlu ukuran file / bitrate terkontrol (sesuai angka resmi YouTube §1) |

Keduanya selalu memakai: `-pix_fmt yuv420p`, `-movflags +faststart`,
flag colorspace bt709 (§1), dan **TANPA seeking** (ASS berbasis
waktu 0 — lihat [`pipeline-detail.md`](pipeline-detail.md) §5).

Contoh pemakaian `[teruji]`:

```bash
./render_clip.sh --input clip_trim.mp4 --layout v3-split \
  --face-crop 858:540:0:540 --ass clip.ass \
  --encoding bitrate --output clip_final.mp4
```

## 4. HWAccel — opsional, dengan fallback `[teruji]`

VM ini CPU-only (tanpa GPU; `ffmpeg -hwaccels` hanya compile-in).
`render_clip.sh --hwaccel auto` memeriksa encoder yang benar-benar
ada (`ffmpeg -encoders`): bila `h264_nvenc` / `h264_vaapi` /
`h264_qsv` tersedia, dipakai; bila tidak, jatuh kembali ke
`libx264` dengan peringatan — render TIDAK gagal hanya karena
hwaccel tidak ada. Jangan memaksa hwaccel di mesin tanpa GPU.

## 5. Verifikasi output `[teruji]`

Setelah render, cek dengan `ffprobe` (resolusi 1080x1920, codec
h264 + aac, `pix_fmt yuv420p`, colorspace bt709) + `loudnorm.sh`
(verifikasi I ±2 LU, TP ≤ -1,0 dBTP) + `qa_check.py` sebelum upload.
Bitrate video terukur harus mendekati target (mode `bitrate`:
±15% dari 8/12 Mbps pada klip ≥10 dtk; klip sangat pendek boleh
menyimpang karena header/container).
