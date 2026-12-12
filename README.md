# clip-agent-skills

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

Skill pack untuk AI agent (Muse atau agent lain) yang mengerjakan **Whop Clip Ship clipping** dan **editing video short-form**. Clone repo ini, baca file `SKILL.md` yang relevan, dan kerjakan sesuai panduannya.

```bash
git clone https://github.com/devcoderama/clip-agent-skills.git
```

> **Kejujuran status:** setiap resep teknis di repo ini berlabel `[teruji]` (dijalankan + diukur sendiri), `[dari-repo]` (klaim lama, belum diuji ulang), atau `[perlu-verifikasi]`. Tidak ada yang menjamin FYP/viral — yang ada adalah sinyal terukur + loop pengukuran. Bukti uji lengkap ada di [`docs/TESTING.md`](docs/TESTING.md); audit fase 1 ada di [`docs/AUDIT.md`](docs/AUDIT.md); audit fase 2 (v3.0.0) sebagai addendum di akhir `docs/AUDIT.md`. Versi Inggris ringkas: [`README.en.md`](README.en.md).

## clipcore — install first (Rust core)

Deterministic work (karaoke ASS, loudness, QA, preflight, enhance) runs in
one small Rust binary so the agent model spends tokens on decisions, not
arithmetic. Skill files are written in English to save tokens; **always reply
to the user in the user's language**. Clip content (titles, hooks, comments,
descriptions) stays in the audience's language.

```bash
# needs: Rust toolchain (cargo), ffmpeg + ffprobe on PATH
cd core && cargo build --release
cp target/release/clipcore ~/.local/bin/   # any dir on PATH
clipcore --help
```

Commands: `ass`, `loudness`, `qa`, `preflight`, `enhance`. Short PASS/FAIL
output by default, `--json` for machines, exit 0 pass / 1 fail / 2 usage
error. Full guide: [`core/README.md`](core/README.md) and
`skills/clip-production/SKILL.md` §4b (includes the manual fallback when the
binary is unavailable).

## Alur kerja end-to-end (v3.0.0)

```
youtube-clipping (riset momen → moments.json)
  → clip-production / clipkit (orkestrator: fetch → window → transkripsi
    → dead-air → hook → punch → reframe → caption → render → loudnorm
    → qa → paket upload)
  → clip-qa-gate (qa_check.py + contact sheet + rubrik — PASS baru upload)
  → fyp-strategy (hook, metadata, desain eksperimen posting)
  → clip-performance-loop (catat metrik → analisis mingguan → putuskan
    lagi/hentikan/uji — pemenang mengalir balik ke moments + hook)
editing-advanced + remotion-shorts = teknik + template untuk langkah produksi.
whop-clip-ship = alur campaign berbayar (aturan campaign menang atas taktik growth).
```

`clipkit.py` adalah orkestrator v3: satu perintah menjalankan seluruh
pipeline produksi dari `moments.json`, membaca `config.yaml`, menyimpan
log per langkah, dan bisa dilanjutkan (`resume`) bila berhenti di tengah
jalan — dokumentasi lengkap: `skills/clip-production/references/clipkit.md`.
Tanpa clipkit, pipeline yang sama bisa dijalankan manual langkah per
langkah — lihat `skills/clip-production/SKILL.md` §4.

## Quickstart 5 menit — 1 klip pertama

1. **Clone + config.** Salin [`config.example.yaml`](config.example.yaml)
   ke `config.yaml` (jangan commit `config.yaml` bila berisi data asli)
   dan isi akun, channel, path tool, preset caption, dan jadwal posting.
   **Jangan tulis email, nama akun, atau path pribadi asli di dalam teks
   skill** — semua itu hidup di config.
2. **Cari momen.** Baca `skills/youtube-clipping/SKILL.md`, lalu jalankan
   riset momen dari satu video/stream sampai keluar `moments.json`
   (5–10 kandidat terurut + skor). `clipkit.py --find-moments --url ...`
   bisa membuat `moments.json` itu otomatis.
