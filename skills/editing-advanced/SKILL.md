---
name: editing-advanced
description: "Teknik editing visual lanjutan untuk Shorts/Reels (kinetic typography, B-roll takeover, mockup UI, freeze frame, grow effect, caption posisi dinamis, color grading, SFX transisi dan matched SFX) — dipakai saat klip dasar sudah jadi dan perlu dipadatkan agar susah di-skip. Pemicu: editing lanjutan, teknik visual, kinetic typography, caption dinamis, SFX transisi, storytelling 3D."
version: 2.2.0
last_verified: 2026-12-09
---

# Editing Lanjutan — Teknik Visual Short-Form

Katalog teknik editing visual tingkat lanjut untuk Shorts / Reels — yang bikin video terasa "AI-edited" (padat, halus, susah di-skip). Teknik-teknik di sini diambil dari analisis frame-by-frame 5 video referensi (lihat §9 Referensi): 4 tutorial BEFORE/AFTER — edit podcast (grid background), marksoy (Premiere Pro + After Effects), dan Gaku Lange ("Recent Visual Editing Trends") — plus 1 storytelling 3D (WarStoriesID, "Markas Bawah Tanah").

Dipakai bersama:

- `../clip-production/SKILL.md` (render + subtitle + verifikasi frame)
- `../clip-production/transitions.md` (transisi dasar + SFX)
- `../clip-production/layouts.md` (v3 split, vertical crop, split bagi dua)
- `../../references/platform-specs.md` (durasi, safe zone, preset caption)
- `../../references/policies.md` (hak cipta, orisinalitas, etika)

> **Label fakta (dipakai di seluruh skill ini):** `[teruji]` = dijalankan/diukur sendiri; `[dari-repo]` = klaim lama, belum diuji ulang; `[perlu-verifikasi]` = belum bisa dipastikan. Tidak ada teknik di sini yang menjamin FYP/viral — yang bisa dilakukan adalah meningkatkan peluang lewat sinyal terukur (hook 1–3 detik, retention, completion, rewatch/loop, share, komentar) dan mengukurnya (lihat `../clip-performance-loop/` bila sudah ada).

> **Larangan etika (berlaku untuk semua teknik):** tidak ada fake engagement / fake views, tidak ada judul menyesatkan, tidak ada repost video orang lain tanpa transformasi, tidak ada musik berhak cipta tanpa izin, tidak ada konten AI "slop" massal, tidak ada klaim palsu di formulir. Detail: `../../references/policies.md`. Kebijakan campaign/platform SELALU menang atas taktik growth.

## 1. Tujuan

Memberi agent pilihan teknik visual yang TEPAT untuk satu momen tertentu — bukan menumpuk semua efek sekaligus. Aturan main: **pilih 2–3 teknik dari katalog ini per video, jangan semua sekaligus.** Teknik yang tepat di momen yang tepat selalu mengalahkan video yang penuh efek tapi berantakan.

### Kapan dipakai

- Klip dasar (potongan + caption + audio) sudah jadi dan terasa datar / mudah di-skip saat ditonton tanpa suara.
- Ada momen kunci (punchline, angka besar, pergantian fakta, reveal) yang butuh penanda visual atau suara.
- Video storytelling / listicle yang butuh ritme lebih padat dari sekadar talking head.

### Kapan TIDAK dipakai

- Klip campaign Whop yang melarang efek menutupi audio live / on-screen text wajib — baca brief campaign dulu; bila ragu, pakai hard cut saja.
- Video yang visualnya sudah kaya (3D, ilustrasi detail) — teks dan efek tambahan justru menutupi cerita (lihat teknik 7.7 di `references/storytelling-3d.md`).

### Input yang dibutuhkan

- Klip sumber + transkrip word-level (dari `clip-production`).
- Daftar momen kunci (hook, punchline, angka, pergantian fakta) + emosi tiap momen.
- Aset: font (Montserrat ExtraBold, Anton, Poppins ExtraBold, font script), B-roll / tekstur / ikon PNG, file SFX (atau sintesis ffmpeg, teknik (o)/(p)).

### Langkah (cara pakai skill ini)

