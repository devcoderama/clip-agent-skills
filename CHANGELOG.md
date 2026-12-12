# CHANGELOG — clip-agent-skills

Semua perubahan penting dicatat di sini. Format: versi + tanggal + ringkasan.
Label fakta: `[teruji]` = dijalankan + diukur; `[dari-repo]` = klaim lama;
`[perlu-verifikasi]` = belum bisa dipastikan. Bukti uji: `docs/TESTING.md`.

## [3.3.0] — 2026-12-12 — clipcore Rust core v0.1.0

Owner request (12 Dec 2026): deterministic clipping work moves from
the model's head into one small Rust binary so old/small-context AI
agents can run the skills. Source in `core/` (serde only, ~0.6 MB
binary, no network/secrets/telemetry). Skill text for clipcore is in
English to save tokens; agents still reply in the user's language.
Clip content (titles, hooks, verbatim lines) is never translated.

- **New:** `core/` — `clipcore ass` (karaoke ASS, one event per word,
  exactly one active-colored word, no `\t` tag, 5 subtitle styles,
  MarginV 360/672), `clipcore loudness` (-14 LUFS ±0.3, TP ≤ -1.0),
  `clipcore qa` (1080x1920, duration, fps, codecs, size),
  `clipcore preflight` (campaign title/hashtags/verbatim/duration,
  views threshold + 80% early-submit), `clipcore enhance`
  (presets a/b/c). Short PASS/FAIL output, `--json`, exit 0/1/2.
- **Tests:** 8 unit tests pass; integration run on a real clip
  (qa PASS, loudness PASS -13.90 LUFS / TP -1.35, ass + preflight +
  enhance preset a verified). Portability build/test on free VMs
  (no GitHub, no secrets) — see core/README.md.
- `clip-production` 2.4.0 → **2.5.0** (§4b thin clipcore guide +
  manual fallback when the binary is missing).

## [3.2.0] — 2026-12-12 — Riset algoritma + editing + subtitle + penjernihan video; pecah file panjang

Atas permintaan pemilik repo (12 Des 2026): 9 karyawan DeepSeek
(Bansos) riset paralel — algoritma Shorts, hook, editing retention,
judul/SEO, strategi channel, engagement, subtitle ala CapCut,
penjernihan video tanpa membesarkan file, thumbnail Shorts — ditinjau kepala peneliti
di atas riset web 11 Des 2026. Output mentah + sintesis:
`research_notes/yt-algorithm-deepseek-20261212/` (di luar repo).
Klaim karyawan yang bertentangan dengan riset 11 Des / aturan
pemilik ditolak dan dicatat di sintesis.

- **Baru:** `fyp-strategy/references/youtube-algorithm.md` (sinyal,
  diagnosis stuck via Studio, engagement, strategi channel,
  eksperimen), `fyp-strategy/references/hook-campaign.md` (contoh
  hook per kategori campaign), `clip-production/references/
  subtitle-styles.md` (5 gaya subtitle libass; pop `\fscx112` +
  kotak BorderStyle=3 chunk `[teruji]` render; `\t` + emoji
  dilarang), `clip-production/references/thumbnail.md` (vonis: thumbnail kecil pengaruhnya di feed autoplay; frame 1 dobel fungsi + pilih frame terbaik saat upload), `clip-production/references/video-enhancement.md`
  (preset cas/hqdn3d/deband/deblock per kondisi sumber; uji render
  `[teruji]`: preset buram di sumber HD membesarkan file +18–66%,
  jadi pakai sesuai klasifikasi sumber; AI upscaler tidak feasible
  CPU-only; upload 1440p = eksperimen, bukan default).
- **Diperkuat:** `hook-pacing-reframe.md` §6 (pacing per kategori,
  punch-in, whoosh 12–18 dB di bawah dialog maks 3–4x, loop
  narasi, dead air), `metadata-playbook.md` §8 (pola kata kunci
  per kategori + koreksi: YouTube memilih hashtag yang tampil,
  bukan 3 pertama).
- **Pecah file kepanjangan** (isi tidak diubah, terverifikasi 0
  baris hilang; file induk jadi indeks): hook-library 603→83
  (+3 file), transitions 472→111 (+2), layouts 348→78 (+2),
  storytelling-3d 301→26 (+2), whop campaign-rules 448→292 (+3;
  blok Mumford/Ella/Slash tetap di file induk untuk lint),
  konten-com campaign-rules 373→103 (+2).
- `fyp-strategy` 2.2.0 → **2.3.0**, `clip-production` 2.3.0 →
  **2.4.0**. Lint: 132 file, 0 gagal.

## [3.1.0] — 2026-12-11 — Riset YouTube Shorts: kenapa views stuck + cara bikin meledak

Atas permintaan pemilik repo ("tambahin kesana hasil riset youtube bre",
11 Des 2026, 20:21 WIB) — hasil riset web mendalam 11 Des 2026 tentang
Shorts yang stuck di 4–27 views setelah 8+ jam.

