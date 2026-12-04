---
name: hyperframes-graphics
description: "Motion graphics vertikal dari HTML dengan HeyGen HyperFrames: pakai saat membuat segmen judul animasi, lower third, atau overlay gerak untuk klip statis — render HTML + GSAP menjadi MP4 1080x1920 yang digabung ke footage via ffmpeg."
version: 3.0.1
last_verified: 2026-12-04
expires: 2027-03-04
---

# HyperFrames Graphics — Motion Graphics dari HTML

> Workflow motion graphics **tanpa React dan tanpa build step**: tulis
> komposisi sebagai `index.html` + animasi GSAP, render jadi MP4 dengan CLI
> HyperFrames (HeyGen, Apache 2.0, repo `github.com/heygen-com/hyperframes`).
> Output target: vertikal **1080x1920, 30fps, H.264 + AAC**, loudness akhir
> **-14 LUFS**. Tidak ada teknik di skill ini yang menjamin FYP/viral — yang
> bisa dilakukan adalah memberi gerakan pada visual yang diam dan menjaga
> kualitas teknis. Skill ini ADAPTASI dari skill resmi HyperFrames
> (`npx skills add heygen-com/hyperframes`) ke pipeline klip — bukan salinan
> mentahnya: resolusi, fps, audio, dan assembly disesuaikan ke Shorts/Reels.

## 1. Tujuan

Menghasilkan segmen motion graphics pendek (judul animasi, lower third,
overlay gerak, equalizer/kartu info) yang: ditulis sebagai HTML biasa
(sehingga bisa di-diff dan di-review seperti kode), deterministik (file
sama → frame sama), dan digabung ke footage klip via ffmpeg tanpa
me-render ulang footage-nya. Use case pemicu: klip musik non-vokal yang
visualnya statis 42 detik — segmen judul + lower third memberi gerakan
tanpa mengubah footage.

## 2. Kapan dipakai — HyperFrames vs Remotion

| Kebutuhan | Pakai |
|---|---|
| Judul animasi / lower third / overlay gerak / kartu info di atas footage statis | **HyperFrames (skill ini)** |
| Shorts narasi fakta/listicle berbahasa Indonesia, karaoke word-level, 5 format komposisi | `remotion-shorts` |
| Klip bersumber dari stream/gameplay, potong + caption + hook | `clip-production` |
| Campaign Whop dengan aturan audio-live | `whop-clip-ship` — kebijakan campaign menang atas taktik di skill ini |

**Beda model authoring:** Remotion = komponen React + build step;
HyperFrames = HTML + CSS + JS biasa, tanpa build. Renderer HyperFrames
TIDAK memutar animasi — ia men-**seek** timeline ke tiap frame lalu
screenshot (frame clock `t = floor(frame) / fps`, tanpa jam dinding).
Karena itu animasi HARUS seekable (GSAP paused, CSS animation, Lottie,
WAAPI) — `setTimeout`, `Date.now()`, `Math.random()` tanpa seed, dan
`repeat: -1` merusak determinisme dan dilarang kontrak (§4.2).

## 3. Input yang dibutuhkan

| Input | Keterangan |
|---|---|
| Judul/teks + durasi segmen | Teks final, durasi 3–10 dtk (segmen, bukan film penuh) |
| Footage yang ditempeli (opsional) | Segmen ini bisa berdiri sendiri (judul) atau jadi overlay; footage digabung di §4.6 |
| Palet + font | Font bawaan HyperFrames (Inter, Montserrat, Outfit, Poppins, dsb.) bisa dipakai by name; font lain butuh `@font-face` ke file lokal |
| Musik/narasi (opsional) | Audio TIDAK di-render di HyperFrames bila segmen bisu — audio dipasang di assembly ffmpeg (§4.6) |

## 4. Prasyarat

