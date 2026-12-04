# Template Remotion — Shorts Listicle Fakta Unik

Template proyek Remotion yang bisa di-clone untuk YouTube Shorts listicle
("7...") berbahasa Indonesia. Bagian dari skill `remotion-shorts`
(`../SKILL.md` — baca dulu sebelum memakai template ini).

- Komposisi: **1080x1920, 30fps**, alur hook → kartu intro fakta → fakta → CTA
- Karaoke word-level (maks 5 kata/chunk), progress bar, kartu intro 0,7 detik
- Komposisi v3.0.0 (§5.6, semua terdaftar di `src/Root.tsx`): `FactsShort`
  (573f), `QuoteShort` (300f), `RankingShort` (480f, 3 item), `StoryShort`
  (510f, 3 babak), `ReactionOverlay` (300f) — props/JSON contoh di
  `src/data/formats.ts`; render uji: `npx remotion render src/index.ts
  <Komposisi> out/test-540.mp4 --scale=0.5 --concurrency=1` [teruji]
- Versi tool: Remotion **4.0.548**, Node 24.x, npm 10.9.4, ffmpeg 8.1.2
  (`last_verified: 2026-12-03`, `expires: 2027-03-04`) [dari-repo]

## Cara pakai

```bash
# [dari-repo] — install lalu render uji resolusi rendah (cepat, ~3 detik video)
npm install
npm run test-render
# Bila lolos, render penuh:
npm run build
```

Hasil uji ada di `out/`. Render penuh bisa lama (contoh lapangan: ~1256 frame,
~11 menit, concurrency 2) [dari-repo] — jalankan detached (nohup) dengan log
persisten bila mesin bisa restart di tengah jalan.

## Cara uji render (bila `npm install` / render gagal)

1. Pastikan Node 24.x + npm 10.9.4 (`node --version`, `npm --version`).
2. `npm install` butuh akses ke registry npm — bila jaringanmu memblokir
   registry, install tidak bisa lanjut; laporkan apa adanya, jangan klaim
   template ter-render.
3. Render pertama mengunduh browser headless (Playwright Chromium) secara
   otomatis — butuh akses jaringan ke CDN browser Remotion. Bila unduhan
   gagal, jalankan `npx remotion browser download` manual lalu ulangi render.
4. Verifikasi hasil dengan `ffprobe` (durasi, 1080x1920, 30fps, H.264 + AAC)
   dan cek frame kunci (lihat `../SKILL.md` §5.8).

## Isi template

| File | Isi |
|---|---|
| `src/index.ts` | Entry point Remotion |
| `src/Root.tsx` | `RemotionRoot` + komposisi `FactsShort` |
| `src/compositions/FactsShort.tsx` | Alur hook → fakta → CTA + transisi slide 0,3 dtk |
| `src/compositions/QuoteShort.tsx` | Kutipan + kata kunci + penulis + sumber (300f) |
| `src/compositions/RankingShort.tsx` | Ranking top-N, #N → #1 + CTA (480f, 3 item) |
| `src/compositions/StoryShort.tsx` | Cerita 3 babak + karaoke narasi (510f) |
| `src/compositions/ReactionOverlay.tsx` | Reaksi berkomentar di atas klip sumber (300f) |
| `src/data/formats.ts` | Props/JSON contoh keempat komposisi §5.6 |
| `src/components/Karaoke.tsx` | Caption kata-per-kata (chunk ≤5 kata) |
| `src/components/ProgressBar.tsx` | Progress bar gradien + thumb |
| `src/components/IntroCard.tsx` | Kartu intro per fakta (0,7 detik) |
| `src/components/FactCard.tsx` | Kartu fakta: pill, overlay angka besar, Ken Burns |
| `src/data/script.ts` | Naskah contoh + data fakta (ganti dengan naskahmu) |
| `src/data/words.json` | Contoh timing kata (hasilkan yang asli via `../scripts/sync_words.py`) |

## Yang harus diganti sebelum dipakai produksi

1. **Naskah + data fakta** di `src/data/script.ts` — ganti contoh dengan
   naskah finalmu (ikuti rumus naskah di `../SKILL.md` §5.1).
2. **Timing kata asli** — hasilkan `words.json` dari audio TTS-mu dengan
   `../scripts/sync_words.py` (resample 16 kHz dulu), lalu ganti
   `src/data/words.json`.
3. **Gambar latar** — template memakai gradien warna sebagai placeholder.
   Ganti dengan **foto asli berlisensi jelas** (satu gambar berbeda per
   scene — aturan mutlak di `../SKILL.md` §5.3) dan catat sumber +
   lisensinya di `sources.md`. Jangan memakai gambar AI / tanpa lisensi.
4. **Audio narasi** — letakkan file audio TTS di `public/narasi.wav`, lalu
   aktifkan komponen `<Audio>` yang sudah disiapkan (komentar) di
   `FactsShort.tsx`. Sesuaikan `durationInFrames` dengan durasi audio
   sebenarnya (`ffprobe`).
5. **Font** — template memakai tumpukan font sistem
   (`Montserrat, 'Arial Black', sans-serif`). Untuk Montserrat ExtraBold
   asli: pasang file TTF lokal + `@font-face`, muat dengan `delayRender` /
   `document.fonts.load` sebelum render (lihat `../SKILL.md` §5.6).
6. **Nama channel / badge** — isi dari konfigurasi (`config.yaml`), bukan
   hardcode nama channel asli di repo.

## Music bed + ducking (opsional)

Hanya musik berlisensi aman (YouTube Audio Library, Pixabay, Mixkit,
Freesound-CC0 — lihat `../references/music-bed.md`).
Campur musik di bawah narasi (-18 s.d. -24 dB) dengan volume envelope —
**JANGAN pakai `sidechaincompress`**: deteksi RMS-nya bereaksi lambat
(sidechain 1 dtk yang di-delay hanya menurunkan dialog ~1,5 dB) [teruji].
Pakai `../scripts/duck_music.py`:

```bash
# [teruji] — musik -12 dB dasar, -12 dB lagi saat narasi bicara (total ~-24 dB)
python3 ../scripts/duck_music.py --narration narasi.wav --music music.wav --output mix.wav
```

Skrip mendeteksi segmen bicara (silencedetect), menurunkan musik dengan
faktor tetap selama segmen itu, lalu mengukur ulang RMS musik di jendela
bicara vs jeda (segmen 2 dtk → -11,5 dB dari target -12 dB) [teruji].

Periksa level akhir dengan `volumedetect` / `loudnorm` sebelum render
final. Target loudness kerja: -14 LUFS, true peak ≤ -1 dBTP
`[perlu-verifikasi]` sebagai spek resmi (lihat
`../../references/platform-specs.md` §3).

## Troubleshooting (generik)

- **Render mati di tengah jalan:** jalankan detached (nohup) + log
  persisten; render ulang bila terpotong [dari-repo].
- **Font tidak termuat:** pastikan font siap sebelum render
  (`delayRender` / `document.fonts.load`); jangan pakai `loadFont`
  (tidak ada di Remotion 4.0.548) [dari-repo].
- **TTS cloud gagal:** layanan cloud yang memakai WebSocket bisa gagal
  bila jaringanmu memblokirnya — pakai TTS offline (Piper) sebagai
  fallback [dari-repo].
- **Lokasi tool/model:** simpan model TTS + file kerja di folder yang
  dikonfigurasi di `config.yaml` (lihat `../../config.example.yaml`
  bagian `paths` / `tts`) — jangan hardcode path absolut di kode.