1. Tentukan jenis video + tujuan retention → lihat **matriks keputusan (§2)**, ambil 2–3 teknik.
2. Baca file tekniknya di `references/teknik-*.md` (atau resep jadi di `recipes/` untuk jenis video yang sudah dipetakan).
3. Terapkan di jalur yang paling mudah (Remotion untuk teks/UI/kartu; ffmpeg untuk grading/overlay/SFX mixing).
4. Nilai diri sendiri dengan **rubrik §8** sebelum render final; total <15 dari 25 → kembali ke edit.
5. Verifikasi frame (sebelum/tengah/sesudah tiap transisi + tiap perubahan caption) sebelum upload — lihat checklist §6.

### Output & kriteria lulus

- Klip 1080x1920 dengan 2–3 teknik yang konsisten dari awal sampai akhir.
- Tiap 4 detik ada perubahan visual; maks 1 transisi per ~5 detik.
- Caption terbaca tanpa suara dan tidak ketutup judul/deskripsi (preset caption: `../clip-production/references/caption-preset.md`).
- Rubrik §8 total ≥15 dari 25.

## 2. Prinsip inti (baca dulu sebelum pilih teknik)

1. **Potong tiap 1–2 detik.** Satu shot diam >3 detik tanpa perubahan visual apa pun = penonton sudah scroll. (Potongan ≠ transisi: "1 transisi per ~5 detik" di `transitions.md` tetap berlaku — potongan rapat memakai hard cut, bukan efek transisi.) **Ritme visual 1–3 detik:** tiap ide visual hanya bertahan ~1–3 detik sebelum berganti mengikuti kalimat; struktur yang bernomor diberi penanda visual yang jelas tiap segmen (Reel @dikawbo, Des 2026). Kalau satu ide visual diam >3 detik, penonton sudah scroll.
2. **Setiap kata penting dapat visual.** Kata kunci = B-roll, teks raksasa, grafik, atau gerakan kamera. Jangan biarkan kata penting lewat hanya sebagai audio.
3. **Caption tidak pernah menutupi aksi.** Caption boleh berpindah posisi mengikuti aksi (teknik (l)) — yang penting tidak menutupi wajah, teks penting, atau gerakan kunci.
4. **2–3 gaya per video, jangan semua sekaligus.** Satu video = satu bahasa visual. Campur 8 gaya = norak.
5. **Transisi mengikuti beat, bukan asal potong.** Potongan di ketukan musik, di akhir kalimat, atau di punchline — bukan di tengah kata.
6. **Suara ikut visual.** Whoosh/riser/hit di tiap perubahan besar (teknik (n) + (o) + `transitions.md` §SFX). Transisi tanpa suara terasa "kering" — dan SFX harus di SETIAP transisi, bukan hanya beberapa. Selain SFX transisi, tiap momen kunci dapat SFX yang maknanya cocok dengan momennya (teknik (p)). **Penempatan frame-exact (sfx-sync):** tiap transisi/event = 1 suara TEPAT di frame kejadian, volume pas, jangan numpuk/telat — verifikasi terdengar + tidak double-mix (lihat teknik (o)).
7. **Pola pikir BEFORE/AFTER.** Sebelum render, tanyakan per detik: "apa yang berubah di layar dibanding detik sebelumnya?" Kalau jawabannya "tidak ada", tambahkan sesuatu (potongan, teks, zoom, grafik) — atau buang detik itu.

## 3. Matriks keputusan — jenis konten × tujuan retention → teknik

| Jenis konten | Tujuan: hook 1–3 dtk | Tujuan: tahan di tengah | Tujuan: payoff / ending |
|---|---|---|---|
| Fakta listicle | (a) kinetic typography + zoom punch-in | (c) B-roll cutaway + (l) caption dinamis | (a) angka raksasa + (k) grow + (p) SFX momen |
| Podcast / talking-head | (a) kata raksasa + (e) blur-untuk-fokus | (c) B-roll cutaway + (b) pill caption | (i) matchcut split + (o) SFX transisi |
| Musik / perform (Clip Ship) | (d) overlay grafik ringan | (m) color grading chorus + (l) caption dinamis | (c) takeover tekstur HANYA di intro/outro |
| Storytelling 3D / proses | (7.1) dunia konsisten + (7.4) karaoke warna saja | (7.2) cross-section + (7.8) satu shot per ide | (7.6) progressive reveal / zoom-out |
| Tutorial / BEFORE-AFTER | (f) kartu 3D miring + label besar | (g) cutout + background ilustrasi | (h) mockup UI hasil akhir |
| Momen analisis / detail kecil | (j) freeze frame + panah/lingkaran | (j) freeze frame + overlay | (k) grow effect reveal objek |

