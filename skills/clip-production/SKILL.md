---
name: clip-production
description: "Produksi klip vertikal 1080x1920 siap posting (Shorts/Reels/TikTok) dari satu momen video YouTube: download sumber, pilih window, transkripsi word-level, auto-reframe layout, caption ASS karaoke, render ffmpeg, QA gate, dan paket upload. Dipakai saat mengubah momen viral menjadi klip, merender ulang klip, atau memperbaiki download/transkripsi/subtitle yang bermasalah."
version: 2.5.0
last_verified: 2026-12-12
---

# Clip Production — Pipeline Render Klip Vertikal

> **Kejujuran dulu:** tidak ada teknik di skill ini yang menjamin FYP atau viral. Algoritma tidak dibuka ke publik. Skill ini memaksimalkan sinyal yang terukur (hook 1–3 detik, retention, completion, rewatch/loop, share, komentar) + menjaga kualitas teknis dan kepatuhan. Setiap saran growth di sini punya cara ukurnya di [`../fyp-strategy/SKILL.md`](../fyp-strategy/SKILL.md).
>
> **Aturan tertinggi:** kebijakan campaign dan platform SELALU menang atas taktik growth. Detail hak cipta/orisinalitas: lihat [`../../references/policies.md`](../../references/policies.md).
>
> **Larangan etika (berlaku untuk semua langkah):** tidak ada fake engagement/views; tidak ada judul/thumbnail menyesatkan; tidak ada repost video orang lain tanpa transformasi; tidak ada musik berhak cipta tanpa izin; tidak ada konten AI "slop" massal; tidak ada klaim palsu di formulir; tidak ada penyimpanan, penebakan, atau pengiriman ulang kode login/OTP — login selalu dilakukan pemilik akun sendiri.

## 1. Tujuan

Mengubah satu momen viral dari video/stream YouTube menjadi klip vertikal **1080x1920, 9:16, H.264 High, `yuv420p`, AAC, `-movflags +faststart`** siap posting — lewat pipeline berurutan yang bisa diulang agent tanpa menebak:

```text
download → pilih window → transkripsi word-level → auto-reframe
→ caption ASS → render → QA gate → paket upload
```

**Satu perintah menjalankan semua langkah di atas:** `scripts/clipkit.py`
(orkestrator, G1) — batch dari `moments.json`, resume per langkah,
log per langkah, nohup-safe. Cara pakai lengkap:
[`references/clipkit.md`](references/clipkit.md). Ringkasnya di §4
bawah ("Orkestrator clipkit"). Langkah manual di bawah tetap berlaku
bila satu langkah perlu dijalankan sendiri (debug / perbaikan).

Detail tiap langkah yang dulu ada di file ini pindah ke [`references/pipeline-detail.md`](references/pipeline-detail.md), [`references/hook-pacing-reframe.md`](references/hook-pacing-reframe.md), [`references/encoding.md`](references/encoding.md), dan [`references/upload-package.md`](references/upload-package.md) — file ini tetap ≤300 baris, detail tidak hilang.

## 2. Kapan dipakai

- Ada `moments.json` dari [`../youtube-clipping/SKILL.md`](../youtube-clipping/SKILL.md) (skema: `video_id`, `video_title`, `generated_at`, `moments[]` dengan `start`, `end`, `score`, `alasan`, `hook`, `layout`, `risiko_hak_cipta`) dan klip harus dirender.
- Render ulang klip yang crop/subtitle/timing-nya salah; download sumber gagal, transkripsi meleset, atau subtitle bergeser.
- Bukan untuk riset momen (pakai `youtube-clipping`), teknik editing lanjutan (pakai [`../editing-advanced/SKILL.md`](../editing-advanced/SKILL.md)), atau strategi distribusi (pakai `fyp-strategy`).

## 3. Input yang dibutuhkan

