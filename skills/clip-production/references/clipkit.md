# clipkit — Orkestrator Satu Perintah

> `scripts/clipkit.py` (v3.0.0, G1) merangkai seluruh pipeline
> clip-production menjadi satu perintah: dari URL/`moments.json` menjadi
> klip final + paket upload, tanpa intervensi manual. `last_verified:
> 2026-12-04` (1 klip end-to-end B1 + batch 2 momen A3 — lihat
> `tests/test_clipkit.py`).
>
> Aturan tertinggi: kebijakan campaign dan platform menang atas taktik
> growth (lihat `../../references/policies.md`). Tidak ada teknik di sini
> yang menjamin FYP/viral.

## 1. Perintah

```bash
# Satu klip dari URL + moments.json (mode normal)
./skills/clip-production/scripts/clipkit.py \
  --moments moments.json --url https://www.youtube.com/watch?v=XXXX \
  --out-dir work/klip-01 --style gaming-hype --platform auto

# Satu klip dari file lokal (uji / fixture — tanpa download)
./skills/clip-production/scripts/clipkit.py \
  --moments moments.json --source tests/fixtures/downloads/a3-robyn-grant-whiskers.webm \
  --out-dir work/a3-00 --style podcast-clean

# Batch: semua momen di moments.json, berurutan (concurrency 1)
./skills/clip-production/scripts/clipkit.py \
  --moments moments.json --url https://www.youtube.com/watch?v=XXXX \
  --out-dir work/batch-01 --all --style gaming-hype

# moments.json dibuat dulu otomatis dari URL (find_moments.py)
./skills/clip-production/scripts/clipkit.py \
  --find-moments --url https://www.youtube.com/watch?v=XXXX \
  --out-dir work/auto-01 --all

# Jalan detached (render lama) — tidak ada input interaktif
nohup ./skills/clip-production/scripts/clipkit.py \
  --moments moments.json --url https://www.youtube.com/watch?v=XXXX \
  --out-dir work/klip-01 --all > work/klip-01/run.log 2>&1 &
```

Satu perintah = satu proses; jangan jalankan dua clipkit bersamaan
(RAM ketat — render + Whisper bersamaan bisa OOM; `pipeline.concurrency`
HARUS 1).

## 2. Langkah yang dijalankan (per klip)

```text
fetch -> window -> transcribe -> deadair -> hook -> punch
-> reframe -> caption -> render -> loop (opsional) -> loudnorm
-> qa -> package
```

| Langkah | Yang dilakukan (script yang dipakai — tidak diduplikasi) | Output |
|---|---|---|
| fetch | `fetch_source.sh` (URL) atau salin file (`--source`) | `source.mp4` |
| window | Pre-trim ke file bersih (input seeking, tanpa filter subtitle — perangkap (e)) | `window.mp4` |
| transcribe | `transcribe_words.py` (model `small` = acuan timing; PyAV rusak — jalur numpy via `wave`) | `words.json` |
| deadair | `remove_deadair.py` (potong jeda diam + filler, crossfade ≥10 ms; A/V sync ≤1 frame) | `deadair.mp4` + `deadair_report.json` |
| hook | `hook_reorder.py` (pindah hook ke 0–3 dtk bila mulai >3 dtk) | `hook.mp4` + `hook_plan.json` |
| punch | `auto_punch.py` (zoom punch-in pada kata penekanan) | `punch.mp4` + `punch_report.json` |
| reframe | Hitung parameter layout dari tracking YuNet (`reframe.py`: `sample_track`, `face_crop`, `cluster_speakers`) — **TIDAK me-render** | `reframe.json` (+ `reframe_track.json`) |
| caption | `make_ass.py` (ASS karaoke, preset dari `--platform`/D6) | `clip.ass` |
| render | `render_clip.sh` (layout + ASS + encoding, 1080x1920, TANPA seeking) | `rendered.mp4` |
| loop | `loop_ending.py` (hanya bila `--loop-mode` diisi) | `looped.mp4` |
| loudnorm | `loudnorm.sh` (dua-pass ke -14 LUFS, TP ≤ -1 dBTP; clipkit meneruskan `--tp` = batas − 0,5 dB karena encode AAC menaikkan TP ~0,3 dB — lihat `loudnorm.sh`) | `final.mp4` |
| qa | `qa_check.py` (verdict PASS/PASS_WITH_WARNINGS = lolos) | `qa/final_qa_report.{json,md,txt}` + contact sheet |
| package | `build_package()` dari `upload_package.py` (diimpor, bukan subprocess) | `upload_package/<clip-id>/` |

