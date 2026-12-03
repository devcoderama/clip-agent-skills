---
name: clip-production
description: "Produksi klip vertikal 1080x1920 siap posting (Shorts/Reels/TikTok) dari satu momen video YouTube: download sumber, pilih window, transkripsi word-level, auto-reframe layout, caption ASS karaoke, render ffmpeg, QA gate, dan paket upload. Dipakai saat mengubah momen viral menjadi klip, merender ulang klip, atau memperbaiki download/transkripsi/subtitle yang bermasalah."
version: 2.0.0
last_verified: 2026-12-04
---

# Clip Production — Pipeline Render Klip Vertikal

> **Kejujuran dulu:** tidak ada teknik di skill ini yang menjamin FYP atau
> viral. Algoritma tidak dibuka ke publik. Skill ini memaksimalkan sinyal
> yang terukur (hook 1–3 detik, retention, completion, rewatch/loop, share,
> komentar) + menjaga kualitas teknis dan kepatuhan. Setiap saran growth
> di sini punya cara ukurnya di
> [`../fyp-strategy/SKILL.md`](../fyp-strategy/SKILL.md).
>
> **Aturan tertinggi:** kebijakan campaign dan platform SELALU menang atas
> taktik growth. Detail hak cipta/orisinalitas: lihat
> [`../../references/policies.md`](../../references/policies.md).
>
> **Larangan etika (berlaku untuk semua langkah):** tidak ada fake
> engagement/views; tidak ada judul/thumbnail menyesatkan; tidak ada repost
> video orang lain tanpa transformasi; tidak ada musik berhak cipta tanpa
> izin; tidak ada konten AI "slop" massal; tidak ada klaim palsu di
> formulir; tidak ada penyimpanan, penebakan, atau pengiriman ulang kode
> login/OTP — login selalu dilakukan pemilik akun sendiri.

## 1. Tujuan

Mengubah satu momen viral dari video/stream YouTube menjadi klip vertikal
**1080x1920, 9:16, H.264 High, `yuv420p`, AAC, `-movflags +faststart`**
siap posting — lewat pipeline berurutan yang bisa diulang agent tanpa
menebak:

```text
download → pilih window → transkripsi word-level → auto-reframe
→ caption ASS → render → QA gate → paket upload
```

## 2. Kapan dipakai

- Ada `moments.json` dari
  [`../youtube-clipping/SKILL.md`](../youtube-clipping/SKILL.md)
  (skema: `video_id`, `video_title`, `generated_at`, `moments[]` dengan
  `start`, `end`, `score`, `alasan`, `hook`, `layout`,
  `risiko_hak_cipta`) dan klip harus dirender.
- Render ulang klip yang crop/subtitle/timing-nya salah; download
  sumber gagal, transkripsi meleset, atau subtitle bergeser.
- Bukan untuk riset momen (pakai `youtube-clipping`), teknik editing
  lanjutan (pakai
  [`../editing-advanced/SKILL.md`](../editing-advanced/SKILL.md)),
  atau strategi distribusi (pakai `fyp-strategy`).

## 3. Input yang dibutuhkan

| `moments.json` | Satu momen terpilih (`start`, `end`, `hook`, `layout`). |
| URL sumber | URL video/stream YouTube (dari `moments.json` / riset). |
| Konfigurasi | Salin `config.example.yaml` ke `config.yaml` (jangan commit bila berisi data asli): akun, channel, path kerja, preset caption, jadwal. **Jangan tulis email, nama akun, atau path pribadi di teks skill atau di chat.** |
| Tool | `yt-dlp`, `ffmpeg` 8.x, Python 3.12 + `faster-whisper`. Versi terverifikasi: lihat `config.example.yaml`. |

**Durasi klip — DEFAULT FLEKSIBEL, bukan aturan kaku** `[dari-repo]`.
Patuhi minimum campaign (Whop min 8 detik) dan maksimum platform
(Shorts 3 menit; TikTok/Reels — lihat
[`../../references/platform-specs.md`](../../references/platform-specs.md)
§1). Default awal untuk klip stream/challenge: **40–47 detik**
`[dari-repo]` (panjang window klip nyata di lapangan, bukan batas
platform). Potong sependek mungkin tanpa merusak busur cerita
(hook → isi → payoff). Bila momen butuh lebih panjang, perpanjang —
jangan pangkas paksa busur demi angka.