Aturan pakai matriks: ambil **2–3 teknik dari SATU baris** (satu jenis konten), jangan campur baris. Kalau satu teknik terasa "norak" di review — buang, ganti hard cut. Hard cut yang tepat waktu selalu lebih baik daripada efek yang salah tempat.

## 4. Indeks teknik (a)–(p)

Setiap teknik punya file sendiri di `references/` dengan isi lengkap (definisi, contoh referensi, cara buat Remotion + ffmpeg, kapan TIDAK dipakai, biaya/efort, risiko visual, versi tool yang berjalan).

| # | Teknik | File | Pakai saat |
|---|---|---|---|
| (a) | Kinetic typography — kata raksasa + font campuran | `references/teknik-a.md` | Punchline, angka, hook |
| (b) | Pill caption — caption kecil dalam pill | `references/teknik-b.md` | Kutipan / frasa yang harus diingat |
| (c) | B-roll cutaway + full-screen takeover | `references/teknik-c.md` | Tiap kata benda/konsep yang bisa divisualkan |
| (d) | Overlay grafik — notifikasi, emoji, ikon, panah, pin | `references/teknik-d.md` | Angka/reaksi/lokasi yang disebut narasi |
| (e) | Blur-untuk-fokus | `references/teknik-e.md` | Kata kunci di atas subjek yang di-blur |
| (f) | Kartu 3D miring + rounded corner + drop shadow | `references/teknik-f.md` | Buka klip, contoh video, BEFORE/AFTER |
| (g) | Cutout + background ilustrasi | `references/teknik-g.md` | Narasi pindah tempat/tema |
| (h) | Mockup UI — klip di dalam HP / YouTube / Pinterest | `references/teknik-h.md` | "Ini konten yang sedang dilihat di aplikasi" |
| (i) | Matchcut split screen | `references/teknik-i.md` | Perbandingan, gerakan menyambung |
| (j) | Freeze frame — bekukan + overlay | `references/teknik-j.md` | Detail yang harus dianalisis penonton |
| (k) | Grow effect — objek scale masuk ke frame | `references/teknik-k.md` | Reveal objek/karakter |
| (l) | Caption posisi dinamis + safe zone | `references/teknik-l.md` | Selalu — caption tidak boleh menutupi aksi |
| (m) | Color grading per-segmen | `references/teknik-m.md` | Pergantian fakta/topik, momen emosional |
| (n) | Sound design — whoosh / riser / hit | `references/teknik-n.md` | Tiap perubahan visual besar |
| (o) | SFX transisi — di SETIAP ganti scene | `references/teknik-o.md` | Setiap transisi (bukan hanya beberapa) |
| (p) | SFX yang sesuai konten (matched SFX) | `references/teknik-p.md` | Momen kunci — bunyi yang maknanya cocok |

> **Batas dengan `transitions.md`:** editing-advanced = KAPAN pakai teknik + emosi yang dituju; `../clip-production/transitions.md` = katalog transisi + resep mixing SFX. Untuk (o)/(p), resep mixing lengkap ada di file tekniknya; katalog + ducking + `volumedetect` ada di `transitions.md` — jangan duplikasi resep mixing di dua tempat.

## 5. Storytelling 3D + resep kombinasi + library siap pakai (v2.1.0)

- **Storytelling 3D (§7 lama, lengkap):** `references/storytelling-3d.md` — 8 teknik dari WarStoriesID "Markas Bawah Tanah": dunia konsisten (7.1), cross-section (7.2), caption tengah + ruang kosong (7.3), karaoke ganti warna saja (7.4), struktur problem → solusi → eskalasi (7.5), progressive reveal (7.6), teks minimal (7.7), satu shot per ide (7.8).
- **Resep kombinasi (dipindah + dirapikan dari §8 dan §3 lama):**
  - `recipes/fakta-listicle.md` — hook + 3 fakta + CTA.
  - `recipes/podcast-talking-head.md` — split bagi dua + B-roll + kinetic typography.
  - `recipes/musik-perform.md` — keep live audio + overlay + hashtag (campaign Whop Clip Ship).
  - Resep storytelling problem → solusi ada di `references/storytelling-3d.md` §8.
