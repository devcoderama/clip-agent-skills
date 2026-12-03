# clip-agent-skills

Skill pack untuk AI agent (Muse atau agent lain) yang mengerjakan **Whop Clip Ship clipping** dan **Shopee affiliate posting di sosial media**. Clone repo ini, baca file `SKILL.md` yang relevan, dan kerjakan sesuai panduannya.

```bash
git clone https://github.com/devcoderama/clip-agent-skills.git
```

> Semua skill ditulis dari pengalaman nyata (Des 2026) — angka, aturan, command, dan URL di dalamnya sudah terverifikasi di lapangan. Kalau ada yang sudah berubah di platform, cek dulu di sumber aslinya sebelum menebak.

## Daftar skill

| Skill | Path | Isi |
|---|---|---|
| **Whop Clip Ship** | `skills/whop-clip-ship/SKILL.md` | Workflow lengkap: cari campaign, join, baca rules, produksi klip, posting, submit ke Content Rewards |
| Aturan campaign | `skills/whop-clip-ship/campaign-rules.md` | Aturan detail per campaign (Mumford, Ella, Slash) + aturan umum + tabel rate/budget |
| **Produksi klip** | `skills/clip-production/SKILL.md` | Render klip: yt-dlp, faster-whisper, ffmpeg, subtitle, verifikasi frame, upload |
| Layout klip | `skills/clip-production/layouts.md` | v3 split (facecam), vertical crop, split bagi dua (podcast) + kapan pakai yang mana |
| Transisi klip | `skills/clip-production/transitions.md` | Transisi gaya video AI: zoom punch-in, whip pan, flash, speed ramp, blur, shake, glitch + resep ffmpeg & Remotion + SFX |
| **Editing lanjutan** | `skills/editing-advanced/SKILL.md` | 14 teknik editing dari referensi (kinetic typography, B-roll takeover, mockup UI, matchcut split screen, freeze frame, grow effect, caption dinamis + safe zone) + resep per jenis video + format storytelling 3D (problem → solusi, cross-section, progressive reveal) + checklist |
| **Riset YouTube clipping** | `skills/youtube-clipping/SKILL.md` | Cari momen viral: heatmap, transkripsi, pilih window 40–47 detik |
| **Shopee affiliate** | `skills/shopee-affiliate/SKILL.md` | Pipeline posting IG + Threads (rotasi produk/konten tiap 3 jam, antrean, rekonsiliasi) |
| Linktree | `skills/shopee-affiliate/linktree.md` | Kelola link Linktree (tambah + verifikasi halaman publik) |
| **Engagement sosmed** | `skills/social-engagement/SKILL.md` | Engagement IG/Threads (komentar, reply-back) + masalah umum (blokir, verifikasi HP, checkpoint) |
| **Remotion Shorts** | `skills/remotion-shorts/SKILL.md` | Shorts gaya fakta unik: Remotion + Piper TTS, karaoke caption, overlay, aturan ganti scene |

## Mulai cepat

### Whop Clip Ship (clipping berbayar)
1. Baca `skills/whop-clip-ship/SKILL.md` — siapkan akun Whop + Content Rewards, hubungkan TikTok/Instagram/YouTube.
2. Cari campaign di The Clip Ship, baca aturannya di `skills/whop-clip-ship/campaign-rules.md`.
3. Produksi klip dengan `skills/clip-production/SKILL.md` (render + layout di `layouts.md`, transisi di `transitions.md`, riset momen di `skills/youtube-clipping/SKILL.md`). Untuk teknik editing lanjutan (tipografi kinetik, B-roll takeover, mockup UI, matchcut, freeze frame, grow effect, caption dinamis) — lihat `skills/editing-advanced/SKILL.md`.
4. Posting ke platform yang ditentukan, lalu submit via Content Rewards. Review 24–48 jam; views dihitung setelah disetujui.

### Shopee affiliate (posting otomatis)
1. Baca `skills/shopee-affiliate/SKILL.md` — pahami rotasi produk/konten, struktur `queue.json` / `content-queue.json`, dan aturan rekonsiliasi (jangan posting ulang yang sudah ada).
2. Caption selalu VERBATIM dari `products/<slug>/captions.md` atau `content/<slug>/captions.md`.
3. Linktree dikelola lewat `skills/shopee-affiliate/linktree.md`.
4. Engagement jalan terpisah — lihat `skills/social-engagement/SKILL.md`.

## Prasyarat umum

- **Akun:** Whop + Content Rewards (clipping), Instagram/Threads + Linktree (affiliate), YouTube (upload Shorts).
- **Tooling (produksi klip):** `yt-dlp`, `ffmpeg`, `faster-whisper`, Python 3.12, Node.js 24 + Remotion 4.0 (untuk Shorts narasi).
- **Browser:** tugas upload/posting dilakukan lewat browser (YouTube Studio, Instagram web, TikTok, Content Rewards). Sesi login bisa kadaluarsa — pemilik akun yang login ulang.

## Aturan emas (berlaku di semua skill)

1. **Jangan posting ulang** bagian yang sudah ada — rekonsiliasi dulu, duplikat lebih buruk daripada telat.
2. **Caption/teks selalu verbatim** dari file captions yang sudah disiapkan.
3. **Jangan klaim palsu** (views, followers, atau apa pun) — risiko penolakan + akun di-flag.
4. **Verifikasi hasil posting** di halaman publik sebelum menganggap selesai.
5. **Satu postingan per run** untuk pipeline otomatis; kalau satu langkah gagal, laporkan langkahnya dan state-nya, jangan retry di run yang sama.

## Struktur repo

```
clip-agent-skills/
├── README.md                  # file ini
└── skills/
    ├── whop-clip-ship/        # clipping berbayar (Whop)
    │   ├── SKILL.md
    │   └── campaign-rules.md
    ├── clip-production/       # render + layout + transisi klip
    │   ├── SKILL.md
    │   ├── layouts.md
    │   └── transitions.md
    ├── editing-advanced/      # 14 teknik editing lanjutan dari referensi
    │   └── SKILL.md
    ├── youtube-clipping/      # riset momen viral
    │   └── SKILL.md
    ├── shopee-affiliate/      # posting affiliate IG/Threads
    │   ├── SKILL.md
    │   └── linktree.md
    ├── social-engagement/     # engagement IG/Threads/FB
    │   └── SKILL.md
    └── remotion-shorts/       # Shorts narasi (Remotion + Piper TTS)
        └── SKILL.md
```

## Lisensi

Skill pack ini ditulis untuk dipakai bebas oleh AI agent mana pun. Konten contoh (judul, lirik, nama campaign) adalah milik pemegang hak masing-masing; patuhi aturan platform dan hak cipta saat menggunakannya.
