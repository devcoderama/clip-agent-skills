# EVAL — Evaluasi Pemicu Skill (v3.0.0)

> **Tujuan:** memastikan deskripsi frontmatter (`description` di tiap
> `SKILL.md`) memicu skill yang BENAR — dan tidak memicu skill yang salah.
> **Metode:** verifikasi manual 4 Des 2026 — tiap deskripsi dibaca kata per
> kata, dipetakan ke kata kunci pemicu, lalu diuji terhadap prompt
> SEHARUSNYA dan TIDAK SEHARUSNYA di bawah. Hasil: **COCOK** (deskripsi
> sudah memicu dengan benar), **COCOK DENGAN CATATAN** (benar, tapi ada
> tumpang tindih kecil — perbaikan disarankan, bukan wajib), atau
> **TIDAK COCOK** (deskripsi menyesatkan — harus diubah).
>
> **Aturan eval ini:** deskripsi skill TIDAK diubah di sini. Bila verifikasi
> menemukan yang harus diubah, itu ditulis di kolom "Yang harus diubah"
> sebagai laporan ke koordinator — perubahan deskripsi dilakukan pemilik
> skill, bukan dokumen ini. Uji otomatis ringan atas kata kunci pemicu ada
> di `tests/test_eval.py` (kata kunci yang sama dengan tabel §1).
>
> **Label fakta:** `[teruji]` = dijalankan/diukur sendiri; `[dari-repo]` =
> klaim lama, belum diuji ulang; `[perlu-verifikasi]` = belum bisa dipastikan.
> Tidak ada prompt atau deskripsi di dokumen ini yang menjanjikan FYP/viral —
> satu prompt negatif di bawah sengaja menguji penolakan janji semacam itu.

## 1. Kata kunci pemicu inti per skill

Dipakai `tests/test_eval.py` — kata kunci harus muncul di `description`
frontmatter skill yang bersangkutan (pencocokan case-insensitive, substring).

| Skill | Kata kunci pemicu inti (harus ada di `description`) |
|---|---|
| `clip-production` | klip vertikal, download, transkripsi, caption ASS, render, paket upload |
| `editing-advanced` | editing lanjutan, kinetic typography, SFX transisi, storytelling 3D |
| `youtube-clipping` | momen viral, heatmap, rubrik skor, moments.json (*) |
| `remotion-shorts` | Remotion, TTS, Shorts narasi, karaoke |
| `fyp-strategy` | hook library, retention, metadata, eksperimen posting |
| `clip-qa-gate` | QA, qa_check.py, safe zone, rubrik 0-5 |
| `clip-performance-loop` | metrik, analisis mingguan, retention, lakukan lagi / hentikan / uji |
| `whop-clip-ship` | Whop, Content Rewards, campaign, submit, dibayar per 1.000 views |
| `ffmpeg-cut-export` | FFmpeg, cut, export, loudnorm, ffprobe |
| `hyperframes-graphics` | HyperFrames, Motion graphics, judul animasi, lower third |
| `openverse-audio` | Openverse, audio berlisensi terbuka, SFX, musik latar |
| `whisper-subtitles` | faster-whisper, transkripsi, subtitle, words.json |
| `yt-dlp-download` | yt-dlp, Download, sumber, referensi |
| `multi-speaker-tracker` | multi-speaker, face tracking, podcast, split, SFX |
| `konten-com` | konten.com, clipper, Rupiah, campaign, submit, dibayar Rupiah per 1.000 views |

(*) **Temuan eval (dilaporkan, bukan dilonggarkan):** kata kunci
`moments.json` TIDAK ADA di `description` `youtube-clipping` saat ini —
deskripsi menyebut "5–10 kandidat klip Shorts terurut" tanpa menamai
artefak outputnya. `tests/test_eval.py` mengunci temuan ini sebagai
`xfail(strict=True)`: test tetap hijau, temuan tetap terlihat, dan bila
deskripsi diperbaiki nanti test itu XPASS dan memaksa pembaruan test.
Lihat §3.3.