- **Resep baru (v2.1.0, masing-masing dengan beat sheet per detik):**
  - `recipes/gaming-stream-reaction.md` — clutch + freeze + overlay (preset `gaming-hype`).
  - `recipes/tutorial-before-after.md` — kartu miring + reveal hasil (preset `storytelling`).
  - `recipes/quote-motivasi.md` — kata raksasa + grading emosional + loop close.
  - `recipes/review-produk-singkat.md` — hook masalah + demo + verdict jujur.

### 5.1 Library komponen Remotion [teruji]

Delapan teknik kini punya komponen ber-props di
`../../remotion-shorts/template/src/components/` (bukan hanya dokumentasi).
Masing-masing ter-render contohnya di 540p + frame diperiksa (4 Des 2026,
Remotion 4.0.548, Node 24 — demo 8 dtk, 240/240 frame; komposisi demo hanya
di salinan uji, bukan di repo):

| Teknik | Komponen | Props kunci |
|---|---|---|
| (a) kinetic typography | `KineticType.tsx` | `words[{text, font?, color?, size?}]`, `top`, `gap` |
| (b) pill caption | `PillCaption.tsx` | `text`, `top`, `fontSize`, `accent?`, `durationInFrames` |
| (d) overlay grafik | `OverlayGraphic.tsx` | `kind` (heart/pin/arrow/magnifier/cube/vinyl/check), `x`, `y`, `label?`, `spin?` |
| (e) blur-fokus | `BlurFocus.tsx` | `children` (background), `keyword`, `blur` (default 8), `keywordSize` |
| (f) kartu 3D miring | `TiltCard.tsx` | `children`, `label?`, `rotateY` (default -10°), `radius` |
| (j) freeze frame | `FreezeFrame.tsx` | `src` (frame ekstrak), `arrow?`, `circle?`, `caption?` |
| (k) grow effect | `GrowEffect.tsx` | `src` (PNG cutout), `children` (clean plate), `width`, `label?` |
| (l) caption dinamis | `DynamicCaption.tsx` | `words`, `fps`, `preset`, `segments[{start, end, top}]` |

Catatan render: `BlurFocus` butuh `keywordSize` kecil untuk kata tunggal
panjang ("INCORPORATE" 140px terpotong; 100px lolos). `FreezeFrame` butuh
`src` = frame hasil ekstrak ffmpeg `select` (sudut sama persis dengan klip).
Ikon `OverlayGraphic` digambar SVG inline (bukan emoji teks) supaya tampil
sama di render headless. Teknik lain (c, g, h, i, m, n, o, p) tetap
dokumentasi + resep ffmpeg/SFX — implementasinya sudah [teruji] di jalurnya
masing-masing (ffmpeg / SFX kit), bukan komponen Remotion baru di v2.1.0.

### 5.2 Preset gaya (`styles/*.yaml`)

Lima preset memetakan jenis konten → 2–3 teknik + caption + pacing + SFX:
`podcast-clean`, `gaming-hype`, `fakta-listicle`, `musik-perform`,
`storytelling`. Skema field + aturan validasi: `styles/README.md`
(clipkit Wave C memakai `clipkit.py --style <nama>`). Status preset:
[perlu-verifikasi] di klip nyata — pemetaannya dari matriks §3 [dari-repo].

### 5.3 SFX kit (`sfx/`)

- `sfx/synth_sfx.sh` — sintesis ffmpeg 7 SFX (whoosh/swoosh/pop/thump/
  riser/ding/error-sting); 7/7 LULUS verifikasi durasi + peak < 0 dB
  (4 Des 2026). Lima pertama = resep `teknik-o.md` [teruji]; ding +
  error-sting = resep baru [teruji] skrip ini.
- `sfx/assets.yaml` — aset berlisensi aman per peran (Pixabay + Mixkit +
  Freesound-CC0 SAJA; entri [perlu-verifikasi] sampai file spesifik diunduh
  + sha256 dicatat).