| `moments.json` | Satu momen terpilih (`start`, `end`, `hook`, `layout`). |
| URL sumber | URL video/stream YouTube (dari `moments.json` / riset). |
| Konfigurasi | Salin `config.example.yaml` ke `config.yaml` (jangan commit bila berisi data asli): akun, channel, path kerja, preset caption, jadwal. **Jangan tulis email, nama akun, atau path pribadi di teks skill atau di chat.** |
| Tool | `yt-dlp`, `ffmpeg` 8.x, Python 3.12 + `faster-whisper` + `opencv` 5.x. Versi terverifikasi: lihat `config.example.yaml`. |

**Durasi klip — aturan campaign/brief selalu menang. Bila campaign TIDAK
mencantumkan aturan durasi, target Shorts 11–25 detik + loop mulus**
`[perlu-verifikasi]` (data vendor korelasional: Returbe 48.804 Shorts —
median views 21–30 dtk 25,0 rb vs 31–45 dtk 10,4 rb; TrendReport 3,47 jt
video — <15 dtk +13%, 15–30 dtk +8%, 30–60 dtk −1% vs median kanal
sendiri; **31–90 dtk adalah zona mati**). Patuhi rentang durasi brief bila
ada (mis. Nada Doaku 30–60 dtk; Whop min 8 detik) dan maksimum platform
(Shorts 3 menit; TikTok/Reels — lihat
[`../../references/platform-specs.md`](../../references/platform-specs.md)
§1). Default lama 40–47 dtk `[dari-repo]` untuk stream/challenge TIDAK LAGI
dipakai untuk Shorts — hanya bila brief/campaign menuntut busur lebih
panjang. Potong sependek mungkin tanpa merusak busur cerita (hook → isi →
payoff); akhiri klip supaya menyambung ke awal (loop, Langkah 6).

## 4. Langkah

### Langkah 1 — Download sumber `[dari-repo]`

Jalankan `scripts/fetch_source.sh` (yt-dlp + fallback terdokumentasi). Aturan dasar: **ffmpeg TIDAK BISA langsung buka URL Google Video** — selalu download dulu dengan yt-dlp; paksa H.264 DASH (`-f "bestvideo[height<=1080][vcodec^=avc1]+bestaudio"`); **JANGAN** `--concurrent-fragments` (me-reset `.part` ke 0). Detail lengkap + perangkap download: [`references/pipeline-detail.md`](references/pipeline-detail.md) §1.

### Langkah 2 — Pilih window (cold open + reorder hook + dead air)

1. Ambil `start`/`end` dari `moments.json`, tambah **pre-roll 10 detik** ke `start` saat download section, lalu verifikasi start sebenarnya via transkripsi sebelum render.
2. **Cold open:** mulai klip dari momen paling kuat, BUKAN dari intro. Bila hook terkuat ada di tengah, jalankan `scripts/hook_reorder.py` — pindahkan hook ke detik 0–3, sisipkan teks hook di posisi atas dalam safe zone. Detail + bukti uji: [`references/hook-pacing-reframe.md`](references/hook-pacing-reframe.md) §1.
3. **Hapus dead air otomatis:** jalankan `scripts/remove_deadair.py` — potong jeda diam + filler ("eee", "anu", "um") dengan crossfade audio ≥10 ms; jeda dramatis dipertahankan (flag dari skor momen). Syarat lulus: A/V sync ≤1 frame setelah potong. Detail: [`references/hook-pacing-reframe.md`](references/hook-pacing-reframe.md) §2.
4. Window harus memuat busur lengkap (hook → isi → penutup) dan berakhir di payoff/punchline — hindari outro panjang dan "terima kasih sudah menonton".

