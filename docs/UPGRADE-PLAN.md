# UPGRADE-PLAN — clip-agent-skills v2.0.0 → v3.0.0 (Fase 0)

> **Status: FASE 0 SELESAI (4 Des 2026). Rencana ini adalah GERBANG.**
> Fase 1 (riset) dan Fase 2 (upgrade per skill) HANYA dimulai setelah pemilik
> repo menyetujui rencana ini + menjawab keputusan di §7.
> Branch: `upgrade/skills-v3` (dari main `d562b003`). Kerja di branch, commit
> kecil per skill, PR di akhir. **JANGAN push langsung ke `main`.**
>
> **Revisi D10 (4 Des 2026 01:31, perintah pemilik):** klip validasi Fase 3
> DIUPLOAD sebagai video PRIVATE ke channel ClipRush Clips (@ClipRushClips-f7y)
> supaya pemilik bisa menontonnya; koordinator hanya melaporkan path file +
> judul/deskripsi `[TEST v3] `, upload dilakukan pemilik via YouTube Studio.
> Lihat §7 D10.
>
> Label fakta: `[teruji]` = dijalankan/diukur; `[dari-repo]` = dibaca dari
> isi file v2.0.0; `[perlu-verifikasi]` = belum bisa dipastikan.
> Aturan tertinggi: kebijakan campaign & platform menang atas taktik growth
> (`references/policies.md`).

## 0. Baseline — 4 Des 2026 [teruji]

### 0.1 Repo & lint
- Main HEAD: `d562b003` (v2.0.0 + MIT License + YAML-fix). Sinkronisasi
  lokal↔main diverifikasi koordinator via **hash blob API GitHub** (79 blob,
  0 missing, 0 mismatch). Catatan: salinan lokal **tidak punya `.git`** —
  verifikasi memakai API, bukan `git status`; subagent Fase 0 yang
  melaporkan "tidak bisa diverifikasi" benar dari sudut mereka, tapi
  koordinator sudah menutupnya dengan metode ini. Pekerja Fase 2 memakai
  metode yang sama bila ragu.
- Lint: `python3 scripts/lint_skills.py` → **0 gagal, 2 peringatan**
  (clip-production 300 baris — tepat di batas; clip-performance-loop 294
  baris). Sesuai ekspektasi prompt §2.
- Frontmatter 8 skill (semua `last_verified: 2026-12-04`, YAML valid —
  sudah diperbaiki 4 Des 2026, commit `29a3966`): clip-production 2.0.0,
  editing-advanced 2.0.0, youtube-clipping 2.0.0, remotion-shorts 2.0.0
  (+`expires: 2027-03-04`), whop-clip-ship 2.0.0, fyp-strategy 1.0.0,
  clip-qa-gate 0.1.0, clip-performance-loop 0.1.0.
- Ukuran SKILL.md: clip-production 300, clip-performance-loop 294,
  youtube-clipping 277, whop-clip-ship 251, remotion-shorts 248,
  fyp-strategy 245, clip-qa-gate 228, editing-advanced 192. Total 2.035 baris.

### 0.2 Tool & environment [teruji]
| Tool | Hasil | Catatan |
|---|---|---|
| ffmpeg | **8.1.2** | Target prompt 8.x — terpenuhi |
| yt-dlp | **2026.11.23** | Standalone `~/workspace/tools/yt-dlp` — **BUKAN di PATH**; skrip harus pakai path absolut / config |
| Python | **3.12.3** | faster-whisper 1.2.1 hanya via `PYTHONPATH=$HOME/.local/lib/python3.12/site-packages` |
| Node | **v24.22.1** | Remotion 4.0.548 |
| PyYAML | 6.0.1 | Lint kini parse YAML ketat (pelajaran bug 4 Des 2026) |
| numpy / PIL | 1.26.4 / 10.2.0 | Ada |
| **opencv (cv2)** | **TIDAK ADA** | Dibutuhkan Fase 2 (reframe tracking, ukur piksel caption) → keputusan D3 |
| **pytest** | **TIDAK ADA** | Dibutuhkan Fase 2 (tests/) → keputusan D3 |
| **GPU / hwaccel** | **TIDAK ADA** | `nvidia-smi` tidak ada, `/dev/dri/` tidak ada. `ffmpeg -hwaccels` menampilkan vdpau/cuda/vaapi/qsv/drm/opencl — itu hanya compile-in, **tidak bisa dipakai** di VM ini. Semua render CPU-only |
| CPU / RAM | 4 core / 7,7 GB | **Sisa 624 MB saat baseline — ketat.** Render paralel harus dibatasi (v2: concurrency 1–2); jangan jalankan render + Whisper + QA bersamaan |

### 0.3 Yang sudah ada di v2 (fondasi — jangan dibangun ulang)
- Pipeline 8 langkah clip-production + 5 script teruji (fetch_source,
  transcribe_words, make_ass, render_clip, loudnorm) + preset caption ASS
  PlayRes 1080×1920 eksplisit [teruji].