## 4. Langkah

### Langkah 1 — Download sumber `[dari-repo]`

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

### Langkah 2 — Pilih window (cold open + reorder hook)

1. Ambil `start`/`end` dari `moments.json`, tambah **pre-roll 10 detik**
   ke `start` saat download section (perangkap §6a) lalu verifikasi
   start sebenarnya via transkripsi sebelum render.
2. **Cold open:** mulai klip dari momen paling kuat (punchline, reaksi,
   gol), BUKAN dari intro. Bila momen punya hook yang lebih kuat di
   tengah, **reorder**: potong hook ke detik 0–3, sisanya mengikuti.
   Visual + audio hook harus bermakna tanpa suara (teks hook jelas).
3. **Hapus dead air otomatis:** deteksi diam lalu potong jeda dan
   filler — pertahankan jeda dramatis yang disengaja `[teruji]`
   (uji 4 Des 2026: jeda diam 2,0–4,0 dtk terdeteksi tepat,
   `silence_start: 1.999977`, `silence_end: 4.000023`):

```bash
ffmpeg -v info -i in.m4a -af "silencedetect=noise=-40dB:d=0.5" -f null -
```

4. Window harus memuat busur lengkap (hook → isi → penutup) dan
   berakhir di payoff/punchline — hindari outro panjang dan
   "terima kasih sudah menonton". Akhir yang menyambung ke awal
   (loop) meningkatkan peluang rewatch `[dari-repo]`.

### Langkah 3 — Transkripsi word-level (acuan timing)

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

### Langkah 4 — Auto-reframe (layout)

Pilih layout dari `moments.json` (`layout`), lalu ikuti
[`layouts.md`](layouts.md) — template ffmpeg berparameter:

| Layout | Pakai saat |
|---|---|
| `v3-split` | Stream ber-facecam (gameplay atas + facecam bawah). |
| `vertical-crop` | Video produksi tanpa facecam; crop mengikuti subjek. |
| `split-bagi-dua` | **[draft — perlu uji klip podcast nyata]** Podcast/talking-head: dua panel 1080x960 atas+bawah. |
| `blur-bg` | Konten 16:9 (fit penuh + background blur). |

- **Posisi facecam BERBEDA tiap video — selalu cek frame dulu**
  `[dari-repo]`. Deteksi facecam otomatis (YuNet/OpenCV) +
  fallback manual — prosedur di `layouts.md` §1. Jangan pakai satu
  nilai `crop`/`x` untuk semua klip `[dari-repo]`.

### Langkah 5 — Caption ASS (karaoke word-highlight)

Jalankan `scripts/make_ass.py` (baca `moments.json` + hasil
transkripsi → ASS karaoke, chunk 3–5 kata, maks 2 baris).
Satu sumber kebenaran:
[`../../references/caption-preset.md`](../../references/caption-preset.md)
(PlayResX=1080 + PlayResY=1920 eksplisit sehingga FontSize = piksel
nyata; dua preset: Shorts-only tepi bawah y1500–1560, cross-post
tepi bawah ≤1248).

- Font: Montserrat ExtraBold, ALL CAPS, putih + outline hitam tebal,
  lisensi SIL OFL (aman untuk monetisasi) `[dari-repo]`. Klaim lama
  "Montserrat dipakai 61% dari 2 juta video; 34,8% export Submagic
  Okt–Nov 2026" — **tanpa sumber dikutip** `[perlu-verifikasi]`;
  jangan jadikan alasan pemilihan font.
- Karaoke: ganti warna kata aktif saja, tanpa blink/pop-in/scale
  `[dari-repo]`.

**Seeking & subtitle — SATU prosedur teruji** `[dari-repo]`:
jangan pakai output seeking (`-ss` setelah `-i`) saat render dengan
filter `subtitles`/`ass` — timestamp tidak ter-reset dan subtitle
bergeser. Prosedur yang benar (dua langkah):

1. Pre-trim sumber ke file bersih (tanpa filter subtitle).
2. Render dari file bersih itu **TANPA seeking**, dengan ASS
   berbasis waktu 0 (kata pertama di t=0 klip).

