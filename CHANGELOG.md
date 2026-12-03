# CHANGELOG — clip-agent-skills

Semua perubahan penting dicatat di sini. Format: versi + tanggal + ringkasan.
Label fakta: `[teruji]` = dijalankan + diukur; `[dari-repo]` = klaim lama;
`[perlu-verifikasi]` = belum bisa dipastikan. Bukti uji: `docs/TESTING.md`.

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