**Struktur komentar/cerita (Shorts — FAKTA RESMI, aturan distribusi 1 Okt 2026):**
klip harus punya suaramu sendiri — bukan sekadar narasi deskriptif atas klip
pinjaman (narasi yang hanya menjelaskan aksi di layar TIDAK dihitung sebagai
nilai tambah). Buka dengan **klaim/pertanyaanmu** (5–10 dtk suara sendiri:
berargumen, menjelaskan, atau menentang — bukan mendeskripsikan), pakai momen
pinjaman sebagai **bukti**, tutup dengan **kesimpulanmu**. **Tes Pacing House:**
bila klip pinjaman dihapus dan tidak ada yang tersisa darimu, itu re-upload
berlapis — jangan posting. Gabung ≥2 lapis orisinalitas (voiceover reaktif/
penjelas + caption yang menambah sudut pandang + struktur yang diubah).
**Momen harus self-contained** atau tambah **framing 1 detik** (teks on-screen
+ suara) yang memberi konteks yang hilang sebelum klip berjalan — bila
`moments.json` menandai kandidat `butuh-framing-1dtk`, framing ini WAJIB.
Detail + sumber: [`../../docs/RESEARCH-SHORTS-VIEWS-2026-12.md`](../../docs/RESEARCH-SHORTS-VIEWS-2026-12.md)
§1.1 dan §4; aturan lengkap: [`../../references/policies.md`](../../references/policies.md) §1.

### Langkah 3 — Transkripsi word-level (acuan timing)

Jalankan `scripts/transcribe_words.py` (faster-whisper, `word_timestamps=True`, resample 16 kHz, input numpy via `wave`). Model `"small"` = subtitle akurat — **timing-nya yang jadi acuan**; `"base"` = cari momen saja (timing `base` bisa meleset ~4,5 detik `[dari-repo]`). **PyAV rusak — jangan pakai jalur PyAV** `[dari-repo]`: beri faster-whisper numpy array yang di-decode via modul `wave`, bukan path file. Detail + perintah ekstrak audio: [`references/pipeline-detail.md`](references/pipeline-detail.md) §3.

### Langkah 4 — Auto-reframe (layout)

Pilih layout dari `moments.json` (`layout`), lalu jalankan `scripts/reframe.py` (deteksi wajah YuNet + tracking pembicara aktif + smoothing EMA + batas kecepatan pan) atau ikuti template manual di [`layouts.md`](layouts.md):

| Layout | Pakai saat |
|---|---|
| `v3-split` | Stream ber-facecam (gameplay atas + facecam bawah). |
| `vertical-crop` | Video produksi tanpa facecam; crop mengikuti subjek. |
| `split-bagi-dua` | **[draft — perlu uji klip podcast nyata]** Podcast/talking-head: dua panel 1080x960 atas+bawah. |
| `blur-bg` | Konten 16:9 (fit penuh + background blur). |
| `pip` | Gameplay penuh + facecam kecil di sudut. |

- **Posisi facecam BERBEDA tiap video — selalu cek frame dulu** `[dari-repo]`. Jangan pakai satu nilai `crop`/`x` untuk semua klip.
- **YuNet di cv2 5.1.0:** confidence ada di **elemen TERAKHIR** baris hasil (indeks 14), bukan `f[4]` `[teruji]` — lihat [`references/hook-pacing-reframe.md`](references/hook-pacing-reframe.md) §4.
- Status uji `split-bagi-dua` di klip podcast nyata: lihat [`references/hook-pacing-reframe.md`](references/hook-pacing-reframe.md) §4 — label `[draft]` hanya dihapus atas persetujuan reviewer.

### Langkah 5 — Caption ASS (karaoke word-highlight)

Jalankan `scripts/make_ass.py` (baca `moments.json` + hasil transkripsi → ASS karaoke, chunk maks 4 kata DAN lebar render maks 760 px — chunking lebar piksel, bukan jumlah kata: kata panjang bisa membuat 4 kata melewati rail TikTok x940; satu kata yang sendirian melewati batas tidak bisa dipecah). Satu sumber kebenaran: [`../../references/caption-preset.md`](../../references/caption-preset.md) (PlayResX=1080 + PlayResY=1920 eksplisit sehingga FontSize = piksel nyata; dua preset: Shorts-only tepi bawah y1500–1560, cross-post tepi bawah ≤1248).