Bukti: render ASS PlayRes eksplisit pada file pre-trim teruji
4 Des 2026 — teks muncul di frame t=2 dtk (window dialog 1–4 dtk),
tinggi cap 42 px pada FontSize=88 (setara quirk lama FontSize=13
tanpa PlayRes: 42 px), tepi bawah y≈1546 (preset Shorts-only).
Lihat `references/caption-preset.md` §4.

### Langkah 6 — Render

Jalankan `scripts/render_clip.sh` (parameterized: input, layout,
preset caption, output). Aturan keandalan `[dari-repo]`:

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
  [`transitions.md`](transitions.md). Semua resep berlabel status;
  yang berlabel `[teruji]` sudah diukur di input sintetis.

### Langkah 7 — QA gate (jangan lewati)

Jalankan [`../clip-qa-gate/SKILL.md`](../clip-qa-gate/SKILL.md)
(`qa_check.py` + contact sheet). Minimal manual, sebelum upload —
cek awal klip (hook terlihat, subtitle benar), tengah klip
(performer/subjek terlihat, tidak terpotong, tidak ada frame
kosong/hitam), akhir klip (penutup terlihat, subtitle terakhir
benar), momen penting lain (punchline, reaksi), dan frame di tiap
transisi (sebelum, tengah, sesudah — tidak ada frame hitam/pecah/
teks terpotong).

**Jangan upload klip yang belum dicek frame-nya** `[dari-repo]`.
Kalau ada frame gagal, perbaiki crop/window lalu render ulang.
Skor QA di bawah ambang → kembali ke edit, bukan upload.

### Langkah 8 — Paket upload

Siapkan paket per klip: file video final + judul + deskripsi +
hashtag + playlist + cover (frame terbaik) + jadwal. Judul/caption/
hashtag/cover/jam posting adalah **eksperimen terukur** — lihat
`fyp-strategy`. Jadwal default operasional: **2x/hari (07:00 +
19:00 WIB) per channel** `[dari-repo]`; jam lain adalah variabel
eksperimen (uji dengan sampel minimum, jangan ganti berdasarkan
satu klip).

**YouTube (YouTube Studio, via browser)** `[dari-repo]`:

- **Studio HARUS GANTI AKUN dulu ke channel target** — Studio sering
  terbuka di channel yang salah. Verifikasi nama + ID channel
  sebelum mengunggah.
- Tugas upload browser butuh video lewat **field `files`** — path di
  teks saja memicu pertanyaan file-ID. Lampirkan file di awal. Isi
  judul, deskripsi, hashtag, playlist, kategori, bahasa sesuai
  instruksi per klip. Verifikasi di halaman publik Shorts setelah
  terbit (video muter normal, judul + deskripsi + hashtag tampil).

**Instagram Reels (web IG)** `[dari-repo]`:

- Scheduling Reels **berhasil di web IG** ("Jadwalkan konten").
  Verifikasi di halaman konten terjadwal IG.
- **Matikan "Share to Facebook" per Reel.** Cover = frame hasil
  ekstrak atau via slider cover.

**Versi A/B hook (bila diminta):** buat **3 varian teks hook** per
klip (A = hook literal dari momen, B = hook pertanyaan,
C = hook kontras/angka) — render 1 video yang sama dengan 3 teks
hook berbeda di detik 0–3 (ganti ASS detik 0–3 saja, jangan render
3 video penuh), lalu uji sebagai eksperimen variabel tunggal di
`fyp-strategy`.

## 5. Output & kriteria lulus

| Video final | 1080x1920, 9:16, H.264 + AAC, `-movflags +faststart`; durasi = window momen (default 40–47 dtk, fleksibel — patuhi min campaign 8 dtk + maks platform); fps = fps sumber (jangan paksa 30 bila sumber 60 + gerakan cepat). Hook: momen terkuat di detik 0–3; teks hook terbaca tanpa suara. |
| Audio | -14 LUFS integrated, true peak ≤ -1 dBTP (ukur `ebur128`); dialog jelas di atas SFX/musik; tanpa clipping. |
| Caption | ASS PlayRes 1080x1920; tepi bawah sesuai preset (Shorts-only y1500–1560 / cross-post ≤1248); maks 2 baris, 3–5 kata/chunk; terbaca tanpa suara; tidak ketutup UI. |
| QA | `qa_check.py` PASS + contact sheet diperiksa; frame kunci lolos (§4 Langkah 7). |
| Paket upload | Video + judul + deskripsi + hashtag + playlist + cover + jadwal tercatat; terverifikasi di halaman publik setelah terbit. |