| Tool | Versi teruji 4 Des 2026 | Keterangan |
|---|---|---|
| Node | **24.22.1** | Syarat CLI: Node ≥ 22 |
| HyperFrames CLI | **0.10.11** | `npm install hyperframes` (pin di skrip: `hyperframes@0.10.11`) |
| ffmpeg / ffprobe | **8.1.2** | Encode akhir + verifikasi output |
| Chrome Headless Shell | 158.0.8127.88 | Diunduh CLI via `hyperframes browser ensure` [teruji] |
| RAM | 7,7 GB total | Render pakai `--workers 1 --low-memory-mode` (§4.4) |

**Dua jebakan setup VM (keduanya [teruji]):**

- **Cache harus privat.** CLI menolak memasang Chrome bila `~/.cache` atau
  `~` masih group-writable: `chmod go-w ~/.cache ~` (disarankan tool-nya
  sendiri; bisa dikembalikan dengan `chmod g+w`). Alternatif: set
  `HYPERFRAMES_CACHE_DIR` ke direktori privat `[perlu-verifikasi]`.
- **`/tmp` tmpfs hanya 512 MB (0,3 GB bebas saat uji).** Render gagal
  `Low disk space` bila temp di `/tmp` — set `TMPDIR` ke direktori di disk
  home + `--frames-cache-dir` ke disk home (§4.4). Jangan render ke `/tmp`.

## 5. Langkah

### 5.1 Scaffold proyek

```bash
# [teruji] — --skip-skills: jangan pasang skill resmi ke ~/.claude/skills; --non-interactive: tanpa prompt
npx hyperframes init judul-klip --resolution portrait --non-interactive --skip-skills
```

Hasilnya: `index.html` (komposisi root), `hyperframes.json`, `meta.json`.
Periksa setup kapan saja:

```bash
# [teruji]
npx hyperframes doctor
```

### 5.2 Tulis komposisi — kontrak render (ringkas; detail: `references/composition-contract.md`)

1. **Root** menyatakan kanvas: `data-composition-id`, `data-start="0"`,
   `data-duration` (detik — inilah panjang video), `data-width="1080"`,
   `data-height="1920"`, `data-fps="30"`.
2. **Tiap elemen berwaktu** = `.clip` + `data-start` + `data-duration`
   (detik, tampil pada `[start, start + duration)`). `data-track-index`
   hanya lane Studio — urutan gambar ditentukan CSS `z-index`.
3. **Satu timeline GSAP paused per komposisi**, didaftarkan di akhir:
   `window.__timelines["<data-composition-id>"] = tl`. Pakai `fromTo`
   (bukan `from` — `from` mencatat state awal sekali lalu drift saat
   seek-back). Jangan pernah `tl.play()`.
4. **Jangan animasikan `.clip` itu sendiri** (kecuali `opacity`-nya) —
   animasikan anaknya. Jangan ada CSS `transform` pada elemen yang
   dianimasikan GSAP (pakai `fromTo` untuk state awal).
5. **Deterministik saja:** tanpa `Date.now()`, `Math.random()` tanpa seed,
   fetch jaringan, timer, atau `repeat: -1`. Ulangi gerakan dengan
   `repeat` berhingga + `yoyo` yang totalnya mengisi durasi.
6. **Font + aset lokal:** GSAP di-vendor ke `assets/gsap.min.js` (tanpa
   CDN — render offline); path aset relatif `assets/...`, tanpa `/` di depan.
7. **Safe zone vertikal:** teks kunci di dalam kotak 80% title-safe;
   lower third JANGAN di tepi bawah (UI TikTok/Reels/Shorts menutup
   ~25% bawah — contoh awal di `y≈1440` masih kena warning, lolos setelah
   naik ke `y≈1010–1220`). Detail + opt-out: `references/composition-contract.md`.
8. **Frame 0 tidak boleh kosong** — frame pertama = thumbnail: minimal
   satu elemen (kicker/bar) sudah tampil di `t=0`, jangan semua fade-in
   dari 0.

Contoh lengkap (judul + lower third, 6 dtk): `examples/burn-title/index.html`
— "BURN / 24 BASSOONS", equalizer 24 bar (satu bar per fagot), lower third
"Satu panggung, 24 fagot — dengarkan sampai akhir."