3. **Produksi 1 klip via clipkit.** Dari `moments.json`, jalankan
   orkestrator untuk kandidat pertama:

   ```bash
   python3 skills/clip-production/scripts/clipkit.py \
     --moments moments.json --url "https://www.youtube.com/watch?v=XXXX" \
     --out-dir work/klip-01 --style gaming-hype --platform auto
   ```

   Opsi `--style <nama>` memilih preset editing-advanced
   (`podcast-clean`, `gaming-hype`, `fakta-listicle`, `musik-perform`,
   `storytelling` — lihat `skills/editing-advanced/styles/README.md`).
   `--all` memproses semua momen di `moments.json` berurutan (batch);
   `--source file.mp4` memakai file lokal tanpa download. Render lama:
   jalankan detached (`nohup ... > run.log 2>&1 &`) — jangan jalankan
   dua clipkit bersamaan (RAM ketat). Keluaran per klip: klip `1080x1920`
   + caption ASS + `upload-package/` (judul, deskripsi, hashtag, cover)
   + laporan QA.
4. **QA gate — PASS baru upload.** Jalankan gerbang QA sebelum posting:

   ```bash
   python3 skills/clip-qa-gate/scripts/qa_check.py klip_final.mp4 \
     --ass caption.ass --moments moments.json --platform auto
   ```

   Perbaiki SEMUA FAIL (durasi, resolusi, caption di safe zone, loudness,
   kepatuhan campaign). Cek `hook_auto`/`pacing` hanya WARN — nilai akhir
   tetap rubrik manual 0–5 (total <18/30 → kembali ke edit).
5. **Posting + catat.** Posting ke platform yang ditentukan (upload lewat
   browser — YouTube Studio / Instagram web / TikTok), lalu catat metrik
   awal di `skills/clip-performance-loop/templates/metrics-log.csv` dan
   submit ke Content Rewards bila klip campaign (lihat
   `skills/whop-clip-ship/SKILL.md`).
6. **Pasang jadwal auto-update (WAJIB, langsung setelah install).**
   Skill pack ini terus berubah — pasang jadwal berulang (cron /
   scheduled job, 1× sehari, pagi) yang `git pull` repo ini + jalankan
   lint. Instruksi lengkap: [`docs/AUTO-UPDATE.md`](docs/AUTO-UPDATE.md).

## Daftar skill (v3.1.0)

| Skill | Versi | Path | Isi |
|---|---|---|---|
| `clip-production` | 2.3.0 | `skills/clip-production/SKILL.md` | Pipeline render: download → transkripsi word-level → reframe → caption ASS (PlayRes eksplisit) → render → loudnorm; + `scripts/` yang sudah diuji + `clipkit.py` (orkestrator) |
| `editing-advanced` | 2.2.0 | `skills/editing-advanced/SKILL.md` | 16 teknik (a)–(p) + storytelling 3D + resep per jenis video; detail tiap teknik di `references/`; `styles/*.yaml` + SFX kit |
| `youtube-clipping` | 2.2.0 | `skills/youtube-clipping/SKILL.md` | Cari momen viral: prosedur heatmap `[teruji]`, rubrik skor 7 kriteria, `find_moments.py` multi-sinyal, output `moments.json` |
| `remotion-shorts` | 3.0.0 | `skills/remotion-shorts/SKILL.md` | Shorts narasi: 5 komposisi Remotion yang bisa di-clone + **ter-render**, tabel TTS (Piper vs ElevenLabs), rumus naskah, `sources.md` |
| `fyp-strategy` | 2.2.0 | `skills/fyp-strategy/SKILL.md` | Distribusi jujur + terukur: hook library 34 pola, retention, metadata per platform, desain eksperimen, playbook seri |
| `clip-qa-gate` | 0.2.2 | `skills/clip-qa-gate/SKILL.md` | Gerbang QA otomatis sebelum upload: `qa_check.py` (20 nama cek: 14 lama + 6 baru, ukur piksel caption + overlay UI) + contact sheet + rubrik 0–5 |
| `clip-performance-loop` | 0.3.0 | `skills/clip-performance-loop/SKILL.md` | Belajar dari data: template metrik, impor CSV Analytics/TikTok/IG, retention curve, analisis mingguan, `winners.md` otomatis |
| `whop-clip-ship` | 2.3.0 | `skills/whop-clip-ship/SKILL.md` | Workflow: cari campaign, join, baca rules, produksi klip, posting, submit ke Content Rewards (aturan 15 jam) |
| `ffmpeg-cut-export` | 3.0.1 | `skills/ffmpeg-cut-export/SKILL.md` | Cookbook FFmpeg: potong/trim, scale/crop 5 layout, encode H.264 + AAC, verifikasi ffprobe, loudnorm EBU R128; perintah dari `render_clip.sh`/`loudnorm.sh` asli |
| `hyperframes-graphics` | 3.0.1 | `skills/hyperframes-graphics/SKILL.md` | Motion graphics dari HTML (HeyGen HyperFrames): judul animasi, lower third, overlay gerak untuk klip statis; render nyata `burn-title.mp4` 1080x1920 |
| `openverse-audio` | 3.0.2 | `skills/openverse-audio/SKILL.md` | Cari + unduh audio berlisensi terbuka (SFX & musik latar) via API Openverse (tanpa key); aturan lisensi cc0/commercial, skip ND |
| `whisper-subtitles` | 3.0.1 | `skills/whisper-subtitles/SKILL.md` | Transkripsi word-level + subtitle karaoke/ASS pakai faster-whisper; `words.json` untuk caption, hook, punch; aturan 16 kHz + jebakan 1,378x |
| `yt-dlp-download` | 3.0.1 | `skills/yt-dlp-download/SKILL.md` | Download sumber + referensi video/audio dengan yt-dlp; format DASH, section, ekstraksi audio 16 kHz; fallback lokal |
| `multi-speaker-tracker` | 3.0.2 | `skills/multi-speaker-tracker/SKILL.md` | Face tracking podcast 2+ orang → klip vertikal: YuNet 5 fps, crop-x kontinu + snap-on-cut, single terpusat vs split saat bicara barengan, hard cut, caption ASS + SFX whoosh; resep teruji v1–v7 |
| `konten-com` | 1.3.0 | `skills/konten-com/SKILL.md` | Workflow: pilih campaign konten.com, baca brief, produksi klip dari materi resmi, posting di KlipIndo, submit setelah min views dalam 15 jam (dalam 24 jam), pantau review admin |