- **Dokumen riset baru:** `docs/RESEARCH-SHORTS-VIEWS-2026-12.md` — vonis
  3 penyebab stuck: (1) aturan distribusi YouTube 1 Okt 2026 (jangkauan
  Shorts dikurangi untuk channel yang utamanya re-upload tanpa nilai tambah;
  narasi deskriptif + caption + loudnorm TIDAK dihitung — FAKTA RESMI,
  TeamYouTube via Pacing House); (2) durasi 20–35 dtk nyangkut di zona mati
  31–90 dtk (data vendor: Returbe 48.804 Shorts, TrendReport 3,47 jt video —
  korelasional); (3) vonis di 8 jam memakai metrik salah (tes distribusi
  bergelombang 24–72 jam; headline views ≠ engaged views). Plus: sinyal
  algoritma (seed audience; appeal/engagement/satisfaction; TIDAK ADA
  threshold resmi — angka vendor 65%/70%/75% bukan aturan), diagnosis stuck
  via Studio (Shown in feed vs chose to view, aturan 48 jam, lonjakan telat
  hari 5–10 / 25–30), hook (payoff dulu + perubahan visual ~1 dtk) +
  caption karaoke hybrid 2–4 kata, judul/deskripsi search-first (judul tidak
  tampil di feed; hashtag sinyal ringan), posting (1/hari sudah di ceiling,
  tes tengah hari di 1 channel saja, jangan hapus+upload ulang, 1 klip
  1 channel, konsolidasi 10→2–3 channel), growth lever (tidak ada yang
  terbukti resmi menaikkan distribusi), daftar JANGAN, dan pertanyaan
  terbuka. Label: FAKTA RESMI / DATA VENDOR (korelasional) / FOLKLORE.
  Tidak menduplikasi `docs/RESEARCH-2026-12.md` §1.3 (sisi monetisasi) —
  hanya ditautkan.
- **Aturan orisinalitas 1 Okt 2026** masuk `references/policies.md` §1
  (FAKTA RESMI + konsekuensi praktis + tautan ke dokumen riset);
  `last_verified` policies.md → 2026-12-11.
- `fyp-strategy` 2.1.0 → **2.2.0**: hook payoff-dulu + perubahan visual
  ~1 dtk (tanpa greeting/logo; question hook underperform), durasi Shorts
  11–25 dtk + loop mulus (zona mati 31–90 dtk), judul search-first +
  hashtag sinyal ringan, aturan posting Shorts (vonis 48 jam vs median
  kanal sendiri, jangan hapus+upload ulang, 1 klip = 1 channel,
  1/hari sudah di ceiling), 3 baris perangkap baru.
- `clip-production` 2.2.0 → **2.3.0**: struktur komentar/cerita (klaim →
  klip sebagai bukti → kesimpulan; tes Pacing House), momen harus
  self-contained atau framing 1 detik (wajib bila `moments.json` menandai
  `butuh-framing-1dtk`), target durasi 11–25 dtk + loop mulus (default lama
  40–47 dtk tidak lagi dipakai untuk Shorts).
- `clip-performance-loop` 0.2.0 → **0.3.0**: vonis 48 jam (bukan 24 jam),
  diagnosis Studio (Shown in feed vs chose to view), bandingkan vs median
  kanal sendiri, lonjakan telat hari 5–10 / 25–30.
- `youtube-clipping` 2.1.0 → **2.2.0**: momen harus self-contained atau
  ditandai `butuh-framing-1dtk` di `alasan` (aturan skor rubrik + kriteria
  lulus §5.3), target durasi Shorts 11–25 dtk.
- `konten-com` 1.2.0 → **1.3.0** (dikerjakan terpisah — lihat
  `skills/konten-com/SKILL.md`).
- Tabel Daftar skill di `README.en.md` ikut diperbarui (4 skill di atas);
  `README.md` dikerjakan terpisah (agen utama).

## [3.0.3] — 2026-12-10 — Jadwal auto-update skill + aturan 1 profile browser = 1 channel YouTube

Atas permintaan pemilik repo (10 Des 2026, 23:25 WIB).

- **Jadwal auto-update (baru):** `docs/AUTO-UPDATE.md` + langkah 6 di
  Quickstart README — AI yang memasang skill ini WAJIB langsung memasang
  jadwal berulang (cron / scheduled job, 1× sehari, pagi) untuk `git pull`
  versi terbaru dari `https://github.com/devcoderama/clip-agent-skills`,
  lalu jalankan lint (harus 0 gagal) dan baca ulang `SKILL.md` yang
  berubah. `config.yaml` TIDAK PERNAH ditimpa update. Bila AI tidak punya
  fitur jadwal: cek update manual sebelum tiap batch produksi baru.
- **Aturan 1 profile browser = 1 channel YouTube (baru, `[teruji]`):**
  keputusan pemilik repo 10 Des 2026 — setiap channel clipping punya SATU
  profile browser khusus; JANGAN pakai profile yang sama untuk 2 channel
  dan JANGAN "Ganti akun" di dalam satu window/profile (YouTube
  menganggapnya spam, trafik views ditekan — klaim komunitas YouTuber
  `[perlu-verifikasi]`, aturannya tetap berlaku). Berlaku untuk SEMUA
  kerja YouTube (upload, hapus, balas komentar, branding, Studio).
  Ditulis sebagai aturan emas 10 di `README.md` + `README.en.md`,
  detail di `skills/konten-com/SKILL.md` Langkah 4, dan pemetaan
  channel → ID profile di `config.example.yaml` (`browser_profiles`,
  ditoleransi skema di `config.schema.yaml`).
- `konten-com` 1.1.0 → **1.2.0** (`last_verified` 2026-12-10); tabel
  Daftar skill README ikut diperbarui (v3.0.3).
- **Format Google Sheets (baru):** `docs/SHEETS-FORMAT.md` — kolom +
  aturan Daftar Channel YouTube (A–O) dan Laporan Harian (A–S,
  termasuk kolom baru R Tgl Status + S Tgl Cair = approve + 5 hari),
  perintah baca/tulis `hatch_gws_cli`, dan daftar kesalahan umum —
  supaya AI lain bisa baca/tulis sheet persis seperti agen pertama.
  ID sheet/folder hidup di `config.yaml` → `sheets:` (placeholder di
  `config.example.yaml`), bukan di teks skill.

