# Kontrak Komposisi HyperFrames (adaptasi pipeline klip)

Ringkasan kontrak render resmi HyperFrames (skill `/hyperframes`,
`references/format.md` di repo `heygen-com/hyperframes`) yang disesuaikan
ke segmen vertikal 1080x1920. Bila bertentangan, kontrak resmi yang berlaku
— tapi angka di sini adalah yang teruji di pipeline ini.

## Bentuk proyek

- `index.html` = komposisi root: menyatakan variabel, me-mount satu scene
  per sub-komposisi dari `compositions/`. Media + font di `assets/`.
- Proyek baru: `npx hyperframes init <dir> --resolution portrait
  --non-interactive --skip-skills` [perlu-verifikasi untuk flag di luar
  yang teruji di SKILL.md §5.1].
- Beri host, root scene, dan kunci timeline id yang SAMA. Id host yang
  berbeda dari scene-nya membuat tiap render menunggu 45 detik per scene
  lalu menampilkan frame statis.
- Root scene di-`style` dengan `inset: 0`, jangan piksel hardcode; kanvas
  adalah `data-width` × `data-height`.
- Id harus unik di seluruh halaman hasil rakitan (beri prefix,
  mis. `#intro-title`). Timeline satu scene tidak bisa menjangkau elemen
  di luar file-nya.

## Atribut yang paling dipakai

| Atribut | Arti |
|---|---|
| `data-start`, `data-duration` | Detik, lokal ke file yang mendeklarasikan elemen |
| `data-track-index` | Lane Studio saja (lihat Lane); urutan gambar = CSS `z-index` |
| `data-track-kind` | `graphics` atau `captions` pada host scene (video/audio dari tag-nya) |
| `data-composition-src`, `data-variable-values` | Mount file scene; nilai variabel per mount (objek JSON) |
| `data-media-start` | Offset ke dalam media sumber (trim) |
| `data-playback-rate` | Kecepatan konstan, 0,1–10 |
| `data-has-audio="true"` | `<video>` menyimpan suaranya; `<video>` berwaktu tanpa ini atau `muted` = gagal lint |
| `data-volume`, `data-fade-in`, `data-fade-out` | Gain (1 = 0 dB, maks 3,98 = +12 dB) + fade tepi |
| `data-hidden` | Disembunyikan di preview dan render; bisa dikembalikan |
| `data-no-timeline` | Pada root komposisi still: tidak ada timeline yang ditunggu |

## Lane

`data-track-index` tidak mengubah render; itu cara edit dibaca di Studio.
Klip yang tidak pernah tumpang-tindih berbagi satu lane:

- Scene dan bagian full-frame berurutan: satu lane.
- Overlay, kartu, dan caption di atas scene: lane berikutnya; satu lagi
  hanya bila dua overlay tumpang-tindih.
- Tiap efek suara: satu lane; musik: lane sendiri; voice: lane sendiri.
- Klip baru masuk lane terendah sejenisnya yang tidak tumpang-tindih —
  jangan buat lane baru untuk tiap klip.

## Variabel

- Deklarasikan array `{id, type, label, default}`: variabel video di
  `<html>` `index.html`, variabel scene/block di `<html>` (atau elemen
  root) file-nya. Tipe: `string`, `number`, `color`, `boolean`, `enum`.
- Bind tanpa skrip: `data-var-text="id"`, `data-var-src="id"`,
  `var(--id)` di CSS; untuk logika, `window.__hyperframes.getVariables()`
  sekali saat init.
- Nilai adalah objek berkunci id. Host `data-variable-values` mengatur
  satu mount; panel Variables Studio dan batch render hanya mengatur
  variabel root — jadi untuk memvariasikan satu block, ubah nilai host-nya.
  Variabel tidak bisa mengubah `data-duration` root.

## Font

- Bawaan (resolve by name): Inter, Montserrat, Outfit, Nunito, Oswald,
  League Gothic, Archivo Black, Space Mono, IBM Plex Mono, JetBrains Mono,
  EB Garamond, Playfair Display, Source Code Pro, Noto Sans JP, Roboto,
  Open Sans, Lato, Poppins. Font sistem umum (Helvetica, Arial, Times,
  Menlo, dsb.) ditukar ke yang terdekat dari daftar ini.
- Bundle hanya berisi teks Latin di beberapa weight per family (Inter:
  400, 700, 900). Family lain butuh `@font-face` ke file di `assets/fonts/`.
  Contoh ini memakai Arial (ditukar ke family bawaan terdekat saat render)
  agar tanpa dependensi font eksternal.

## Timing dan timeline

- Klip tampil pada `[start, start + duration)`: end state yang mendarat
  tepat di ujung tidak pernah ter-render.
