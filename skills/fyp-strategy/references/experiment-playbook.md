# Experiment Playbook — Template Eksperimen & Kalender Uji 4 Minggu

> Detail dari `fyp-strategy/SKILL.md` §5.4. Prinsip: 1 variabel, 2 kondisi,
> sampel minimum ≥5 per kondisi, keputusan pakai MEDIAN (bukan rata-rata),
> dan "belum bisa diputuskan" adalah jawaban yang sah.
>
> Label fakta: `[perlu-verifikasi]` untuk angka praktis (sampel minimum,
> ambang 5 poin) — angka praktis, bukan hasil uji statistik formal
> (views short-form sangat bervariasi antar klip).

## 1. Template eksperimen — salin & isi sebelum posting

| Field | Isi |
|---|---|
| Nama eksperimen | (mis. EXP-07 Hook pertanyaan vs klaim) |
| Variabel (SATU saja) | Hook / jam posting / durasi / cover / judul |
| Kondisi A (default saat ini) | (mis. A = hook klaim langsung) |
| Kondisi B (varian baru) | (mis. B = hook pertanyaan) |
| Yang dibuat SAMA | Kanal, platform, jenis klip/momen, durasi ±5 dtk, hari posting selang-seling |
| Urutan posting | A / B / A / B / ... (selang-seling — JANGAN semua A dulu lalu semua B; tren harian/mingguan akan mengacaukan hasil) |
| Sampel minimum | ≥5 klip per kondisi (≥10 lebih baik bila kanal memproduksi cukup klip) |
| Metrik keputusan (urutan penting) | 1. retention 3 detik → 2. completion % → 3. avg watch time → 4. shares/saves → 5. komentar bermakna → 6. views (PALING AKHIR) |
| Titik ukur | 24 jam / 48 jam / 7 hari setelah posting (sama untuk semua klip) |
| Aturan keputusan | Adopsi B hanya bila MEDIAN retention 3 detik ATAU completion naik ≥5 poin persentase pada sampel minimum, dan tidak ada pelanggaran kepatuhan. Selisih <5 poin atau sampel belum cukup = "belum bisa diputuskan — lanjutkan sampel" |
| Catatan | Tanggal, jam, varian, metrik — dicatat di `clip-performance-loop` |
| Hasil | (diisi setelah sampel cukup) |
| Keputusan | Adopsi B / tetap A / belum bisa diputuskan |

**Contoh terisi (EXP-07):**

| Field | Isi |
|---|---|
| Nama eksperimen | EXP-07 Hook pertanyaan vs klaim (kanal Media Reactor) |
| Variabel | Hook (teks hook saja; visual + durasi sama) |
| Kondisi A | Hook klaim: "Dia bilang ini mustahil. Sepuluh detik kemudian..." |
| Kondisi B | Hook pertanyaan: "Apa jadinya kalau dia coba trik mustahil ini?" |
| Yang dibuat SAMA | Klip stream Speed, YouTube Shorts, durasi 36–40 dtk, cover frame puncak |
| Urutan posting | A/B/A/B/A/B/A/B/A/B (10 klip, 5 per kondisi) |
| Sampel minimum | 5 per kondisi |
| Metrik keputusan | Retention 3 detik (median) → completion % (median) → shares → views |
| Titik ukur | 48 jam setelah posting |
| Aturan keputusan | Adopsi B bila median retention 3 detik naik ≥5 poin vs A |
| Hasil | (diisi setelah 10 klip) |
| Keputusan | (diisi setelah hasil) |

## 2. Variabel yang BOLEH vs TIDAK BOLEH diuji

**BOLEH diuji:** hook (teks/sudut), jam posting, durasi (panjang vs
pendek untuk momen sejenis), cover (frame/teks), judul.

**TIDAK BOLEH diuji dengan melanggar aturan:** apa pun yang melanggar
campaign brief, kebijakan platform, atau larangan etika
(`../SKILL.md` §4) — mis. menguji judul menyesatkan "demi data" tetap
dilarang; menguji musik berhak cipta tetap dilarang; menguji CTA
engagement bait ("komen X") tetap dilarang.

## 3. Kesalahan yang paling sering terjadi

| Kesalahan | Kenapa fatal | Perbaikan |
|---|---|---|
| Mengubah 2 hal sekaligus (hook + jam) lalu mengklaim "jam baru lebih bagus" | Tidak tahu penyebab perubahan | Variabel tunggal; yang lain dibuat sama |
| Menilai dari views klip | Views dipengaruhi distribusi, bukan hanya kualitas | Nilai dari retention 3 detik + completion |
| Mengganti jam setelah 1 klip sepi | 1 klip = noise, bukan sinyal | Tunggu sampel minimum; selingi A/B |
| Membaca rata-rata views, bukan median | 1 klip viral menutupi 9 klip sepi | Pakai median untuk keputusan adopsi |
| Semua A dulu, lalu semua B | Tren harian/mingguan mengacaukan hasil | Selingi A/B/A/B |
| Mengumumkan pemenang sebelum sampel cukup | Keputusan dari noise | "Belum bisa diputuskan" adalah jawaban sah |

## 4. Kalender uji 4 minggu (siklus yang berulang)

Jadwal posting default 07:00 + 19:00 WIB tetap berjalan selama kalender
ini (D7 — default operasional, BUKAN bukti jam optimal; jam itu sendiri
diuji di Minggu 2).

| Minggu | Fokus eksperimen | Kegiatan |
|---|---|---|
| Minggu 1 — Riset + hook | Hook (teks/sudut) | Riset tren 30 menit (`references/trend-research.md` §2); pilih 1 pola hook baru dari `references/hook-library.md`; nilai tiap hook dengan `../scripts/score_hook.py` (skor <60 = tulis ulang); posting selang-seling A/B hook |
| Minggu 2 — Jam posting | Jam posting | A = 19:00 (default), B = 21:00 (atau jam lain yang dihipotesiskan dari data kanal); klip sejenis, hook sama; selang-seling; sampel ≥5 per kondisi |
| Minggu 3 — Durasi + cover | Durasi, lalu cover | Paruh pertama: durasi pendek vs menengah untuk momen sejenis (hipotesis di `references/series-playbook.md` §5). Paruh kedua: cover frame puncak vs frame reaksi (teks cover sama). JANGAN uji durasi + cover bersamaan — satu variabel per eksperimen |
| Minggu 4 — Judul + evaluasi | Judul/caption + rekap | A = judul janji langsung, B = judul pertanyaan (kata kunci sama di awal); akhir minggu: rekap semua eksperimen bulan ini di `clip-performance-loop` — adopsi pemenang (median ≥5 poin), hentikan yang kalah, lanjutkan sampel yang belum bisa diputuskan |

**Setelah 4 minggu:** ulangi siklus dengan variabel berikutnya
(format seri baru, pola hook lain, jam lain). Eksperimen yang sudah
diputuskan TIDAK diulang tanpa alasan baru — kanal belajar dari catatan,
bukan dari mengulang tes yang sama.
