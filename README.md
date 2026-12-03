# clip-agent-skills

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

Skill pack untuk AI agent (Muse atau agent lain) yang mengerjakan **Whop Clip Ship clipping** dan **editing video short-form**. Clone repo ini, baca file `SKILL.md` yang relevan, dan kerjakan sesuai panduannya.

```bash
git clone https://github.com/devcoderama/clip-agent-skills.git
```

> **Kejujuran status:** setiap resep teknis di repo ini berlabel `[teruji]` (dijalankan + diukur sendiri), `[dari-repo]` (klaim lama, belum diuji ulang), atau `[perlu-verifikasi]`. Tidak ada yang menjamin FYP/viral — yang ada adalah sinyal terukur + loop pengukuran. Bukti uji lengkap ada di [`docs/TESTING.md`](docs/TESTING.md); audit fase 1 ada di [`docs/AUDIT.md`](docs/AUDIT.md).

## Alur kerja end-to-end

```
youtube-clipping (riset momen → moments.json)
  → clip-production (download → transkripsi → reframe → caption ASS → render → loudnorm)
  → clip-qa-gate (qa_check.py + contact sheet + rubrik — PASS baru upload)
  → fyp-strategy (hook, metadata, desain eksperimen posting)
  → clip-performance-loop (catat metrik → analisis mingguan → putuskan lagi/hentikan/uji)
editing-advanced + remotion-shorts = teknik + template untuk langkah produksi.
whop-clip-ship = alur campaign berbayar (aturan campaign menang atas taktik growth).
```

## Daftar skill

| Skill | Path | Isi |
|---|---|---|
| **Whop Clip Ship** | `skills/whop-clip-ship/SKILL.md` | Workflow: cari campaign, join, baca rules, produksi klip, posting, submit ke Content Rewards |
| Aturan campaign | `skills/whop-clip-ship/campaign-rules.md` | Aturan detail per campaign (Mumford, Ella, Slash — `last_verified` 4 Des 2026) + kalkulator + preflight + tracker |
| **Produksi klip** | `skills/clip-production/SKILL.md` | Pipeline render: download → transkripsi word-level → reframe → caption ASS (PlayRes eksplisit) → render → loudnorm; + `scripts/` yang sudah diuji |
| Layout klip | `skills/clip-production/layouts.md` | v3 split (facecam), vertical crop, split bagi dua `[draft]`, blur-bg, PIP + decision tree + deteksi facecam otomatis |
| Transisi klip | `skills/clip-production/transitions.md` | Katalog transisi + resep ffmpeg `[teruji]` (flash/dip drawbox, shake tersegmentasi, speed ramp + atrim) + SFX kit + ducking |
| **Editing lanjutan** | `skills/editing-advanced/SKILL.md` | 16 teknik (a)–(p) + storytelling 3D + resep per jenis video; detail tiap teknik di `references/` |
| **Riset YouTube clipping** | `skills/youtube-clipping/SKILL.md` | Cari momen viral: prosedur heatmap `[teruji]`, rubrik skor 7 kriteria, output `moments.json` |
| **Remotion Shorts** | `skills/remotion-shorts/SKILL.md` | Shorts narasi: template Remotion yang bisa di-clone + **ter-render**, tabel TTS (Piper vs ElevenLabs), rumus naskah, `sources.md` |
| **Strategi FYP** | `skills/fyp-strategy/SKILL.md` | Distribusi jujur + terukur: hook library, retention, metadata per platform, desain eksperimen |
| **QA Gate** | `skills/clip-qa-gate/SKILL.md` | Gerbang QA otomatis sebelum upload: `qa_check.py` + contact sheet + rubrik 0–5 |
| **Performance Loop** | `skills/clip-performance-loop/SKILL.md` | Belajar dari data: template metrik, analisis mingguan, `analyze_metrics.py` |

Spesifikasi platform + kebijakan (satu sumber kebenaran): [`references/platform-specs.md`](references/platform-specs.md), [`references/policies.md`](references/policies.md).

## Mulai cepat

### Whop Clip Ship (clipping berbayar)
1. Baca `skills/whop-clip-ship/SKILL.md` — siapkan akun Whop + Content Rewards, hubungkan TikTok/Instagram/YouTube.
2. Cari campaign, baca aturannya di `skills/whop-clip-ship/campaign-rules.md` (cek `last_verified`; bila sudah >120 hari, cek live dulu). Hitung kelayakan dengan `scripts/campaign_calc.py`.
3. Produksi klip dengan `skills/clip-production/SKILL.md` (riset momen di `skills/youtube-clipping/SKILL.md`; teknik lanjutan di `skills/editing-advanced/SKILL.md`).
4. Jalankan `skills/clip-qa-gate/` (`qa_check.py`) — PASS baru posting. Cek preflight campaign sebelum submit.
5. Posting ke platform yang ditentukan, lalu submit via Content Rewards. Catat di tracker + `clip-performance-loop`.