## [3.0.2] — 2026-12-04 — Skill multi-speaker tracker + konten-com baru, aturan non-lirik Whop

Atas permintaan pemilik repo (klip v7 di-upload private, lalu "tulis
skill nya di repo github"). Branch: `upgrade/skills-v3.0.2` (dari main
`fdc071dd`). PR #4 terbuka; merge menunggu "gas merge" pemilik repo.

- `multi-speaker-tracker` (baru, `[teruji]`): face tracking podcast 2+
  orang → klip vertikal 1080x1920; YuNet sampling 5 fps, klaster
  pembicara by center-x + greedy assignment, pembicara aktif via
  aktivitas mulut (optical flow) + histeresis, crop-x kontinu
  (median 0,75 dtk + dead zone 25 px + EMA 0,05 + pan-cap 15 px/frame),
  snap-on-cut (>120 px, hold 9 frame), mode single terpusat vs split
  saat bicara barengan, transisi hard cut, caption ASS (MarginV 135,
  hook MarginV 60) + SFX whoosh 14× (CC0 via Openverse), loudnorm
  −14 LUFS. Resep teruji lewat 7 iterasi satu jendela podcast 30 dtk
  (skor pemilik repo 65 → 67 → 69 → 70 → 70 → 70 → v7 menunggu):
  centering v7 mean 48,8 px / 60,4% dalam ±40 px; mean step 1,31
  px/frame; kamera diem 55% frame single / 70% keseluruhan.
  Script referensi: `skills/multi-speaker-tracker/scripts/` —
  `smooth_track_v7.py` (final) + `smooth_track.py` (v1, dependensi;
  `load_reframe()` dibuat portabel — cari `reframe.py` relatif
  terhadap repo dulu).
- Pelajaran kunci yang ditulis di skill: transisi slide/crossfade/
  zoom-blur SEMUA berartefak (zoom-blur paling buruk, ghosting 3×
  wajah — jangan dicoba lagi); caption MarginV 360 (y~1560) menutupi
  wajah panel bawah split; hook MarginV 300 menutupi mata/mulut panel
  atas; sampling 2 fps tidak menangkap osilasi kepala 2–4 Hz; loudnorm
  single-pass gagal untuk SFX <0,4 dtk (normalisasi manual).
- Sinkronisasi skill baru ke README (v3.0.2), `TRIGGER_KEYWORDS`
  (`test_eval.py`), `docs/EVAL.md` §1, dan ekspektasi jumlah skill
  13 → 14 (`test_frontmatter.py`, `test_cross_skill_consistency.py`).
- `konten-com` (baru, `[teruji]`, 6 Des 2026): campaign clipping
  konten.com (marketplace clipper Indonesia, Rupiah) — pilih campaign
  dari rotasi (Teh Pucuk Rp8.000/1K → Miranda Rp5.000/1K → King Cello →
  Monster Hunter → Milkow → Karomah Insani → David Wijaya → Cenli Yani
  ×2), baca brief, produksi klip Shorts dari materi resmi (standar
  KlipIndo: 1080×1920 30fps, hook 1–2 dtk, loudnorm −14 LUFS, karaoke
  satu-event-per-kata), posting di KlipIndo, submit dalam 24 jam, pantau
  review admin. Net = 80% tarif; dibayar dari 1.000 views, CPM penuh
  dari 10.000, retroaktif. Brief Teh Pucuk + Miranda diringkas di
  `references/`; tracker submission KlipIndo baru.