File pendukung per skill: `skills/whop-clip-ship/campaign-rules.md` (aturan
detail per campaign — Mumford, Ella, Slash — `last_verified` 4 Des 2026 +
kalkulator ROI + preflight + tracker), `skills/clip-production/layouts.md`
(v3 split, vertical crop, split bagi dua `[draft]`, blur-bg, PIP + decision
tree + deteksi facecam otomatis), `skills/clip-production/transitions.md`
(katalog transisi + resep ffmpeg `[teruji]` + SFX kit + ducking).

Spesifikasi platform + kebijakan (satu sumber kebenaran): [`references/platform-specs.md`](references/platform-specs.md), [`references/policies.md`](references/policies.md).

## Jalur kerja lain

### Whop Clip Ship (clipping berbayar)
1. Baca `skills/whop-clip-ship/SKILL.md` — siapkan akun Whop + Content Rewards, hubungkan TikTok/Instagram/YouTube.
2. Cari campaign, baca aturannya di `skills/whop-clip-ship/campaign-rules.md` (cek `last_verified`; bila sudah >120 hari, cek live dulu). Hitung kelayakan + ROI dengan `scripts/campaign_calc.py`.
3. Produksi klip dengan `skills/clip-production/SKILL.md` (riset momen di `skills/youtube-clipping/SKILL.md`; teknik lanjutan di `skills/editing-advanced/SKILL.md`).
4. Jalankan `skills/clip-qa-gate/` (`qa_check.py`) — PASS baru posting. Cek preflight campaign (`scripts/preflight.py`) sebelum submit.
5. Posting ke platform yang ditentukan, lalu submit via Content Rewards. Catat di tracker + `clip-performance-loop`.

### Shorts narasi (fakta listicle)
1. Baca `skills/remotion-shorts/SKILL.md` — clone `template/`, isi naskah + `sources.md`.
2. Narasi: ElevenLabs (utama, komersial) atau Piper (draf internal saja — voice `news_tts` non-komersial). Sinkronisasi timing kata: `scripts/sync_words.py`.
3. Render template, verifikasi frame, jalankan `clip-qa-gate` sebelum upload (PRIVATE dulu + review).

## Konfigurasi

Salin [`config.example.yaml`](config.example.yaml) ke `config.yaml` (jangan commit `config.yaml` bila berisi data asli) dan isi dengan nilai kamu: akun, channel, path tool, preset caption, jadwal posting, TTS, bobot `find_moments`, dan bagian pipeline clipkit. **Jangan tulis email, nama akun, atau path pribadi asli di dalam teks skill** — semua itu hidup di config.