**Dua keputusan desain (baca sebelum mengubah urutan):**

1. **Transkripsi diulang bila timeline berubah.** Dead-air dan hook
   reorder menggeser waktu; kata dari transkripsi pertama jadi tidak
   sejajar. Bila keduanya tidak mengubah timeline, transkripsi hanya
   sekali (`words.json`). Bila berubah, clipkit mentranskripsi ulang
   (`words_final.json`) dan punch + caption memakai kata yang sejajar
   timeline akhir. Tanpa kata (mis. musik tanpa vokal), caption dan
   punch dilewati — klip tetap jalan, QA tanpa `--ass`.
2. **Reframe tidak me-render.** `reframe.py` dan `render_clip.sh`
   sama-sama me-render video vertikal penuh; menjalankan keduanya berarti
   layout ganda. clipkit hanya menghitung parameter (face-crop / crop-x /
   top-bot crop) dan `render_clip.sh` yang menerapkan layout SEKALI.
   Bila model YuNet tidak ada atau tidak ada wajah terdeteksi, dipakai
   crop tengah + WARN (klip tetap jalan, bukan gagal).

## 3. Batch, resume, dry-run, log

```bash
# Batch 2 momen saja (indeks 0 dan 2) — jalankan dua kali, atau --all
./clipkit.py --moments moments.json --source src.mp4 --moment-index 0 --out-dir work/x
./clipkit.py --moments moments.json --source src.mp4 --moment-index 2 --out-dir work/x

# Resume: lewati langkah yang sudah selesai + output-nya valid
./clipkit.py --moments moments.json --source src.mp4 --out-dir work/x --resume
# (tanpa --resume, semua langkah dijalankan ulang)

# Dry-run: tampilkan rencana tanpa eksekusi
./clipkit.py --moments moments.json --source src.mp4 --out-dir work/x --dry-run
```

- **Resume** memakai `<clip-dir>/state.json` + validasi output (video:
  ffprobe durasi > 0; JSON: bisa di-parse; ASS: mengandung
  `[Script Info]`). Langkah yang gagal TIDAK ditandai selesai — perbaiki
  penyebabnya, lalu `--resume`.
- **Struktur output per klip** (`<out-dir>/<clip-id>/`):
  `source.mp4`, `window.mp4`, `words.json`, `deadair.mp4`,
  `hook.mp4`, `punch.mp4`, `clip.ass`, `rendered.mp4`, `final.mp4`,
  `qa/`, `upload_package/<clip-id>/`, `clipkit.log`, `logs/<langkah>.log`,
  `state.json`, `summary.json`, `moments_clip.json`.
- **Log:** tiap langkah menulis stdout/stderr ke `logs/<langkah>.log`;
  ringkasan tiap langkah ke `clipkit.log` + stdout. Ringkasan seluruh
  run: `<out-dir>/run_summary.json` (status, verdict QA, waktu render,
  selisih A/V per klip).
- **Waktu render tercatat** di `summary.json` (`render_seconds`) dan
  `run_summary.json` — kriteria lulus §5.2.
- **A/V sync diukur dari konten ter-decode, bukan durasi stream.**
  Durasi stream audio MP4 menghitung priming/padding AAC (~0,02–0,12
  dtk) — selisih durasi stream bisa 0,12 dtk padahal waveform sejajar
  persis (cross-correlation lag 0, teruji e2e B1). clipkit menghitung
  durasi audio dari jumlah sampel WAV hasil decode; `av_sync_ok` =
  selisih ≤ 1 frame + 0,02 dtk.

## 4. Style, platform, preset

```bash
--style podcast-clean    # preset gaya editing-advanced (5 nama, lihat styles/README.md)
--platform shorts        # shorts -> preset shorts-only; tiktok/reels/auto -> cross-post (D6)
--preset cross-post      # eksplisit, menang atas --platform dan --style
--layout vertical-crop   # paksa layout (menang atas momen/style/config)
--encoding bitrate       # target resmi YouTube (8 Mbps <=30fps / 12 Mbps >30fps)
--whisper-model tiny     # hanya untuk uji cepat (timing kurang akurat)
--campaign mumford       # cek kepatuhan campaign di QA
--loop-mode crossfade    # loop ending (none = tidak dipakai)
--skip-steps punch,loop  # lewati langkah opsional (hanya: deadair,hook,punch,reframe,loop)
```