- Hanya timeline root komposisi yang paused; timeline bersarang di
  dalamnya tidak. Jangan pernah `tl.play()`.
- Clock scene mulai dari 0 pada `data-start` host-nya; `data-start` media
  lokal ke komposisinya. `<video>`/`<audio>` tanpa `data-duration`
  memainkan panjang penuhnya; `<img>` tanpa durasi bertahan 3 detik.
- Slot host `data-duration` = slot scene: timeline scene yang lebih pendek
  menahan frame terakhirnya; slot lebih pendek dari video jadi blank saat
  berakhir.
- `data-start="intro + 0.5"` mulai setelah `intro` berakhir (spasi wajib).
  Typo / id hilang / siklus diam-diam jadi 0 — snapshot apa yang di-time
  dengan cara ini.
- Klip bersarang di dalam elemen berwaktu lain menghitung `data-start`
  dari komposisi, bukan dari elemen itu, dan hanya tampil selama elemen
  itu tampil.
- `npx hyperframes timeline --json` [perlu-verifikasi] mendaftar tiap klip
  per jenis dengan `absStart`, `absEnd`, `file`, `src`, `playbackRate`,
  `nested`, `host`, `durationSource` — baca itu daripada membuka tiap file.

## Safe zone vertikal (teruji di contoh burn-title)

- Teks kunci di dalam kotak 80% title-safe; konten di dalam 90%
  action-safe. Studio menggambar panduannya — jangan tambah garis sendiri.
- Hasil ukur contoh (1080x1920, `hyperframes check`):
  - Judul "BURN" 220 px lolos; 240 px + letter-spacing 6 px kena tepi
    kanan (YouTube Shorts).
  - Subjudul "24 BASSOONS" 56 px + letter-spacing 10 px kena tepi kanan
    (TikTok); lolos di 52 px + letter-spacing 4 px.
  - Lower third di `y≈1242–1437` (margin bawah 480 px) MASIH kena tepi
    bawah (TikTok, Reels, Shorts); lolos setelah naik ke `y≈1010–1220`
    (margin bawah 700 px). Teks di `x=60` kena tepi kiri (TikTok, Reels);
    lolos di `x=134`.
- `letter-spacing` menambah lebar kotak teks ke kanan (termasuk spasi
  setelah glyph terakhir) — kecilkan spacing sebelum mengecilkan font.

## Opt-out audit layout

`check` mengukur kotak pada waktu sampel; `overflow: hidden` tidak
membungkam temuan. Pakai opt-out tersempit:

| Atribut | Membungkam |
|---|---|
| `data-layout-allow-overflow` | Overflow pada elemen + semua descendant, termasuk cek teks terpotong — taruh di wrapper dekoratif terkecil |
| `data-layout-bleed="true"` | Satu crop teks utama yang disengaja |
| `data-layout-allow-overlap` | Layering teks yang disengaja, pada block itu saja (tidak diwariskan) |
| `data-layout-allow-occlusion` | Elemen yang memang menutupi teks |
| `data-layout-allow-caption-zone` | Copy yang disengaja di pita caption |
| `data-layout-ignore` | Elemen dekoratif yang tidak pernah diaudit |

## Error lint yang paling sering ditemui

| Aturan | Perbaikan |
|---|---|
| `video_missing_muted` | `<video>` berwaktu diberi `data-has-audio="true"` atau `muted` |
| `gsap_css_transform_conflict` | Set state awal di dalam tween (`gsap.fromTo`), bukan CSS `transform` |
| `gsap_animates_clip_element` | Animasikan anak `.clip`, atau `opacity`-nya |
| `video_nested_in_timed_element` | Time `<video>`-nya; wrapper tetap tak berwaktu |
| `media_missing_id`, `media_crossorigin_breaks_preview` | Tiap `<audio>` diberi `id`; buang `crossorigin` |
| `gsap_timeline_registered_before_async_build` | Daftarkan timeline di akhir callback async |
| `standalone_composition_wrapped_in_template` | Hanya file scene yang memakai `<template>` |
| `subcomposition_root_styled_by_class` | Style root scene sebagai `#root` |
| `subcomposition_blanks_before_host` | Buat slot scene mencakup waktu ia harus tampil |
| `clip_ends_past_root_duration` | Naikkan `data-duration` root |
| `sweep_static` | Video 3 dtk+ tanpa perubahan visual: sebarkan gerakan, atau tandai komposisi still `data-no-timeline` |
| `missing_data_no_timeline` | Root/host tanpa timeline: tambah `data-no-timeline`, atau tiap render menunggu 45 dtk |
| `nested_structure_needs_subcomposition` | Elemen `.clip` berisi `<div>` bersarang — pindahkan ke sub-komposisi `compositions/` (warning; diterima untuk contoh satu-file) |
