# Musik latar (bed) — memilih trek yang aman dipakai

> Pelengkap SKILL.md §7. Aturan ducking + mixing lengkap ada di skill
> `remotion-shorts` §8 dan skill `editing-advanced` (`sfx/README.md` §3) —
> file ini TIDAK menduplikasi resep itu, hanya aturan pemilihan treknya.

## 1. Syarat trek bed

1. **Lisensi:** CC0 dulu; bila tidak ada yang cocok, CC-BY + atribusi
   tertulis di deskripsi video. Tolak NC dan ND (lihat
   `references/licenses.md`).
2. **Durasi:** ≥ durasi video (Shorts umumnya ≤ 60 dtk). Bila trek lebih
   pendek, loop dengan crossfade — jangan ulang mentah dengan jeda hening.
3. **Karakter:** bed = latar, bukan pemeran utama. Pilih trek tanpa vokal
   menonjol dan tanpa perubahan dinamika ekstrem di tengah (drop tiba-tiba
   akan menenggelamkan narasi).
4. **Cek halaman sumber** (`foreign_landing_url`) sebelum pakai — lisensi
   di halaman sumber yang berlaku, bukan hanya yang dikembalikan API.

## 2. Level — angka kerja (bukan spek platform)

- Bed musik **-18 s.d. -24 dB di bawah narasi** (ducking).
- Target loudness akhir video: **-14 LUFS, true peak ≤ -1 dBTP** sebagai
  target kerja [perlu-verifikasi — target kerja, bukan spek resmi platform].
- Ducking = volume envelope deterministis (skrip `duck_music.py` di skill
  `remotion-shorts`), BUKAN `sidechaincompress` — sidechain bereaksi
  lambat untuk dialog [dari-repo].
- Jangan menaruh musik di atas hook 3 detik pertama bila mengganggu
  keterbacaan hook — hook harus bekerja tanpa suara.

## 3. Bila tidak ada trek yang cocok di Openverse

Urutan fallback (jangan loncat ke lagu komersial):

1. Ganti kata kunci (sinonim §3 `references/queries.md`) atau longgarkan
   `license=cc0` → `license_type=commercial` (BY + atribusi).
2. YouTube Audio Library / Pixabay Music — cek lisensi per file, atribusi
   bila diminta.
3. SFX `synth_fallback` tetap tersedia untuk SFX (bukan untuk musik bed).
4. Bila tetap tidak ada: video tanpa bed musik lebih aman daripada bed
   berlisensi meragukan.