`--style` memilih: layout default dari `content_type` preset
(podcast → `split-bagi-dua`, gaming → `v3-split`, fakta/musik/storytelling
→ `vertical-crop`) dan preset caption dari `caption.preset` preset
(kecuali `--preset`/`caption.preset` di config diisi — keduanya menang
atas style). Teknik + pacing + SFX preset dicatat di `summary.json`
(bukan diterapkan sebagai filter — lihat §6 batasan).

## 5. Konfigurasi

```bash
cp config.example.yaml config.yaml   # jangan commit bila berisi data asli
./clipkit.py --moments m.json --url URL --config config.yaml --out-dir work/x
```

Skema + arti tiap field: `config.schema.yaml`. Bila config tidak valid,
clipkit berhenti (exit 2) dengan pesan yang menyebut field + nilai salah
+ yang diharapkan, contoh:

```text
ERROR: config tidak valid:
  - pipeline.concurrency = 2 (diharapkan: 1 (render concurrency 1 — RAM ketat, ...))
  - pipeline.whisper_model = 'huge' (diharapkan: salah satu dari ['tiny', 'base', 'small', 'medium', 'large'])
  - find_moments.weights.heatmap = 2.0 (diharapkan: angka 0 s.d. 1)
  - encoding.crf = 99 (diharapkan: integer 0 s.d. 51)
```

Bobot `find_moments` W1 (belum dikalibrasi): heatmap 0.30, audio_energy
0.20, transcript 0.20, laugh_shout_burst 0.10, scene_change 0.10,
comments 0.10. Bila jumlah bobot bukan 1.0, `find_moments.py`
menormalisasi otomatis (clipkit memberi peringatan, bukan error).

## 6. Batasan yang diketahui (jujur)

- **Lebar chunk caption tidak dibatasi (cacat make_ass, bukan clipkit).**
  `make_ass.py` memotong chunk per jumlah kata (maks 4 kata / 42 karakter),
  bukan per lebar piksel — chunk lebar (mis. "study the evolution of",
  terukur x128–951) menabrak kolom tombol TikTok (x940) sehingga
  `qa_check` `ui_overlay` FAIL, walau tepi bawah caption lolos. Perbaikan
  (chunking berbasis lebar) milik `make_ass.py` — dilaporkan ke
  koordinator, tidak dikerjakan di sini. Window batch dipilih yang
  terukur lolos (lihat `tests/test_clipkit.py`).
- **Ukuran/font caption preset gaya belum diterapkan penuh.**
  `make_ass.py` v3 me-render FontSize=88 Montserrat ExtraBold tetap;
  `caption.size_px`/`font` dari preset gaya hanya divalidasi + dicatat,
  belum mengubah ASS. Yang diterapkan dari style: layout default +
  preset caption. (Perlu `make_ass.py` mendukung `--font-size` —
  di luar scope clipkit.)
- **Ukur piksel `qa_check` bisa false-FAIL `ui_overlay` di latar terang
  bertekstur (cacat qa_check, bukan clipkit).** `measure_caption_pixels`
  mencari glyph di pita ±60 px sekitar caption dan mengambil `x_range`
  dari SEMUA piksel terang-dekat-gelap di pita itu — bulu/pasir terang di
  pita ikut terhitung, walau teks asli berhenti di x~780 (terbukti
  frame window A3 220–230: `x_range` sampai x1026, teks sampai x~780).
  Perbaikan (batasi `x_range` ke baris glyph yang terdeteksi) milik
  `qa_check.py` — dilaporkan ke koordinator.
- **SFX preset gaya belum di-mix.** `sfx.transition`/`moment_map`/
  `ducking_db` dari preset hanya divalidasi (ada di SFX kit atau alias
  `hit`→`thump` — lihat catatan di `clipkit.py`); clipkit tidak
  menambahkan SFX ke audio. Audio live tidak diganti musik (aturan
  campaign).
