# TESTING — clip-agent-skills

Log perintah yang diuji + hasil ukur. Jangan mengarang hasil: setiap baris di
sini berasal dari perintah yang benar-benar dijalankan pada tanggal yang
tercantum. Label: `[teruji]` = dijalankan + diukur; `[dari-repo]` = klaim lama
dari repo v1; `[perlu-verifikasi]` = belum bisa dipastikan.

Versi tool (4 Des 2026): **ffmpeg 8.1.2**, **yt-dlp 2026.11.23**,
**faster-whisper 1.2.1**, **Remotion 4.0.548**, **Node 24.x**, **Python 3.12**.
Input sintetis dibuat dengan `testsrc` / `sine` / `anoisesrc` ffmpeg kecuali
disebut lain. Input sintetis membuktikan resep JALAN, bukan bahwa hasilnya
bagus di footage nyata — itu `[perlu-verifikasi]`.

## 1. Uji end-to-end pipeline (4 Des 2026, koordinator)

Satu klip sintetis lewat seluruh pipeline: moments.json → transkripsi →
caption ASS → render → loudnorm → qa_check. Skenario: fakta listicle
"Ubur-ubur abadi bisa kembali menjadi bayi" (teks dari Piper TTS).

### 1.1 Langkah + hasil ukur

| # | Langkah | Perintah / alat | Hasil ukur |
|---|---|---|---|
| 1 | Narasi TTS | Piper (`~/tts/venv/bin/piper`, model id.onnx) | `speech.wav` 9,694 dtk |
| 2 | Resample | `ffmpeg -ar 16000 -ac 1` | `speech16k.wav` 9,694 dtk (mono 16 kHz) |
| 3 | Video sumber | ffmpeg `testsrc` 1920x1080 30fps + audio | `source.mp4` 1080p H.264 + AAC, 9,695 dtk |
| 4 | moments.json | tulis manual (skema youtube-clipping) | 1 momen 0,0–9,69, skor 85, layout `vertical-crop`, risiko rendah — valid JSON |
| 5 | Transkripsi kata | `transcribe_words.py` (faster-whisper tiny, id) | **22 kata, 3 segmen**. Whisper tiny salah dengar "Ubur-ubur"→"Ubud Ubud", "bayi"→"baik" (wajar untuk model tiny; yang diuji timing, bukan isi). Model `small` di audio TTS nyata = `[perlu-verifikasi]` |
| 6 | Caption ASS | `make_ass.py` (preset cross-post, hook-text) | **7 event** (1 hook + 6 chunk), PlayResX 1080 / PlayResY 1920 eksplisit |
| 7 | Render | `render_clip.sh` (vertical-crop, crop-x 656, ASS) | **1080x1920 H.264 + AAC, 9,728 dtk** |
| 8 | Loudnorm | `loudnorm.sh --tp -1.5` | Input -15,99 LUFS / TP 0,13 → output **-14,21 LUFS / TP -1,17 dBTP**; verifikasi OK, exit 0 |
| 9 | QA gate | `qa_check.py --caption-preset cross-post` | **PASS 14/14, 0 WARN, 0 FAIL**, exit 0; contact sheet 5400x1920 (5 frame) |

### 1.2 Bug yang ditemukan uji e2e + perbaikan