- `whop-clip-ship` 2.1.0 → 2.2.0 (`[teruji]`, 6 Des 2026): aturan
  on-screen text WAJIB NON-LIRIK — Content Rewards menolak Mumford
  Clip 1 (36265daf, $4,09 dibalikkan, "on-screen text doesn't fit the
  requirement") + Ella Clip 1 (fa1644c7, $5,99 dibalikkan, "no on-screen
  text lyrics doesn't count as on-screen text"); total $10,08
  dibalikkan → $0. Karaoke lirik boleh tetap sebagai subtitle, tapi
  klip WAJIB punya teks non-lirik yang jelas. Cek manual baru (C9) di
  `references/preflight-checklist.md` — script tidak bisa memeriksa isi
  teks. Kedua penolakan dicatat di `references/submission-tracker.csv`.
- Sinkronisasi `konten-com` ke README (+ README.en.md),
  `TRIGGER_KEYWORDS` (`test_eval.py`), `docs/EVAL.md` §1, dan
  ekspektasi jumlah skill 14 → 15 (`test_frontmatter.py`,
  `test_cross_skill_consistency.py`); `whop-clip-ship` 2.2.0 disinkronkan
  ke README (+ README.en.md).
- **Tambahan 9 Des 2026 (masih di branch/PR yang sama, belum rilis):**
  - **Aturan submit universal 15 jam `[teruji]`** (keputusan pemilik
    repo 7 Des 2026, diperkuat 16:35 — Whop DAN konten.com): submit
    HANYA setelah video mencapai min views DALAM 15 jam setelah posting
    (Whop 1.500; konten.com Teh Pucuk 1.000, Miranda 500, King Cello
    1.000, Milkow 1.000). Bila tidak nyentuh → JANGAN submit otomatis,
    laporkan angkanya ke pemilik repo, tunggu keputusan.
    `whop-clip-ship` 2.2.0 → **2.3.0** (preflight baru
    `check_submit_window`: `views_now` + `hours_since_post`; tanpa data
    = WARN; di bawah ambang = FAIL; checklist item C10),
    `konten-com` 1.0.0 → **1.1.0** (Langkah 5 + §2.2 + Aturan Emas).
  - **KOREKSI aturan kata Mumford `[teruji]`:** brief live TIDAK
    mensyaratkan jumlah kata hook — catatan lama "minimal 5 kata /
    maksimum 10–12 kata, hook di detik pertama" SALAH. Dihapus dari
    `whop-clip-ship` (SKILL.md Langkah 3, `campaign-rules.md` §2.1 +
    §3.1), `preflight.py` (`check_mumford`, M2 kini lolos bila
    `on_screen_text` ada; `hook_word_count` hanya informatif),
    `preflight-checklist.md` (M2), dan `clip-qa-gate` 0.2.1 → **0.2.2**
    (`qa_check.py` M2). Tests baru: hook 2 kata LOLOS (preflight +
    QA gate).
  - **Tracker dilengkapi (data nyata 4–9 Des 2026):** Whop 6 → 16 baris
    (Mumford Clip 2 YT+IG, Ella Clip 3, Ella Folder 2, Lainey v2,
    duet-red, Clip 4, duet-orange/TYDWM/chorus 2 belum submit);
    konten-com 4 → 9 baris (Teh Pucuk 1–3 **Approved** 8 Des 2026:
    Rp206.828 / Rp7.686 / Rp174.272; Miranda 1–2; Teh Pucuk 5/6/7;
    King Cello 1 Pending).
  - **Pelajaran loudness/AAC `[teruji]`** (Teh Pucuk clip 6 §7 + clip 7
    §7): encode AAC 192k menaikkan true peak ~+1,5 dB (terbukti via
    FLAC pre-encode — bukan ~0,3 dB). Untuk mix peaky, jinakkan
    transien sumber dulu; JANGAN paksa lewat cap TP lebih rendah.
    `clip-production` 2.2.1 → **2.2.2** (`references/encoding.md` §2).
  - **Milkow — koreksi + brief lengkap `[teruji]`** (dibaca live
    9 Des 07:44): rate **Rp6.000/1K** (catatan lama Rp4.000 SALAH),
    CPM Awal 1.000, CPM Penuh 10.000, maks 2.000.000/video, budget
    75%. Blok campaign §6 + `references/milkow-brief.md` baru.
    **King Cello — brief lengkap `[teruji]`** (dibaca 8 Des): blok
    campaign §5 + `references/king-cello-brief.md` baru (narasi wajib
    2 kalimat, min 30 dtk, hashtag TIDAK ADA, maks 1.000.000/video).
  - **Preseden daur ulang Teh Pucuk `[teruji]`** (`konten-com`
    `campaign-rules.md` §2.5): stok momen segar habis (audit 8 Des);
    daur ulang SAH bila window belum pernah tayang di channel itu +
    angle/edit baru (preseden clip 4/6/7).
  - **Karaoke diperkeras `[teruji]`:** `\t` DILARANG + `\k`+`\2c`
    terbukti bermasalah — SATU event Dialogue per kata, kata aktif
    kuning via `\1c`, verifikasi frame tepat 1 kata kuning.
  - **Teknik Reel Instagram `[perlu-verifikasi]`** (Reel @dikawbo,
    Des 2026 — sound design video AI agent): SFX frame-exact
    (sfx-sync: 1 suara tepat di frame kejadian, verifikasi terdengar +
    tidak double-mix) di `editing-advanced` teknik (o); hook
    Janji+Masalah pola 11A + hook library 33 → **34 pola**
    (`fyp-strategy` 2.0.0 → **2.1.0**); highlight blok warna solid +
    tipografi kinetik per frasa di teknik (a); ritme visual 1–3 detik
    + layout switching talking-head di `clip-production` (layouts §6);
    loop penutup = kalimat pembuka; Openverse sebagai sumber SFX agent
    (`openverse-audio` 3.0.1 → **3.0.2**, peringatan lisensi
    monetisasi); `editing-advanced` 2.1.0 → **2.2.0**.
  - Tests baru: 5 test preflight (M2 hook 2 kata + 4 jendela submit)
    + 1 test QA gate (M2 hook 2 kata); test tracker Whop diperbarui
    (judul Mumford boleh "Here" atau "Just A Woman").

## [3.0.1] — 2026-12-04 — 5 skill editing tools baru

Atas permintaan pemilik repo (5 tools di screenshot: Remotion, HyperFrames,
FFmpeg, Whisper, yt-dlp) + Openverse (library audio gratis, diminta terpisah).
Branch: `upgrade/skills-v3.0.1` (dari main `fdc38b3`). PR #3.

- `hyperframes-graphics` (baru, `[teruji]`): motion graphics dari HTML
  (HeyGen HyperFrames, Apache 2.0) — judul animasi / lower third / overlay
  gerak untuk klip statis; render nyata `burn-title.mp4` 1080x1920 30fps
  ("BURN / 24 Bassoons", jawaban C2 yang dinilai 40/100 karena statis).
  GSAP 3.15.0 di-vendor lokal (`examples/burn-title/assets/`, offline).
- `ffmpeg-cut-export` (baru, `[teruji]`): cookbook FFmpeg cut & export —
  5 layout, loudnorm, ffprobe; smoke test 7/7 lolos; perintah dari
  `render_clip.sh`/`loudnorm.sh` asli.
- `whisper-subtitles` (baru, `[teruji]`): transkripsi word-level +
  subtitle karaoke/ASS pakai faster-whisper; 3/3 test lolos.
- `yt-dlp-download` (baru, `[teruji]`): download sumber + referensi
  pakai yt-dlp; download nyata 2x terverifikasi.
- `openverse-audio` (baru, `[teruji]`): cari + unduh audio berlisensi
  terbuka (SFX & musik latar) via API Openverse (tanpa key); smoke test
  lolos; aturan lisensi cc0/commercial, skip ND. Koreksi riset
  `[teruji]`: `category=sound_effect` = 0 hasil (pakai
  `source=freesound` + `length=shortest`); `license_type=all-commercial`
  = HTTP 400; `category=music` tidak menyaring lisensi.
- Perbaikan CI (PR #3): `check_links.py` tidak lagi crash pada URL
  malformed — `UnicodeError`/`ValueError` (IDNA) jadi FAIL per-URL
  (penyebab: URL contoh `https://rr<...>.googlevideo.com/<...>` di
  yt-dlp-download, label host kosong); URL contoh diubah jadi
  placeholder `<...>`; + 2 tes regresi. Sinkronisasi 5 skill baru ke
  README (v3.0.1), `TRIGGER_KEYWORDS` (`test_eval.py`), `docs/EVAL.md`
  §1, dan ekspektasi jumlah skill 8 → 13 (`test_frontmatter.py`,
  `test_cross_skill_consistency.py`).
- Lint akhir: **0 gagal, 0 peringatan (103 file .md)**.

## [3.0.0] — 2026-12-04 — Upgrade besar v3 (prompt upgrade v3 + Fase 0–3)

Refactor + orkestrasi menyeluruh atas perintah pemilik repo ("kalo
menurutmu bagus buat upgrade gas aja", 4 Des 2026; gerbang D1–D12
disetujui "gas semua sesuai rekomendasi"). Branch: `upgrade/skills-v3`
(dari main `d562b003`). Fase 0: `docs/UPGRADE-PLAN.md` (baseline +
gap G1–G13 terverifikasi: 8 TERBUKA / 5 TERTUTUP-SEBAGIAN / 0 TERTUTUP).
Fase 1: `docs/RESEARCH-2026-12.md`. Fase 2: upgrade per skill.
Fase 3: validasi 3 klip nyata lewat clipkit (lihat bawah + TESTING §10).
Lint akhir: **0 gagal, 0 peringatan (85 file .md)**. Suite: lihat
TESTING §9.

### Fondasi (baru)
- `tests/` (pytest 9.2.0) — 20 file uji + `conftest.py` + `README.md`;
  358 item terkumpul, 3 deselected (marker network). `run_tests.sh` +
  `pytest.ini` (default `-m "not network"`). `TMPDIR` wajib di disk
  home (suite gagal di /tmp tmpfs 512 MB — `OSError: No space left`,
  lihat TESTING §9).
- `.github/workflows/ci.yml` — lint + pytest di CI (D9, didahulukan
  sebelum P1 untuk menahan regresi).
- `docs/EVAL.md` — prompt uji per skill + kata kunci pemicu (8 skill,
  diuji `test_eval.py`).
- `tests/fixtures/` — `manifest.yaml` + `fetch-fixtures.sh` +
  `verify-fixtures.sh` + `ATTRIBUTION.md`; video TIDAK di-commit.
  Fixture CC BY terverifikasi sha256: A1 Ton Roosendaal (+ `.srt`
  Inggris = ground truth), A3 Robyn Grant, C1 Daryl Braithwaite,
  C2 Burn – 24 Bassoons.
- `config.schema.yaml` (baru) + `config.example.yaml` (diperbarui).

### Orkestrator — `clip-production` 2.2.1
- `clipkit.py` v3.0.0 (baru): satu perintah URL/moments.json → klip
  final + paket upload; `--all` batch (concurrency 1); `--resume`;
  `--source` lokal; `--find-moments`; `--layout`; `--platform` →
  preset caption otomatis (D6); `--campaign`; `--loop-mode`;
  `--encoding` (crf/bitrate); `--whisper-model` (default small).
- Script baru: `remove_deadair.py` (deteksi hening + filler, dramatic
  pause dipertahankan), `auto_punch.py` (penekanan kata kunci by
  energi), `hook_reorder.py` (reorder cold open + window hook
  terpadat), `reframe.py` (tracking pembicara + EMA smoothing +
  split-bagi-dua + blur-bg), `loop_ending.py`, `upload_package.py`.
- **Default preset caption disamakan** (temuan Fase 0 #2):
  `make_ass.py` ↔ `qa_check.py` sama-sama `cross-post`.
- Target export: H.264 High Profile 1080p SDR 8 Mbps @30 / 12 Mbps
  @60, AAC-LC 48 kHz 384 kbps, MP4 faststart (RESEARCH §1.7).
- SKILL.md 300 → 180 baris (dokumentasi pindah ke `references/`).

### Riset momen — `youtube-clipping` 2.1.0
- `find_moments.py` (baru): multi-sinyal — heatmap, energi audio,
  transkrip (SRT/words), komentar, scene change (scenedetect);
  rubrik + dimensi orisinalitas (klip tanpa edit kreatif = risiko
  FYF-ineligible / YPP-reused, bukan sekadar skor rendah); smart cut
  (awal kalimat, saran cold open); bobot config ternormalisasi.
- Kalibrasi bobot tetap prosedur (bukan angka karangan — R8).

### Editing — `editing-advanced` 2.1.0
- Library komponen Remotion (9 baru): BlurFocus, DynamicCaption,
  FreezeFrame, GrowEffect, KineticType, OverlayGraphic, PillCaption,
  ProgressBar, TiltCard. Resep baru (4): gaming-stream-reaction,
  quote-motivasi, review-produk-singkat, tutorial-before-after.
- Style preset (5 YAML): fakta-listicle, gaming-hype, musik-perform,
  podcast-clean, storytelling. `pacing_report.py` (baru).
- SFX kit (`sfx/`): `assets.yaml` per peran + lisensi (Pixabay /
  Mixkit / Freesound-CC0) + `synth_sfx.sh` fallback. Peran `hit`
  ditambahkan (lihat "Defect" di bawah).

### Strategi — `fyp-strategy` 2.0.0
- Hook library Indonesia: **33 pola** — status
  `[menunggu-review-penutur-asli]` (D12): klaim "natural" TIDAK
  ditulis `[teruji]` sampai pemilik repo mereview. `score_hook.py`
  (baru): skor + saran + penalti clickbait + varian satu variabel.
- Ambang persen universal DIHAPUS (tidak ada angka resmi).
  Playbook seri (episode 30–45 dtk, recap 2–3 dtk, cliffhanger
  spesifik, konversi Ep1→2). Jadwal 07:00+19:00 tetap eksperimen.

### QA — `clip-qa-gate` 0.2.1
- Cek caption **ukur piksel** (`caption_pixels` + `_glyph_x_range`,
  BUKAN OCR) + mock UI platform (`ui_overlay`, angka organik Fernya
  Nov 2026 + mode ketat template iklan) + cek hook heuristik +
  pacing + cek WARN "reused". Total cek terdefinisi konsisten: 20
  (temuan Fase 0 #3 — "14 cek" v2 = cara hitung lama).
- SKILL.md 278 baris; `references/qa-checks-detail.md` (baru).

### Performa — `clip-performance-loop` 0.2.0
- `import_metrics.py` + `retention_curve.py` (baru): impor CSV manual
  (D5, tanpa kredensial); retention curve → saran edit per detik;
  pemenang → `winners.md` + usulan bobot rubrik (prosedur saja).
  Pembanding = median kanal sendiri. SKILL.md 294 → 280 baris.

### Remotion — `remotion-shorts` 3.0.0
- Komposisi baru: QuoteShort, RankingShort, StoryShort,
  ReactionOverlay (total 5). `duck_music.py` (baru).
  `sync_words.py`: align dari teks naskah + interpolasi + chunk
  maks 5 kata.
- TTS ID: ElevenLabs tetap utama; **Piper `news_tts` DILARANG untuk
  konten monetisasi** (non-komersial, RESEARCH §5.1).

### Whop — `whop-clip-ship` 2.1.0
- **Bug watermark Ella DIPERBAIKI** (temuan Fase 0 #1 + D11):
  preflight lama FAIL untuk watermark apa pun kecuali `"none"`,
  termasuk `"clip-ship"` — padahal Ella mengizinkan watermark The
  Clip Ship. Kini per-campaign + regression test
  (`test_ella_clipship_watermark_allowed`).
- Preflight tambah: watermark orang lain + label AI, cek akun,
  duplikasi (ID/URL/tracker nyata), batas harian, probe file nyata.
  ROI = payout ÷ jam + 3 skenario (pesimis/realistis/optimis).
- Data campaign `last_verified: 2026-12-04` (cek live 4 Des 00:10):
  Mumford AKTIF sisa $9.649 / 58 kreator; Ella AKTIF sisa $2.478 /
  30 kreator; Slash AKTIF sisa $765 / 5 kreator (kandidat).
  "31 Mei 2026" TIDAK BISA dipakai sebagai deadline (AUDIT §15).

### Defect QA (sesudah Fase 2 — bukti TESTING §8)
- **Defect 1 — chunk caption lebar piksel (`make_ass.py`):**
  chunking lama (4 kata / 42 karakter) tidak membatasi lebar piksel
  ("whiskers because Harry" ter-render ~722 px, xmax ~x901, 39 px
  dari rail TikTok x940). Kini `MAX_CHUNK_RENDER_PX = 760` +
  `RENDER_WIDTH_FACTOR = 0.66` (faktor terukur 0,641–0,645).
  Terbukti level unit + regresi window A3 60–70. Catatan jujur:
  baseline 60–70 TIDAK mereproduksi FAIL `ui_overlay` — Defect 1
  end-to-end PASS→PASS, bukan FAIL→PASS.
- **Defect 2 — `ui_overlay` FAIL palsu (`qa_check.py`):**
  bbox piksel terlalu lebar (bulu latar ikut terhitung, x_range
  (300, 1023) padahal teks x300–500). Kini `_glyph_x_range`
  (ambang kolom + klaster terpadat menang). Terbukti FAIL→PASS
  end-to-end (a3test-01: FAIL → PASS, auto_score 19,0/19).
- **Defect 3 — peran SFX `hit` tidak ada di `assets.yaml`:**
  4 preset style + SKILL.md merujuk `hit`, hanya ada alias
  `hit`→`thump` di clipkit.py. Kini entri `hit` ditambahkan
  (bunyi sama dengan `thump`, satu file `thump.wav`).
- **Defect 4 — loudnorm two-pass divergen pada input keras
  (`loudnorm.sh`, ditemukan + diperbaiki di Fase 3):** input B1
  sudah keras (I=-16,14 LUFS, TP=-0,17 dBTP) — two-pass (measured_*
  + offset + linear) divergen: TP terukur NAIK saat --tp diturunkan
  (-1,5 -> -0,88; -2,5 -> -0,82; -3,5 -> +0,63; -4,5 -> +0,79;
  meleset 5,3 dB; 4x retry clipkit gagal). Kini fallback single-pass
  (tanpa measured/offset) bila verifikasi two-pass gagal + sekali
  lagi dengan --tp 0,5 dB lebih rendah. Terbukti: B1 resume lolos
  percobaan pertama (fallback single-pass --tp -1,5 -> I=-14,63,
  TP=-1,20); C2 juga lolos via fallback (attempt 2, --tp -2,5 ->
  I=-15,15, TP=-1,82); input normal tetap two-pass (A1, B2).
  Two-pass tetap default — single-pass tidak diganti sebagai default.

### Fase 3 — validasi 3 klip nyata (lihat TESTING §10)
- (a) Podcast A1 Ton Roosendaal (CC BY) — split-bagi-dua (D8),
  29,80 dtk, QA PASS_WITH_WARNINGS (18,5/19). Percobaan 1 gagal
  render: split-bagi-dua tidak tahan input 720p (BUG, mitigasi
  upscale window -> 1080p; kode tidak diubah).
- (b) Stream+facecam B1 Speed GTA 6 — v3-split, 10,40 dtk, QA
  PASS_WITH_WARNINGS (18,5/19). Gagal loudnorm 4x (Defect 4),
  lolos setelah fallback single-pass.
- (c) Musik C2 Burn – 24 Bassoons (CC BY, non-vokal) —
  vertical-crop, 42,00 dtk, QA PASS_WITH_WARNINGS (17/19). Hook
  dilewati (--skip-steps; Defect 5 — hook_reorder gagal di konten
  non-vokal, tidak diperbaiki di Fase 3).
- Cadangan B2 Windah COD — v3-split, 19,60 dtk, QA
  PASS_WITH_WARNINGS (18,5/19) (two-pass lulus duluan).
- Semua di-upload PRIVATE ke ClipRush Clips (judul `[TEST v3] `)
  atas perintah pemilik (revisi D10, 4 Des 2026).

### Yang BELUM (terbuka — lihat TESTING §11)
- `references/platform-specs.md` + `references/policies.md` BELUM
  diperbarui dari RESEARCH §1 (masih `last_verified: 2026-12-03`).
- Hook library ID (33 pola) menunggu review penutur asli (Rams, D12).
- Tetap terbuka: zoompan `d=1` di footage nyata; "review 24–48 jam"
  Whop; `fadewhite`/`fadeblack` xfade; safe zone organik TikTok/Reels;
  syarat Slash 200rb+ views/bulan.
- Alias SFX `hit`→`thump` di clipkit.py masih ada (redundan pasca
  Defect 3 — kandidat bersih-bersih).

## [2.0.0] — 2026-12-04 — Upgrade besar (prompt upgrade + audit fase 1)

Refactor menyeluruh atas perintah pemilik repo ("gas semua sesuai rekomendasi",
4 Des 2026). Branch: `upgrade/skills-v2`. Audit: `docs/AUDIT.md` (3 Des 2026).

### Fondasi (baru)
- `references/platform-specs.md` — durasi maks, safe zone, loudness + sumber +
  tanggal verifikasi (3 Des 2026; expires 3 Mar 2027).
- `references/policies.md` — satu sumber kebenaran hak cipta / orisinalitas /
  larangan etika; kebijakan campaign/platform menang atas taktik growth.
- `config.example.yaml` — akun/channel/path/preset caption/jadwal/TTS sebagai
  konfigurasi (bukan di teks skill).
- `scripts/lint_skills.py` — lint repo (frontmatter, tautan, privasi, campaign,
  label resep). Hasil akhir: **0 gagal, 2 peringatan** (2 SKILL.md 294–300 baris).

### Bug yang diperbaiki (dengan bukti uji — lihat docs/TESTING.md)
- **Flash putih / dip-to-black `fade in+out` SALAH TOTAL [teruji]** — video
  putih/hitam 9,87 dtk dari 10 dtk. Diganti `drawbox` + `enable='between(...)'`.
- **Speed ramp: audio tidak di-trim [teruji]** — slow-mo 0.5x menghasilkan
  video 1,97 dtk + audio 19,99 dtk (desync total). Ditambah `atrim`+`asetpts`.
  Bug ini TIDAK disebut di prompt upgrade — ditemukan audit.
- **Shake mengecilkan resolusi [teruji]** — 270x480 → 250x460 + berlaku
  sepanjang klip. Diganti segmentasi + `crop`+`scale` di segmen. `enable`
  pada `crop` GAGAL di ffmpeg 8.1.2 ("not supported") — jangan dipakai.
- **Teknik (k) editing-advanced RUSAK [teruji]** — `-loop 1` hanya di background
  + `shortest=1` → output 1 frame (0,04 dtk). Diperbaiki (loop di kedua input,
  hapus `shortest=1`) → 3,0 dtk / 75 frame.
- **loudnorm.sh: verifikasi mencetak "OK" tanpa memeriksa TP [teruji]** — file
  dengan TP terukur -0,73 dBTP lolos sebagai OK. Verifikasi kini menegakkan
  batas pengiriman (I ±2 LU, TP ≤ -1,0 dBTP). Temuan: codec AAC bisa menaikkan
  TP ~0,3 dB setelah loudnorm — set `--tp` 0,5 dB di bawah batas.
- **qa_check.py: estimasi caption mengabaikan Alignment [teruji]** — teks hook
  rata atas (MarginV=200) dihitung sebagai tepi bawah y1720 (salah). Kini
  sadar Alignment (bawah/atas/tengah); hook dilaporkan terpisah.
- **qa_check.py: contact sheet 4/5 tile hitam [teruji]** — filter `tile`
  tanpa label hanya membaca input pertama. Diganti `hstack` berlabel eksplisit.
- **qa_check.py: frame akhir gagal diekstrak [teruji]** — durasi format (audio)
  bisa lebih panjang dari video (9,80 vs 9,667 dtk). Kini pakai durasi stream
  video.
- **Karaoke template Remotion pakai scale(1.08) [diperbaiki]** — bertentangan
  dengan aturan repo (karaoke = ganti warna SAJA). Diubah ke color-only +
  padding; render ulang terverifikasi (kata terpisah jelas).

### Skill yang dipecah / ditulis ulang
- `editing-advanced`: 1.022 baris → SKILL.md 192 baris + 16 file
  `references/teknik-*.md` + `references/storytelling-3d.md` + 3 `recipes/`.
  §9 "(bukti)" → "anekdot" (skor 70→75→77→78, 1 reviewer, 4 video) +
  rubrik kuantitatif 0–5.
- `whop-clip-ship`: 410 baris → SKILL.md 251 + `references/accounts.md` +
  `references/troubleshooting.md` + `references/preflight-checklist.md` +
  `scripts/campaign_calc.py` + `scripts/preflight.py` + tracker submission.
  `campaign-rules.md`: data live 4 Des 2026 per campaign + `archive/` (kosong —
  tidak ada campaign yang diarsip di ronde ini, lihat bawah).
- `clip-production`: SKILL.md 300 baris (pipeline 8 langkah) + `transitions.md`
  463 + `layouts.md` 325 (deteksi facecam otomatis, split-bagi-dua `[draft]`,
  blur-bg, PIP, decision tree) + 5 script teruji + preset caption ASS
  (PlayRes 1080x1920 eksplisit — menutup item audit #2: FontSize=88 setara
  quirk lama, FontSize=13 eksplisit = 7 px).
- `youtube-clipping`: SKILL.md 277 baris; prosedur heatmap `[teruji]`
  (puncak 11759–11935 value=1,000 terverifikasi ulang 4 Des 2026); rubrik
  skor 7 kriteria; output `moments.json` (skema di `references/`); contoh
  spesifik pindah ke lampiran bertanggal.
- `remotion-shorts`: SKILL.md 250 baris + template Remotion yang bisa di-clone
  dan **ter-render** (1080x1920, 573/573 frame, 19,1 dtk) + tabel TTS
  (Piper vs ElevenLabs — ElevenLabs opsi resmi) + `scripts/sync_words.py`.

### Skill baru
- `clip-qa-gate`: `qa_check.py` (14 cek otomatis + contact sheet + rubrik 0–5;
  ambang total <18/30 → kembali ke edit). Teruji PASS 14/14 + 5 kasus FAIL.
- `fyp-strategy`: hook library (11 pola + sebelum/sesudah), retention,
  metadata per platform, desain eksperimen (variabel tunggal, sampel ≥5,
  keputusan median ≥5 poin). Jadwal 07:00+19:00 = default + variabel eksperimen.
- `clip-performance-loop`: template metrik, analisis mingguan,
  `analyze_metrics.py` (teruji di CSV sintetis).

### Koreksi dari cek live 4 Des 2026 (menggantikan rekomendasi audit §12c)
- Audit merekomendasikan arsip Mumford (deadline brief 31 Mei 2026 lewat).
  **Cek live membuktikan rekomendasi itu salah: ketiganya AKTIF.**
  Mumford: AKTIF, sisa budget $9.649, 58 kreator, deadline `[perlu-verifikasi]`
  (brief bilang 31 Mei 2026 tapi campaign live + budget terpakai).
  Ella: AKTIF, sisa $2.478, 30 kreator. Slash: AKTIF, tetap KANDIDAT,
  sisa $765, 5 kreator, syarat 200rb+ views/bulan `[perlu-verifikasi]`.
  Tidak ada campaign yang diarsip di ronde ini.

### Yang BELUM bisa diverifikasi (terbuka — lihat docs/AUDIT.md §11)
- Zoompan `d=1` di footage nyata; ASS PlayRes eksplisit di klip nyata
  (keterbacaan di atas gameplay ramai); safe zone organik per platform;
  bitrate/batas ukuran file organik; deadline ketiga campaign; aturan
  reused/unoriginal terbaru; TikTok Studio 30 vs 60 mnt; −14 LUFS resmi;
  statistik Montserrat "61%/34,8%"; "review 24–48 jam" Whop; `fadewhite`/
  `fadeblack` xfade; split-bagi-dua di klip podcast nyata (masih `[draft]`);
  `sync_words.py` model `small` di audio TTS nyata.

## [1.0.0] — 2026-12-03 — Rilis awal
- Skill pack awal: whop-clip-ship, clip-production, editing-advanced (14 teknik),
  youtube-clipping, remotion-shorts (+ shopee-affiliate + social-engagement —
  dipindah ke repo `affiliate-social-skills` pada hari yang sama; repo ini fokus
  clipping + editing video).
- De-identifikasi: semua email + nama akun/channel pribadi dihapus (repo publik).