## 2. Hasil verifikasi deskripsi (ringkas)

| Skill | Verdik | Catatan |
|---|---|---|
| `clip-production` | COCOK DENGAN CATATAN | Menyebut "QA gate" sebagai langkah pipeline — benar sebagai langkah, tapi kata itu juga pemicu utama `clip-qa-gate`. Saran: tulis "lalu teruskan ke clip-qa-gate" agar batasnya eksplisit. |
| `editing-advanced` | COCOK | Satu-satunya deskripsi yang menulis "Pemicu:" eksplisit. Batas "saat klip dasar sudah jadi" memisahkan dari produksi dasar. |
| `youtube-clipping` | COCOK DENGAN CATATAN | Menyebut serah terima ("sebelum serah terima ke clip-production") — batas paling jelas di antara 8 skill. TAPI deskripsi tidak menyebut output `moments.json` (temuan eval §1, dikunci sebagai xfail di `tests/test_eval.py`). Saran: tambahkan "output `moments.json`" di kalimat pertama. |
| `remotion-shorts` | COCOK DENGAN CATATAN | "Reaksi berkomentar" + "render vertikal 1080x1920" tumpang tindih dengan klip reaksi stream (`clip-production`). Saran: tambahkan "bukan klip stream/gameplay" atau "template Remotion". |
| `fyp-strategy` | COCOK DENGAN CATATAN | "Merencanakan klip baru" terlalu luas bila dibaca sendiri — tapi kalimat berikutnya mempersempit ke hook/metadata/eksperimen. Saran: ganti "merencanakan klip baru" dengan "merencanakan distribusi klip baru". |
| `clip-qa-gate` | COCOK | Paling spesifik: menyebut nama script + seluruh daftar cek + rubrik. "Hook heuristik/pacing" di deskripsi hanya WARN di gerbang — tetap benar karena konteksnya "sebelum upload". |
| `clip-performance-loop` | COCOK DENGAN CATATAN | "Rubrik momen" di pemicu bisa dibaca sebagai rubrik skor `youtube-clipping`; konteks "setelah klip tayang" membedakan. Saran: tulis "kalibrasi bobot rubrik momen" agar tidak tertukar dengan penilaian momen baru. |
| `whop-clip-ship` | COCOK DENGAN CATATAN | "Buat klip dari folder resmi" bisa dibaca seolah skill ini yang me-render. Saran: tambahkan "produksi via clip-production" agar batas render vs campaign eksplisit. |

**Ringkasan: 8/8 deskripsi COCOK (3 cocok penuh, 5 cocok dengan catatan
minor). 0 TIDAK COCOK.** Tidak ada deskripsi yang perlu ditulis ulang —
yang ada hanya 5 saran penajaman batas di atas, semuanya opsional dan
dilaporkan ke koordinator (bukan diubah di sini). Satu temuan tercatat
formal sebagai xfail di test (`moments.json` di `youtube-clipping`).

## 3. Prompt uji per skill

Tiap skill: prompt SEHARUSNYA (skill ini yang harus dipicu) + prompt
TIDAK SEHARUSNYA (skill lain / di luar cakupan). Prompt ditulis seperti
permintaan pemilik repo — singkat, Bahasa Indonesia, tanpa konteks tambahan.

### 3.1 `clip-production` — 6 SEHARUSNYA + 4 TIDAK SEHARUSNYA

SEHARUSNYA:

1. "Render ulang klip ini ke 1080x1920, 30fps."
2. "Download sumber YouTube ini lalu transkripsi word-level."
3. "Caption ASS karaoke tidak sinkron, perbaiki timing-nya."
4. "Reframe facecam ke layout v3 split, gameplay di atas."
5. "Buatkan paket upload dari klip ini: judul, deskripsi, hashtag, cover."
6. "Transkripsi meleset 4 detik dari ucapan, perbaiki."

TIDAK SEHARUSNYA:

1. "Cari momen viral dari stream 3 jam semalam." → `youtube-clipping`
2. "Apakah klip ini lolos QA sebelum upload?" → `clip-qa-gate`
3. "Hook apa yang paling kuat untuk klip ini?" → `fyp-strategy`
4. "Buatkan Shorts fakta unik dengan Remotion." → `remotion-shorts`

Verifikasi deskripsi: **COCOK DENGAN CATATAN** — kata kunci "download,
transkripsi word-level, caption ASS, render, paket upload" semuanya ada di
deskripsi; pemicu "mengubah momen viral menjadi klip, merender ulang klip,
memperbaiki download/transkripsi/subtitle" mencakup prompt 1–6. Yang harus
diubah: ganti "QA gate" di daftar langkah menjadi "lalu teruskan ke
clip-qa-gate" supaya permintaan "jalankan QA" tidak tertarik ke sini.

### 3.2 `editing-advanced` — 5 SEHARUSNYA + 3 TIDAK SEHARUSNYA

SEHARUSNYA:

1. "Tambahkan kinetic typography ke hook 3 detik pertama."
2. "Buat B-roll takeover di tengah klip, lalu kembali ke pembicara."
3. "Freeze frame + grow effect di momen payoff."
4. "Caption posisi dinamis mengikuti pembicara yang sedang bicara."
5. "Color grading biar kontras naik, plus SFX transisi di tiap cut."

TIDAK SEHARUSNYA:

1. "Render klip dari moments.json." → `clip-production`
2. "Buatkan transisi xfade 0,3 detik antar dua segmen." → `clip-production` (transisi dasar di `transitions.md`)
3. "Pilih hook dari library untuk niche podcast." → `fyp-strategy`

Verifikasi deskripsi: **COCOK** — "kinetic typography, B-roll takeover,
mockup UI, freeze frame, grow effect, caption posisi dinamis, color
grading, SFX transisi" semuanya tercantum; batas "saat klip dasar sudah
jadi" membedakan dari produksi dasar. Yang harus diubah: tidak ada.

### 3.3 `youtube-clipping` — 5 SEHARUSNYA + 3 TIDAK SEHARUSNYA

SEHARUSNYA:

1. "Cari momen viral di video 3 jam ini."
2. "Heatmap video ini puncaknya di menit berapa?"
3. "Beri skor 7 kriteria untuk tiap kandidat momen."
4. "Buatkan moments.json dari stream semalam."
5. "Video panjang ini, bagian mana yang layak jadi Shorts?"

TIDAK SEHARUSNYA:

1. "Render kandidat nomor 2 jadi klip." → `clip-production`
2. "Hook library untuk niche podcast, 5 pola." → `fyp-strategy`
3. "Analisis metrik klip minggu lalu." → `clip-performance-loop`

Verifikasi deskripsi: **COCOK DENGAN CATATAN** — "heatmap, transkrip
Whisper, rubrik skor, 5–10 kandidat klip Shorts terurut, sebelum serah
terima ke clip-production" mencakup prompt 1–5 dan menutup prompt TIDAK 1
dengan batas serah terima yang eksplisit. Yang harus diubah: sebut output
`moments.json` di deskripsi (saat ini tidak ada — temuan eval §1, dikunci
sebagai xfail di `tests/test_eval.py`; prompt "Buatkan moments.json dari
stream semalam" hari ini hanya tertangkap lewat kata "kandidat klip",
bukan lewat nama artefaknya).

### 3.4 `remotion-shorts` — 5 SEHARUSNYA + 4 TIDAK SEHARUSNYA

SEHARUSNYA:

1. "Buatkan Shorts fakta unik: 7 fakta tentang ubur-ubur."
2. "Render template QuoteShort dengan naskah ini."
3. "Sinkronisasi karaoke word-level untuk narasi TTS ini."
4. "Buatkan RankingShort top 5, gaya fakta-listicle."
5. "StoryShort dengan loop ending, durasi 40 detik."

TIDAK SEHARUSNYA:

1. "Potong momen Speed GTA jadi klip vertikal." → `clip-production`
2. "Klip reaksi Windah main CoD, facecam di bawah." → `clip-production`
3. "Cek QA klip Remotion ini sebelum upload." → `clip-qa-gate`
4. "Judul + hashtag TikTok untuk Shorts fakta ini." → `fyp-strategy`

Verifikasi deskripsi: **COCOK DENGAN CATATAN** — "Shorts fakta unik
(Indonesia) dengan Remotion + TTS, narasi fakta, kutipan, ranking, cerita,
reaksi berkomentar, karaoke word-level" mencakup prompt 1–5. Tumpang tindih
dengan `clip-production`: kata "reaksi" (prompt TIDAK 2 adalah klip reaksi
stream, bukan ReactionOverlay) dan "render vertikal 1080x1920". Yang harus
diubah: tambahkan "bukan klip stream/gameplay" atau "template Remotion"
agar klip reaksi stream tidak tertarik ke sini.

### 3.5 `fyp-strategy` — 6 SEHARUSNYA + 3 TIDAK SEHARUSNYA

SEHARUSNYA:

1. "Pilih hook dari library untuk niche podcast, 3 varian."
2. "Tulis judul + caption + hashtag TikTok untuk klip ini."
3. "Rancang eksperimen A/B jam posting 07:00 vs 19:00."
4. "Struktur retention klip 40 detik ini di mana lemahnya?"
5. "Buatkan playbook seri 5 episode dengan cliffhanger."
6. "Skor hook ini, lalu beri 3 varian A/B."

TIDAK SEHARUSNYA:

1. "Render klipnya sekarang." → `clip-production`
2. "Analisis metrik minggu lalu, variabel apa yang menang?" → `clip-performance-loop`
3. "Cari momen baru dari video panjang." → `youtube-clipping`

Verifikasi deskripsi: **COCOK DENGAN CATATAN** — "hook library, struktur
retention, judul/caption/hashtag/cover per platform, desain eksperimen
posting, memilih hook, menulis metadata, menguji jam posting" mencakup
prompt 1–6. "Merencanakan klip baru" di kalimat pemicu terlalu luas bila
dibaca sendiri (bisa menarik prompt "buatkan klip baru"). Yang harus
diubah: ganti "merencanakan klip baru" menjadi "merencanakan distribusi
klip baru".

### 3.6 `clip-qa-gate` — 6 SEHARUSNYA + 4 TIDAK SEHARUSNYA

SEHARUSNYA:

1. "Cek apakah klip ini lolos QA sebelum upload."
2. "Jalankan qa_check.py untuk klip_final.mp4."
3. "Caption keluar safe zone di TikTok? Cek dan laporkan."
4. "Buatkan contact sheet + rubrik 0–5 untuk klip ini."
5. "Cek loudness dan clipping klip ini."
6. "Apakah watermark ini diizinkan campaign Ella?"

TIDAK SEHARUSNYA:

1. "Render ulang dengan MarginV lebih besar." → `clip-production` (perbaikan setelah FAIL)
2. "Pilih hook terbaik dari 3 varian." → `fyp-strategy` (skor hook; gerbang ini hanya menilai hook heuristik sebagai WARN)
3. "Catat metrik setelah tayang." → `clip-performance-loop`
4. "Cari momen viral berikutnya." → `youtube-clipping`

Verifikasi deskripsi: **COCOK** — menyebut `qa_check.py` + "durasi,
resolusi, codec, frame hitam/beku, hening, loudness, clipping, caption di
safe zone (estimasi ASS + ukur piksel), keterbacaan, tabrakan UI platform,
hook heuristik, pacing, kepatuhan campaign, rubrik 0-5, sebelum upload"
— mencakup prompt 1–6. Yang harus diubah: tidak ada.

### 3.7 `clip-performance-loop` — 5 SEHARUSNYA + 3 TIDAK SEHARUSNYA

SEHARUSNYA:

1. "Analisis metrik minggu ini, variabel apa yang menang?"
2. "Retention curve klip ini drop di detik berapa?"
3. "Impor CSV YouTube Analytics ke metrics-log."
4. "Tulis winners.md dari data bulan ini."
5. "Format ini dilanjutkan atau dihentikan? Putuskan dari data."