| # | Bug | Bukti ukur | Perbaikan | Hasil sesudah |
|---|---|---|---|---|
| E1 | **loudnorm.sh: verifikasi "OK" tanpa memeriksa TP** — file TP terukur -0,73 dBTP lolos sebagai OK | loudnorm TP=-1 → terukur -0,73 dBTP via ebur128 (selisih metode ukur ~0,27 dB) | Verifikasi kini menegakkan batas pengiriman (I ±2 LU, TP ≤ -1,0 dBTP) dengan pesan yang menyarankan `--tp` lebih rendah | `--tp -1.5` → terukur -1,17 dBTP, verifikasi OK |
| E2 | **codec AAC menaikkan TP ~0,3 dB setelah loudnorm** | TP=-1 → -0,73; TP=-1,5 → -1,17 (konsisten +0,27/+0,33 dB) | Didokumentasikan di header `loudnorm.sh` + aturan praktis: set `--tp` 0,5 dB di bawah batas | Aturan dipakai di langkah 8 (hasil OK) |
| E3 | **qa_check.py: estimasi caption mengabaikan Alignment** — teks hook rata atas (MarginV=200) dihitung tepi bawah y1720 | Run pertama qa_check: FAIL caption_ass "y1720 (batas y1248)" untuk file yang benar | `check_ass` kini sadar Alignment: bawah → 1920−MarginV; atas → MarginV+tinggi blok (dilaporkan terpisah, WARN bila >y600); tengah → pusat frame | Hook dilaporkan terpisah: tepi bawah estimasi y320; caption rata bawah y1248 = tepat di batas → PASS |
| E4 | **qa_check.py: frame akhir gagal diekstrak (rc=0, file kosong)** — durasi format (audio) 9,80 dtk vs stream video 9,667 dtk (290 frame); seek ke 9,70 melampaui frame terakhir | Reproduksi manual: input seeking DAN output seeking sama-sama "Output file is empty" | `probe_video_duration()` (ffprobe stream video); waktu frame akhir = `max(min(dur_format, dur_video) − 0,15, 0)` | Frame akhir diekstrak di t=9,5 dtk; contact sheet lengkap |
| E5 | **qa_check.py: contact sheet 4/5 tile hitam** — filter `tile=5x1` tanpa label hanya membaca input pertama | Sheet 5400x1920 tapi tile 1–4 luma 0 (dicek visual + piksel) | Diganti `hstack` berlabel eksplisit per input | 5 tile berisi frame (luma tengah 185–189); dicek visual: hook + karaoke kuning aktif + caption terbaca di semua tile |

Hasil akhir e2e: **loudnorm OK (exit 0) + qa_check PASS 14/14 (exit 0) + contact
sheet lengkap dan terbaca** (`clip_norm3.mp4`, 1080x1920, 9,80 dtk, I −14,1
LUFS, TP −1,2 dBTP, caption tepi bawah y1248, hook y320). Artefak uji e2e
tidak di-commit (file di `/tmp/e2e`, bukan di repo).

## 2. Uji audit ffmpeg — AUDIT.md §3 (3 Des 2026)

Semua di input sintetis. Rincian perintah + angka lengkap di `docs/AUDIT.md`.

| ID | Resep | Hasil | Perbaikan di v2 |
|---|---|---|---|
| T1 | Flash putih `fade in+out` | **SALAH TOTAL** — video putih 9,87 dtk dari 10 dtk, konten cuma 4 frame | `drawbox` + `enable='between(...)'` [teruji] |
| T1b | Dip-to-black `fade in+out` | Sama — video hitam 9,87 dtk | `drawbox` hitam [teruji] |
| F1 | Flash `drawbox` | Bekerja: flash 0,075 dtk di tengah konten | Dipakai di `transitions.md` |
| F1b | Dip `drawbox` | Bekerja | Dipakai di `transitions.md` |
| T2 | Speed ramp 0.5x (video saja) | **BUG AUDIO** — video 1,97 dtk + audio 19,99 dtk | `atrim`+`asetpts` → video 1,967 + audio 1,972 dtk [teruji] |
| F2 | Speed ramp + atrim | Bekerja | Dipakai di `transitions.md` |
| F2b | Speed ramp 2x | Bekerja | — |
| F2c | Speed ramp 0.5x + atrim | Bekerja | — |
| T3 | Shake `crop=iw-20:ih-20` | **Resolusi mengecil** 270x480 → 250x460 + sepanjang klip | Segmentasi + `crop`+`scale` di segmen [teruji]; `enable` pada `crop` GAGAL di ffmpeg 8.1.2 ("not supported") — jangan dipakai; varian offset×`between()` jalan tapi buruk (MAD ~31) → DITOLAK |
| T4 | Zoompan `d=1` | **Tidak ter-reproduksi** — 60 frame/2,0 dtk tepat, zoom halus monoton | Tetap `[perlu-verifikasi]` di footage nyata |
| T5 | xfade + acrossfade | **LOLOS** — 19,700/19,715 dtk (harap 19,7) | Tidak berubah |
| H1 | Heatmap `yt-dlp --dump-json` | **LOLOS** — field `heatmap` ADA (100 segmen); puncak 11759–11935 value=1,000 persis sama dengan klaim skill | Prosedur di `youtube-clipping` |

## 3. Uji per skill (oleh subagent per skill, 4 Des 2026)

### 3.1 clip-production
- **Transisi** (semua bug §2 diperbaiki + diuji ulang): flash drawbox F1/F1b,
  shake tersegmentasi F2, speed ramp + atrim F5, xfade tidak berubah [teruji],
  zoompan label `[perlu-verifikasi]`.