- **Preset default = `cross-post`** (paling aman lintas platform; disamakan dengan default `qa_check.py` — temuan Fase 0 §1.1.2). Flag `--platform {shorts,tiktok,reels,auto}` (default `auto`) memilih preset otomatis: `shorts` → `shorts-only`, `tiktok`/`reels` → `cross-post`. `--preset` eksplisit tetap menang atas `--platform`.
- Font: Montserrat ExtraBold, ALL CAPS, putih + outline hitam tebal, lisensi SIL OFL (aman untuk monetisasi) `[dari-repo]`. Montserrat adalah font caption paling umum di ekspor Submagic (34,8% video Okt–Nov 2026; 61% pada sampel ~2 jt video Apr 2025) `[teruji]`.
- Karaoke: ganti warna kata aktif saja; pop halus `\fscx112` pada kata aktif teruji tanpa `\t` (tag `\t` DILARANG — sticky). Katalog gaya subtitle ala CapCut yang dipetakan ke libass: [`references/subtitle-styles.md`](references/subtitle-styles.md).
- **Seeking & subtitle — SATU prosedur teruji** `[dari-repo]`: jangan pakai output seeking (`-ss` setelah `-i`) saat render dengan filter `subtitles`/`ass`. Pre-trim sumber ke file bersih dulu, lalu render dari file itu **TANPA seeking**, dengan ASS berbasis waktu 0. Detail: [`references/pipeline-detail.md`](references/pipeline-detail.md) §5.

### Langkah 6 — Render + pacing + loop ending

Jalankan `scripts/render_clip.sh` (parameterized: input, layout, preset caption, output). Aturan keandalan `[dari-repo]`: jalankan render ffmpeg **DETACHED (`nohup`)**; optimasi v3: preset `fast` + blur di resolusi seperempat lalu scale up; **JANGAN `pkill -f <pattern>`** bila pattern-nya ada di command line sendiri.

- **Pacing otomatis:** jalankan `scripts/auto_punch.py` sebelum render final — zoom punch-in / pattern interrupt pada kata penekanan, maks 1 gaya transisi per ±5 detik, HANYA resep teruji (`drawbox` flash/dip, speed ramp `atrim`, shake via segmentasi). Detail: [`references/hook-pacing-reframe.md`](references/hook-pacing-reframe.md) §3.
- **Encoding profesional:** lihat [`references/encoding.md`](references/encoding.md) — target YouTube resmi: 1080p SDR **8 Mbps @24–30 fps / 12 Mbps @48–60 fps**, AAC-LC 48 kHz **384 kbps**, `-movflags +faststart`, `yuv420p`, colorspace bt709 konsisten; hwaccel opsional dengan fallback libx264. `render_clip.sh --encoding bitrate` memakai target ini otomatis dari fps sumber.
- **Loop ending (dianjurkan untuk Shorts — target durasi 11–25 dtk, §3):** `scripts/loop_ending.py` — akhir menyambung ke awal (crossfade visual/audio singkat) atau kalimat penutup; ukur durasi + artefak sebelum dipakai. Varian loop: **kalimat penutup = kalimat pembuka** supaya video mengulang mulus (trik retensi Reels/Shorts — Reel referensi @dikawbo, Des 2026). Detail: [`references/hook-pacing-reframe.md`](references/hook-pacing-reframe.md) §5.
- Audio: normalisasi dua-pass ke **-14 LUFS, true peak ≤ -1 dBTP** dengan `scripts/loudnorm.sh` (target kerja praktik umum, BUKAN spek resmi TikTok/IG — lihat `platform-specs.md` §3). Teruji 4 Des 2026: -35,76 LUFS → -14,03 LUFS, true peak -9,52 dBTP.
- Transisi (zoom punch-in, whip pan, flash, speed ramp, dsb.): [`transitions.md`](transitions.md). Semua resep berlabel status; yang berlabel `[teruji]` sudah diukur di input sintetis.

### Langkah 7 — QA gate (jangan lewati)