- Heatmap yt-dlp [teruji] + rubrik 7 kriteria + skema moments.json.
- qa_check.py (14 cek versi prompt / 16 nama cek terhitung — lihat §1.4) +
  contact sheet + rubrik manual 0–5, ambang <18/30.
- analyze_metrics.py (CSV sintetis), campaign_calc.py + preflight.py +
  tracker kerangka + data campaign live 4 Des 2026.
- Template Remotion FactsShort [teruji] render penuh 573/573 frame.
- references/platform-specs.md + policies.md (expires 2027-03-03),
  config.example.yaml, lint_skills.py (0 gagal).
- **Konteks data live (dicatat, bukan diverifikasi ulang):** cek live
  4 Des 2026 00:10 — Mumford AKTIF sisa $9.649 (58 kreator), Ella AKTIF
  sisa $2.478 (30 kreator), Slash AKTIF sisa $765 (5 kreator, tetap
  kandidat); tanggal "31 Mei 2026" di brief **TIDAK BISA dipakai** sebagai
  deadline (halaman campaign tanpa deadline, budget terus terpakai).

## 1. Gap terverifikasi (G1–G13)

Verdik: **TERBUKA** = belum ada sama sekali; **TERTUTUP-SEBAGIAN** =
fondasi manual/deteksi/resep ada, otomatisasi/eksekusi/uji nyata belum ada;
**SUDAH TERTUTUP** = tidak ada di daftar ini (tidak satu pun gap v3 sudah
tertutup penuh di v2 — itu wajar, v3 memang dirancang sebagai kelanjutan).

