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
python3 scripts/lint_skills.py   # 4 Des 2026 (dijalankan ulang koordinator lanjutan)
# Hasil akhir v3: 0 GAGAL, 0 peringatan — 85 file .md diperiksa
#   (v2 berakhir 0 gagal, 2 peringatan; kedua file sudah di bawah batas:
#   skills/clip-production/SKILL.md 300 -> 180 baris,
#   skills/clip-performance-loop/SKILL.md 294 -> 280 baris)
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

## 6. Fase 1 — riset (4 Des 2026, `docs/RESEARCH-2026-12.md`, 58 KB)

Riset web + uji tooling di VM. Lingkungan (§0): Python 3.12.3, ffmpeg 8.1.2,
Node v24.22.1, faster-whisper 1.2.1 (via PYTHONPATH user site); RAM SANGAT
KETAT saat riset (`free` 122–371 MB, `available` 560–1.042 MB, total 7,7 GB)
— semua uji tooling dijalankan SATU PER SATU, tidak paralel; CPU-only,
tanpa GPU/hwaccel; disk lapang (128 GB tersedia).

- **Tooling terpasang:** opencv 5.1.0 + pytest 9.2.0 (oleh koordinator,
  sebelum riset); scenedetect 0.7.3, mediapipe 1.2.3, matplotlib 3.11.2
  (user site, selama riset); lib sistem `libegl1` + `libgles2` via apt
  (**TIDAK persisten bila VM diganti** — lihat RESEARCH §4.5).
- **Perangkap lingkungan (§0, teruji):** numpy 2.5.5 (dibawa opencv 5.1.0)
  vs scipy 1.11.4 — pip mengeluh `scipy requires numpy<1.28.0`
  (peringatan konflik, tidak fatal untuk uji §4; skrip Fase 2 yang memakai
  scipy harus diuji eksplisit). matplotlib sistem 3.6.3 RUSAK dengan
  numpy 2.x (`numpy.core.multiarray failed to import`) — diperbaiki
  dengan matplotlib 3.11.2 di user site; skrip yang mengimpor matplotlib
  wajib memakai PYTHONPATH user site. pip `TMPDIR` wajib di disk home
  untuk wheel besar (torch 888 MB menggagalkan install lewat /tmp tmpfs).
- **Isi riset (§1–§5):** §1 spesifikasi + kebijakan terbaru (durasi,
  safe zone organik Nov 2026, bitrate rekomendasi YouTube, kebijakan
  inauthentic/reused 2025–2026, label AI Mei 2026, YPP 2027, TikTok
  Studio 30-vs-60, −14 LUFS sebagai praktik); §2 sinyal ranking yang
  dinyatakan resmi; §3 praktik editing short-form 2026 (termasuk
  Montserrat "61%/34,8%" — kedua angka bersumber dari Submagic, §3.4;
  patokan ukuran teks 7–9% tinggi frame, §3.2); §4 tooling lokal
  (faster-whisper jalur numpy, YuNet confidence indeks terakhir,
  scenedetect, MediaPipe, WhisperX 3.8.6); §5 TTS + SFX/musik berlisensi
  aman (Piper `news_tts` **DILARANG untuk konten monetisasi** —
  non-komersial; narasi komersial = ElevenLabs atau Google Cloud TTS).
