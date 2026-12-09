---
name: whop-clip-ship
description: Mengerjakan campaign clipping The Clip Ship di Whop dan mengirim hasilnya lewat Content Rewards sampai dibayar per 1.000 views — pilih campaign, baca brief, buat klip dari folder resmi, posting, submit, dan pantau review. Dipakai saat memilih atau mengerjakan campaign clipping Whop/Content Rewards, saat submit klip, atau saat troubleshooting login dan submission.
version: 2.3.0
last_verified: 2026-12-09
---

# Whop Clip Ship

Panduan mengerjakan campaign clipping di **The Clip Ship** (komunitas clipping
di Whop) dan mengirim hasilnya lewat **Content Rewards** sampai dibayar.

> **Bahasa:** Bahasa Indonesia; istilah teknis (campaign, submission, clip
> picker, dll.) tetap dalam Bahasa Inggris seperti yang dipakai platformnya.
>
> **Label fakta:** setiap angka/fakta di skill ini berlabel `[teruji]`
> (dijalankan/diukur sendiri), `[dari-repo]` (klaim lama, belum diuji ulang),
> atau `[perlu-verifikasi]`. Hal yang belum diketahui tertulis
> `[perlu-verifikasi]` — jangan ditebak. Tidak ada teknik yang menjamin
> FYP/viral; yang bisa dilakukan adalah meningkatkan peluang dan mengukurnya.

---

## 1. Tujuan

Mengubah satu campaign clipping aktif menjadi klip yang lolos review,
terposting di platform yang ditentukan, tersubmit di Content Rewards, dan
terbayar per 1.000 views — tanpa melanggar aturan campaign atau kebijakan
platform.

**Aturan tertinggi:** kebijakan campaign dan platform SELALU menang atas
taktik growth. Bila taktik bertentangan dengan aturan campaign Whop (audio
live, teks wajib, larangan watermark, lintas platform), aturan campaign yang
dipakai. Brief / Google Doc campaign yang dibaca **setelah join** adalah
sumber terbaru — skill ini referensi, bukan pengganti brief.

**Larangan etika (berlaku selalu):** tidak ada fake engagement/views, tidak
ada judul menyesatkan, tidak ada repost video orang lain tanpa transformasi,
tidak ada musik berhak cipta tanpa izin, tidak ada konten AI "slop" massal,
tidak ada klaim palsu di formulir. Detail lengkap: `../../references/policies.md`.

---

## 2. Kapan dipakai

- Memilih campaign clipping baru di The Clip Ship.
- Mengerjakan campaign yang sudah di-join (buat klip → posting → submit).
- Submit klip ke Content Rewards atau memeriksa status submission.
- Troubleshooting: login, akun "Masuk lagi", kode verifikasi, clip picker,
  submission gagal, klaim Content ID, sesi media sosial terlempar.
- Menilai kelayakan campaign sebelum menghabiskan waktu edit.

**Tidak dipakai untuk:** clipping non-Whop (pakai `clip-production` /
`youtube-clipping`), strategi distribusi umum (pakai `fyp-strategy`),
analisis performa pasca-posting (pakai `clip-performance-loop`).

---

## 3. Input yang dibutuhkan

| Input | Keterangan |
|---|---|
| Campaign target | Nama campaign + halaman Content Rewards-nya (lihat `campaign-rules.md`) |
| Akun terhubung | TikTok, Instagram, YouTube terhubung di Whop **DAN** Content Rewards (lihat `references/accounts.md`) |
| Folder asset | Folder footage resmi campaign (terbuka setelah join/approved) |
| Brief campaign | Google Doc / guidelines lengkap — dibaca sampai habis |
| Akun posting | Akun sosial milik sendiri yang sudah terhubung, sesuai platform campaign |
| Konfigurasi | Placeholder akun/channel/path ada di `../../config.example.yaml` — JANGAN tulis data akun asli di skill |