## Prasyarat umum

- **Akun:** Whop + Content Rewards (clipping), YouTube (upload Shorts).
- **Tooling (produksi klip):** `yt-dlp`, `ffmpeg` 8.x, `faster-whisper`, Python 3.12, Node.js 24 + Remotion 4.0 (untuk Shorts narasi). Versi + `last_verified` ada di `config.example.yaml`.
- **Browser:** tugas upload/posting dilakukan lewat browser (YouTube Studio, Instagram web, TikTok, Content Rewards). Sesi login bisa kadaluarsa — pemilik akun yang login ulang. Agent tidak pernah menyimpan/menebak/mengirim ulang kode login/OTP.

## Pengujian + lint

```bash
python3 scripts/lint_skills.py   # harus 0 gagal (lihat docs/TESTING.md)
./run_tests.sh                   # full suite pytest (lihat tests/README.md)
```

Lint memeriksa: frontmatter `name`/`description` + `SKILL.md` ≤300 baris; tautan relatif valid; tanpa path/email pribadi; campaign punya `status` + `last_verified` dan tidak kedaluwarsa di bagian aktif; setiap resep ffmpeg/yt-dlp/Remotion punya label status; **(v3.0.0)** resep baru (ffprobe, `npx remotion`, scenedetect) juga wajib berlabel (WARN bila tidak); setiap `last_verified` yang >120 hari (WARN); **larangan klaim jaminan FYP/viral — "pasti FYP", "pasti viral", "dijamin viral", "pasti masuk FYP" dan variannya (FAIL)**. Evaluasi pemicu skill: [`docs/EVAL.md`](docs/EVAL.md).

## Aturan emas (berlaku di semua skill)

1. **Jangan posting ulang** bagian yang sudah ada — rekonsiliasi dulu, duplikat lebih buruk daripada telat.
2. **Caption/teks selalu verbatim** dari file captions yang sudah disiapkan.
3. **Jangan klaim palsu** (views, followers, atau apa pun) — risiko penolakan + akun di-flag.
4. **Verifikasi hasil posting** di halaman publik sebelum menganggap selesai.
5. **Kalau satu langkah gagal, laporkan langkahnya dan state-nya, jangan retry di run yang sama.**
6. **Tidak ada yang menjamin FYP/viral.** Tulis "meningkatkan peluang" + cara mengukurnya.
7. **Kebijakan campaign & platform menang** atas taktik growth apa pun. Bila bertentangan, ikuti campaign/platform.
8. **Setiap resep baru wajib berlabel status** `[teruji]` / `[dari-repo]` / `[perlu-verifikasi]` — resep tanpa label ditolak lint.
9. **`last_verified` yang sudah >120 hari harus dicek ulang** sebelum dipakai sebagai fakta.
10. **1 channel YouTube = 1 profile browser (aturan tetap).** Setiap channel punya SATU profile browser khusus (ID di `config.yaml` → `browser_profiles`); jangan pakai profile yang sama untuk 2 channel dan jangan "Ganti akun" di dalam satu profile — YouTube menganggapnya spam dan menekan trafik views. Berlaku untuk semua kerja YouTube: upload, hapus video, balas komentar, branding, dan semua manajemen YouTube Studio.

## Dokumen