| # | Gap | Verdik | Bukti ringkas [dari-repo] | Yang dibangun Fase 2 |
|---|---|---|---|---|
| G1 | Orkestrator + batch pipeline | **TERBUKA** | Tidak ada `clipkit.py`/Makefile/CLI (grep 0 hit di luar node_modules); pipeline hanya urutan teks di SKILL.md §4; moments.json uji e2e ditulis manual; config tanpa bagian pipeline | `scripts/clipkit.py` (atau CLI setara): fetch→window→transcribe→dead-air→reframe→hook reorder→caption→render→loudnorm→qa→paket upload; batch dari moments.json; resume; log per langkah; nohup-safe; baca config.yaml |
| G2 | Hook: reorder + skor + posisi teks | **TERTUTUP-SEBAGIAN** | Sisip teks hook otomatis ada sebagian [teruji] (`make_ass.py --hook-text`, event 0–3 dtk); reorder cold open hanya instruksi teks (SKILL.md:95-103); tidak ada `score_hook.py`; posisi teks hook masih `[perlu-verifikasi]` | `hook_reorder.py` + `score_hook.py`; uji posisi teks hook di klip nyata sampai label tertutup |
| G3 | Pacing: auto-zoom + hapus dead air/filler | **TERTUTUP-SEBAGIAN** | Deteksi dead air [teruji] (`silencedetect`, jeda 2–4 dtk tepat) tapi hanya deteksi; aturan pacing hanya teks; tidak ada `remove_deadair.py`/`auto_punch.py`/`pacing_report.py`; tidak ada daftar filler ("eee"/"anu"/"um") | `remove_deadair.py` (potong + crossfade audio ≥10 ms, pertahankan jeda dramatis via flag), `auto_punch.py`, `pacing_report.py`; uji A/V sync ≤1 frame |
| G4 | Reframe: speaker tracking + smoothing; split-bagi-dua | **TERTUTUP-SEBAGIAN** | Deteksi facecam YuNet [teruji] tapi hanya cuplikan kode di `layouts.md` (foto Lena, skor 0,909), bukan file skrip; tidak ada tracking pembicara aktif; smoothing hanya prosedur `[perlu-verifikasi]`; `split-bagi-dua` masih `[draft]` | `reframe.py` (deteksi wajah sebagai file + tracking pembicara aktif + smoothing EMA/batas pan); uji `split-bagi-dua` di 1 klip podcast nyata sampai reviewer setuju, baru hapus `[draft]` |
| G5 | Caption: penekanan kata kunci + varian niche + pilih preset otomatis | **TERBUKA** | Satu gaya saja (kedua preset identik kecuali MarginV — Montserrat ExtraBold 88, putih + outline hitam, ALL CAPS); tidak ada deteksi kata kunci / variasi warna-ukuran / emoji; tidak ada varian per niche; preset dipilih manual via flag | Mesin penekanan kata kunci; varian gaya caption per niche; pemilihan preset otomatis dari target platform |
| G6 | editing-advanced: katalog → library siap pakai | **TERBUKA** | 16 teknik (a)–(p) = dokumentasi `.md` saja, 0 file kode di skill ini; tidak ada komponen Remotion (0 blok tsx di file teknik); hanya 3 resep; SFX kit = sintesis ffmpeg inline, bukan kit; tidak ada `styles/*.yaml`; tidak ada `pacing_report.py` | Library komponen Remotion ber-props untuk (a)(b)(d)(e)(f)(j)(k)(l) + contoh render + uji visual; `styles/*.yaml` (podcast-clean, gaming-hype, fakta-listicle, musik-perform, storytelling); SFX kit rapi + metadata lisensi; `pacing_report.py`; ≥3 resep baru |
| G7 | youtube-clipping: multi-sinyal + moments.json otomatis + kalibrasi | **TERTUTUP-SEBAGIAN** | Heatmap [teruji] + rubrik 7 kriteria manual; sinyal tambahan hanya teks fallback (semua `[perlu-verifikasi]`); `youtube-clipping/` **tidak punya folder `scripts/` sama sekali**; bobot rubrik belum dikalibrasi (hanya mekanisme usulan di performance-loop) | `find_moments.py` multi-sinyal (heatmap + energi audio + tawa/teriakan + kepadatan kata/intonasi + scene change + komentar bertimestamp bila ada; bobot di config.yaml); prosedur kalibrasi dari performance-loop (tulis prosedur, JANGAN mengarang bobot) |
| G8 | fyp-strategy: hook library ID + scoring + seri | **TERBUKA** | Hook library hanya **11 pola** (target ≥30); niche podcast/edukasi/review/motivasi hilang; tidak ada `score_hook.py`; tidak ada riset tren/audio otomatis; tidak ada scoring judul/caption; tidak ada strategi seri/format berulang; loop ending hanya 1 baris | Perluas hook library ID ke ≥30 pola + 4 niche hilang (review penutur asli); `score_hook.py` (checklist + 3 varian A/B); prosedur riset tren/audio; scoring judul/caption; playbook seri + loop-ending teruji |
| G9 | clip-qa-gate: QA ukur piksel + hook/pacing + overlay UI | **TERBUKA** | Cek caption hanya **estimasi dari ASS**, bukan ukur piksel (docstring `check_ass` mengakuinya); tidak ada penilaian hook/pacing otomatis (docstring: "TIDAK menilai hook, retention, orisinalitas"); tidak ada simulasi overlay UI platform; contact sheet hanya 5 frame `hstack` | Ukur piksel caption sebenarnya (render frame → deteksi area teks); overlay mock UI TikTok/Reels/Shorts di contact sheet; cek hook heuristik (WARN saja); cek pacing via `pacing_report.py`; cek keterbacaan |
| G10 | clip-performance-loop: impor data + retention curve + umpan balik | **TERBUKA** | Input metrik masih **manual via CSV** (isi 1 baris saat posting + salin angka di 24 jam/48 jam/7 hari); tidak ada impor otomatis (YouTube Analytics/TikTok/IG); tidak ada retention curve → saran edit; tidak ada `winners.md` (grep 0 hit) — "pemenang" tidak mengalir balik | Skrip impor (Analytics API/CSV export, TikTok & IG export) → normalisasi ke `metrics-log.csv`; impor kurva retensi → tandai drop-off → saran edit per detik; perluas `analyze_metrics.py` (median/IQR, uji antar varian, outlier, laporan mingguan Markdown); tulis otomatis "pemenang" ke `winners.md` + usulan bobot rubrik |
| G11 | remotion-shorts: variasi format + TTS ID | **TERBUKA** | Hanya **1 komposisi** (`FactsShort`); tidak ada Quote/Ranking/Story/Reaction; TTS ID: hanya Piper yang teruji di audio nyata (sebagian); `sync_words.py` masih `[perlu-verifikasi]` di audio TTS nyata (baru model tiny; `words.json` di template adalah CONTOH, bukan timing nyata); musik bed memakai `sidechaincompress` yang terbukti lambat | ≥4 komposisi baru (`QuoteShort`, `RankingShort`, `StoryShort`, `ReactionOverlay`); perbandingan TTS ID + sampel audio + lisensi; uji `sync_words.py` di audio TTS nyata (model `small`, Piper + ElevenLabs); perbaiki ducking |
| G12 | whop-clip-ship: ROI + preflight lengkap + tracker multi-akun | **TERTUTUP-SEBAGIAN** | Kalkulator ambang + preflight parsial + tracker kerangka + data live 4 Des sudah ada; tapi: **tidak ada** skor ROI vs waktu (satu angka asumsi views, bukan rentang), preflight belum cek akun terhubung/duplikasi/file-nyata (input self-declared dari JSON), tracker belum multi-akun (tanpa kolom akun, hanya 1 baris contoh) | ROI = estimasi payout ÷ jam kerja + rentang pesimis/realistis/optimis dari data kanal sendiri; preflight: cek akun terhubung + duplikasi (baca tracker) + probe file nyata (ffprobe durasi/audio); tracker: kolom `account`, `submitted_at`, `review_status`, `payout_actual_usd`, `rejection_reason` + isi baris nyata (Mumford "Here" + 3 Ella, 3 Des) |
| G13 | Repo-level: tests + CI + clipkit + eval | **TERBUKA** | **Tidak ada** `tests/`/pytest, **tidak ada** CI (`.github/` tidak ada), **tidak ada** CLI `clipkit` (grep 0 hit), **tidak ada** eval trigger skill. Pengujian v2 **dominan sintetis** (testsrc/sine); **0 klip nyata end-to-end**; 15 item `[perlu-verifikasi]` terbuka (AUDIT §11) | `tests/` pytest untuk semua skrip + fixture kecil; `.github/workflows/ci.yml` (lint + pytest + cek tautan, jalan di PR); CLI `clipkit` + validasi schema `config.yaml`; eval skill (5–10 prompt uji per skill) |