**Keamanan login (wajib):** agent TIDAK menyimpan, menebak, atau mengirim
ulang kode login/OTP apa pun. Login (Whop, Content Rewards, TikTok, Instagram,
YouTube) selalu dilakukan **pemilik akun sendiri** — termasuk login QR TikTok
dan penyelesaian checkpoint keamanan. Agent hanya memberi tahu langkahnya dan
menunggu pemilik akun menyelesaikan login. Detail: `references/accounts.md`.

---

## 4. Langkah

### Langkah 1 — Pilih dan join campaign

1. Buka halaman clipping The Clip Ship.
2. Bandingkan campaign dari angka publiknya: rate, min/max payout, sisa
   budget, jumlah creator, platform. Aturan detail + angka live tiap campaign:
   lihat `campaign-rules.md`.
3. Nilai kelayakan dengan kalkulator sebelum edit — ROI sebagai RENTANG
   tiga skenario (pesimis/realistis/optimis), bukan angka tunggal, bersih
   setelah fee platform 10% dan dibagi jam kerja/klip (angka live
   4 Des 2026 sudah jadi preset) `[teruji]`:

```bash
python3 scripts/campaign_calc.py --demo
python3 scripts/campaign_calc.py --campaign ella --expected-views 5000
# Ganti asumsi views dengan median kanal sendiri + ukur jam kerja/klip:
python3 scripts/campaign_calc.py --campaign mumford --expected-views 5000 \
  --views-pesimis 2000 --views-optimis 20000 --hours-per-clip 0.5
```

   Output: ambang views, rentang ROI per klip ($/jam bersih tiap
   skenario), risiko budget habis + laju bakar budget (estimasi),
   rekomendasi KERJAKAN / KERJAKAN DENGAN HATI-HATI / LEWATI. Estimasi
   adalah ASUMSI (parameter `--expected-views` dkk.), bukan prediksi.
   Asumsi default (1.000/5.000/20.000 views, 1 jam/klip) wajib diganti
   data kanal sendiri (median views 24 jam dari tracker).
4. Klik campaign → **Join** (atau **Apply** kalau apply-only). Formulir
   apply-only: isi dengan JUJUR — jangan pernah menulis klaim palsu (lihat
   `campaign-rules.md` §5.2).

### Langkah 2 — Baca rules sampai paham

1. **Baca brief / Google Doc campaign sampai habis.** Detail yang menentukan
   lolos/tidaknya monetisasi ada di sini (audio, teks, watermark, hashtag,
   durasi, batas posting per hari).
2. **Periksa folder asset** — catat file mana saja yang BOLEH dipakai. Hanya
   footage dari folder yang disetujui yang boleh dipakai.
3. **Periksa folder Overlays** bila campaign mewajibkannya — aturan + daftar
   13 format ada satu sumber di `campaign-rules.md` §6.
4. Catat untuk campaign itu: rate, min, max, budget, deadline; aturan audio;
   teks wajib; hashtag + kata judul; durasi minimum; batas posting harian;
   boleh/tidaknya lintas platform; larangan; kapan kirim analitik.

### Langkah 3 — Buat klip

1. **Gunakan HANYA footage dari folder yang disetujui.** Sumber lain (YouTube, TikTok orang lain, dsb.) = alasan penolakan.
2. **Ikuti aturan audio campaign:** bila brief bilang pertahankan audio live, jangan menutupnya dengan musik.
3. **On-screen text** (bila wajib): teks dari daftar yang disediakan campaign; tebal, kontras tinggi, hook di 1 detik pertama
   (TIDAK ada aturan jumlah kata — koreksi 9 Des 2026: brief live tidak mensyaratkan min/maks kata hook). **WAJIB teks NON-LIRIK** (hook/komentar/narasi) — **lirik karaoke TIDAK dihitung sebagai
   on-screen text** `[teruji]` (penolakan 6 Des 2026: Mumford + Ella Clip 1 ditolak, $10,08 dibalikkan). Karaoke lirik BOLEH tetap
   ada sebagai subtitle, tapi klip WAJIB punya teks non-lirik yang jelas — klip yang teksnya HANYA lirik = DITOLAK.
