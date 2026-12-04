# Pipeline Detail — Download, Transkripsi, Seeking, Render

> Detail Langkah 1, 3, 5, dan 6 dari
> [`SKILL.md`](../SKILL.md). Dipindah ke sini 4 Des 2026 supaya
> `SKILL.md` tetap ≤300 baris — isinya TIDAK berubah, hanya alamatnya.
>
> Label fakta: `[teruji]` = dijalankan/diukur sendiri;
> `[dari-repo]` = klaim lama, belum diuji ulang;
> `[perlu-verifikasi]` = belum bisa dipastikan.

## 1. Download sumber `[dari-repo]`

Jalankan `scripts/fetch_source.sh` (yt-dlp + fallback terdokumentasi).
Aturan dasar:

- **ffmpeg TIDAK BISA langsung buka URL Google Video** (proxy gagal).
  Selalu download dulu dengan yt-dlp; kalau `--download-sections`
  gagal, download media penuh lalu potong lokal.
- Video produksi panjang bisa 30 fps dan format `299` mungkin TIDAK
  ada. Format default bisa resolve ke SABR itag 616 (ffmpeg HLS jalan
  0,001x = mustahil — kill saja) atau macet di AV1. Paksa H.264 DASH
  `[dari-repo]`:

```bash
yt-dlp -f "bestvideo[height<=1080][vcodec^=avc1]+bestaudio" <url>
```

- **JANGAN `--concurrent-fragments`** — me-reset `.part` ke 0
  `[dari-repo]`.
- Format audio punya sufiks bahasa (contoh: `249-22` / `251-22`).
  Periksa daftar format dulu sebelum memilih `[dari-repo]`.
- Section download mendarat **+10 dtk terlambat** (keyframe) — minta
  section 10 dtk lebih awal + verifikasi start via transkripsi
  sebelum render (perangkap (a) di
  [`perangkap.md`](perangkap.md)).

## 2. Pilih window — aturan busur `[dari-repo]`

Window harus memuat busur lengkap (hook → isi → penutup) dan berakhir
di payoff/punchline — hindari outro panjang dan "terima kasih sudah
menonton". Akhir yang menyambung ke awal (loop) meningkatkan peluang
rewatch — lihat [`hook-pacing-reframe.md`](hook-pacing-reframe.md) §5.

## 3. Transkripsi word-level (acuan timing)

Jalankan `scripts/transcribe_words.py` (faster-whisper,
`word_timestamps=True`, resample 16 kHz, input numpy via `wave`).
Model:

- `"small"` = subtitle akurat — **timing-nya yang jadi acuan**.
  `"base"` = cari momen saja.
- **PERINGATAN:** timing model `base` bisa meleset ~4,5 detik
  (terbukti pada satu transkrip video challenge) `[dari-repo]`.
  Selalu verifikasi timing dengan model `small` sebelum render.
- **PyAV rusak — jangan pakai jalur PyAV** `[dari-repo]`: beri
  faster-whisper numpy array yang di-decode via modul `wave`
  Python, bukan path file. (Teruji 4 Des 2026: path file gagal
  `av.open() ... metadata_errors` pada `av` lama; jalur numpy
  berhasil — word timestamp 1,04–18,36 dtk pada sampel 19 dtk.)

Ekstrak segmen audio untuk transkripsi — decode, **JANGAN `-c copy`**
`[dari-repo]`:

```bash
ffmpeg -ss <start> -t <dur> -i <opus> -ac 1 -ar 16000 <out.wav>
```

## 4. Auto-reframe — ringkas

Detail layout + template ffmpeg ada di [`../layouts.md`](../layouts.md);
deteksi wajah + tracking + smoothing ada di
[`hook-pacing-reframe.md`](hook-pacing-reframe.md) §4.

## 5. Seeking & subtitle — SATU prosedur teruji `[dari-repo]`

Jangan pakai output seeking (`-ss` setelah `-i`) saat render dengan
filter `subtitles`/`ass` — timestamp tidak ter-reset dan subtitle
bergeser. Prosedur yang benar (dua langkah):

1. Pre-trim sumber ke file bersih (tanpa filter subtitle).
2. Render dari file bersih itu **TANPA seeking**, dengan ASS
   berbasis waktu 0 (kata pertama di t=0 klip).

Bukti: render ASS PlayRes eksplisit pada file pre-trim teruji
4 Des 2026 — teks muncul di frame t=2 dtk (window dialog 1–4 dtk),
tinggi cap 42 px pada FontSize=88 (setara quirk lama FontSize=13
tanpa PlayRes: 42 px), tepi bawah y≈1546 (preset Shorts-only).
Lihat `../../references/caption-preset.md` §4.

## 6. Render — aturan keandalan `[dari-repo]`

Jalankan `scripts/render_clip.sh` (parameterized: input, layout,
preset caption, output). Aturan keandalan:

- **Jalankan render ffmpeg DETACHED (`nohup`)** — service restart
  bisa membunuh/merusak render yang sedang jalan.
- **Optimasi v3:** preset `fast` + blur di resolusi seperempat
  (540x620) lalu scale up.
- **JANGAN `pkill -f <pattern>`** bila pattern-nya ada di command
  line sendiri — itu membunuh shell sendiri. Kill by PID.
- Audio: normalisasi dua-pass ke **-14 LUFS, true peak ≤ -1 dBTP**
  dengan `scripts/loudnorm.sh` (`[perlu-verifikasi]` sebagai target
  resmi; lihat `platform-specs.md` §3). Teruji 4 Des 2026:
  -35,76 LUFS → -14,03 LUFS, true peak -9,52 dBTP. Ducking dialog
  atas SFX/musik — lihat `transitions.md` §SFX.
- Transisi (zoom punch-in, whip pan, flash, speed ramp, dsb.):
  [`../transitions.md`](../transitions.md). Semua resep berlabel
  status; yang berlabel `[teruji]` sudah diukur di input sintetis.
- Encoding profesional (bitrate resmi YouTube, AAC 384 kbps,
  faststart, bt709, hwaccel fallback): lihat
  [`encoding.md`](encoding.md).