### 1.1 Temuan baru Fase 0 (di luar G1–G13 — harus masuk Fase 2)
1. **Bug `preflight.py`: cek watermark over-strict [dari-repo].** `check_common` FAIL
   untuk watermark apa pun kecuali `"none"` — termasuk `"clip-ship"`, padahal
   Ella **mengizinkan** watermark The Clip Ship (`campaign-rules.md` §4.2, §6).
   Checklist mencatat pengecualian itu, kode tidak mengimplementasikannya
   per-campaign. Perbaiki + jadikan regression test.
2. **Default preset caption TIDAK KONSISTEN [dari-repo] — risiko FAIL/PASS
   palsu.** `make_ass.py --preset` default `shorts-only` (tepi bawah ~y1546)
   vs `qa_check.py --caption-preset` default `cross-post` (batas y1248).
   Klip render default lalu di-QA default = FAIL caption palsu; sebaliknya
   lolos palsu di TikTok/Reels. Fase 2: samakan default + pilih preset
   otomatis dari target platform (G5).
3. **Hitung cek QA: "14 cek" vs 16 nama [dari-repo].** Prompt menyebut 14 cek;
   `qa_check.py` mengeluarkan 16 nama (`check_container` = 5 sub-cek,
   `check_true_peak_and_clipping` = 2). Bukan bug — beda cara hitung. Fase 2:
   tetapkan definisi hitung yang konsisten di SKILL.md + TESTING.md.

### 1.2 Koreksi klaim prompt v3 (kejujuran — diverifikasi Fase 0)
- **"Hook library banyak contoh bergaya Inggris/placeholder" — TIDAK TERBUKTI.**
  Dari 11 pola: **9 contoh SESUDAH Indonesia natural penuh, 0 berbahasa
  Inggris penuh**, 1 sebagian placeholder (`[TERIAKAN]` + teks Indonesia),
  1 cue/placeholder (`"[nada tinggi / chorus] — langsung dari panggung."`).
  Kelemahan sebenarnya = **jumlah (11 vs ≥30) + niche hilang**, bukan bahasa.
- **Jumlah skill: 8, bukan 9.** Prompt di beberapa tempat menyebut 9 skill;
  `ls skills/` = 8 direktori (clip-production, editing-advanced,
  youtube-clipping, remotion-shorts, fyp-strategy, clip-qa-gate,
  clip-performance-loop, whop-clip-ship).
- **Baseline prompt §2 terkonfirmasi:** lint 0 gagal + 2 peringatan (300/294
  baris) ✓; ffmpeg 8.x ✓ (8.1.2).
- **15 item `[perlu-verifikasi]` AUDIT §11 tetap terbuka** — Fase 1 menutup
  sebagian via riset (lihat §4); sisanya hanya tertutup via uji klip nyata
  Fase 3 (zoompan footage nyata, ASS PlayRes di klip nyata, safe zone
  organik, split-bagi-dua podcast nyata, `sync_words.py` model `small` di
  TTS nyata).

### 1.3 Yang harus DIPERTAHANKAN (jangan ditimpa Fase 2)
Perangkap lapangan yang benar: yt-dlp (SABR itag 616, AV1,
`--concurrent-fragments` mereset `.part`, pre-roll keyframe), PyAV rusak →
numpy via `wave`, Whisper `small` untuk timing (`base` meleset ~4,5 dtk),
subtitle bergeser bila output-seeking + filter ass, libass PlayRes 384x288
→ preset PlayRes 1080x1920 eksplisit, render `nohup`, jangan `pkill -f`.
Resep ffmpeg teruji: flash/dip `drawbox`+`enable`, speed ramp wajib
`atrim`+`asetpts`, shake via segmentasi (`enable` pada `crop` GAGAL di
ffmpeg 8.1.2), xfade+acrossfade lolos. Aturan repo: caption 2 preset
(Shorts-only y1500–1560 / cross-post ≤1248), karaoke = ganti warna SAJA,
ganti scene = ganti gambar, SFX transisi + matched SFX, jadwal default
07:00+19:00 WIB sebagai variabel eksperimen, kebijakan campaign/platform
menang atas taktik growth.