4. **Format vertikal 9:16**, resolusi tinggi. Jangan re-encode sampai kualitas turun.
5. **Jangan tambahkan watermark apa pun** — kecuali campaign secara eksplisit mengizinkannya. Aturan watermark PER-CAMPAIGN:
   **Ella mengizinkan watermark The Clip Ship** (`clip-ship`); **Mumford tidak mengizinkan watermark apa pun** (`none` saja);
   Slash `none` saja (brief terkunci). Preflight menegakkan aturan ini per campaign (lihat §5).
6. **Judul:** buat judul sendiri untuk tiap klip (judul sama untuk semua klip bisa ditolak). Sertakan kata kunci yang diwajibkan brief
   di judul/caption.
7. **Durasi:** patuhi minimum (umumnya min 8 detik) dan rentang yang disarankan.
8. **Verifikasi sebelum posting:** tonton klip sampai habis — cek subtitle benar, tidak ada teks sumber yang ikut tampil, tidak ada
   frame hitam/kosong, audio jelas.

### Langkah 4 — Posting ke platform

1. Posting sesuai batas harian (umumnya **1–2 klip/hari, maks 3/hari** per platform).
2. **Aturan lintas platform BERBEDA tiap campaign** — cek di `campaign-rules.md`: Mumford BOLEH (1x per platform),
   Ella DILARANG (1 klip = 1 platform). Salah di sini = tidak dibayar.
3. Pakai hashtag yang diwajibkan + kata kunci di judul/caption.
4. **Jangan posting video yang sama lebih dari 1x per platform** (termasuk repost dengan edit berbeda).
5. Catat URL publik tiap postingan — URL ini yang akan di-submit.

### Langkah 5 — Submit ke Content Rewards (satu sumber cara submit)

**Aturan submit universal 15 jam `[teruji]`** (keputusan pemilik repo 7 Des 2026, diperkuat 16:35 — Whop DAN konten.com): submit HANYA setelah klip mencapai **1.500 views DALAM 15 jam setelah posting**. Bila tidak nyentuh dalam 15 jam → **JANGAN submit otomatis** — laporkan angkanya ke pemilik repo, tunggu keputusan. Preflight menegakkan lewat `check_submit_window` (`views_now` + `hours_since_post`; tanpa data = WARN). Ambang 1.500 = min payout $4,50 @ $3/1K — beda dari ambang mulai menghasilkan 2.000 views (`campaign-rules.md` §4.4).

1. Buka Content Rewards → halaman campaign → **Kiriman / Submit**.
2. **Pilih akun + klip lewat pemilih klip bawaan form** (clip picker): pilih
   akun sosial yang sesuai, lalu pilih klip yang sudah diposting.
3. **Kalau klip tidak muncul di pemilih** (terutama YouTube): batalkan pilihan
   pemilih, lalu **tempel URL publik klip langsung di kotak tautan** form.
   Ini cara yang terbukti berhasil `[dari-repo]`.
4. Kirim. Dialog **"Klip terkirim"** menandakan berhasil.
5. **Catat ID submission** (format UUID) dan tanggal submit — masukkan ke
   `references/submission-tracker.csv` (satu baris per submission × platform,
   kolom `account`, `submitted_at`, `review_status`, `payout_actual_usd`,
   `rejection_reason` wajib diisi bila datanya ada; kosongkan bila belum
   ada — jangan ditebak). Akun + URL postingan yang belum diketahui tulis
   `[perlu-verifikasi]`, lalu dilengkapi pemilik akun.
6. Verifikasi di daftar Kiriman: submission baru harus muncul di baris
   teratas (urutan Terbaru dulu) dengan status **MENUNGGU REVIEW**.

### Langkah 6 — Setelah submit

- Status **MENUNGGU REVIEW** — review **24–48 jam** `[dari-repo]`.
- **Views dihitung SETELAH disetujui.** Views sebelum approval tidak
  menghasilkan apa-apa.