- **Teknik visual preset (kinetic/pill/grow/dll.) belum diterapkan
  sebagai filter.** Yang diterapkan: layout + punch (auto_punch) +
  caption. Teknik lanjutan tetap manual via editing-advanced.
- **`split-bagi-dua` masih `[draft]`** sampai uji klip podcast nyata
  disetujui reviewer (lihat SKILL.md Langkah 4).
- **QA `moments_clip.json`:** clipkit menulis moments per-klip
  (start=0, end=durasi final) untuk `qa_check.py`, karena window sumber
  sudah berubah oleh dead-air/hook. `check_moments` dengan moments asli
  hanya memberi WARN bila window di luar durasi — bukan FAIL.
- **Tanpa GPU/hwaccel di VM ini** — semua render CPU-only (`libx264`).

## 7. Troubleshooting

| Gejala | Penyebab → perbaikan |
|---|---|
| `config tidak valid: ...` | Baca pesan error — field + nilai + yang diharapkan sudah disebut; perbaiki `config.yaml` (bandingkan `config.example.yaml`). |
| `fetch_source.sh gagal` | YouTube bot-check flaky — fetch punya fallback 3 percobaan; bila semua gagal, unduh manual lalu pakai `--source FILE`. Jangan pakai `--concurrent-fragments` (me-reset `.part`). |
| `transkripsi gagal` (log `transcribe`) | faster-whisper butuh `PYTHONPATH=$HOME/.local/lib/python3.12/site-packages`; model `small` sudah di cache (`~/.cache/huggingface`). Klip tetap jalan tanpa kata (caption dilewati). |
| `remove_deadair gagal` / A/V sync >1 frame | Lihat `logs/deadair.log` + `deadair_report.json` (`av_diff_sec`); jangan edit manual file antara lalu `--resume` tanpa menghapus `state.json` langkah itu. |
| `qa_check verdict=FAIL` | Baca `qa/final_qa_report.md` — tiap FAIL punya "Perbaiki:"; perbaiki penyebabnya (crop/window/loudness), lalu `--resume` (render ulang otomatis bila langkah render ditandai ulang — hapus `rendered.mp4` + entri `render` di `state.json` bila perlu render ulang). |
| `loudnorm.sh gagal` / `true peak terukur ... melebihi batas` | Audio sumber sudah panas (TP tinggi) — AAC menaikkan TP ~0,3 dB setelah loudnorm. clipkit v3.0.0 sudah meneruskan `--tp` = batas − 0,5 dB; bila masih gagal, turunkan `encoding.true_peak_db` di config (mis. -1.5) lalu `--resume`. |
| `reframe: tracking gagal (No module named 'cv2')` | clipkit dijalankan tanpa user-site di `sys.path` (proses lama sebelum perbaikan v3.0.0) — perbarui clipkit; fallback crop tengah tetap dipakai, bukan error fatal. |
| `reframe: fallback crop tengah` | Model YuNet tidak ada (`~/.cache/clip-agent-skills/face_detection_yunet_2023mar.onnx`, lisensi MIT) atau tidak ada wajah — unduh model atau beri layout yang tidak butuh wajah (`blur-bg`). Bukan error fatal. |
| `style ... sfx ... tidak dikenal` | Nama SFX di preset tidak ada di `sfx/assets.yaml` (kecuali alias `hit`→`thump`). Perbaiki preset gaya, bukan clipkit. |
| Render lambat / OOM | `free -m` sebelum render; jangan jalankan dua clipkit / render + Whisper bersamaan; potong window lebih pendek untuk uji (`--moment-index` + window pendek di `moments.json`). |
| `layout tidak dikenal: 'v3'` | Nilai layout moments.json disingkat — clipkit menormalisasi `v3`→`v3-split`, `vertical`→`vertical-crop`, `split`→`split-bagi-dua`, `blur`→`blur-bg`. Nilai lain harus nama penuh. |

## 8. Referensi

- `../SKILL.md` — pipeline + perangkap (a)–(j).
- `pipeline-detail.md` — detail download/transkripsi/seeking/render.
- `hook-pacing-reframe.md` — hook reorder, dead air, auto-punch, reframe.
- `encoding.md` — preset encoding profesional.
- `upload-package.md` — skema paket upload.
- `../../config.schema.yaml` — skema `config.yaml`.
- `../../../tests/test_clipkit.py` — uji unit + end-to-end.