- **Layout**: deteksi facecam YuNet teruji di foto Lena — 1 wajah, skor 0,909;
  split-bagi-dua `[draft]` teruji sintetis 1080x1920; blur-bg + PIP teruji.
- **Script**: `fetch_source.sh` — percobaan 1 kena bot-check YouTube, percobaan 2
  BERHASIL 19,014 dtk (fallback terbukti); bug mkv remux diperbaiki.
  `transcribe_words.py` — 34 kata; jalur numpy/wave bekerja; jalur path-file
  gagal `av.open() metadata_errors` (membuktikan perangkap repo).
  `make_ass.py` — 10 event; Shorts-only tepi bawah y1545 ✓; cross-post y1233 ✓.
  `render_clip.sh` — 1080x1920, 5,000 dtk; subtitle terbukti via diff frame.
  `loudnorm.sh` — -35,76 → -14,01 LUFS, TP -4,26; bug v1 membuang video diperbaiki.
- **ASS PlayRes eksplisit — menutup item audit #2 [teruji]**: FontSize=88 →
  cap 43 px, lebar 613 px, tepi bawah y1535 (≈ quirk lama); FontSize=13
  eksplisit → cap 7 px (bukti angka lama tidak berlaku); MarginV=672 → tepi
  bawah glyph y1223 (≤1248 ✓); Outline preset = 12 (bukan 20 — diukur).
- **SFX kit**: riser/whoosh/hit/pop disintesis + diukur volumedetect; ducking
  envelope teruji (dialog -21,1 → -30,2 dB). **Temuan jujur:**
  `sidechaincompress` bereaksi LAMBAT (hanya untuk musik latar panjang, bukan
  SFX pendek); volumedetect + `-ss`/`-to` memberi angka menyesatkan (verifikasi
  ducking harus via PCM/astats).

### 3.2 editing-advanced
- Banyak resep diuji di input sintetis: drawtext, pill, takeover, perspective,
  chromakey, SFX (o)/(p) — angka lama silencedetect/volumedetect dipertahankan
  `[dari-repo]`.
- **Bug teknik (k) TERBUKTI RUSAK [teruji]**: `-loop 1` hanya di background +
  `shortest=1` → output 1 frame (0,04 dtk). Diperbaiki (`-loop 1` di kedua
  input, hapus `shortest=1`, tambah `eval=frame`) + diuji ulang: 3,0 dtk /
  75 frame.

### 3.3 remotion-shorts
- **Render [teruji]**: npm install OK (247 packages); render uji 540x960 90/90
  frame; render penuh 1080x1920 **573/573 frame** (~95 dtk), out 2,6 MB,
  ffprobe 1080x1920 H.264 19,100 dtk; cek frame t=1,5/6,0/18,5 dtk.
- `sync_words.py` — model tiny; sine → 0 kata → fallback interpolasi; ucapan
  nyata 12 dtk → 3 kata timing nyata; resample 22,05 kHz identik dengan direct
  (jalur resample 16 kHz bekerja); faster-whisper + PyAV tidak kompatibel →
  decode via ffmpeg ke numpy. Model `small` di audio TTS nyata =
  `[perlu-verifikasi]`.
- **Perbaikan integrasi (koordinator)**: Karaoke.tsx memakai scale(1.08) +
  fontSize 72 pada kata aktif — bertentangan dengan aturan repo (karaoke =
  ganti warna SAJA). Diperbaiki (color-only, fontSize 64 seragam); render ulang
  frame 150–210 skala 0,5: 61/61 frame; frame t=1,5 dtk dicek visual — kata
  terpisah jelas, tanpa menempel.

### 3.4 whop-clip-ship
- `campaign_calc.py` [teruji]: demo exit 0 — Mumford ambang 1.500/300.000 views,
  5.000 views → $10/klip, KERJAKAN; Ella $15/klip KERJAKAN; Slash risiko SEDANG
  KERJAKAN DENGAN HATI-HATI; uji negatif exit 1; `--json` teruji; heuristik
  risiko diperbaiki saat uji.
- `preflight.py` [teruji]: Mumford lolos 9/9 exit 0; Ella ditolak 2/8 exit 1
  dengan 6 FAIL benar; Slash 5/6 gagal di brief terkunci; `--json` teruji.