## 2. Urutan kerja (prioritas §9 prompt — dampak terbesar dulu)

| Prioritas | Fokus | Skill (§5) | Urutan Fase 2 |
|---|---|---|---|
| P1 — FYP/retention | Hook engine + momen multi-sinyal + hook library ID & `score_hook.py` | 5.2 (hook), 5.1, 5.4 | Setelah Fase 1 riset |
| P2 — kesan profesional | Reframe + tracking halus, hapus dead air, caption kata kunci, SFX/ducking | 5.2 (reframe/deadair), 5.3 | Setelah P1 |
| P3 — kecepatan produksi | `clipkit` orkestrator + batch + paket upload | 5.2 (clipkit) | Setelah P1–P2 (clipkit merangkai semua) |
| P4 — kualitas jangka panjang | QA ukur piksel + performance loop impor data & umpan balik | 5.5, 5.7 | Setelah P3 |
| P5 — terakhir | Variasi Remotion, ROI campaign, CI/eval | 5.6, 5.8, 5.9 | Berjalan paralel bila memungkinkan; CI/eval sebaiknya AWAL (menahan regresi) — lihat §5 risiko |

Catatan urutan: **CI + tests (G13) sebaiknya didahulukan** meski di P5 —
tanpa penahan, perubahan P1–P4 bisa mematahkan resep `[teruji]` tanpa
ketahuan (preseden: bug E1–E5 baru ketemu saat uji e2e manual). Rekomendasi
koordinator: kerjakan kerangka CI + pytest dulu (1–2 hari kerja), baru P1.
Keputusan ada di pemilik repo (§7, D9).

Alur fase: **Fase 1 riset** (`docs/RESEARCH-2026-12.md`) → **Fase 2** per
skill (commit kecil per skill di branch ini) → **Fase 3 validasi nyata**
(3 klip nyata, perbandingan v2 vs v3, uji ketahanan) → **PR** + laporan
akhir (§7 prompt v3) → merge atas persetujuan pemilik repo.

## 3. Rencana set uji — `tests/fixtures/` (Fase 0: rencana saja)

**Belum ada video yang diunduh di Fase 0.** Pendekatan: skrip unduh +
checksum, video TIDAK di-commit. Struktur (outline, skrip ditulis Fase 2/3):

```
tests/
  fixtures/
    README.md            # cara pakai, lisensi & atribusi tiap fixture, cara re-download
    manifest.yaml        # SATU sumber kebenaran: id, category, title, source_url,
                         # download_url, license, license_proof_url, attribution,
                         # sha256, size_bytes, duration_sec, resolution, fps, expected,
                         # local_only (true/false)
    ATTRIBUTION.md       # teks atribusi CC BY per fixture
    fetch-fixtures.sh    # unduh (idempotent, resume) + verifikasi sha256 + ffprobe
    verify-fixtures.sh   # cek sha256 + ffprobe tanpa download ulang
    .gitignore           # fixtures video TIDAK di-commit
    downloads/           # gitignored; hasil unduhan + .sha256
```

### 3.1 Kandidat (a) podcast / talking head — CC BY via Wikimedia Commons
| ID | Kandidat | Durasi | Resolusi | Lisensi + bukti | Kecocokan |
|---|---|---|---|---|---|
| **A1 ⭐ utama** | Interview: Ton Roosendaal introducing Project Gooseberry (Blender Foundation, 2014) | 11:41 (165 MB) | 1280×720 | CC BY — halaman Commons: "released under the Creative Commons license option on YouTube" + "share / remix – attribution" | Wawancara 2 orang, talking-head, Q&A panjang, ada jeda/filler; **subtitle Inggris tersedia (TimedText .srt) = ground truth transkrip** |
| A2 | Interview with Steve Wozniak (ConversationEDU, 2016) | 14:48 (160 MB) | 1920×1080 | CC BY — Commons: "reviewed … by YouTubeReviewBot, which confirmed … under the stated Creative Commons license" | Resolusi tertinggi di (a); cocok untuk uji reframing 1080p + diarization |
| A3 (smoke test) | Interview with biologist Dr Robyn Grant — "Five things you never knew about whiskers" (The Royal Society) | 5:43 (48 MB) | 1920×1080 | CC BY — template CC BY, atribusi The Royal Society | Terpendek & teringan; format "5 hal" = momen terstruktur, mudah dinilai |
| A-alt ⚠️ | Open Minds … from Creative Commons, Ep. 21 (Smarthistory) | 25:00 | audio saja | CC BY 4.0 | AUDIO-ONLY — 3 pembicara, paling mirip podcast asli untuk diarization/transkrip, tapi TIDAK bisa uji reframing/layout visual |