- `sfx/README.md` — aturan mixing + ducking [teruji]: SFX 0,2–0,3 di bawah
  narasi (-18 s.d. -12 dB); ducking dialog pakai volume-envelope (bukan
  `sidechaincompress` — lambat untuk SFX pendek); mixing post-render
  `adelay` + `amix` + `loudnorm`; verifikasi akhir `volumedetect`
  max_volume < 0 dB. Bukti mixing kit: klip sintetis 6 dtk + 3 SFX →
  max_volume -3,9 dB. Resep lengkap: `../clip-production/transitions.md`.

### 5.4 Pacing report (`scripts/pacing_report.py`)

Ukur pacing dari daftar shot/cut atau video (`--video` = scene detection
ffmpeg): cut/menit, shot terpanjang, interval tanpa perubahan visual,
cut/ transisi berefek terbanyak per 5 dtk. Peringatan: shot diam >3 dtk
(`LONG_STATIC_SHOT`), >1 transisi berefek per 5 dtk (`TOO_MANY_TRANSITIONS`),
interval tanpa perubahan >4 dtk (`SPARSE_VISUAL_CHANGE`). Hard cut rapat
tiap 1–2 dtk BOLEH — yang dibatasi hanya transisi berefek. Output JSON +
ringkasan; `--fail-on-warning` untuk qa-gate. Uji:
`tests/test_pacing_report.py` (12 tes, hijau 4 Des 2026).

## 6. Checklist sebelum render

- [ ] Caption tidak ketutup judul/deskripsi/nama channel? (Preset caption: `../clip-production/references/caption-preset.md`; Shorts-only tepi bawah y1500–1560, cross-post ≤1248 — lihat `../../references/platform-specs.md` §2.4. Ukur dari frame render, jangan perkiraan.)
- [ ] Tiap 4 detik ada perubahan visual? (potongan / B-roll / teks / gerakan / grading — kalau tidak ada, tambahkan atau buang detik itu.)
- [ ] Pacing terukur (`scripts/pacing_report.py` dari daftar shot/cut): tanpa `LONG_STATIC_SHOT` / `TOO_MANY_TRANSITIONS` / `SPARSE_VISUAL_CHANGE`?
- [ ] Maksimal 1 transisi per ~5 detik; 2–3 gaya saja per video?
- [ ] Setiap kata penting dapat visual? (B-roll / teks raksasa / grafik.)
- [ ] Audio sinkron? (kata yang diucapkan = visual yang tampil di saat yang sama.)
- [ ] SFX di SETIAP transisi? (teknik (o): satu jenis SFX per jenis transisi, volume subtil, tidak ada clipping — cek `volumedetect` max_volume < 0 dB, narasi tetap jelas.)
- [ ] SFX momen kunci ada + timing tepat? (teknik (p): satu momen = satu SFX, tepat di frame kemunculan elemen, emosinya cocok; tidak ada SFX di tiap kata.)
- [ ] On-screen text terbaca selama transisi? (tidak ketutup efek/blur/takeover.)
- [ ] Tidak ada watermark tambahan? (kecuali watermark brand sendiri: kecil, konsisten, di pojok yang sama.)
- [ ] Verifikasi frame di tiap transisi + tiap perubahan caption? (frame sebelum, tengah, sesudah — tidak ada frame hitam/pecah/teks terpotong.)

## 7. Batasan + kejujuran — apa yang BISA dan TIDAK BISA (Remotion)

**BISA di Remotion (versi sederhana dari teknik di atas):** semua teknik (a)–(p) dalam bentuk sederhana — freeze + scale (bukan rotoscope mask), tilt CSS 2.5D (bukan 3D camera), cutout PNG siap-pakai (bukan masking otomatis), mockup UI dari div, matchcut dari pemilihan momen (bukan motion tracking). Cross-section: diagram SVG/CSS berlapis atau foto/diagram siap-pakai; progressive reveal: zoom-out `interpolate` scale di frame akhir. Kinetic typography, pill caption, B-roll, overlay grafik, blur, grading, caption dinamis, sound design — semua bisa penuh di Remotion. SFX (o)/(p): BISA via `<Audio>`, tapi LEBIH BAIK dicampur di ffmpeg SETELAH render — kalau SFX salah, cukup ulangi mixing ffmpeg (detik) tanpa re-render video (menit).