- **Status akhir Fase 1 (§6, terhadap AUDIT.md §11 — 15 item):**
  tertutup penuh 6 (#2 quirk libass, #5 Mumford live, #6 Ella live,
  #8 reused/unoriginal, #11 Montserrat, #13-sebagian durasi minimum);
  tertutup-sebagian 6 (#3 safe zone organik, #4 bitrate/batas file,
  #7 Slash 200rb+, #9 TikTok Studio 30-vs-60, #10 −14 LUFS resmi,
  #12 versi tool); **tetap terbuka 3** (#1 zoompan `d=1` di footage
  nyata, #14 "review 24–48 jam" Whop, #15 `fadewhite`/`fadeblack` xfade).
  Sisanya hanya tertutup via uji klip nyata Fase 3 / brief berikutnya.
- **Yang TIDAK dilakukan Fase 1:** `references/platform-specs.md` +
  `references/policies.md` BELUM diperbarui dari RESEARCH §1 (header
  masih `last_verified: 2026-12-03`, `expires: 2027-03-03`; tanpa
  kutipan Fernya) — lihat §11. Implikasi per skill ada di RESEARCH §7.

## 7. Fase 2 — uji per skill v3 (4 Des 2026)

Uji baru = file `tests/test_*.py` (20 file, 284 fungsi `def test`;
dengan parametrisasi: 358 item terkumpul, 3 deselected network —
lihat §9). Nama fungsi uji di bawah ini dibaca dari file uji; hasil
lolos dibuktikan suite §9, bukan klaim per fungsi.

### 7.1 youtube-clipping — `find_moments.py` (baru) + `test_find_moments.py` (29 fungsi)
- Sinyal multi-sinyal: heatmap (puncak tertinggi), energi audio
  (puncak/spike, pause-then-burst, deret energi dari WAV sintetis),
  transkrip (SRT/words, kalimat, hook score — pertanyaan mengalahkan
  pernyataan polos), komentar (boost sinyal), scene change.
- Rubrik momen: emotional beats vs datar, penalti pronoun di awal,
  tanpa transkrip = netral + ditandai; deteksi risiko; kriteria +
  pemetaan copyright; smart cut (mulai di awal kalimat, saran cold
  open, tanpa transkrip = simetris); kandidat terurut + validasi
  moments.json; bobot config (default + kustom ternormalisasi).
- CLI: help, SRT+WAV sintetis, bobot config tercermin, input hilang
  gagal. **Klip nyata:** `test_real_local_clip`,
  `test_real_speed_clip_audio_whisper_tiny` (audio Speed asli, Whisper
  tiny), `test_real_heatmap_speed_full_video` (heatmap video Speed
  penuh).

### 7.2 clip-production — `clipkit.py` (baru, orkestrator) + 6 script baru + `test_clipkit.py` (22 fungsi)
- `clipkit.py` v3.0.0: satu perintah URL/moments.json → klip final +
  paket upload; `--all` batch (concurrency 1); `--resume`; `--source`
  lokal; `--find-moments`; `--layout` (v3-split/vertical-crop/
  split-bagi-dua/blur-bg/pip); `--platform` → preset caption otomatis
  (D6: shorts → shorts-only; tiktok/reels/auto → cross-post);
  `--preset` eksplisit menang; `--campaign`; `--loop-mode`;
  `--encoding` (crf/bitrate); `--whisper-model` (default small).
- Script baru: `remove_deadair.py` (10 fungsi uji: deteksi hening,
  filler, dramatic pause dipertahankan, segmen mikro dibuang, filter
  chain, 60fps segmen pertama pendek), `auto_punch.py` (6: energi
  kata keras vs pelan, kata penekanan, jarak minimum antar punch,
  tanpa penekanan = salin), `hook_reorder.py` (11: window hook
  terpadat, aturan reorder, rencana segmen, tanpa reorder bila hook
  sudah di depan, output ASS, **default make_ass = cross-post**,
  gaya hook di safe zone, **uji klip B1 nyata**),
  `reframe.py` (12: EMA smoothing, bawa frame hilang, batas kecepatan
  pan, crop wajah, klaster pembicara 2-vs-1, **split-bagi-dua sintetis
  + divider putih**, blur-bg sintetis, **YuNet mendeteksi facecam
  frame B1**, **split-bagi-dua klip A3 nyata**), `loop_ending.py`
  (diuji via `test_upload_package.py`: crossfade menjaga durasi,
  closing-line menambah kartu, terlalu pendek gagal),
  `upload_package.py` (11: skema metadata, checklist, waktu kandidat
  dari penekanan, frame datar, CLI, paket sintetis).
- **Default preset caption disamakan (temuan Fase 0 #2):**
  `make_ass.py` DAN `qa_check.py` sama-sama default `cross-post`
  (diuji `test_make_ass_default_is_cross_post` +
  `test_hook_reorder_real_b1` + `test_make_ass_cli_default_and_platform`).
- Target export (RESEARCH §1.7 #4): H.264 High Profile, 1080p SDR
  8 Mbps @30fps / 12 Mbps @60fps, AAC-LC 48 kHz 384 kbps, MP4 faststart.
- Perangkap baru didokumentasikan: faster-whisper jalur numpy (§4.1);
  YuNet confidence indeks terakhir (§4.4).

### 7.3 editing-advanced — library komponen + SFX kit + `test_pacing_report.py` (12 fungsi)
- Komponen Remotion baru (9): BlurFocus, DynamicCaption, FreezeFrame,
  GrowEffect, KineticType, OverlayGraphic, PillCaption, ProgressBar,
  TiltCard. Resep baru (4): gaming-stream-reaction, quote-motivasi,
  review-produk-singkat, tutorial-before-after (total 7 resep).
- Style preset (5 YAML + README): fakta-listicle, gaming-hype,
  musik-perform, podcast-clean, storytelling.
- SFX kit (`sfx/`): `assets.yaml` (aset per peran + lisensi Pixabay /
  Mixkit / Freesound-CC0 + `status:`), `synth_sfx.sh` (sintesis
  fallback), README. Peran `hit` ditambahkan (lihat §8 Defect 3).
- `pacing_report.py` (baru): pacing bersih lolos; shot statis panjang
  WARN; transisi efek WARN tapi hard cut tidak; shot dari cuts; maks
  transisi per window; CLI (shots/cuts JSON + flag gagal).
- Karaoke = ganti warna SAJA (aturan v2 dipertahankan; template
  Remotion diperbaiki di v2, §3.3).

### 7.4 fyp-strategy — hook library ID + `score_hook.py` + `test_score_hook.py` (10 fungsi)
- Hook library (`references/hook-library.md`): **33 pola** Indonesia.
  Status: **`[menunggu-review-penutur-asli]`** — ditulis dalam bahasa
  Indonesia, TAPI klaim "natural" **tidak** ditulis `[teruji]` sampai
  pemilik repo (penutur asli, D12) mereview. Tanpa review itu, pola
  hanya "ditulis", bukan "terverifikasi natural".
- `score_hook.py`: kasus skor, hook bagus tanpa saran/clickbait, hook
  buruk bersaran, clickbait ditandai + dipenalti, deteksi trigger per
  tipe, pembuka generik/lemah, varian mengubah tepat satu variabel,
  CLI (JSON + teks + demo).
- Ambang persen universal DIHAPUS/dilarang (tidak ada angka resmi,
  RESEARCH §2.4). Sinyal ranking resmi masuk sebagai FAKTA (§2.1–2.2).
  Playbook seri: episode 30–45 dtk, recap 2–3 dtk, cliffhanger
  spesifik, konversi Ep1→2 sebagai vital sign. Jadwal 07:00+19:00
  tetap eksperimen (D7).

### 7.5 clip-qa-gate — ukur piksel + mock UI + hook/pacing + `test_qa_check.py` (31 fungsi)
- Cek caption **ukur piksel** (`caption_pixels`, threshold luma +
  `_glyph_x_range` — lihat §8 Defect 2): tepi bawah glyph terukur,
  1 baris terukur, kontras; BUKAN OCR (dinyatakan di detail cek).
- Mock UI platform (`ui_overlay`, `UI_ZONES`): TikTok tombol kanan
  x940 y840 w140 h720; Shorts x945; Reels x960 (angka organik Fernya,
  Shorts Nov 2026 + mode ketat template iklan, RESEARCH §1.2).
- Cek hook heuristik + pacing (scene-detection ambang 0,4
  `[perlu-verifikasi]` — dinyatakan di detail cek) + cek WARN "reused"
  (watermark orang lain / tanpa edit kreatif).
- **Definisi hitungan cek disamakan (temuan Fase 0 #3):** total 20 cek
  di laporan (`total_checks: 20`; "14 cek" v2 = cara hitung lama di
  mana `check_container` = 5 sub-cek — bukan bug, definisi kini
  konsisten di `qa-checks-detail.md`).

### 7.6 clip-performance-loop — impor + retention curve + `test_analyze_metrics.py` (36 fungsi)
- `import_metrics.py` (baru) + `retention_curve.py` (baru):
  impor mulai CSV manual (D5, tanpa kredensial); format impor
  didokumentasikan (`references/import-formats.md`); retention curve →
  saran edit per detik (`references/retention-curve.md`); pemenang →
  `winners.md` + usulan bobot rubrik (prosedur saja, BUKAN bobot
  karangan — R8).
- Pembanding: median kanal sendiri; data Buffer/FeedHive/Socialinsider
  hanya konteks eksternal, bukan target (RESEARCH §2.3).

### 7.7 remotion-shorts — 4 komposisi baru + TTS ID + `test_remotion.py` (11 fungsi)
- Komposisi baru: QuoteShort, RankingShort, StoryShort,
  ReactionOverlay (total 5 dengan FactsShort). `formats.ts` (baru).
- `sync_words.py`: align memakai teks naskah, interpolasi kata
  hilang, baca penanda fakta naskah, chunk maks 5 kata. `duck_music.py`
  (baru): ekspresi + interval ducking, uji sintetis.
- TTS ID: ElevenLabs tetap utama; **Piper `news_tts` DILARANG untuk
  konten monetisasi** (non-komersial, RESEARCH §5.1).
- Uji `sync_words.py` model `small` di audio TTS nyata = Fase 3 (§10).

### 7.8 whop-clip-ship — ROI + preflight + tracker + `test_preflight.py` (28 fungsi)
- **Bug watermark Ella DIPERBAIKI (temuan Fase 0 #1 + D11):**
  preflight lama FAIL untuk watermark apa pun kecuali `"none"`,
  termasuk `"clip-ship"`, padahal Ella MENGIZINKAN watermark The Clip
  Ship. Kini per-campaign: `test_ella_clipship_watermark_allowed`
  (lolos), `test_mumford_clipship_watermark_rejected` (ditolak),
  `test_ella_other_watermark_rejected`, `test_mumford_none_watermark_passes`,
  `test_allowed_watermarks_table`. Regression test ada.
- Preflight tambah: cek watermark orang lain + label AI (konten
  realistis-AI, RESEARCH §1.5); cek akun (keduanya terhubung lolos,
  hilang = WARN bukan FAIL, satu hilang gagal, daftar akun lolos);
  duplikasi (ID submission, URL, lawan tracker nyata); batas harian;
  probe file nyata (durasi cocok/gagal, video saja tanpa audio gagal,
  landscape gagal, file hilang gagal, tanpa file = WARN); flag CLI
  tracker.
- ROI: 3 skenario (pesimis/realistis/optimis), dibatasi payout maks,
  skala per jam; `assess` mencakup ROI + net rate; tracker CSV kolom
  baru + baris nyata.
- Data campaign: `last_verified: 2026-12-04` (cek live halaman publik
  Content Rewards 4 Des 2026 00:10 — Mumford AKTIF sisa $9.649 / 58
  kreator; Ella AKTIF sisa $2.478 / 30 kreator; Slash AKTIF sisa $765 /
  5 kreator, kandidat). "31 Mei 2026" TIDAK BISA dipakai sebagai
  deadline (AUDIT §15).

### 7.9 Repo-level — tests/ + CI + eval + fixtures (D9)
- `tests/`: 20 file uji + `conftest.py` + `README.md` + `fixtures/`
  (manifest.yaml + fetch-fixtures.sh + verify-fixtures.sh +
  ATTRIBUTION.md + `.gitignore`; video TIDAK di-commit).
  Fixture terunduh + terverifikasi sha256 (307 MB):
  A1 Ton Roosendaal `.ogv` 166 MB + `.en.srt` (CC BY, ground truth
  transkrip), A3 Robyn Grant 49 MB, C1 Daryl Braithwaite 31 MB,
  C2 Burn – 24 Bassoons 63 MB (semua CC BY via Wikimedia Commons).
  (b) stream+facecam = file lokal saja (B1 Speed 52 dtk 1080p60,
  B2 Windah COD 48 dtk 1080p60 + transkrip/SRT sudah ada).
- `.github/workflows/ci.yml` (baru): lint + pytest di CI.
  `config.schema.yaml` (baru) + `config.example.yaml` (diperbarui).
- `docs/EVAL.md` (baru): kata kunci pemicu per skill (8 skill,
  diuji `test_eval.py` 4 fungsi: semua skill punya trigger,
  deskripsi mengandung trigger, bukan umpan trigger kosong,
  youtube-clipping menyebut moments.json).
- `test_cross_skill_consistency.py` (10 fungsi), `test_frontmatter.py`
  (5), `test_lint.py` (2), `test_links.py` (8; 2 di antaranya network).

## 8. Perbaikan 3 defect QA (4 Des 2026 — sesudah Fase 2)

Ditemukan saat uji QA pasca-Fase 2 (koordinator defect-QA). File yang
diubah (10 file, `/tmp/defectqa-paths.txt`): `make_ass.py`,
`qa_check.py`, `sfx/assets.yaml`, `sfx/README.md`,
`clip-production/SKILL.md`, `clip-qa-gate/SKILL.md`, `README.md`,
`README.en.md`, `tests/test_scripts_smoke.py`, `tests/test_qa_check.py`.
Bukti end-to-end di `~/workspace/defect-qa-evidence/` (baseline + fix;
jalur asli `/tmp/defect-baseline/`, `/tmp/defect-fix/` — sudah tidak ada,
yang tersimpan hanya salinan bukti ASS + laporan QA + summary + log).
Versi sesudah perbaikan: clip-production 2.2.1, clip-qa-gate 0.2.1.

### Defect 1 — chunk caption tidak membatasi lebar piksel [teruji — unit + regresi]
- **Masalah:** chunking lama (maks 4 kata / 42 karakter) TIDAK
  membatasi lebar piksel: 4 kata panjang ("whiskers because Harry",
  PIL 1123 px) ter-render selebar ~722 px (xmax ~x901 — 39 px dari
  rail kanan TikTok x940); chunk yang sedikit lebih panjang FAIL
  `ui_overlay` di qa_check.
- **Perbaikan (`make_ass.py`):** chunking berbasis lebar piksel
  TER-RENDER: lebar render = panjang advance PIL (Montserrat
  ExtraBold, FontSize 88) × `RENDER_WIDTH_FACTOR = 0.66` (faktor
  terukur 0,641–0,645 di VM ini — ffmpeg 8.1.2 + libass: 6 teks ×
  2 ukuran + 14 event A3 nyata + 3 event klip A3 60–70, prediksi vs
  x_range qa_check ≤ 5 px; 0,66 = pembulatan ke atas + margin kerning
  HarfBuzz libass vs PIL + anti-alias tepi). `MAX_CHUNK_RENDER_PX =
  760` → teks terpusat (Alignment 2, x=540) → xmax = 540 + 760/2 =
  920 < rail TikTok x940 (zona paling ketat `UI_ZONES`; Shorts x945,
  Reels x960 lebih longgar), xmin = 160 > MarginL 40, dan < 1000
  (lebar area MarginL/R) sehingga libass tidak pernah wrap chunk
  jadi 2 baris. Fallback tanpa metrik font: `FALLBACK_MAX_CHARS = 20`
  (diukur dari render A3 nyata: chunk ≤ 22 karakter semuanya ≤ x901;
  20 memberi margin — BATAS EMPIRIS, bukan jaminan).
- **Bukti unit (`tests/test_scripts_smoke.py`):**
  `test_make_ass_chunk_width_pixel_limit` — "whiskers because Harry
  Potter" HARUS pecah jadi 2 chunk, tiap chunk ≤ 760 px; 4 kata biasa
  tetap 1 chunk. `test_make_ass_chunk_a3_study_evolution` (regresi) —
  kata-kata window A3 60–70 (transkrip nyata Whisper tiny, baseline
  4 Des 2026): "study the evolution of" tetap 1 chunk, "whiskers
  because Harry" tetap 1 chunk, SEMUA chunk ≤ 760 px.
  `test_make_ass_chunk_fallback_no_font_metrics` — tanpa PIL/font,
  chunk ≤ 20 karakter (kecuali satu kata sendirian).
- **Catatan jujur (W8):** uji baseline pada kata-kata window A3 60–70
  (transkrip nyata) **TIDAK mereproduksi FAIL `ui_overlay`** — chunk
  "whiskers because Harry" ter-render xmax ~x901, masih 39 px dari
  rail x940. Defect 1 terbukti di **level unit** (chunk 4 kata panjang
  > 760 px HARUS pecah) + regresi window 60–70, dan end-to-end
  **PASS→PASS** (a3test-00: baseline PASS_WITH_WARNINGS → fix
  PASS_WITH_WARNINGS; a3test-01: baseline FAIL → fix PASS — tapi
  FAIL-nya Defect 2, bukan Defect 1). Margin 39 px terlalu tipis
  untuk jaminan — itulah alasan batas keras 760 px. JANGAN klaim
  Defect 1 pernah "FAIL→PASS" end-to-end: tidak ada bukti itu.

### Defect 2 — `ui_overlay` FAIL palsu: bbox piksel terlalu lebar [teruji — FAIL→PASS]
- **Masalah:** cek `ui_overlay` baseline a3test-01 FAIL: "caption
  menabrak zona UI tiktok 'tombol kanan' (y840-1560) [piksel]".
  Penyebab: `analyze_caption_band` menghitung SEMUA piksel terang di
  pita sebagai lebar teks — bulu hewan terang di latar ikut terhitung
  dan memberi x_range (300, 1023) di frame A3 220–230 nyata (t=1,69),
  padahal teks hanya x300–500.
- **Perbaikan (`qa_check.py`):** `_glyph_x_range(cand, groups, y0,
  x0, np)` (def baris 847, dipakai baris 987) — hanya kolom dengan
  dukungan piksel cukup yang dihitung (ambang max(5, 15% × tinggi
  grup)); gumpalan latar yang lolos ambang tapi terpisah jauh dibuang
  (klaster terpadat menang).
- **Bukti unit (`tests/test_qa_check.py`):**
  `test_glyph_x_range_pure` — pita 60 baris × 500 kolom, grup glyph
  baris frame 1010–1050 (tinggi 41 → ambang 6 px/kolom): teks
  x100–199 (30 px/kolom) → (100, 199); bulu tersebar x300–309
  (4 px/kolom) diabaikan; gumpalan padat x400–449 (30 px/kolom,
  50 kolom, terpisah 200 px + lebih kecil) tetap dibuang, teks menang;
  tanpa kolom lolos → None.
  `test_analyze_caption_band_x_range_ignores_fur` (frame sintetis) —
  glyph 'H' x300–500 + bulu terang tersebar x900–1030 pada baris yang
  sama: x_range HARUS tetap ~x300–500 (terukur xmin 295–305,
  xmax 490–510), BUKAN sampai x1026.
- **Bukti end-to-end (FAIL→PASS):** clip a3test-01 (A3 Robyn Grant,
  window 220,0–230,0, 10 dtk, style podcast-clean, preset cross-post):
  baseline `final_qa_report.json` verdict **FAIL** (19 cek: 18 PASS,
  0 WARN, 1 FAIL `ui_overlay`, 1 SKIP compliance) → sesudah perbaikan
  verdict **PASS** (19 PASS, 0 WARN, 0 FAIL, 1 SKIP; auto_score
  19,0/19). `caption_pixels` di kedua run PASS (tepi bawah glyph
  terukur y1231 ≤ y1248, kontras 11,12). a3test-00 di kedua run
  PASS_WITH_WARNINGS (2 WARN: freezedetect 3 interval beku terpanjang
  0,76 dtk; pacing LONG_STATIC_SHOT — bukan defect).
- **Catatan:** run fix sempat menunjukkan a3test-00 `status=failed`
  di satu `run.log` (total 310,49 dtk) — itu run resume terpisah yang
  menabrak flake hwaccel/nvenc (lihat §9 + §10); `run_summary.json`
  run fix (total 60,38 dtk) mencatat a3test-00 ok + a3test-01 ok.
  Flake dicatat, bukan disembunyikan.

### Defect 3 — peran SFX `hit` dirujuk 4 preset tapi tidak ada di `assets.yaml` [teruji — suite]
- **Masalah (inkonsistensi, bukan crash):** 4 preset style memakai
  peran `hit` (`gaming-hype.yaml` clutch_kill, `musik-perform.yaml`
  punchline_lirik, `podcast-clean.yaml` punchline,
  `storytelling.yaml` eskalasi) + SKILL.md editing-advanced §6/§102
  menyebut whoosh/riser/hit — tapi `sfx/assets.yaml` tidak
  mendefinisikan peran `hit` (hanya `thump`). Satu-satunya yang
  menanganinya adalah alias `hit`→`thump` di `clipkit.py`
  (`SFX_KIT_ALIASES`, baris 616; `_kit_name` baris 685) — workaround
  di layer yang salah (styles/sfx milik editing-advanced, di luar
  scope clipkit — diakui di komentar kode itu sendiri).
- **Perbaikan (`sfx/assets.yaml` baris 67):** entri peran `hit`
  ditambahkan — bunyinya SAMA dengan `thump` (satu file kit
  `thump.wav`, bukan file baru — jangan sintesis hit.wav terpisah);
  `synth_fallback: thump.wav`; `status: perlu-verifikasi`.
- **Bukti:** pipeline clipkit style gaming-hype (memakai `hit`) lolos
  di suite (§9; `test_clipkit.py` + validasi style
  `test_...validate_style...` — peran `hit` kini lolos
  `load_sfx_roles()` langsung dari assets.yaml, bukan hanya via alias).
- **Sisa:** alias `SFX_KIT_ALIASES = {"hit": "thump"}` di clipkit.py
  MASIH ADA (redundan, tidak berbahaya — `_kit_name("hit")` →
  "thump", perilaku identik karena bunyinya sama). Kandidat
  bersih-bersih, bukan blocker.

## 9. Full test suite v3 (pytest, 4 Des 2026)

Perintah: `./run_tests.sh` (= `python3 -m pytest`, default `-m "not
network"`; PYTHONPATH user site di-set skrip). `TMPDIR` wajib di disk
home (bukan /tmp tmpfs 512 MB) — lihat di bawah.

- **Run sebelumnya (koordinator defect-QA,
  `~/workspace/defect-qa-evidence/fix/full-suite-2.log`): 344 passed,
  10 skipped, 3 deselected, 1 xfailed dalam 19:18 (1158,30 dtk).**
  3 deselected = marker network (`test_find_moments.py:489`,
  `test_links.py:61,71`). 10 skipped = kondisi lingkungan (model/
  fixture tidak tersedia di VM — dirinci di log).
- **Run pertama (fix/full-suite.log) GAGAL karena /tmp penuh:**
  `OSError: [Errno 28] No space left on device` di setup
  `test_golden_readability_pass` (`tmp_path_factory.mktemp` di
  `/tmp/pytest-of-root/pytest-5`) — bukti /tmp tmpfs 512 MB tidak
  cukup untuk suite; mitigasi = `TMPDIR` di disk home (dipakai run
  kedua + re-run ini).
- **Re-run konfirmasi (koordinator lanjutan, 4 Des 2026, 23:10–23:29 UTC):
  344 passed, 10 skipped, 3 deselected, 1 xfailed dalam 19:39
  (1179,17 dtk)** — jumlah PERSIS SAMA dengan run sebelumnya (344/10/3/1;
  hanya 21 dtk lebih lambat). Perintah sama (`./run_tests.sh`), `TMPDIR`
  di disk home (`~/workspace/v3-phase3/pytest-tmp`, 372 MB terpakai),
  log `~/workspace/v3-phase3/full-suite-rerun.log`. Catatan: run ini
  lebih lambat di tengah (`test_clipkit.py` e2e klip B1 nyata: transkripsi
  Whisper small + render v3-split ~8 menit) — bukan macet; `test_qa_check`
  + `test_remotion` juga berat (render). Tidak ada flake nvenc di suite
  ini (render pakai libx264).
- **Re-run akhir pasca-perbaikan loudnorm.sh (koordinator lanjutan,
  4 Des 2026, 00:45–01:04 UTC): 344 passed, 10 skipped, 3 deselected,
  1 xfailed dalam 19:22 (1162,54 dtk)** — jumlah PERSIS SAMA dengan
  kedua run sebelumnya (344/10/3/1); 0 FAILED, 0 ERROR. Perintah
  `./run_tests.sh -v`, `TMPDIR` di disk home, log
  `~/workspace/v3-phase3/full-suite-final.log`. Perubahan kode sejak
  run sebelumnya: hanya `loudnorm.sh` (fallback single-pass) — tidak
  ada regresi. `test_sync_words_real_tts_small` (Piper + ElevenLabs,
  model small) + `test_sync_words_elevenlabs_matches_production_words`:
  ketiganya PASSED (lihat §11 — item sync_words TERTUTUP oleh suite).
- **Uji targeted defect (terverifikasi parent, 4 Des 2026):
  `pytest tests/test_qa_check.py tests/test_scripts_smoke.py` —
  55 passed, 2 skipped** (31 + 26 fungsi = 57 item; mencakup semua
  uji Defect 1 + Defect 2 di §8).

## 10. Fase 3 — 3 klip validasi nyata (4 Des 2026)

Semua klip lewat `clipkit.py` v3.0.0 (concurrency 1, CPU-only, tanpa
GPU; output di disk home, bukan /tmp). **Hasil: 3/3 klip lolos QA gate
— semua PASS_WITH_WARNINGS, auto_score 18,5/19.** Satu klip cadangan
(B2) juga lolos (18,5/19). Tidak ada flake hwaccel/nvenc di Fase 3
(0x; semua render pakai libx264 — mitigasi `--resume` siap tapi tidak
dibutuhkan).

| Klip | Sumber / window | Style + layout | Durasi | QA verdict (skor) | Loudness / TP | Glyph bawah |
|---|---|---|---|---|---|---|
| (a) A1 podcast | Ton Roosendaal, 560,6–590,3 (29,7 dtk) | podcast-clean + split-bagi-dua | 29,80 dtk | PASS_WITH_WARNINGS (18,5/19) | −14,0 LUFS / −2,4 dBTP | y1222 ≤ y1248 |
| (b) B1 stream | Speed GTA 6, 13,0–24,7 (11,7 dtk) | gaming-hype + v3-split | 10,40 dtk | PASS_WITH_WARNINGS (18,5/19) | −15,0 LUFS / −1,2 dBTP | y1232 ≤ y1248 |
| (c) C2 musik | Burn – 24 Bassoons, 290,0–333,5 (43,5 dtk) | musik-perform + vertical-crop | 42,00 dtk | PASS_WITH_WARNINGS (17/19) | −15,0 LUFS / −1,8 dBTP | — (hanya Hook; tanpa caption bawah) |
| cadangan B2 | Windah COD, 28,5–48,0 (19,5 dtk) | gaming-hype + v3-split | 19,60 dtk | PASS_WITH_WARNINGS (18,5/19) | −13,7 LUFS / −1,2 dBTP | y1245 ≤ y1248 |

File: `~/workspace/v3-phase3/clips/<id>/` (final.mp4 + qa/ +
upload_package/ + SUMMARY.md per klip). Judul/deskripsi usulan
`[TEST v3] ` ada di SUMMARY.md tiap klip (upload PRIVATE ke ClipRush
Clips oleh parent, revisi D10).

### (a) Podcast A1 — Ton Roosendaal (CC BY, `.srt` = ground truth)
- **Percobaan 1 — GAGAL di [render]** (23:36–23:39 UTC, 164,74 dtk):
  `render_clip.sh` gagal (rc=234) — `[Parsed_crop_3] Invalid too big
  or non positive size for width '960' or height '1080'` — `BOT_CROP`
  default `960:1080:960:0` (render_clip.sh baris 37) mengasumsikan
  input 1920x1080; sumber A1 1280x720 → crop 960x1080 di x=960 keluar
  frame. `reframe.json`: top_crop `562:500:140:0`, bot_crop `null` →
  clipkit tidak meneruskan `--bot-crop` → default 1080p dipakai.
  **BUG (bukan flake): layout split-bagi-dua tidak tahan input <1080p;**
  kasus 720p tidak pernah diuji (suite hanya 1080p: sintetis
  1920x1080 + A3 1920x1080). Juga: desain panel bawah untuk 1
  pembicara tidak didefinisikan ("panel bawah default" = belahan
  kanan frame). `render_clip.sh`/`clipkit.py` TIDAK diubah (di luar
  scope). Mitigasi tanpa ubah kode: window attempt 1 (29,72 dtk,
  1280x720) di-upscale ke 1920x1080 (`window-1080p.mp4`) + moments.json
  digeser ke 0–29,7 (`moments-a1-window.json`). (Upaya upscale
  SELURUH sumber 701 dtk dibatalkan — VM reboot 23:56 UTC mematikan
  ffmpeg pada 268 MB, file parsial tanpa moov dihapus.)
- **Percobaan 2 — HASIL: OK** (00:00–00:09 UTC, 504,57 dtk):
  status=ok, QA PASS_WITH_WARNINGS (render 102,29 dtk). final.mp4
  1080x1920 H.264 + AAC, 29,80 dtk, 25 fps, 25,2 MB. Paket upload
  lengkap. QA: 18 PASS, 1 WARN, 0 FAIL, 1 SKIP; auto_score 18,5/19.
  Loudness −14,0 LUFS ✓, TP −2,4 dBTP ✓. caption_ass PASS
  (22 Dialogue, tepi bawah estimasi y1248 = tepat di batas
  cross-post); caption_pixels PASS (tepi bawah glyph terukur y1222 ≤
  y1248, 2 baris terukur, kontras 6,65). WARN pacing: 1 shot,
  0,0 cut/menit, shot terpanjang 29,8 dtk (LONG_STATIC_SHOT +
  SPARSE_VISUAL_CHANGE — wajar untuk talking head statis). SKIP
  compliance (tanpa --campaign). av-sync: selisih 0,0427 dtk
  (toleransi 0,060) — OK.
- Transkripsi: Whisper small 79 kata (window) + 79 kata (final,
  sesudah reorder — reorder TIDAK membuang kata). Hook 5,64–8,64 dtk
  ("Of course, I wouldn't do this if it would be easy, right?")
  dipindah ke 0–3 dtk (hook_plan.json). vs `.srt` ground truth: isi
  cocok (kalimat sama); kata pembuka SRT ("I really want the
  internet...") memang DI LUAR window (cue 555,97–562,09; window
  mulai 560,6 — Whisper benar memulai dari "moment in history").
  Perbedaan ejaan/angka kecil wajar ("5,000" vs "5000", "Okay" vs
  "aha", "That's the 10" vs "Let's do 10").
- reframe (1080p): **2 pembicara terdeteksi (cluster-x)** — top_crop
  `204:182:268:15`, bot_crop `756:672:312:97` (vs attempt 1 di 720p:
  1 pembicara, top_crop `562:500:140:0`, bot_crop null). OBSERVASI:
  panel atas = crop wajah ketat 204x182 → di-upscale 5,3x ke
  1080x960 (lembut by construction); panel bawah 756x672 → 1,4x.
  Deteksi jumlah pembicara BERGANTUNG resolusi input (1 di 720p,
  2 di 1080p) — dicatat sebagai temuan, bukan kegagalan (QA lolos).
  **D8 (split-bagi-dua opsi 1 di klip podcast nyata): TERTUTUP** —
  layout bekerja di 1080p; catatan: tidak tahan input <1080p
  (bug di atas, tetap terbuka sebagai perbaikan kode).
- Judul usulan: "[TEST v3] Ton Roosendaal: Open Source Film vs Hollywood"
- Deskripsi usulan: "Klip uji pipeline clip-agent-skills v3.0.0
  (PRIVATE, bukan konten channel). Sumber: Ton Roosendaal, Blender
  Foundation (CC BY). Momen 560,6–590,3: 'Of course, I wouldn't do
  this if it would be easy, right?' — layout split-bagi-dua, QA
  PASS_WITH_WARNINGS (18,5/19)."

### (b) Stream+facecam B1 — Speed GTA 6 (1080p60)
- **Percobaan 1 — GAGAL di [loudnorm]** (00:11–00:17 UTC, 355,01 dtk):
  jalur OK sampai render (window 11,70 dtk, transcribe small 34 kata,
  deadair ada potongan, hook reorder=tidak, transcribe-final 28 kata,
  punch 2 kata, reframe facecam 11 sampel -> 268:169:129:671, caption
  28 kata, render 1080x1920 10,30 dtk). **BUG deterministik, bukan
  flake** — lihat subseksi Defect 4 di bawah.
- **Resume — HASIL: OK** (00:31–00:32 UTC, 46,94 dtk):
  `clipkit.py --resume` (langkah selesai dilewati; mulai dari
  loudnorm). `logs/loudnorm.log`: two-pass gagal (I -14,23, TP -0,88)
  -> fallback single-pass --tp -1,5 LULUS (I -14,63, TP -1,20) ->
  "OK: final.mp4 (fallback single-pass --tp -1.5...)" — perbaikan
  terbukti di jalur produksi clipkit, percobaan pertama, tanpa retry
  --tp. clipkit selesai: status=ok, QA PASS_WITH_WARNINGS (38,1 dtk).
  final.mp4 1080x1920 H.264 + AAC, 10,40 dtk, 60 fps, 10,3 MB. Paket
  upload lengkap. QA: 18 PASS, 1 WARN, 0 FAIL, 1 SKIP; auto_score
  18,5/19. Loudness −15,0 LUFS (ebur128; verifikasi loudnorm −14,63)
  ✓, TP −1,2 dBTP ✓. caption_ass PASS (8 Dialogue, tepi bawah
  estimasi y1248 = tepat di batas cross-post); caption_pixels PASS
  (tepi bawah glyph terukur y1232 ≤ y1248, 1 baris terukur, kontras
  7,12). WARN pacing: 1 shot, 0,0 cut/menit, shot terpanjang 10,4 dtk
  (LONG_STATIC_SHOT + SPARSE_VISUAL_CHANGE — wajar untuk gameplay
  statis). SKIP compliance (tanpa --campaign). av-sync: selisih
  0,0207 dtk (toleransi 0,037) — OK.
- Judul usulan: "[TEST v3] Speed GTA 6 — Stream + Facecam (clipkit v3)"
- Deskripsi usulan: "Klip uji pipeline clip-agent-skills v3.0.0
  (PRIVATE, bukan konten channel). Sumber: IShowSpeed, GTA 6 stream.
  Momen 13,0-24,7 'Oh my God.' — layout v3-split."

#### Defect 4 — loudnorm two-pass DIVERGEN pada input keras [teruji — ditemukan + diperbaiki di Fase 3]
- **Masalah:** input `rendered.mp4` B1 sudah keras (I=-16,14 LUFS,
  TP=-0,17 dBTP). Two-pass (measured_* + offset + linear) DIVERGEN —
  TP terukur NAIK saat --tp diturunkan (4x retry clipkit gagal semua):
  --tp -1,5 -> TP -0,88; -2,5 -> -0,82; -3,5 -> +0,63; -4,5 -> +0,79
  (meleset 5,3 dB). Two-pass tanpa linear (dynamic) juga gagal
  (I=-13,59, TP=+0,70). Bukti file: `loudnorm-diag.mp4` (two-pass
  gagal, TP +0,79), `loudnorm-dynamic.mp4` (TP +0,70),
  `loudnorm-singlepass.mp4` (I -14,63, TP -1,20; QA manual
  PASS_WITH_WARNINGS 17,5/18) + `qa-manual/loudnorm-singlepass_qa_report.*`.
- **Perbaikan (`loudnorm.sh`, keputusan parent):** bila verifikasi
  two-pass gagal, jalankan single-pass (tanpa measured/offset/linear)
  pada --tp yang diminta; bila itu juga gagal, coba sekali lagi
  dengan --tp 0,5 dB lebih rendah; bila keduanya gagal -> exit 1
  (clipkit tetap retry dengan --tp lebih rendah). Two-pass tetap
  default (masih [teruji] di input normal) — fallback HANYA bila
  verifikasi two-pass gagal. Selama perbaikan ditemukan: nama temp
  `${OUT}.singlepass.tmp` membuat ffmpeg gagal memilih muxer (tanpa
  ekstensi) — diganti `${OUT%.*}.singlepass.tmp.${OUT##*.}` +
  encode fallback dijaga `|| { ...; exit 1; }` (set -e akan
  mematikan script dengan kode samar bila tidak dijaga).
- **Bukti perbaikan (uji langsung, sebelum resume):** --tp -1,5 ->
  two-pass gagal (I -14,23, TP -0,88) -> fallback single-pass -1,5
  LULUS (I -14,63, TP -1,20), exit 0. Default --tp -1 -> two-pass
  gagal (I -14,07, TP -0,84) -> fallback -1 gagal (I -14,34,
  TP -0,82) -> fallback -1,5 LULUS (I -14,63, TP -1,20), exit 0.
  Input normal A1 -> two-pass lulus duluan (I -14,01, TP -2,36),
  tanpa fallback, exit 0 (tidak ada regresi). File uji:
  `test-fixed-tp15.mp4`, `test-fixed-tp10.mp4`,
  `test-sp-tp15.mp4`, `test-sp-tp10.mp4`.
- **Bukti end-to-end:** resume B1 (di atas) — fallback terpicu di
  clipkit, lolos percobaan pertama. B2 (di bawah) two-pass lulus
  duluan (I -13,75, TP -1,17) — fallback tidak terpicu, tidak ada
  regresi di jalur normal.
- **Catatan jujur:** single-pass TIDAK diganti sebagai default —
  hanya terbukti lebih andal pada input keras ini; two-pass tetap
  [teruji] pada input normal (e2e §6 + A1 + B2). Bila suatu hari
  single-pass terbukti lebih andal secara umum, ganti default saat
  itu (keputusan terpisah).

### (b-cadangan) Stream+facecam B2 — Windah COD (1080p60)
- **Hasil: OK** (00:22–00:31 UTC, 523,47 dtk): status=ok, QA
  PASS_WITH_WARNINGS. Momen 28,5–48,0 (19,5 dtk), layout v3-split,
  style gaming-hype, preset cross-post, Whisper small, id. Jalur:
  fetch, window 19,50 dtk, transcribe small 25 kata, deadair tanpa
  potongan, hook reorder=ya, transcribe-final 12 kata, punch,
  reframe facecam 20 sampel -> 295:186:44:815, caption 12 kata,
  render 1080x1920 19,52 dtk (107,3 dtk). **Loudnorm: two-pass
  LULUS duluan** (input I=-11,24, TP=-0,15 -> output I=-13,75,
  TP=-1,17) — tanpa fallback. Catatan: input B2 juga keras (TP
  -0,15) tapi two-pass konvergen di sini; divergensi B1
  spesifik-input, bukan semua input keras.
- final.mp4 1080x1920 H.264 + AAC, 19,60 dtk, 60 fps, 11,8 MB. Paket
  upload lengkap. QA: 18 PASS, 1 WARN, 0 FAIL, 1 SKIP; auto_score
  18,5/19. Loudness −13,7 LUFS (ebur128; verifikasi loudnorm −13,75)
  ✓, TP −1,2 dBTP ✓. caption_ass PASS (6 Dialogue, tepi bawah
  estimasi y1248 = tepat di batas cross-post); caption_pixels PASS
  (tepi bawah glyph terukur y1245 ≤ y1248, 2 baris terukur, kontras
  7,24). WARN pacing: 1 shot, 0,0 cut/menit, shot terpanjang 19,6 dtk
  (LONG_STATIC_SHOT + SPARSE_VISUAL_CHANGE — wajar untuk gameplay).
  SKIP compliance (tanpa --campaign). av-sync: selisih 0,0200 dtk
  (toleransi 0,037) — OK.
- **Peran:** cadangan B1. B1 sudah PASS setelah perbaikan loudnorm,
  jadi 3 klip Fase 3 = A1 + B1 + C2; B2 adalah klip ke-4 yang lolos
  (cadangan bila B1/C2 bermasalah saat review parent).
- Judul usulan: "[TEST v3] Windah COD — Stream + Facecam (clipkit v3)"
- Deskripsi usulan: "Klip uji pipeline clip-agent-skills v3.0.0
  (PRIVATE, bukan konten channel). Sumber: Windah Basudara, Call of
  Duty. Momen 28,5-48,0 — layout v3-split."

### (c) Musik C2 — Burn, 24 Bassoons (CC BY, non-vokal)
- **Percobaan 1 — GAGAL di [hook]** (00:34–00:37 UTC, 169,33 dtk):
  fetch, window 290,0–333,5 (43,48 dtk), transcribe small **2 kata**
  (79,2 dtk — Whisper small menghalusinasi 2 kata karakter Khmer
  "្្្្", bahasa terdeteksi "la", pada 42,06–43,46 dtk, yaitu di
  keheningan akhir), deadair memotong keheningan 41,913–43,498 dtk
  -> durasi 41,913 dtk (kata-kata halusinasi itu berada DI DALAM
  potongan). **GAGAL di [hook] — BUG (Defect 5, lihat bawah):**
  `hook_reorder.py` gagal (rc=2): "jendela hook 42.06-45.06 di luar
  durasi 41.91 dtk".
- **Resume (--skip-steps hook) — HASIL: OK** (00:39–00:43 UTC,
  252,41 dtk): hook dilewati (langkah yang BOLEH dilewati —
  SKIPPABLE di clipkit.py); transcribe-final **0 kata** dari
  deadair.mp4 (117,5 dtk); punch 0 kata penekanan (diterapkan,
  1,6 dtk, tanpa crash); reframe vertical-crop subjek terdeteksi
  (cx 1149) -> crop-x 844; caption clip.ass preset cross-post,
  0 kata (ASS hanya event Hook "Burn — 24 Bassoons" 0–3 dtk);
  render 1080x1920 41,92 dtk (60,9 dtk); loudnorm (lihat bawah);
  QA PASS_WITH_WARNINGS.
- final.mp4 1080x1920 H.264 + AAC, 42,00 dtk, 29,97 fps. Paket
  upload lengkap. QA: 15 PASS, 4 WARN, 0 FAIL, 1 SKIP; auto_score
  17/19. Loudness −15,0 LUFS (ebur128) ✓, TP −1,8 dBTP ✓.
  caption_ass PASS (1 Dialogue = event Hook; tepi bawah estimasi
  y0 — tidak ada caption rata bawah); caption_pixels WARN (hanya
  teks hook terdeteksi di piksel; caption rata bawah tidak
  terdeteksi — cek frame manual); caption_readability PASS (tinggi
  cap 49 px; kontras tidak terukur di piksel). freezedetect WARN
  (18 interval beku, terpanjang 0,77 dtk — shot konser statis).
  hook_auto WARN (3/4 sinyal: gerak TIDAK — beda luma 1,7 < ambang
  2,0; teks hook ya, onset audio ya). pacing WARN (1 shot,
  0,0 cut/menit, shot terpanjang 42,0 dtk). SKIP compliance (tanpa
  --campaign). av-sync: selisih 0,0120 dtk (toleransi 0,053) — OK.
- **Perilaku clipkit tanpa kata (temuan yang dicari fase3-plan):**
  transcribe-final 0 kata -> punch dilewati-efektif (0 kata) ->
  caption ASS hanya event Hook -> QA caption_ass PASS (1 Dialogue),
  caption_pixels WARN (bukan FAIL). Pipeline TIDAK crash pada konten
  non-vokal; QA lolos dengan peringatan yang wajar.
- **Loudnorm — fallback terbukti ke-2x di produksi:** input TENANG
  (I=-22,05 LUFS, TP=-6,47 dBTP — kebalikan B1 yang keras).
  Attempt 1 (--tp -1,5): two-pass gagal (I -14,31, TP -0,94) ->
  fallback single-pass -1,5 gagal (I -14,96, TP +0,14!) -> fallback
  -2,0 gagal (I -15,05, TP -0,41) -> exit 1. Attempt 2 (--tp -2,5):
  two-pass gagal (I -14,40, TP -0,77) -> **fallback single-pass
  -2,5 LULUS (I -15,15, TP -1,82)** -> exit 0. Catatan: two-pass
  C2 JUGA divergen ringan (-1,5 -> TP -0,94; -2,5 -> TP -0,77 —
  TP naik saat --tp turun, sama polanya dengan B1). Tanpa fallback,
  clipkit akan retry -3,5/-4,5 dengan two-pass yang kemungkinan
  tetap gagal. Single-pass TIDAK monoton terhadap --tp di input ini
  (-1,5 -> +0,14; -2,0 -> -0,41; -2,5 -> -1,82) — kombinasi
  two-pass + fallback + tangga --tp clipkit-lah yang andal, bukan
  satu metode saja. Bukti: `logs/loudnorm-attempt1.log` +
  `logs/loudnorm.log`.
- **Hook manual:** `find_moments.py` tidak bisa membuat hook tanpa
  transkrip — memberi placeholder ("Transkrip belum tersedia —
  tentukan hook dari kalimat pertama setelah transkripsi"). Hook
  momen 0 diisi manual judul karya ("Burn — 24 Bassoons") —
  keputusan editorial koordinator (musik non-vokal tidak punya
  kalimat hook). File asli disimpan (`moments-c2.orig.json`).
- Judul usulan: "[TEST v3] Burn — 24 Bassoons (momen non-vokal, clipkit v3)"
- Deskripsi usulan: "Klip uji pipeline clip-agent-skills v3.0.0
  (PRIVATE, bukan konten channel). Sumber: Burn — 24 Bassoons (CC BY).
  Momen 290,0-333,5 (finale) — layout vertical-crop, musik non-vokal."

#### Defect 5 — hook_reorder gagal pada konten non-vokal [teruji — ditemukan di Fase 3, TIDAK diperbaiki (di luar scope)]
- **Masalah:** `hook_reorder.py` mengasumsikan ada ucapan. (1)
  `auto_hook_window` memakai kepadatan kata sebagai proxy hook —
  pada musik non-vokal, Whisper small menghalusinasi kata di
  keheningan (C2: 2 kata Khmer di 42,06–43,46 dtk); (2) clipkit
  memberi hook step `words.json` PRA-deadair tapi inputnya file
  PASCA-deadair — timestamp kata tidak sejajar bila deadair
  memotong timeline (C2: kata-kata itu terpotong, file tinggal
  41,91 dtk); (3) tidak ada validasi/clamp jendela ke durasi file
  — jendela 42,06–45,06 di luar durasi 41,91 dtk -> hard-fail
  rc=2. Bahkan tanpa potongan deadair pun gagal (45,06 > durasi
  window 43,48 dtk). Bila 0 kata, `auto_hook_window` kembalikan
  None -> "GAGAL: tidak ada kata di words.json" (rc=2).
- **Mitigasi (tanpa ubah kode):** resume `--skip-steps hook`
  (hook langkah SKIPPABLE). Caption Hook tetap ada (dari teks hook
  moments.json). Klip C2 lolos QA (17/19) tanpa langkah hook.
- **Usulan perbaikan (keputusan parent, BUKAN di scope Fase 3):**
  (a) clamp jendela hook ke durasi file di `hook_reorder.py`
  (geser mundur ke [durasi-3, durasi] bila meluber); (b) bila
  tidak ada kata yang bisa dipakai -> lewati reorder (tanpa
  reorder, lanjut dengan file apa adanya) alih-alih hard-fail;
  (c) jangka panjang: hook berbasis energi audio untuk konten
  non-vokal (bukan kepadatan kata). Perbaikan ini TIDAK
  dikerjakan koordinator Fase 3 — butuh keputusan parent karena
  di luar `loudnorm.sh` + docs.

### Temuan Fase 3 (di luar klip)
- **split-bagi-dua tidak tahan input <1080p** (A1 attempt 1, bug —
  lihat (a); `render_clip.sh`/`clipkit.py` TIDAK diubah, di luar
  scope; mitigasi upscale window 720p -> 1080p). Tetap terbuka
  sebagai perbaikan kode.
- **Hook non-vokal (Defect 5, lihat (c)):** `find_moments.py`
  tidak bisa membuat hook tanpa transkrip (placeholder — diisi
  manual judul karya untuk C2). `hook_reorder.py` hard-fail bila
  jendela hook di luar durasi / tidak ada kata — TIDAK diperbaiki
  di Fase 3 (di luar scope); mitigasi `--skip-steps hook`; usulan
  perbaikan dicatat di Defect 5 untuk keputusan parent.
- **Loudnorm fallback terbukti 2x di produksi (B1 + C2):** B1 input
  keras (I -16,14) + C2 input tenang (I -22,05) — keduanya two-pass
  divergen, keduanya lolos via fallback single-pass. Kombinasi
  two-pass + fallback + tangga --tp clipkit-lah yang andal.
- **Flake hwaccel/nvenc: 0x di Fase 3** (A1 attempt 2, B1 resume, B2,
  C2 — semua render libx264). Mitigasi `--resume` siap tapi tidak
  dibutuhkan.
- **Yang ditutup Fase 3:** D8 split-bagi-dua opsi 1 di klip podcast
  nyata (A1, 1080p — lihat (a)); ASS PlayRes eksplisit di klip nyata
  (caption PASS di A1/B1/B2/C2 — tepi bawah glyph terukur di bawah
  batas preset di semua klip). `sync_words.py` model `small` di audio
  TTS nyata: BUKAN oleh klip Fase 3 (klip memakai
  `transcribe_words.py` via clipkit; `sync_words.py` milik
  remotion-shorts) — ditutup oleh suite `test_remotion.py`
  (`test_sync_words_real_tts_small`, Piper + ElevenLabs, model small)
  — ketiganya PASSED di re-run akhir §9 (lihat §11).

## 11. Yang BELUM diuji / masih `[perlu-verifikasi]` (status akhir v3)

Daftar ini menggantikan §5 sebagai status akhir (item §5 yang sudah
tertutup dirujuk ke RESEARCH §6 / §§6–8 di atas).

- **BELUM dilakukan (rencana Fase 1, RESEARCH §7):**
  `references/platform-specs.md` + `references/policies.md` belum
  diperbarui dari RESEARCH §1 (header masih `last_verified:
  2026-12-03`, `expires: 2027-03-03`; tanpa kutipan Fernya / bitrate
  rekomendasi YouTube / label AI Mei 2026 / YPP 2027). Bukan blocker
  DoD, tapi PR v3 tidak lengkap terhadap rencananya sendiri — putuskan
  sebelum/sesudah merge.
- **Hook library ID (33 pola): `[menunggu-review-penutur-asli]`** —
  klaim "natural" tidak boleh ditulis `[teruji]` sampai Rams mereview
  (D12). Ditandai jujur di file + CHANGELOG.
- **Tetap terbuka dari AUDIT §11 / RESEARCH §6:** zoompan `d=1` di
  footage nyata (#1 — hanya tertutup via klip nyata Fase 3 bila dipakai;
  tidak dipakai di 3 klip Fase 3, jadi tetap terbuka); "review 24–48
  jam" Whop (#14 — butuh brief campaign berikutnya);
  `fadewhite`/`fadeblack` xfade (#15 — butuh uji ffmpeg); safe zone
  organik TikTok/Reels (#3-sebagian — butuh screenshot HP sendiri);
  bitrate/batas file organik TikTok/IG (#4-sebagian); syarat Slash
  200rb+ views/bulan (#7-sebagian — brief terkunci, tidak bisa
  diverifikasi dari halaman publik).
- **Alias SFX `hit`→`thump` di clipkit.py masih ada** (redundan pasca
  Defect 3 — kandidat bersih-bersih, §8).
- **Lingkungan tidak persisten:** lib sistem `libegl1` + `libgles2`
  (MediaPipe) via apt hilang bila VM diganti; opencv/pytest/
  scenedetect/mediapipe/matplotlib user site ikut hilang bila VM
  diganti (instal ulang via `pip --break-system-packages` +
  PYTHONPATH — lihat RESEARCH §4.6 + §0).
- **Flake hwaccel/nvenc** (`Cannot load libcuda.so.1`): render kadang
  gagal lalu lolos via `--resume` — frekuensi di Fase 3: **0x**
  (semua render libx264; mitigasi `--resume` siap tapi tidak
  dibutuhkan, §10). Bukan blocker, tapi `render_clip.sh` belum
  dibuat tahan-flake.
- **Defect 5 — hook_reorder gagal pada konten non-vokal (§10 (c)):**
  TIDAK diperbaiki di Fase 3 (di luar scope); mitigasi
  `--skip-steps hook`. Usulan perbaikan (clamp jendela + fallback
  tanpa kata) menunggu keputusan parent.
- **Split-bagi-dua tidak tahan input <1080p (§10 (a)):** BUG
  (render_crop keluar frame di 720p); mitigasi upscale window.
  `render_clip.sh`/`clipkit.py` TIDAK diubah — tetap terbuka
  sebagai perbaikan kode.
- **Yang ditutup Fase 3:** D8 split-bagi-dua opsi 1 di klip podcast
  nyata (A1, 1080p — §10 (a)); ASS PlayRes eksplisit di klip nyata
  (caption PASS di A1/B1/B2/C2 — tepi bawah glyph terukur di bawah
  batas preset di semua klip). `sync_words.py` model `small` di
  audio TTS nyata: BUKAN oleh klip Fase 3 (klip memakai
  `transcribe_words.py` via clipkit; `sync_words.py` milik
  remotion-shorts) — ditutup oleh suite `test_remotion.py`
  (`test_sync_words_real_tts_small`, Piper + ElevenLabs, model
  small, + `test_sync_words_elevenlabs_matches_production_words`):
  ketiganya PASSED di re-run akhir §9.