**Batasan jujur (a):** tidak ada kandidat yang benar-benar format podcast
2-orang-dalam-1-frame seperti podcast modern; semuanya wawancara
talking-head (pewawancara sering off-camera). Diterima atau diatasi dengan
rekaman sendiri → keputusan D1.

### 3.2 Kandidat (c) musik / performance — CC BY via Wikimedia Commons
| ID | Kandidat | Durasi | Resolusi | Lisensi + bukti | Kecocokan |
|---|---|---|---|---|---|
| C1 (smoke test) | Daryl Braithwaite – "Love Songs" live at MEMO Music Hall | 3:17 (30 MB) | 1280×720 | CC BY — Commons: reviewed by TadejM, confirmed under stated license | Terpendek & teringan; live audio asli, vokalis + band |
| **C2 ⭐ utama** | Burn – The Grand Concerto for 24 Bassoons (Schola Cantorum Basiliensis, 2016) | 5:33 (62 MB) | 1920×1080 | CC BY — Commons: "You are free: to share / to remix"; atribusi theheckelerOtt | 1080p, ensemble 24 pemain (gerakan panggung nyata), audio polifonik live — menguji deteksi momen NON-vokal, persis kelemahan pipeline berbasis speech |
| C3 (cadangan) | European Lute Orchestra (Laval, 2018) | 9:43 (182 MB) | 1280×720 | CC BY — Commons: confirmed by YouTubeReviewBot | Konser live multi-pemain, 4 gerakan; paling berat — hanya bila perlu durasi panjang |

**Batasan jujur (c):** tidak ada kandidat pop/rock modern berlisensi bebas
yang ditemukan — semua yang CC-nya jelas adalah klasik/live akustik.
Itu batas wajar fixture publik; klip pop komersial tetap hanya boleh jadi
input uji lokal, tidak di-commit → keputusan D2.

### 3.3 (b) stream / gameplay + facecam — file lokal saja (TIDAK di-commit)
| ID | File lokal | Durasi | Resolusi | Keterangan |
|---|---|---|---|---|
| **B1 ⭐** | `youtube/media-reactor/speed-clip-source.mp4` | 52 dtk | 1920×1080, 60 fps | IShowSpeed GTA 6 stream + facecam — sumber utama (b) |
| **B2 ⭐** | `youtube/media-reactor/windah/windah-cod-source.mp4.mkv` | 48 dtk | 1920×1080, 60 fps | Windah CoD + facecam — sudah ada transkrip + SRT di folder yang sama |
| B3 | `youtube/media-reactor/windah/windah-amongus-source2.mp4` | 45 dtk | 1920×1080, 60 fps | Windah Among Us + facecam — alternatif |
| B-alt | `youtube/media-reactor/mrbeast/mrbeast-neymar-source.mp4.mkv` | 48 dtk | 1920×1080, 29,97 fps | MrBeast challenge — BUKAN stream/facecam; cadangan variasi non-gameplay |

Catatan: materi Clip Ship (`youtube/cliprush/ella/`, `youtube/cliprush/mumford/`)
adalah komersial — **tidak dipakai** sebagai fixture. Semua file (b) di atas
adalah input uji **lokal saja** (di manifest: `local_only: true` + `local_path`,
tanpa `download_url`).

### 3.4 Risiko fixture
- Klaim CC di Commons bersandar pada opsi lisensi CC di YouTube + review
  bot/manusia; template Commons memperingatkan human review masih diperlukan
  (video turunan). Di manifest, pin versi lisensi per file (pra-1 Agu 2025 =
  CC BY 3.0) + `license_proof_url`.
- A1: file .ogv 165 MB paling besar di (a); pewawancara sering off-camera
  (uji speaker-switch visual lebih lemah).
- A2: 14:48 cukup panjang; ada kemungkinan B-roll/cutaway — tonton 2 menit
  pertama di Fase 3 sebelum ditetapkan.
- C2: musik klasik tanpa vokal/lirik — tidak menguji clipping berbasis
  lirik/hook vokal (disengaja sebagai uji ketahanan); jangan jadikan
  satu-satunya fixture (c).
- ID YouTube A1 belum tertangkap dari halaman Commons — ambil dari field
  "Imported media from…" di halaman file sebelum menulis manifest; jangan
  tebak.

## 4. Fase 1 — riset wajib (`docs/RESEARCH-2026-12.md`)