## 6. Perangkap (Gejala → Penyebab → Perbaikan)

| # | Gejala | Penyebab | Perbaikan | Status |
|---|---|---|---|---|
| (a) | Section download mendarat **+10 dtk terlambat** | yt-dlp `--download-sections` mulai dari keyframe | Minta section 10 dtk lebih awal + verifikasi start via transkripsi sebelum render | `[dari-repo]` |
| (b) | Section download hasilkan file **terpotong** | `--force-keyframes-at-cuts` + re-encode | Pakai `--downloader native` dengan `-c copy`, tanpa re-encode. **Utamakan `-c copy`.** | `[dari-repo]` |
| (c) | `--download-sections` **gagal total** | Video tertentu tidak mendukung section | Download audio penuh (format 249) dulu, potong lokal | `[dari-repo]` |
| (d) | File section punya **~5 dtk pre-roll keyframe** | Keyframe sebelum start section ikut terunduh | Jangan asumsikan file mulai di awal section | `[dari-repo]` |
| (e) | Subtitle **bergeser** setelah render | Output seeking (`-ss` setelah `-i`) tidak me-reset timestamp untuk filter `subtitles` | Dua langkah: pre-trim sumber ke file bersih, render dari file itu **tanpa seeking** | `[dari-repo]` |
| (f) | Download HLS jalan 0,001x / macet AV1; file `.part` ke-reset 0 | Format default resolve ke SABR itag 616 atau AV1; `--concurrent-fragments` | Paksa H.264 DASH: `-f "bestvideo[height<=1080][vcodec^=avc1]+bestaudio"`; jangan pakai `--concurrent-fragments` | `[dari-repo]` |
| (g) | Timing subtitle meleset ~4,5 dtk | Model Whisper `base` | Timing acuan = model `small` | `[dari-repo]` |
| (h) | Transkripsi gagal `PyAV` / `av.open()` | faster-whisper diberi path file (jalur PyAV, sensitif versi `av`) | Decode via `wave` → numpy array (lihat Langkah 3) | `[teruji]` |
| (i) | Render mati/rusak tengah jalan | Service restart membunuh proses foreground | Render detached (`nohup`); kill by PID, bukan `pkill -f` pola sendiri | `[dari-repo]` |
| (j) | Subtitle raksasa / nyaris tak terlihat | Quirk libass: PlayRes default 384x288 → skala ~6,67x | Pakai preset ASS PlayRes eksplisit (`references/caption-preset.md`); JANGAN "perbaiki" FontSize=13 lama menjadi 40 di file lama | `[dari-repo]` |

## 7. Referensi

- [`layouts.md`](layouts.md) — layout (v3 split, vertical crop,
  split-bagi-dua, blur-bg) + decision tree. ·
  [`transitions.md`](transitions.md) — katalog transisi + SFX kit +
  resep ffmpeg teruji.
- [`../../references/caption-preset.md`](../../references/caption-preset.md)
  — satu sumber kebenaran preset subtitle ASS. ·
  [`../../references/platform-specs.md`](../../references/platform-specs.md)
  — durasi maks, safe zone, loudness (sumber + tanggal verifikasi). ·
  [`../../references/policies.md`](../../references/policies.md) —
  hak cipta, orisinalitas, etika. ·
  [`../../config.example.yaml`](../../config.example.yaml) — akun,
  channel, path, preset caption, jadwal (placeholder generik).
- [`../youtube-clipping/SKILL.md`](../youtube-clipping/SKILL.md) — riset momen → `moments.json`. · [`../editing-advanced/SKILL.md`](../editing-advanced/SKILL.md) — teknik editing visual lanjutan.
- [`../fyp-strategy/SKILL.md`](../fyp-strategy/SKILL.md) — hook library, retention, metadata + desain eksperimen. · [`../clip-qa-gate/SKILL.md`](../clip-qa-gate/SKILL.md) — gerbang QA otomatis sebelum upload. · [`../whop-clip-ship/SKILL.md`](../whop-clip-ship/SKILL.md) — aturan campaign Whop (menang atas taktik growth).