### 5.3 Check + snapshot (WAJIB sebelum render)

```bash
# [teruji] — lint + runtime + layout + motion + contrast; 0 error = lanjut
npx hyperframes check
```

```bash
# [teruji] — PNG frame di detik 0, 1, 3, 5 + contact-sheet; baca frame-nya sebelum render
npx hyperframes snapshot --at 0,1,3,5
```

Contoh `burn-title` lolos check 0 error; 3 warning `nested_structure_needs_subcomposition`
diterima sadar (contoh satu-file; film multi-scene dipecah ke `compositions/`
via `data-composition-src`). Kontras teks 18/18 lolos WCAG AA.

### 5.4 Render

```bash
# [teruji] — 6 detik 1080x1920, ~23–28 detik di VM ini (1 worker, software GL)
npx --yes hyperframes@0.10.11 render --quality looks --workers 1 --low-memory-mode \
  --frames-cache-dir "$PWD/.frames-cache" -o out/burn-title.mp4
```

Dengan `TMPDIR` di disk home (lihat §4). Atau jalankan skrip yang sama
isinya (check + render + verifikasi): `scripts/render-example.sh`
(dijalankan dari direktori proyek berisi `index.html`).

Kualitas: `--quality draft` (iterasi cepat), `looks` = CRF 16 (default,
dipakai di sini), `delivery` (final). Format lain: `--format webm|mov|gif`
— MOV/WebM membawa transparansi bila butuh overlay alpha.

### 5.5 Verifikasi ffprobe (WAJIB)

```bash
# [teruji] — hasil contoh burn-title, 4 Des 2026
ffprobe -v error -select_streams v:0 \
  -show_entries stream=codec_name,width,height,avg_frame_rate,nb_frames \
  -show_entries format=duration -of default=noprint_wrappers=1 out/burn-title.mp4
```

Hasil contoh: `codec_name=h264, width=1080, height=1920,
avg_frame_rate=30/1, nb_frames=180, duration=6.000000` (704,7 KB).
Frame kunci diperiksa dari strip frame: frame 0 = kicker + bar datar,
frame 1 dtk = judul mid-fade, frame 3–6 dtk = judul penuh + lower third,
tinggi bar berbeda tiap frame (animasi jalan). **Catatan:** segmen ini
tanpa trek audio (sengaja — audio dipasang di §5.6); `clip-qa-gate`
`audio_stream` FAIL pada file ini adalah ekspektasi, bukan cacat.

### 5.6 Gabung ke pipeline klip — judul di depan footage + loudness

Segmen HyperFrames (bisu) ditempel di depan footage, lalu loudness
dinormalisasi **dua-pass** ke -14 LUFS, true peak ≤ -1 dBTP:

```bash
# [teruji] — scripts/assemble-with-title.sh <judul.mp4> <footage.mp4> <output.mp4>
bash scripts/assemble-with-title.sh judul.mp4 footage.mp4 final.mp4
```

Skrip: beri trek senyap pada judul → `concat` judul + footage →
loudnorm pass 1 (ukur) → pass 2 (terapkan dari hasil ukur) → ukur ulang.
**Bukti [teruji, 4 Des 2026]:** gabungan uji 12,0 dtk (judul 6 dtk + footage
uji 6 dtk) terukur **-14,00 LUFS, true peak -12,8 dBTP**; H.264 + AAC,
1080x1920, 30 fps. **Satu-pass loudnorm TIDAK cukup:** pada file yang
sama hasilnya -20,22 LUFS (separuh file senyap menarik rata-rata ke
bawah) — jangan pakai satu-pass untuk rakitan berisi segmen bisu.

## 6. Output & kriteria lulus

| Output | Kriteria lulus |
|---|---|
| `index.html` + `assets/` | `hyperframes check` 0 error; snapshot frame kunci dibaca |
| Segmen MP4 1080x1920 30fps | `ffprobe` lolos (§5.5); durasi = `data-duration` root; tanpa frame hitam/teks terpotong |
| Rakitan final (judul + footage) | 1080x1920 30fps H.264 + AAC; ukur ulang -14 LUFS (±0,5), true peak ≤ -1 dBTP |
| Upload | PRIVATE dulu → review reviewer → baru Public (sama seperti `remotion-shorts` §5.9) |