Jalankan [`../clip-qa-gate/SKILL.md`](../clip-qa-gate/SKILL.md) (`qa_check.py` + contact sheet). Minimal manual, sebelum upload — cek awal klip (hook terlihat, subtitle benar), tengah klip (performer/subjek terlihat, tidak terpotong, tidak ada frame kosong/hitam), akhir klip (penutup terlihat, subtitle terakhir benar), momen penting lain (punchline, reaksi), dan frame di tiap transisi (sebelum, tengah, sesudah — tidak ada frame hitam/pecah/teks terpotong).

**Jangan upload klip yang belum dicek frame-nya** `[dari-repo]`. Kalau ada frame gagal, perbaiki crop/window lalu render ulang. Skor QA di bawah ambang → kembali ke edit, bukan upload.

### Langkah 8 — Paket upload

Jalankan `scripts/upload_package.py` — hasilkan `upload_package/` berisi video final, cover (frame terbaik: dipilih otomatis dari frame ekspresi/aksi puncak, bukan frame datar), `metadata.json` per platform (judul, caption, hashtag), dan checklist. Detail skema + aturan judul/caption: [`references/upload-package.md`](references/upload-package.md).

**YouTube (YouTube Studio, via browser)** `[dari-repo]`: **Studio HARUS GANTI AKUN dulu ke channel target** — Studio sering terbuka di channel yang salah. Verifikasi nama + ID channel sebelum mengunggah. Tugas upload browser butuh video lewat **field `files`** — path di teks saja memicu pertanyaan file-ID. Lampirkan file di awal. Isi judul, deskripsi, hashtag, playlist, kategori, bahasa sesuai instruksi per klip. Verifikasi di halaman publik Shorts setelah terbit (video muter normal, judul + deskripsi + hashtag tampil).

**Instagram Reels (web IG)** `[dari-repo]`: scheduling Reels **berhasil di web IG** ("Jadwalkan konten"). Verifikasi di halaman konten terjadwal IG. **Matikan "Share to Facebook" per Reel.** Cover = frame hasil ekstrak atau via slider cover.

**Jadwal default operasional: 2x/hari (07:00 + 19:00 WIB) per channel** `[dari-repo]`; jam lain adalah variabel eksperimen (uji dengan sampel minimum, jangan ganti berdasarkan satu klip).

**Versi A/B hook (bila diminta):** buat **3 varian teks hook** per klip (A = hook literal dari momen, B = hook pertanyaan, C = hook kontras/angka) — render 1 video yang sama dengan 3 teks hook berbeda di detik 0–3 (ganti ASS detik 0–3 saja, jangan render 3 video penuh), lalu uji sebagai eksperimen variabel tunggal di `fyp-strategy`.

### Orkestrator clipkit (satu perintah — G1)

`scripts/clipkit.py` merangkai Langkah 1–8 + auto-punch + loop (opsional)
dalam satu perintah, tanpa duplikasi logika (memanggil script yang sudah
ada; `build_package()` diimpor dari `upload_package.py`):

```bash
./skills/clip-production/scripts/clipkit.py \
  --moments moments.json --url https://www.youtube.com/watch?v=XXXX \
  --out-dir work/klip-01 --style gaming-hype --platform auto
./skills/clip-production/scripts/clipkit.py \
  --moments moments.json --source file-lokal.mp4 --all --resume
```

- **Batch:** `--all` memproses semua momen berurutan (concurrency 1 —
  RAM ketat); `--moment-index N` satu momen.
- **Resume:** `--resume` melewati langkah yang output-nya sudah ada +
  valid (video: ffprobe durasi > 0; JSON: bisa di-parse); status di
  `<clip-dir>/state.json`. Tanpa `--resume`, semua langkah diulang.
- **Log:** `logs/<langkah>.log` per langkah + `clipkit.log` + ringkasan
  `<out-dir>/run_summary.json` (status, verdict QA, **waktu render**,
  selisih A/V). Aman `nohup` (tanpa input interaktif).