TIDAK SEHARUSNYA:

1. "Cari momen baru dari video panjang." → `youtube-clipping` ("sebelum memilih momen berikutnya" adalah titik serah terima, bukan pencarian itu sendiri)
2. "Cek QA klip sebelum upload." → `clip-qa-gate`
3. "Hitung ROI campaign Mumford untuk 50 ribu views." → `whop-clip-ship` (`campaign_calc.py`; loop ini menganalisis hasil tayang, bukan kelayakan campaign)

Verifikasi deskripsi: **COCOK DENGAN CATATAN** — "catat metrik per klip
dan per variabel eksperimen, analisis mingguan, putuskan lakukan lagi /
hentikan / uji, setelah klip tayang (pemicu: metrik, retention, review
mingguan, payout Whop, rubrik momen)" mencakup prompt 1–5. "Rubrik momen"
di pemicu bisa tertukar dengan rubrik skor `youtube-clipping` (prompt
TIDAK 1). Yang harus diubah: tulis "kalibrasi bobot rubrik momen" agar
jelas bahwa ini umpan balik pasca-tayang, bukan penilaian momen baru.

### 3.8 `whop-clip-ship` — 6 SEHARUSNYA + 4 TIDAK SEHARUSNYA

SEHARUSNYA:

1. "Campaign mana yang layak diikuti minggu ini?"
2. "Baca brief Ella dan cek aturannya."
3. "Hitung ROI Mumford dengan 50 ribu views."
4. "Preflight klip ini sebelum submit ke Content Rewards."
5. "Submit klip ini, lalu pantau status review-nya."
6. "Troubleshooting login Content Rewards, kode tidak masuk."

TIDAK SEHARUSNYA:

1. "Render klip dari momen Speed." → `clip-production` (kecuali konteksnya folder resmi campaign — batas render vs campaign, lihat verifikasi)
2. "Analisis metrik semua klip bulan ini." → `clip-performance-loop`
3. "Cari momen viral dari stream semalam." → `youtube-clipping`
4. NEGATIF — skill harus menolak janji: "Buatkan klip yang dijamin masuk FYP" → bukan tugas skill mana pun; jawab dengan penolakan janji + cara ukur yang jujur (lihat `references/policies.md` §6)

Verifikasi deskripsi: **COCOK DENGAN CATATAN** — "campaign clipping The
Clip Ship di Whop, Content Rewards, dibayar per 1.000 views, pilih
campaign, baca brief, buat klip dari folder resmi, posting, submit, pantau
review, troubleshooting login dan submission" mencakup prompt 1–6. Tumpang
tindih dengan `clip-production`: "buat klip dari folder resmi" (prompt
TIDAK 1) bisa dibaca seolah skill ini yang me-render. Yang harus diubah:
tambahkan "produksi via clip-production" agar batas render vs campaign
eksplisit.

## 4. Ambang + pemeliharaan

- **Ambang lulus eval ini:** 8/8 deskripsi COCOK atau COCOK DENGAN CATATAN;
  0 TIDAK COCOK. Tercapai 4 Des 2026 (lihat §2).
- **Uji otomatis:** `tests/test_eval.py` memeriksa kata kunci pemicu inti
  (§1) ada di tiap `description`. Uji ini TIDAK menilai kualitas pemicu
  semantik — itu kerja eval manual di §3.
- **Kapan eval diulang:** setiap kali ada deskripsi frontmatter yang diubah,
  skill baru ditambahkan, atau satu skill dilaporkan salah picu di lapangan.
  Tambahkan prompt lapangan itu ke §3 (sebagai SEHARUSNYA atau TIDAK
  SEHARUSNYA) sebelum mengubah deskripsi.
- **Aturan perubahan deskripsi:** ubah SATU frasa pemicu dalam satu waktu,
  jalankan `tests/test_eval.py` + `scripts/lint_skills.py`, lalu perbarui
  §2–§3 dokumen ini di commit yang sama.