- Sebagian campaign meminta **kirim analitik setelah klip mencapai ambang
  tertentu** (mis. 1.500 views) — catat dan lakukan saat tercapai.
- Pantau daftar Kiriman untuk perubahan status (Disetujui / Ditolak).
- Total akun di halaman Kiriman: **Klip, Menunggu, Disetujui, Ditolak,
  Dihapus**.
- Catat views @24 jam / @48 jam / @7 hari + estimasi payout di `references/submission-tracker.csv`; saat review berubah, isi
  `review_status` + `payout_actual_usd` (bila sudah dibayar) atau `rejection_reason` (bila ditolak). Analisis polanya di
  `clip-performance-loop` (skill batch berikut).

---

## 5. Output & kriteria lulus

| Output | Kriteria lulus |
|---|---|
| Campaign terpilih | Lolos `campaign_calc.py` (bukan LEWATI); brief dibaca habis |
| Klip | Lolos `scripts/preflight.py` (exit 0); tonton habis tanpa cacat |
| Postingan | URL publik tercatat; hashtag + kata wajib ada; batas harian dipatuhi |
| Submission | Dialog "Klip terkirim"; ID tercatat; muncul di daftar Kiriman, status MENUNGGU REVIEW |
| Tracker | Baris baru di `references/submission-tracker.csv` per (submission × platform), kolom `account` / `submitted_at` / `review_status` / `payout_actual_usd` / `rejection_reason` terisi bila datanya ada |

**Preflight compliance (wajib sebelum submit):**

```bash
python3 scripts/preflight.py clip.json
python3 scripts/preflight.py clip.json --tracker path/ke/tracker.csv
python3 scripts/preflight.py clip.json --no-probe   # lewati probe file
```

Script memeriksa metadata klip terhadap checklist per campaign
(`references/preflight-checklist.md`) dan **MENOLAK submit bila ada item
gagal** (exit 1 + daftar item gagal). Perbaiki item FAIL dulu, baru submit.
Yang diperiksa v2.2.0 — bukan hanya metadata self-declared:

- **Watermark per-campaign** (Ella boleh `clip-ship`, Mumford `none` saja).
- **Teks non-lirik (CEK MANUAL, v2.2.0):** script TIDAK bisa memeriksa isi teks — produser WAJIB menonton klip dan
  memastikan ada teks non-lirik (hook/komentar/narasi) yang jelas, bukan hanya lirik karaoke. Lihat
  `references/preflight-checklist.md` item C9.
- **Probe file nyata (ffprobe):** durasi file vs deklarasi, ada/tidaknya
  audio stream, format vertikal 9:16 — isi `file_path` di `clip.json`.
- **Akun terhubung:** Whop DAN Content Rewards (daftarnya TERPISAH).
- **Duplikasi submit:** `submission_id`/`url` dicocokkan ke tracker.
- **Batas harian:** maks 3 klip/hari per platform (bila `posts_today` diisi).
- **Jendela submit 15 jam (v2.3.0):** `views_now` + `hours_since_post` vs ambang 1.500 views — di bawah ambang = FAIL (<15 jam: "jangan submit dulu"; ≥15 jam: "jangan submit otomatis, laporkan ke pemilik repo"). Tanpa data = WARN.
- Item yang datanya tidak tersedia jadi **WARN** (bukan FAIL) — tetap
  LOLOS, tapi wajib diperiksa manual sebelum submit.

---

## 6. Perangkap