Sebelum menulis perubahan (prompt §4). Semua klaim dari **sumber resmi**,
catat URL + tanggal; bedakan pernyataan resmi vs dugaan komunitas:
1. **Spesifikasi & kebijakan terbaru** TikTok / Reels / Shorts: durasi maks,
   safe zone/UI overlay, aturan "unoriginal/reused", monetisasi/Creator
   Rewards, label AI-generated, kebijakan musik. Verifikasi ulang item
   `[perlu-verifikasi]` AUDIT §11 (terutama #3, #4, #8, #9, #10).
2. **Sinyal ranking yang dinyatakan resmi** (watch time, completion, replays,
   shares, original content). Hanya yang resmi boleh jadi fakta.
3. **Praktik editing short-form terkini (2026):** gaya caption, pacing,
   hook, loop, format seri — dari sumber kredibel (blog resmi creator
   platform, studi data publik, kreator yang membuka metrik).
4. **Tooling lokal:** transkripsi/diarization/face-tracking terbaru yang bisa
   jalan lokal (faster-whisper, WhisperX/pyannote bila lisensi cocok,
   YuNet/MediaPipe, scenedetect, opencv). Pilih yang stabil + lisensi aman;
   catat versi. Catatan: opencv & pytest belum terpasang di VM (lihat §0.2).
5. **TTS & SFX/musik berlisensi aman** (termasuk suara bahasa Indonesia).
   Catat lisensi tiap aset.

## 5. Risiko (Fase 1–3)

| # | Risiko | Mitigasi |
|---|---|---|
| R1 | **Regresi tanpa penahan** — v2 baru refactor besar (41 lint-gagal → 0); tanpa CI/test, perubahan Fase 2 bisa mematahkan resep `[teruji]` tanpa ketahuan (preseden: bug E1–E5 baru ketemu saat uji e2e manual) | Dahulukan kerangka CI + pytest (lihat §2 catatan urutan) |
| R2 | **Klaim `[teruji]` menyesatkan bila dibaca tanpa konteks** — hampir semua `[teruji]` v2 = sintetis; satu-satunya bukti nyata: heatmap + 1 unduhan + 1 foto + 12 dtk audio | Fase 3 wajib 3 klip nyata; jangan promosikan `[perlu-verifikasi]` jadi `[teruji]` tanpa uji klip nyata |
| R3 | **RAM ketat (624 MB bebas) + tanpa GPU** — render + Whisper + QA bersamaan bisa OOM; render 1080p60 lambat di CPU | Concurrency 1–2, render terpisah dari transkripsi, potong fixture ke segmen uji bila perlu |
| R4 | **clip-production SKILL.md tepat 300 baris** — dokumentasi orkestrator (G1) + caption (G5) akan melanggar lint bila ditulis di SKILL.md | Pecah ke `references/` SEBELUM menambah isi (Fase 2, langkah pertama skill itu) |
| R5 | **Preset caption default tidak konsisten** (G5, temuan §1.1.2) — FAIL/PASS palsu di QA | Samakan default + pilih otomatis dari target platform |
| R6 | **Bug watermark Ella di preflight** (§1.1.1) — menolak submit yang sah | Perbaiki per-campaign + regression test |
| R7 | **Preset campaign hardcode cepat basi** — budget Mumford naik $2.693→$2.782 dalam sehari; tanpa refresh, kalkulator memberi rekomendasi dari angka kemarin | Refresh angka live sebelum Fase 2 selesai (5.8); tulis `last_verified` + prosedur refresh |
| R8 | **Bobot rubrik tanpa data = mengarang angka** (dilarang prompt §1.4/§5.1) | Tulis prosedur kalibrasi, JANGAN bobot palsu; kalibrasi hanya dari performance-loop setelah sampel memenuhi syarat |
| R9 | **Tanpa eval, skill bisa salah picu** (deskripsi frontmatter 8 skill tumpang tindih) | Eval 5–10 prompt uji per skill (G13) |
| R10 | **Frontmatter YAML** — deskripsi mengandung ": " HARUS dikutip (bug 4 Des 2026 merusak 4/8 frontmatter); lint kini parse ketat — jalankan lint setiap selesai mengedit | Aturan tetap di lint + checklist Fase 2 |

## 6. Definisi selesai (ringkas — lengkap di prompt §8)

- [ ] Lint 0 gagal; semua SKILL.md ≤300 baris + frontmatter lengkap
      (`name`, `description`, `version`, `last_verified`).
- [ ] Semua script baru punya test + bukti di `docs/TESTING.md`.
- [ ] Setiap klaim teknis berlabel status yang benar; klaim platform punya
      sumber + `last_verified`.
- [ ] 3 klip nyata lolos QA gate dan frame diperiksa.
- [ ] Tidak ada klaim "pasti FYP/viral", tidak ada data pribadi, tidak ada
      aset tanpa lisensi.
- [ ] `clipkit` menghasilkan paket upload dari URL + `moments.json` tanpa
      intervensi manual.
- [ ] PR terbuka, tidak ada push langsung ke `main`.

## 7. Keputusan yang butuh pemilik repo (GERBANG — jawab sebelum Fase 1)

| # | Keputusan | Opsi | Rekomendasi koordinator |
|---|---|---|---|
| D1 | Fixture (a) podcast — terima kandidat CC atau rekam sendiri? | (i) Terima **A1 Ton Roosendaal** utama + A3 smoke test; (ii) rekam podcast 2-orang sendiri untuk split-screen sejati | **(i)** — A1 punya ground truth subtitle + 2 pembicara; rekaman sendiri menunda Fase 3 tanpa kepastian jadwal. Split-screen sejati bisa diuji terpisah dengan rekaman sendiri bila ada waktu |
| D2 | Fixture (c) musik — terima klasik/akustik atau uji lokal komersial? | (i) Terima **C2 Burn 24 Bassoons** utama + C1 smoke test; (ii) (c) cukup diuji lokal dengan materi komersial seperti (b) | **(i)** — C2 menguji momen non-vokal (kelemahan pipeline speech); materi komersial tetap bisa jadi input lokal tambahan, bukan pengganti fixture publik |
| D3 | Install library baru? | opencv + pytest (wajib untuk G13/G4/G9); scenedetect / MediaPipe / pyannote / WhisperX (Fase 1 menilai lisensi + kestabilan) | **Setujui opencv + pytest** (gratis, standar). scenedetect/MediaPipe/pyannote/WhisperX diputuskan setelah riset Fase 1 (lisensi + uji jalan di VM) |
| D4 | TTS berbayar baru? | ElevenLabs sudah opsi resmi (dipakai lapangan Gen Z v3); opsi baru hanya bila riset Fase 1 menemukan yang lebih baik | **Tidak ada TTS baru dulu** — bandingkan di Fase 1, putuskan bila ada yang jelas lebih baik/murah |
| D5 | API berbayar / impor analytics? | YouTube Analytics API (butuh kredensial pemilik — TIDAK PERNAH di repo), ekspor CSV manual TikTok/IG | **Mulai dari ekspor CSV manual** (tanpa kredensial); API hanya bila pemilik setuju memberi akses + menjelaskan cara amannya |
| D6 | Kebijakan cross-post vs Shorts-only? | (i) Dua preset tetap + pilih otomatis dari target platform + samakan default make_ass ↔ qa_check; (ii) satu preset saja | **(i)** — dua preset sudah diputuskan v2 (4 Des 2026); yang belum ada hanya pemilihan otomatisnya |
| D7 | Jadwal default 07:00+19:00 WIB? | Tetap default + variabel eksperimen (keputusan v2) vs ubah | **Tetap** — sudah diputuskan v2; performance-loop yang menguji |
| D8 | Split-bagi-dua — uji opsi 1 di klip podcast nyata? | (i) Uji opsi 1 (dua panel 1080×960) di klip (a) Fase 3, hapus `[draft]` bila reviewer setuju; (ii) tunggu pemilik mematok layout lain | **(i)** — sesuai rekomendasi audit v2 yang sudah disetujui pemilik ("gas semua sesuai rekomendasi", 4 Des 2026) |
| D9 | Urutan kerja — dahulukan CI + tests? | (i) Kerangka CI + pytest dulu, baru P1; (ii) ikuti §9 apa adanya (P1 dulu) | **(i)** — menahan regresi (risiko R1); kerangka CI murah, dikerjakan paralel dengan riset Fase 1 |
| D10 | Validasi nyata — 3 klip dari fixture CC + lokal (b)? | Setuju / ada keberatan (mis. jangan pakai materi (b) tertentu) | **Setuju** — hasil uji (angka + tabel v2 vs v3) dicatat di TESTING.md. **REVISI 4 Des 2026 01:31 (perintah pemilik): klip uji DIUPLOAD sebagai video PRIVATE ke channel ClipRush Clips (@ClipRushClips-f7y) supaya pemilik bisa menontonnya** — koordinator hanya melaporkan path file lokal + durasi + hasil QA + judul/deskripsi usulan (judul diawali `[TEST v3] `); upload dilakukan pemilik via YouTube Studio. Semua klip tetap PRIVATE; jangan ubah visibilitas tanpa perintah pemilik. |
| D11 | Bug watermark Ella di preflight — perbaiki per-campaign? | (i) Ya, Ella boleh `clip-ship`, Mumford tetap `none`; (ii) biarkan | **(i)** — ini bug, bukan pilihan desain; jadikan regression test |
| D12 | Reviewer hook library ID (≥30 pola)? | Pemilik sendiri / orang yang ditunjuk pemilik | **Pemilik sendiri** (penutur asli) — atau tunjuk 1 reviewer; tanpa review penutur asli, klaim "natural" tidak bisa ditulis `[teruji]` |

## 8. Catatan penutup Fase 0

- Semua verdik di §1 berasal dari **baca file + uji baseline** — tidak ada
  video yang diunduh, tidak ada resep baru yang dijalankan di Fase 0.
- **13 gap: 8 TERBUKA** (G1, G5, G6, G8, G9, G10, G11, G13); **5 TERTUTUP-SEBAGIAN**
  (G2, G3, G4, G7, G12); **0 SUDAH TERTUTUP**.
- Dokumen ini + laporan koordinator ke parent adalah gerbang Fase 1.
  **JANGAN lanjut sebelum §7 dijawab.**