- **Style/platform:** `--style <nama>` (5 preset editing-advanced:
  podcast-clean, gaming-hype, fakta-listicle, musik-perform,
  storytelling — memilih layout default + preset caption);
  `--platform {shorts,tiktok,reels,auto}` memilih preset caption
  otomatis (D6; `--preset` eksplisit menang). Konfigurasi dari
  `config.yaml` (skema: `config.schema.yaml` — config tidak valid =
  error jelas menyebut field + nilai salah + yang diharapkan).
- **Dua hal yang sengaja berbeda dari urutan teks:** (1) transkripsi
  diulang bila dead-air/hook mengubah timeline — punch + caption selalu
  memakai kata yang sejajar timeline akhir; (2) reframe hanya menghitung
  parameter (tracking YuNet) — `render_clip.sh` yang menerapkan layout
  SEKALI (dua render layout = layout ganda). Detail + troubleshooting:
  [`references/clipkit.md`](references/clipkit.md).

## 4b. clipcore (Rust core — prefer this, thin guide)

Deterministic steps live in one binary, `clipcore` (source: `core/`
in this repo; build/install: `core/README.md`). Short PASS/FAIL
output, exit 0 pass / 1 fail / 2 usage error. Use it instead of
writing throwaway scripts:

| When | Run |
|---|---|
| Word timing ready, need karaoke ASS | `clipcore ass timing.json out.ass --style 1` (styles 1-5 = subtitle-styles catalog; `--margin-v 672` cross-post, `--pop` optional) |
| After loudnorm render | `clipcore loudness clip.mp4` (PASS = -14 LUFS ±0.3, TP ≤ -1.0) |
| Before upload | `clipcore qa clip.mp4 --min-duration <campaign minimum>` |
| Before upload/submit | `clipcore preflight meta.json` (title, required hashtags, verbatim lines, duration, views threshold + 80% early-submit) |
| Source looks soft/blocky | `clipcore enhance in.mp4 out.mp4 --preset a\|b\|c` (a = clean HD default; burn ASS after this) |

Rules the binary already enforces — do not re-derive them: no `\t`
tag, exactly one active-colored word per ASS event, MarginV 360/672
presets, campaign minimum duration wins, required hashtags per
campaign. On FAIL, fix the `[X]` items and rerun; on exit 2, read the
one-line error. Add `--json` when another script consumes the result.

**Fallback if the binary is missing:** follow the manual steps in §4
and the references (caption-preset, subtitle-styles,
video-enhancement, campaign rules) exactly as before — clipcore is
an accelerator, never a requirement. Build it with
`cargo build --release` in `core/` when a Rust toolchain is present.

## 5. Output & kriteria lulus

| Video final | 1080x1920, 9:16, H.264 + AAC, `-movflags +faststart`; durasi = window momen (ikut durasi brief campaign; bila campaign tidak mencantumkan durasi, target Shorts 11–25 dtk + loop mulus `[perlu-verifikasi]` — data vendor, zona mati 31–90 dtk; patuhi maks platform); fps = fps sumber (jangan paksa 30 bila sumber 60 + gerakan cepat). Hook: momen terkuat di detik 0–3; teks hook terbaca tanpa suara, di dalam safe zone. Struktur komentar/cerita ada (klaim → klip sebagai bukti → kesimpulan); momen self-contained atau framing 1 dtk terpasang. |
| Audio | -14 LUFS integrated, true peak ≤ -1 dBTP (ukur `ebur128`); dialog jelas di atas SFX/musik; tanpa clipping. |
| Caption | ASS PlayRes 1080x1920; tepi bawah sesuai preset (Shorts-only y1500–1560 / cross-post ≤1248); maks 2 baris, maks 4 kata/chunk, lebar render maks 760 px (xmax ≤ x920 < rail TikTok x940); terbaca tanpa suara; tidak ketutup UI. |
| QA | `qa_check.py` PASS + contact sheet diperiksa; frame kunci lolos (§4 Langkah 7). |
| Paket upload | Video + judul + deskripsi + hashtag + playlist + cover + jadwal tercatat; terverifikasi di halaman publik setelah terbit. |
| Pacing | Dead air/filler terpotong, A/V sync ≤1 frame; punch-in ≤1 gaya transisi per ±5 dtk; loop ending tanpa artefak bila dipakai. |