| Perangkap | Penjelasan |
|---|---|
| On-screen text HANYA lirik karaoke | **DITOLAK — lirik tidak dihitung sebagai on-screen text** `[teruji]` (6 Des 2026: Mumford Clip 1 + Ella Clip 1 ditolak, $10,08 dibalikkan). Klip WAJIB punya teks NON-LIRIK yang jelas (hook/komentar/narasi); karaoke lirik boleh tetap ada sebagai subtitle, tapi bukan satu-satunya teks |
| Daftar akun Whop vs Content Rewards TERPISAH | Refresh TIDAK menyinkronkan keduanya. Akun "Masuk lagi" di Content Rewards = submission gagal. Perbaiki langsung di Content Rewards → Settings → Accounts. Detail: `references/accounts.md` |
| Sign-in lewat iframe Whop | TIDAK BISA (cross-origin). Sign-in langsung di halaman login Content Rewards |
| Kode login 5 menit | Kode Whop dan Content Rewards datang dari pengirim BERBEDA dan kedaluwarsa dalam 5 menit. Cek pengirim yang benar |
| Verifikasi IG via kode bio | Kode ditambahkan ke bio, diverifikasi, lalu **DIHAPUS** dari bio |
| Clip picker kosong (YouTube) | Batalkan pemilih, tempel URL publik langsung di kotak tautan |
| Klaim palsu di formulir | Aplikasi ditolak + akun Whop bisa di-flag. Bila tidak ada halaman yang memenuhi syarat, LEWATI campaign itu |
| Tertukar aturan lintas platform | Mumford BOLEH, Ella DILARANG. Cek `campaign-rules.md` tiap kali |
| Tertukar aturan watermark | Ella BOLEH `clip-ship`, Mumford TIDAK BOLEH apa pun. Jangan samakan; preflight menegakkan per campaign |
| Brief lama vs brief baru | Brief setelah join adalah sumber terbaru. Bila skill ini bertentangan dengan brief, BRIEF yang menang |
| "Prioritas yang terbukti" | ANEKDOT (1 orang, tanpa data): kerjakan campaign yang rate-nya bagus DAN budget-nya masih besar, dengan hook kuat. Bukan bukti — ukur lewat tracker |

Troubleshooting lengkap (§6.1–§6.8 lama, dirapikan):
`references/troubleshooting.md`.

---

## 7. Aturan Emas

1. Jangan repost video orang lain tanpa transformasi.
2. Jangan klaim palsu di formulir aplikasi.
3. Verifikasi hasil posting (tonton klip, cek URL publik, cek status
   submission) sebelum menganggap selesai.
4. Laporkan kegagalan apa adanya — tanpa retry di run yang sama bila
   kegagalan itu butuh tindakan pemilik akun (login, checkpoint, OTP).
5. **Submit HANYA setelah 1.500 views dalam 15 jam** (aturan universal 15 jam, Langkah 5) — di bawah ambang = laporkan ke pemilik repo, jangan submit otomatis.
6. Aturan umum Whop (wajib/dilarang) + folder Overlays: satu sumber di
   `campaign-rules.md` — jangan menghafal dari sini.

---

## 8. Referensi

- Aturan detail per campaign + tabel perbandingan + template campaign baru:
  `campaign-rules.md`
- Akun Whop vs Content Rewards, sign-in, kode login, verifikasi IG:
  `references/accounts.md`
- Troubleshooting: `references/troubleshooting.md`
- Checklist preflight machine-readable:
  `references/preflight-checklist.md`
- Tracker submission: `references/submission-tracker.csv`
- Kebijakan (hak cipta, orisinalitas, etika): `../../references/policies.md`
- Spesifikasi platform (durasi, safe zone, loudness):
  `../../references/platform-specs.md`
- Konfigurasi (placeholder akun/channel): `../../config.example.yaml`
- The Clip Ship (Whop): https://whop.com/theclipship/exp_gELKSum0xoWk9l/app/?type=clipping
- Content Rewards (login langsung): https://contentrewards.com/login
- Content Rewards (daftar Kiriman): https://contentrewards.com/c/submissions
- Content Rewards (pengaturan akun): https://contentrewards.com/c/settings
- Whop (pengaturan akun eksternal): https://whop.com/@me/settings/external-accounts/
- Folder Overlays: https://drive.google.com/drive/folders/1tNb55mmteEYkZIs2GRyl-yI3pqQBEvYP