**TIDAK BISA 1:1 di Remotion — dan alternatif yang boleh dipakai:**

| Batasan | Alternatif yang boleh dipakai |
|---|---|
| Rotoscope penuh (masking objek frame-by-frame) | Freeze + scale (teknik (j)), atau PNG cutout siap-pakai (remove.bg / Photoshop / green screen + chromakey) — teknik (g)/(k) |
| 3D camera After Effects (tracking, depth, parallax asli) | Tilt CSS 2.5D (`perspective` + `rotateX`/`rotateY`) — mirip dari jauh, bukan 3D beneran; atau render 3D di Blender lalu rakit di Remotion |
| Motion tracking objek (grafik menempel mengikuti objek bergerak) | Animasikan posisi grafik manual mengikuti perkiraan gerakan (keyframe kasar), atau pakai posisi tetap |
| Matchcut yang sempurna | Butuh dua klip dengan gerakan yang benar-benar selaras. Kalau tidak selaras, JANGAN dipaksakan: ganti whip pan atau hard cut |

**BISA di ffmpeg, tapi lebih mudah di Remotion:** mockup UI, kartu 3D + rounded corner + drop shadow, pill membulat, kinetic typography multi-font — semua ini butuh banyak filter + overlay PNG di ffmpeg, sementara di Remotion hanya div + CSS.

**Aturan praktis:** kalau satu efek butuh lebih dari 30 menit untuk dibuat di ffmpeg, buat di Remotion. Kalau butuh rotoscope/motion tracking beneran, kerjakan di After Effects — jangan memaksakan Remotion/ffmpeg.

## 8. Anekdot: loop review → skor naik + rubrik review kuantitatif

### 8.1 Anekdot (BUKAN bukti)

> Skor di bawah ini adalah **anekdot, bukan bukti**: skor 0–100 dari SATU reviewer, 4 video, tanpa kontrol, tanpa kelompok pembanding. Skor naik tidak membuktikan tekniknya bekerja secara umum — yang bisa diambil hanyalah pelajaran prosesnya.

Skor review reviewer untuk video fakta listicle (skala 0–100, dinilai dari tontonan di HP):

- v3 hewan abadi: **70** — transisi + animasi bagus, subtitle terlalu bawah (ketutup judul).
- Gen Z v1: **75** (+5) — caption dinaikkan + transisi/animasi makin kaya, tapi caption terlalu tinggi (menutupi gambar) + karaoke berkedip.
- Gen Z v2: **77** (+2) — setelah feedback posisi caption (metode lingkaran hijau, teknik (l)) + SFX di tiap transisi (teknik (o)).
- Gen Z v3: **78** (+1) — caption duduk di zona lingkaran hijau (tepi bawah y≈1550–1561) + karaoke ganti warna saja (tanpa kedip) + font naik 62→70px + SFX transisi 8 momen. Jalan ke **80** = SFX yang sesuai konten (teknik (p)): bunyi error saat tengkorak muncul, pop saat angka besar, ding saat notifikasi — satu SFX per momen kunci, maknanya cocok.

Pelajaran: loop "review reviewer → perbaiki SATU masalah spesifik → skor naik" bekerja. Setiap putaran hanya memperbaiki 1–2 hal yang ditunjuk reviewer — bukan merombak semuanya. Catat skor tiap versi; kalau skor berhenti naik, masalahnya bukan lagi di teknik, tapi di naskah/hook.

### 8.2 Rubrik review kuantitatif 0–5 (nilai diri sendiri sebelum render final)

| # | Item | 0 | 3 | 5 |
|---|---|---|---|---|
| 1 | Hook (1–3 dtk) | Tidak ada hook; mulai dari intro | Momen kuat tapi teks hook kurang jelas | Momen paling kuat + teks hook terbaca tanpa suara |
| 2 | Kepadatan visual | Shot diam >3 dtk tanpa perubahan | Perubahan tiap ~4 dtk, beberapa detik kosong | Tiap 1–2 dtk ada potongan/teks/gerakan yang mengikuti isi |
| 3 | Keterbacaan caption | Ketutup judul/aksi, >2 baris | Terbaca, kadang menutupi aksi | Di dalam preset caption, ≤2 baris, 3–5 kata/chunk, tidak menutupi aksi |
| 4 | Audio | SFX menutupi narasi / clipping | SFX ada tapi tidak konsisten | SFX di tiap transisi + momen kunci, subtil, max_volume < 0 dB |
| 5 | Payoff / ending | Outro panjang, tidak ada penutup | Ada penutup tapi datar | Loop ke awal / punchline cepat / progressive reveal |