- Data campaign = **cek live halaman publik Content Rewards 4 Des 2026** (tanpa
  login): Mumford AKTIF $2/1K, terpakai $2.782/$12.431, sisa $9.649, 58 kreator;
  Ella AKTIF $3/1K, terpakai $1.666/$4.144, sisa $2.478, 30 kreator; Slash
  AKTIF $3/1K, terpakai $1.060/$1.825, sisa $765, 5 kreator. Status
  join/submission akun sendiri + formulir aplikasi Slash TIDAK bisa dicek tanpa
  login (bukan bagian uji ini).

### 3.5 clip-qa-gate
- **PASS 14/14 di klip sintetis benar** (loudnorm terukur −14,0 LUFS persis via
  ebur128); **5 kasus FAIL terdeteksi benar** (resolusi salah, audio hening,
  frame hitam, caption keluar zona, frame beku); preset switch bekerja
  (shorts-only PASS, cross-post FAIL untuk y1560).
- **2 bug parser ketemu + diperbaiki saat uji** (silencedetect multi-baris;
  freezedetect tanpa freeze_end). Ambang clipping diperbaiki (PASS ≤ −1 dB,
  WARN −1 s.d. −0,5 dB, FAIL ≥ −0,5 dB).
- Bug e2e E3/E4/E5 (§1.2) ditemukan sesudahnya oleh koordinator — sudah
  diperbaiki + diuji ulang (PASS 14/14, §1.1).

### 3.6 clip-performance-loop
- `analyze_metrics.py` [teruji] di CSV sintetis 10 baris, exit 0; bug parsing
  kolom FAIL ketemu + diperbaiki saat uji.

### 3.7 youtube-clipping
- **Heatmap terverifikasi live lagi 4 Des 2026**: puncak 11759–11935 value 1,0
  persis sama dengan audit; views berubah 6,62 jt → 6.634.959 — bukti views
  tidak boleh jadi aturan.
- Skema moments.json terverifikasi `json.loads`; contoh spesifik pindah ke
  lampiran bertanggal (`references/examples-2026-12-03.md`).

### 3.8 fyp-strategy
- Tidak ada kode yang bisa diuji otomatis — isi berupa hook library (11 pola +
  contoh SEBELUM/SESUDAH + alasan + kapan TIDAK dipakai + cara ukur) dan
  desain eksperimen (variabel tunggal, sampel ≥5/kondisi, keputusan median
  ambang ≥5 poin persentase). 0 klaim "pasti FYP/viral" (diperiksa lint).

## 4. Lint repo

```bash
python3 scripts/lint_skills.py   # 4 Des 2026
# Hasil akhir: 0 GAGAL, 2 peringatan
#   - skills/clip-performance-loop/SKILL.md: 294 baris (mendekati batas 300)
#   - skills/clip-production/SKILL.md: 300 baris (tepat di batas)
```

Baseline repo v1 (sebelum refactor): 41 gagal. Lint memeriksa: frontmatter
`name`/`description`; `SKILL.md` ≤300 baris; tautan relatif valid; tanpa path
pribadi (`/home/`, `/Users/`, email asli — alamat sistem no-reply@whop.com +
noreply@contentrewards.com di-allowlist); campaign punya `status:` +
`last_verified:` dan tidak kedaluwarsa di bagian aktif; tiap resep
ffmpeg/yt-dlp/Remotion punya label status di dekatnya.

## 5. Yang BELUM diuji / masih `[perlu-verifikasi]`

Daftar lengkap: `docs/AUDIT.md` §11 (15 item). Yang paling penting:
- Zoompan `d=1` di footage nyata (tidak ter-reproduksi di sintetis).
- ASS PlayRes eksplisit di klip nyata (keterbacaan di atas gameplay ramai).
- Safe zone organik per platform (angka di repo berasal dari template iklan).
- Bitrate/batas ukuran file organik per platform.
- Deadline ketiga campaign (Mumford: brief bilang 31 Mei 2026 tapi campaign
  live — perlakukan "sampai anggaran habis" sampai ada bukti lain).
- Aturan reused/unoriginal terbaru; TikTok Studio 30 vs 60 mnt; −14 LUFS resmi;
  statistik Montserrat "61%/34,8%"; "review 24–48 jam" Whop;
  `fadewhite`/`fadeblack` xfade; split-bagi-dua di klip podcast nyata
  (masih `[draft]`); `sync_words.py` model `small` di audio TTS nyata.