## 6. Perangkap (Gejala → Penyebab → Perbaikan)

Tabel lengkap (a)–(j) — termasuk download section +10 dtk, PyAV, Whisper `base` meleset, subtitle bergeser, quirk libass — ada di [`references/perangkap.md`](references/perangkap.md). Tiga yang paling sering mematikan render, hafalkan:

| # | Gejala | Perbaikan |
|---|---|---|
| (e) | Subtitle **bergeser** setelah render | Pre-trim sumber ke file bersih, render **tanpa seeking** (ASS berbasis waktu 0). |
| (h) | Transkripsi gagal `PyAV` / `av.open()` | Decode via `wave` → numpy array (Langkah 3). |
| (j) | Subtitle raksasa / nyaris tak terlihat | Pakai preset ASS PlayRes eksplisit; JANGAN "perbaiki" FontSize=13 lama menjadi 40 di file lama. |

## 7. Referensi

- [`layouts.md`](layouts.md) — layout (v3 split, vertical crop, split-bagi-dua, blur-bg, pip, layout switching untuk talking-head statis) + decision tree. · [`transitions.md`](transitions.md) — katalog transisi + SFX kit + resep ffmpeg teruji.
- [`references/subtitle-styles.md`](references/subtitle-styles.md) — katalog 5 gaya subtitle ala CapCut di libass (kuning klasik, Anton event, hook ALL CAPS, chunk musik, beauty outline) + larangan `\t`/emoji. · [`references/video-enhancement.md`](references/video-enhancement.md) — preset penjernih ffmpeg per kondisi sumber (cas/hqdn3d/deband/deblock), encoding upload CRF, AI upscaler tidak feasible di CPU. · [`references/thumbnail.md`](references/thumbnail.md) — thumbnail Shorts pengaruhnya kecil (feed autoplay tidak menampilkannya): frame 1 dobel fungsi + pilih frame terbaik saat upload, jangan desain custom per klip.
- [`references/pipeline-detail.md`](references/pipeline-detail.md) — detail Langkah 1/3/5/6 (download, transkripsi, seeking, render). · [`references/clipkit.md`](references/clipkit.md) — orkestrator satu perintah (batch, resume, log, troubleshooting). · [`references/hook-pacing-reframe.md`](references/hook-pacing-reframe.md) — hook reorder, dead air, auto-punch, reframe, loop ending. · [`references/encoding.md`](references/encoding.md) — preset encoding profesional (bitrate resmi YouTube + AAC 384 kbps). · [`references/upload-package.md`](references/upload-package.md) — skema paket upload + cover + checklist. · [`references/perangkap.md`](references/perangkap.md) — tabel perangkap lapangan (a)–(j).
- [`../../references/caption-preset.md`](../../references/caption-preset.md) — satu sumber kebenaran preset subtitle ASS. · [`../../references/platform-specs.md`](../../references/platform-specs.md) — durasi maks, safe zone, loudness (sumber + tanggal verifikasi). · [`../../references/policies.md`](../../references/policies.md) — hak cipta, orisinalitas, etika. · [`../../config.example.yaml`](../../config.example.yaml) — akun, channel, path, preset caption, jadwal (placeholder generik).
- [`../youtube-clipping/SKILL.md`](../youtube-clipping/SKILL.md) — riset momen → `moments.json`. · [`../editing-advanced/SKILL.md`](../editing-advanced/SKILL.md) — teknik editing visual lanjutan.
- [`../fyp-strategy/SKILL.md`](../fyp-strategy/SKILL.md) — hook library, retention, metadata + desain eksperimen. · [`../clip-qa-gate/SKILL.md`](../clip-qa-gate/SKILL.md) — gerbang QA otomatis sebelum upload. · [`../whop-clip-ship/SKILL.md`](../whop-clip-ship/SKILL.md) — aturan campaign Whop (menang atas taktik growth).