**Cara pakai:** nilai tiap item 0–5, total maksimal 25. **Total <15 → kembali ke edit, bukan render final.** Catat skor + 1–2 hal yang diperbaiki per putaran (seperti anekdot §8.1) supaya loop review bisa dilacak.

### 8.3 Rubrik BUKAN bukti — performance loop yang menguji (v2.1.0)

Rubrik §8.2 adalah **alat kerja** (checklist sebelum render final), bukan
bukti bahwa satu teknik menaikkan retention. Skor rubrik, skor anekdot
§8.1, dan "terasa lebih bagus" TIDAK BOLEH ditulis sebagai bukti
efektivitas teknik. Yang menguji teknik adalah **performance loop**
(`../clip-performance-loop/`):

1. **Satu variabel per uji.** Variasikan SATU hal (mis. preset `gaming-hype`
   vs `podcast-clean`, atau freeze frame ada vs tidak), tahan sisanya.
2. **Bandingkan dengan median kanal sendiri**, bukan ambang universal
   (tidak ada ambang persen resmi — RESEARCH-2026-12 §2.4). Ukur: hook 1–3
   dtk (viewed vs swiped away), average percentage viewed, completion,
   rewatch/loop, share, komentar.
3. **Catat pemenang di `winners.md`** performance-loop + usulan bobot rubrik
   HANYA bila sampel memenuhi syarat kalibrasi (jangan mengarang bobot dari
   1–2 video). **Teknik yang kalah uji A/B dibuang.** Teknik yang menang di
   2+ uji sejenis boleh naik ke [teruji] — dengan data uji dicatat.

## 9. Referensi

Teknik-teknik di skill ini dianalisis frame-by-frame dari 5 video referensi berikut (4 tutorial BEFORE/AFTER + 1 storytelling 3D, semua publik):

1. **Podcast edit — BEFORE/AFTER, grid background** (B-roll cutaway, label BEFORE/AFTER besar). https://youtube.com/shorts/V3XkiRzyIZI
2. **marksoy — Premiere Pro, kinetic typography** (kata raksasa "QUALITY / QUANTITY", pill caption, takeover matriks oranye, notifikasi hati, blur-untuk-fokus, grade hangat AFTER). https://youtube.com/shorts/LyAoEo4NnDc
3. **marksoy — Premiere + After Effects, 3D + font campuran** (kartu 3D miring, cutout + background ilustrasi, font sans + script, kata kunci merah, takeover tekstur koran, kartu teks minimal, watermark kecil). https://youtube.com/shorts/MoVlt-ptxIk
4. **Gaku Lange — "Recent Visual Editing Trends"** (3 tren: Freeze Frame Rotoscope, Grow Effect, Match Cut Split Screen; mockup UI iOS/YouTube/Pinterest; ikon lingkaran melayang; caption posisi dinamis; vinyl berputar). https://youtube.com/shorts/SmsNAtaLR9I
5. **WarStoriesID — "Markas Bawah Tanah"** (storytelling 3D low-poly, 51,5 dtk; detail lengkap di `references/storytelling-3d.md`). https://youtube.com/shorts/OUWMR938jVs

Kreator publik lain yang disebut sebagai CONTOH saja (bukan channel pembaca): IShowSpeed (streamer viral), MrBeast (kreator challenge viral), Windah Basudara (streamer gaming Indonesia), Nike (iklan matchcut).

## Perangkap umum

- Memakai semua 16 teknik dalam satu video (campur 8 gaya = norak).
- SFX di tiap kata (teknik (p) hanya di momen kunci; kalau semua berbunyi, tidak ada yang menonjol).
- Caption ditebak posisinya ("naik/turun berapa px") tanpa metode lingkaran hijau + verifikasi frame render (teknik (l)).
- Efek menutupi on-screen text wajib campaign atau wajah performer.
- Mengklaim satu teknik "pasti" menaikkan retention — ukur lewat rubrik §8.2 dan loop performa, bukan klaim.