| Dokumen | Isi |
|---|---|
| [`docs/AUTO-UPDATE.md`](docs/AUTO-UPDATE.md) | Jadwal update otomatis: AI yang memasang skill ini wajib langsung pasang jadwal berulang (1× sehari) untuk `git pull` versi terbaru |
| [`docs/SHEETS-FORMAT.md`](docs/SHEETS-FORMAT.md) | Format Google Sheets: kolom + aturan Daftar Channel YouTube dan Laporan Harian (baca/tulis via `hatch_gws_cli`), termasuk kolom Tgl Status + Tgl Cair |
| [`docs/AUDIT.md`](docs/AUDIT.md) | Audit fase 1 (3 Des 2026) + koreksi cek live + addendum fase 2 (v3.0.0, 4 Des 2026) |
| [`docs/UPGRADE-PLAN.md`](docs/UPGRADE-PLAN.md) | Rencana upgrade v2 → v3: gap G1–G13, urutan kerja, keputusan pemilik repo |
| [`docs/RESEARCH-2026-12.md`](docs/RESEARCH-2026-12.md) | Riset fase 1: spesifikasi + kebijakan platform terbaru, sinyal ranking resmi, tooling lokal, TTS/SFX berlisensi |
| [`docs/RESEARCH-SHORTS-VIEWS-2026-12.md`](docs/RESEARCH-SHORTS-VIEWS-2026-12.md) | Riset 11 Des 2026: kenapa Shorts stuck di views kecil + cara meningkatkan peluang views meledak (aturan orisinalitas 1 Okt 2026, hook, durasi 11–25 dtk, vonis 48 jam) |
| [`docs/TESTING.md`](docs/TESTING.md) | Log perintah yang diuji + hasil ukur |
| [`docs/EVAL.md`](docs/EVAL.md) | Evaluasi pemicu skill: 5–10 prompt uji per skill + hasil verifikasi deskripsi frontmatter |
| [`CHANGELOG.md`](CHANGELOG.md) | Riwayat perubahan per versi |
| [`tests/README.md`](tests/README.md) | Cara menjalankan + menambah test pytest |

## Struktur repo

```
clip-agent-skills/
├── README.md                  # file ini
├── README.en.md               # ringkasan Bahasa Inggris
├── CHANGELOG.md               # riwayat perubahan per versi
├── config.example.yaml        # contoh konfigurasi (akun/channel/path/preset)
├── run_tests.sh               # pembungkus pytest (set PYTHONPATH user-site)
├── docs/
│   ├── AUTO-UPDATE.md           # jadwal update otomatis (pasang langsung setelah install)
│   ├── SHEETS-FORMAT.md         # format Google Sheets Daftar Channel + Laporan Harian
│   ├── AUDIT.md               # audit fase 1 (3 Des 2026) + addendum fase 2
│   ├── EVAL.md                # evaluasi pemicu skill (v3.0.0)
│   ├── RESEARCH-2026-12.md    # riset fase 1
│   ├── TESTING.md             # log perintah yang diuji + hasil ukur
│   └── UPGRADE-PLAN.md        # rencana upgrade v2 → v3
├── references/
│   ├── platform-specs.md      # durasi maks, safe zone, loudness + sumber + tanggal
│   └── policies.md            # hak cipta, orisinalitas, larangan etika
├── scripts/
│   └── lint_skills.py         # lint repo (frontmatter, tautan, privasi, campaign,
│                              #   label resep, last_verified, larangan klaim jaminan)
├── tests/                     # pytest: lint, frontmatter, skrip, eval, konsistensi
└── skills/
    ├── whop-clip-ship/        # clipping berbayar (Whop) + campaign-rules + archive + scripts
    ├── clip-production/       # pipeline render + layouts + transitions + scripts + clipkit
    ├── editing-advanced/      # 16 teknik (references/) + storytelling 3D + recipes/ + styles/ + sfx/
    ├── youtube-clipping/      # riset momen viral + find_moments.py + moments.json
    ├── remotion-shorts/       # Shorts narasi + 5 komposisi + template Remotion + sync_words.py
    ├── fyp-strategy/          # strategi distribusi + hook library 33 pola + score_hook.py
    ├── clip-qa-gate/          # qa_check.py (20 cek) + contact sheet + rubrik
    └── clip-performance-loop/ # template metrik + impor + retention curve + analyze_metrics.py
```

## Skill terkait

Untuk skill **affiliate marketing dan sosial media** (Shopee affiliate, engagement IG/Threads/Facebook), lihat repo terpisah: https://github.com/devcoderama/affiliate-social-skills

## Lisensi

Proyek ini dilisensikan di bawah **MIT License** — lihat [`LICENSE`](LICENSE).

Artinya: siapa pun boleh memakai, menyalin, mengubah, dan mendistribusikan skill pack ini — untuk **pribadi, komersial, maupun grup usaha** — termasuk menjual produk atau jasa yang dibuat dengannya. Satu-satunya syarat: **sertakan pemberitahuan hak cipta + teks lisensi ini** di setiap salinan atau bagian substansial. Tidak ada garansi apa pun (lihat teks lisensi).

Konten contoh (judul, lirik, nama campaign) adalah milik pemegang hak masing-masing; patuhi aturan platform dan hak cipta saat menggunakannya.
