# Contoh: burn-title — Judul Animasi + Lower Third

Segmen 6 detik, 1080x1920, 30 fps: judul "BURN / 24 BASSOONS" dengan
equalizer 24 bar (satu bar per fagot) + lower third
"Satu panggung, 24 fagot — dengarkan sampai akhir."
Dibuat untuk klip musik statis (visual pertunjukan diam butuh gerakan).

## Isi

- `index.html` — komposisi (root `burn-title`, `data-duration="6"`)
- `assets/gsap.min.js` — GSAP 3.15.0 lokal (di-vendor dari paket
  hyperframes; tanpa CDN supaya render offline)

## Cara pakai

```bash
# [teruji] — salin ke direktori kerja (JANGAN render di dalam repo skill),
# lalu jalankan skrip render dari sana
cp -r examples/burn-title ~/kerja-hyperframes/burn-title
cd ~/kerja-hyperframes/burn-title
bash <path-ke-skill>/scripts/render-example.sh out/burn-title.mp4
```

Skrip menjalankan `hyperframes check`, lalu render, lalu verifikasi
ffprobe. Butuh: Node ≥ 22, ffmpeg/ffprobe, Chrome Headless Shell
(`hyperframes browser ensure`).

## Hasil teruji (4 Des 2026)

- `hyperframes check`: **0 error**; 3 warning
  `nested_structure_needs_subcomposition` (diterima — contoh satu-file);
  layout + craft 0 warning; kontras 18/18 lolos WCAG AA.
- Render: 704,7 KB, 6,0 dtk, ~23–28 detik (1 worker, software GL).
- `ffprobe`: H.264, 1080x1920, 30 fps, 180 frame, durasi 6,000000.
  Tanpa trek audio (sengaja — audio dipasang saat assembly, lihat
  `scripts/assemble-with-title.sh`).
- Frame kunci: frame 0 = kicker + bar datar; 1 dtk = judul mid-fade;
  3–6 dtk = judul penuh + lower third; tinggi bar berbeda tiap frame.

## Timeline (6 detik)

| Waktu | Yang terjadi |
|---|---|
| 0,0 dtk | Kicker "PERTUNJUKAN LIVE" sudah tampil (frame 0 tidak kosong); judul mulai fade+naik; equalizer mulai |
| 0,8 dtk | Garis emas tumbuh (scaleX 0 → 1) |
| 1,0 dtk | Subjudul "24 BASSOONS" masuk |
| 2,5 dtk | Lower third naik + dot LIVE berdenyut |
| 6,0 dtk | Akhir; frame terakhir ditahan |

## Yang diubah selama pengujian (pelajaran safe zone)

- Judul 240 px → 220 px; subjudul 56 px + letter-spacing 10 px →
  52 px + 4 px (keduanya sempat kena tepi kanan).
- Lower third margin bawah 140 → 320 → 480 px masih kena tepi bawah;
  lolos di 700 px (`y≈1010–1220`); teks `x=60` kena tepi kiri,
  lolos di `x=134`.