## 7. Perangkap

| Gejala | Penyebab | Perbaikan |
|---|---|---|
| `Low disk space` saat render | Temp render di `/tmp` tmpfs 512 MB | `TMPDIR` + `--frames-cache-dir` di disk home (§4, §5.4) |
| `browser ensure` menolak install Chrome | `~/.cache` / `~` group-writable | `chmod go-w ~/.cache ~` (§4) |
| Render lambat / Chrome makan RAM | Worker default >1 di RAM 7,7 GB | `--workers 1 --low-memory-mode` |
| `gsap_css_transform_conflict` | Ada CSS `transform` pada elemen yang dianimasikan GSAP | State awal di `fromTo`, bukan di CSS |
| Animasi drift saat seek-back | Pakai `from`, bukan `fromTo` | Selalu `fromTo` di dalam scene |
| Timeline tidak jalan / frame statis | Timeline tidak terdaftar / tidak paused | `window.__timelines["<id>"] = tl`, `paused: true`, jangan `play()` |
| Frame 0 kosong (thumbnail hitam) | Semua elemen fade-in dari 0 | Satu elemen sudah tampil di `t=0` (§5.2 butir 8) |
| Warning safe zone tepi bawah | Lower third terlalu rendah (UI platform) | Naikkan ke zona aman, atau `data-layout-allow-caption-zone` bila memang disengaja |
| Loudness akhir meleset (-20 LUFS) | Satu-pass loudnorm + segmen bisu | Loudnorm dua-pass (§5.6) |
| `check` warning `nested_structure_*` | Elemen `.clip` berisi `<div>` bersarang | Diterima untuk contoh satu-file; film multi-scene → `compositions/` + `data-composition-src` |

## 8. Yang tidak boleh dilakukan

- Jangan memakai `Date.now()`, `Math.random()` tanpa seed, fetch jaringan,
  timer, atau `repeat: -1` di komposisi (merusak determinisme render).
- Jangan menganimasikan `.clip` itu sendiri (selain `opacity`); jangan
  menaruh CSS `transform` pada elemen yang dianimasikan GSAP.
- Jangan render dari `/tmp` atau dari dalam repo skill — salin contoh ke
  direktori kerja dulu (`node_modules`, `.tmp`, `.frames-cache`, output
  MP4 tidak boleh masuk staging/repo).
- Jangan melewati `check` + snapshot — segmen yang belum dicek frame-nya
  tidak boleh masuk rakitan final.
- Jangan memakai musik berhak cipta tanpa izin; jangan mempublikasikan
  sebelum reviewer approve (upload pertama selalu PRIVATE).
- Jangan menjalankan `npx hyperframes events` / login HeyGen / cloud render
  dari pipeline ini — skill resmi memintanya sekali di awal (usage note +
  telemetri akun); pipeline klip lokal tidak membutuhkannya.

## 9. Referensi

- Kontrak komposisi lengkap (atribut, lane, variabel, font, opt-out layout):
  `references/composition-contract.md`
- Detail render + assembly + loudness (flag, low-memory, TMPDIR, dua-pass):
  `references/render-pipeline.md`
- Contoh render (judul + lower third "BURN — 24 Bassoons"):
  `examples/burn-title/README.md`
- Skrip render + verifikasi: `scripts/render-example.sh`; skrip rakitan +
  loudnorm: `scripts/assemble-with-title.sh`
- Skill resmi HyperFrames (sumber adaptasi — baca, jangan salin mentah):
  https://github.com/heygen-com/hyperframes (Apache 2.0); CLI:
  https://hyperframes.heygen.com/packages/cli
- Skill `remotion-shorts` (Shorts narasi — kapan pakai Remotion, §2) ada di
  repo yang sama; bandingkan dengan tabel §2 sebelum memilih tool.