### Shorts narasi (fakta listicle)
1. Baca `skills/remotion-shorts/SKILL.md` — clone `template/`, isi naskah + `sources.md`.
2. Narasi: Piper (lokal) atau ElevenLabs (voice bawaan — periksa lisensi voice). Sinkronisasi timing kata: `scripts/sync_words.py`.
3. Render template, verifikasi frame, jalankan `clip-qa-gate` sebelum upload (PRIVATE dulu + review).

## Konfigurasi

Salin [`config.example.yaml`](config.example.yaml) ke `config.yaml` (jangan commit `config.yaml` bila berisi data asli) dan isi dengan nilai kamu: akun, channel, path tool, preset caption, jadwal posting, TTS. **Jangan tulis email, nama akun, atau path pribadi asli di dalam teks skill** — semua itu hidup di config.

## Prasyarat umum

- **Akun:** Whop + Content Rewards (clipping), YouTube (upload Shorts).
- **Tooling (produksi klip):** `yt-dlp`, `ffmpeg` 8.x, `faster-whisper`, Python 3.12, Node.js 24 + Remotion 4.0 (untuk Shorts narasi). Versi + `last_verified` ada di `config.example.yaml`.
- **Browser:** tugas upload/posting dilakukan lewat browser (YouTube Studio, Instagram web, TikTok, Content Rewards). Sesi login bisa kadaluarsa — pemilik akun yang login ulang. Agent tidak pernah menyimpan/menebak/mengirim ulang kode login/OTP.

## Pengujian + lint

```bash
python3 scripts/lint_skills.py   # harus 0 gagal (lihat docs/TESTING.md)
```

Lint memeriksa: frontmatter `name`/`description` + `SKILL.md` ≤300 baris; tautan relatif valid; tanpa path/email pribadi; campaign punya `status` + `last_verified` dan tidak kedaluwarsa di bagian aktif; setiap resep ffmpeg/yt-dlp/Remotion punya label status.

## Aturan emas (berlaku di semua skill)

1. **Jangan posting ulang** bagian yang sudah ada — rekonsiliasi dulu, duplikat lebih buruk daripada telat.
2. **Caption/teks selalu verbatim** dari file captions yang sudah disiapkan.
3. **Jangan klaim palsu** (views, followers, atau apa pun) — risiko penolakan + akun di-flag.
4. **Verifikasi hasil posting** di halaman publik sebelum menganggap selesai.
5. **Kalau satu langkah gagal, laporkan langkahnya dan state-nya, jangan retry di run yang sama.**
6. **Tidak ada yang menjamin FYP/viral.** Tulis "meningkatkan peluang" + cara mengukurnya.

## Struktur repo

```
clip-agent-skills/
├── README.md                  # file ini
├── CHANGELOG.md               # riwayat perubahan per versi
├── config.example.yaml        # contoh konfigurasi (akun/channel/path/preset)
├── docs/
│   ├── AUDIT.md               # audit fase 1 (3 Des 2026) + koreksi cek live
│   └── TESTING.md             # log perintah yang diuji + hasil ukur
├── references/
│   ├── platform-specs.md      # durasi maks, safe zone, loudness + sumber + tanggal
│   └── policies.md            # hak cipta, orisinalitas, larangan etika
├── scripts/
│   └── lint_skills.py         # lint repo (frontmatter, tautan, privasi, campaign, label resep)
└── skills/
    ├── whop-clip-ship/        # clipping berbayar (Whop) + campaign-rules + archive + scripts
    ├── clip-production/       # pipeline render + layouts + transitions + scripts + examples
    ├── editing-advanced/      # 16 teknik (references/) + storytelling 3D + recipes/
    ├── youtube-clipping/      # riset momen viral + moments.json + lampiran bertanggal
    ├── remotion-shorts/       # Shorts narasi + template Remotion + sync_words.py
    ├── fyp-strategy/          # strategi distribusi + hook library + metadata playbook
    ├── clip-qa-gate/          # qa_check.py + contact sheet + rubrik
    └── clip-performance-loop/ # template metrik + analisis mingguan + analyze_metrics.py
```

## Skill terkait

Untuk skill **affiliate marketing dan sosial media** (Shopee affiliate, engagement IG/Threads/Facebook), lihat repo terpisah: https://github.com/devcoderama/affiliate-social-skills

## Lisensi

Proyek ini dilisensikan di bawah **MIT License** — lihat [`LICENSE`](LICENSE).

Artinya: siapa pun boleh memakai, menyalin, mengubah, dan mendistribusikan skill pack ini — untuk **pribadi, komersial, maupun grup usaha** — termasuk menjual produk atau jasa yang dibuat dengannya. Satu-satunya syarat: **sertakan pemberitahuan hak cipta + teks lisensi ini** di setiap salinan atau bagian substansial. Tidak ada garansi apa pun (lihat teks lisensi).

Konten contoh (judul, lirik, nama campaign) adalah milik pemegang hak masing-masing; patuhi aturan platform dan hak cipta saat menggunakannya.
