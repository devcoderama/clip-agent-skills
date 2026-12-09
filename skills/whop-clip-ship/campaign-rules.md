# Campaign Rules — The Clip Ship (Whop)

Referensi aturan detail per campaign yang sudah dikerjakan, aturan umum yang
berlaku ke semua campaign, dan tabel perbandingan rate/budget.

> **Sumber angka:** angka campaign di sini berasal dari pengamatan langsung
> halaman publik Content Rewards. Ambang views dihitung dari rate dan
> min/max payout (perhitungan ditampilkan supaya bisa diperiksa). Hal yang
> tidak diketahui tertulis **`[perlu-verifikasi]`** — jangan ditebak.
>
> **Peringatan:** aturan tiap campaign bisa berubah. Brief / Google Doc
> campaign yang dibaca **setelah join** adalah sumber yang paling baru —
> dokumen ini adalah referensi, bukan pengganti brief.

---

## 0. Koreksi penting — cek live 4 Desember 2026

**Catatan bertanggal 2026-12-04 (menarik rekomendasi AUDIT.md §12c):**

Audit 3 Des 2026 merekomendasikan campaign Mumford & Sons / Chris Stapleton
dipindah ke `archive/` karena deadline brief-nya (31 Mei 2026) sudah lewat.
**Rekomendasi itu SALAH dan ditarik.** Cek live halaman publik Content
Rewards pada 4 Des 2026 00:10 WIB (tanpa login) membuktikan:

- **Mumford & Sons / Chris Stapleton: AKTIF** — status "Menerima klip",
  diluncurkan 1 minggu lalu. Anggaran terpakai naik $2.693 → $2.782 dalam
  sehari, dan jumlah kreator naik 56 → 58. Campaign yang sudah mati tidak
  menerima klip dan anggarannya tidak bergerak.
- **Ella Langley x Kameron Marlowe: AKTIF** — diluncurkan 2 bulan lalu,
  kreator naik 29 → 30.
- **Slash: AKTIF** — diluncurkan 3 hari lalu, 5 kreator.

**Kesalahan audit:** tanggal 31 Mei 2026 di brief lama dipakai sebagai dasar
arsip, padahal halaman campaign TIDAK menampilkan tanggal deadline sama sekali
— dan campaign-nya live, menerima klip, dan budget-nya terus terpakai.
Pelajaran: **deadline brief lama TIDAK BISA dipakai sebagai dasar arsip
tanpa cek live halaman campaign.** Sejak koreksi ini, tiap blok campaign di
bawah memakai `status:` + `last_verified:` + `expires:` — dan `expires:`
ditulis `[perlu-verifikasi]` bila tanggalnya tidak tercantum di halaman
publik maupun brief. Sampai ada bukti lain, ketiga campaign diperlakukan
sebagai **"aktif sampai anggaran habis"**.

Yang TIDAK bisa dicek tanpa login (tetap `[perlu-verifikasi]`): status
join/submission akun sendiri, dan formulir aplikasi Slash. Jangan minta
OTP/login ke siapa pun untuk mengeceknya.

**Tidak ada campaign yang diarsip di ronde ini.** Folder `archive/` dibuat
siap pakai (lihat `archive/README.md`) untuk campaign yang benar-benar sudah
berakhir — dibuktikan cek live, bukan dari tanggal brief lama.

**Refresh 4 Des 2026 02:39 WIB (cek ulang halaman publik Content Rewards,
tanpa login — crawl langsung, bukan dari ingatan):**

- **Mumford: AKTIF, menerima klip** — terpakai $2.782 → **$2.785**, sisa
  **$9.646** (total $12.431, min $3, maks $600, rate $2/1K, 58 kreator).
  ClippingAlpha (cermin halaman yang sama, crawl 3 Des 19:17 UTC):
  sisa $9.645, laju bakar ~$58/hari → sisa budget ~52 hari (proyeksi,
  BUKAN deadline), $1.265 dibayar ke clipper dalam 7 hari.
- **Ella: AKTIF, menerima klip** — terpakai $1.666 → **$1.673**, sisa
  **$2.471** (total $4.144, min $4,50, maks $400, rate $3/1K, kreator
  30 → **31**). ClippingAlpha: sisa $2.477, laju bakar ~$46/hari → sisa
  budget ~38 hari (proyeksi, BUKAN deadline), $429 dibayar dalam 7 hari.
- **Slash: MASIH LIVE menurut ClippingAlpha** ("Slash · Press Circuit
  Clips", $3/1K) — TAPI budget diperkirakan habis **~2–3 hari** pada laju
  bakar saat ini. Angka repo (terpakai $1.060, sisa $765, 5 kreator)
  **[perlu-verifikasi]**: URL halaman Content Rewards Slash tidak ada di
  repo sehingga sisa budget/creator tidak bisa dicek ulang dari sumber
  primer. Jangan kerjakan Slash tanpa cek live dulu.
- **Fee platform 10% (baru dicatat):** payout di dokumen ini adalah BRUTO.
  Content Rewards memotong fee 10% — bersih: Mumford $1,80/1K (maks
  $540/klip), Ella/Slash $2,70/1K (maks Ella $360/klip, Slash $180/klip).
  Sumber: ClippingAlpha + dev.to + clipsdk (meringkas ketentuan Content
  Rewards), crawl 3 Des 2026.
- Deadline ketiga campaign tetap **[perlu-verifikasi]** — tidak tercantum
  di halaman campaign mana pun.

---

## 1. Tabel Perbandingan

| Campaign | Rate (per 1K views) | Min payout / klip | Max payout / klip | Budget (total / terpakai / sisa) | Deadline | Creators | Klip sama lintas platform? |
|---|---|---|---|---|---|---|---|
| Mumford & Sons / Chris Stapleton | **$2** | **$3** (1.500 views) | **$600** (300.000 views) | $12.431 / $2.785 / **$9.646** | [perlu-verifikasi] | 58 | **BOLEH** (1x per platform) |
| Ella Langley x Kameron Marlowe | **$3** | **$4,50** (1.500 views) | **$400** (≈133.333 views) | $4.144 / $1.673 / **$2.471** | [perlu-verifikasi] | 31 | **DILARANG** (1 klip = 1 platform) |
| Slash | **$3** | **$6** (2.000 views) | **$200** (≈66.667 views) | $1.825 / $1.060 / **$765** [perlu-verifikasi] | [perlu-verifikasi] | 5 [perlu-verifikasi] | [perlu-verifikasi] |

Angka budget + creators di tabel ini `[teruji]` dari halaman publik Content
Rewards, **last_verified: 2026-12-04** — kecuali Slash (lihat §0 refresh
4 Des: angka Slash tidak bisa dicek ulang tanpa URL halaman campaign-nya).

**Fee platform 10%:** payout di tabel ini BRUTO. Bersih setelah fee:
Mumford $1,80/1K (maks $540/klip), Ella $2,70/1K (maks $360/klip),
Slash $2,70/1K (maks $180/klip). Lihat §0.

**Cara membaca ambang views:**

- Min payout $3 pada rate $2/1K → $3 ÷ $2 × 1.000 = **1.500 views**.
- Min payout $4,50 pada rate $3/1K → $4,50 ÷ $3 × 1.000 = **1.500 views**.
- Min payout $6 pada rate $3/1K → $6 ÷ $3 × 1.000 = **2.000 views**.
- Max payout $600 pada rate $2/1K → $600 ÷ $2 × 1.000 = **300.000 views**.
- Max payout $400 pada rate $3/1K → $400 ÷ $3 × 1.000 = **≈133.333 views**.
- Max payout $200 pada rate $3/1K → $200 ÷ $3 × 1.000 = **≈66.667 views**.

**Aturan yang sama untuk semua campaign di tabel:**

- Review **24–48 jam** setelah submit `[dari-repo]`.
- Views dihitung **SETELAH klip disetujui**.
- Pembayaran berhenti saat **budget campaign habis**.
- Submission lewat Content Rewards → campaign → **Kiriman / Submit**.

---

## 2. Aturan Umum (Semua Campaign)

> Satu sumber aturan umum Whop — `SKILL.md` menautkan ke sini, bukan
> mengulang isinya. **Tetap baca brief tiap campaign** karena detailnya bisa
> berbeda.

### 2.1 Wajib

- Pakai **HANYA footage dari folder yang disetujui** campaign.
- Baca brief / Google Doc campaign **sampai habis** sebelum membuat klip.
- **On-screen text** tebal, kontras tinggi, mudah dibaca; hook di detik pertama.
- **On-screen text WAJIB teks NON-LIRIK** (hook/komentar/narasi) — **lirik karaoke TIDAK dihitung sebagai on-screen text** `[teruji]` (penolakan 6 Des 2026: Mumford Clip 1 + Ella Clip 1 ditolak, $10,08 dibalikkan; alasan Ella: "no on-screen text lyrics doesn't count as on-screen text"; Mumford: "on-screen text doesn't fit the requirement"). Karaoke lirik BOLEH tetap ada sebagai subtitle, tapi klip WAJIB punya teks non-lirik yang jelas.
- Format **vertikal 9:16**, resolusi tinggi.
- Buat **judul sendiri** untuk tiap klip.
- Pakai **hashtag yang diwajibkan** campaign.
- Posting sesuai batas harian (umumnya **1–2 klip/hari, maks 3/hari** per platform).
- Akun sosial terhubung di **Whop DAN Content Rewards**.
- Catat **ID submission** dan pantau status di daftar Kiriman (https://contentrewards.com/c/submissions).

### 2.2 Dilarang (umumnya tidak dibayar)

- Watermark apa pun — **kecuali** campaign secara eksplisit mengizinkan watermark tertentu.
- On-screen text yang **HANYA lirik lagu (karaoke)** — lirik tidak dihitung sebagai on-screen text (penolakan 6 Des 2026, lihat §2.1).
- Teks asli dari sumber yang ikut tampil di klip.
- Judul menyesatkan / tidak sesuai isi.
- Judul yang sama untuk semua klip.
- Re-encode kualitas rendah.
- Repost video orang lain tanpa edit.
- Video tanpa edit (uncut / tidak diedit).
- Konten AI / deepfake / "AI slop".
- Posting video yang sama lebih dari 1x per platform.
- Repost video yang sama dengan edit berbeda.
- Klaim palsu di formulir aplikasi (risiko ditolak + akun Whop di-flag).
- Sumber footage di luar folder yang disetujui.

### 2.3 Hal yang BERBEDA tiap campaign (wajib dicek di brief)

- Apakah klip yang sama **boleh lintas platform**? (Mumford: boleh. Ella: dilarang.)
- Apakah **audio live harus dipertahankan** atau boleh diganti musik?
- Daftar **teks on-screen** yang diizinkan (tiap folder bisa punya daftar sendiri).
- Apakah **watermark The Clip Ship** diizinkan?
- Ambang views untuk mulai dibayar dan kapan **kirim analitik**.
- **Maks payout per clipper** (mis. % dari budget).
- Deadline campaign dan apa yang terjadi saat budget habis.
- Syarat screening untuk campaign apply-only.

### 2.4 Jendela submit 15 jam `[teruji]`

**Aturan submit universal 15 jam (keputusan pemilik repo 7 Des 2026,
diperkuat 16:35 — berlaku untuk Whop DAN konten.com):** submit HANYA
setelah klip mencapai **1.500 views DALAM 15 jam setelah posting**.
Bila tidak nyentuh 1.500 views dalam 15 jam → **JANGAN submit otomatis**
— laporkan angkanya ke pemilik repo dan tunggu keputusannya. Ambang
1.500 = ambang min payout ($4,50 pada rate $3/1K); ambang mulai
menghasilkan menurut brief adalah 2.000 views (§4.4) — keduanya beda,
jangan disamakan. Preflight menegakkan aturan ini
(`check_submit_window`, `SKILL.md` Langkah 5).

---

## 3. Mumford & Sons / Chris Stapleton

```yaml
status: aktif
last_verified: 2026-12-04
expires: [perlu-verifikasi]
rate: $2 per 1.000 views
min_payout: $3
max_payout: $600
budget_total: $12.431
budget_terpakai: $2.785
budget_sisa: $9.646
creators: 58
```

| Item | Keterangan |
|---|---|
| Campaign page | https://contentrewards.com/c/campaigns/ab601e43-9404-4375-8e1e-2b49db1aef26 |
| Rate | **$2 / 1.000 views** (bersih setelah fee 10%: $1,80/1K) |
| Min payout / klip | **$3** (1.500 views) |
| Max payout / klip | **$600** (300.000 views; bersih $540) |
| Budget | **$12.431** total; terpakai **$2.785**; sisa **$9.646** `[teruji]` 2026-12-04 (cek ulang 02:39 WIB; laju bakar ~$58/hari → sisa ~52 hari, proyeksi ClippingAlpha, BUKAN deadline) |
| Deadline | **[perlu-verifikasi]** — tidak tercantum di halaman campaign. Brief lama menyebut 31 Mei 2026 (atau sampai budget habis), TAPI campaign live + menerima klip + budget terus terpakai (lihat koreksi §0). Perlakukan sebagai "sampai anggaran habis" sampai ada bukti lain |
| Creators | **58** (naik dari 56 saat join) `[teruji]` 2026-12-04 |
| Maks payout per clipper | **30% dari budget** |
| Diluncurkan | 1 minggu lalu (per halaman campaign, 2026-12-04) |

Catatan budget: angka repo lama ($12.000) berbeda $431 dari angka live
($12.431) — selisih itu kini tertutup: **$12.431 adalah angka live yang
benar** `[teruji]` 2026-12-04.

### 3.1 Aturan DO (lakukan)

- **Pakai HANYA footage dari folder yang disetujui.**
- **PERTAHANKAN AUDIO LIVE — jangan menutupnya dengan musik.** (Ini koreksi penting dari brief: "Keep the live performance audio... don't cover it with music".)
- On-screen text **tebal, kontras tinggi**; **hook di 1 detik pertama**. **Teks WAJIB NON-LIRIK** (hook/komentar/narasi) — lirik karaoke TIDAK dihitung sebagai on-screen text (penolakan 6 Des 2026: Clip 1 ditolak, $4,09 dibalikkan, alasan "on-screen text doesn't fit the requirement"). **KOREKSI (9 Des 2026):** brief live TIDAK mensyaratkan jumlah kata hook — catatan lama "minimal 5 kata / maksimum 10–12 kata" SALAH dan sudah dihapus dari skill + preflight + QA gate.
- Format **vertikal 9:16**, resolusi tinggi.
- Posting **1–2 klip/hari** (maks **3/hari**).
- **1 klip per platform** — klip yang sama **BOLEH lintas platform, 1x tiap platform** (mis. klip yang sama boleh diposting 1x di YouTube, 1x di Instagram, 1x di TikTok).
- Hashtag wajib: **#mumfordandsons #chrisstapleton #cmas #performance**.
- **English only** (konten berbahasa Inggris).
- Durasi **min 8 detik**.
- **Format posting dari folder ClipShip_Overlays WAJIB dipakai** (lihat bagian 6).
- **Kirim analitik setelah 1.500 views.**

### 3.2 Aturan DON'T (ditolak / tidak dibayar)

- Watermark apa pun.
- Teks asli dari sumber yang ikut tampil.
- Judul menyesatkan / tidak sesuai isi.
- Judul yang sama untuk semua klip.
- Re-encode kualitas rendah.
- **Menutup audio live dengan musik.**
- Sumber di luar folder yang disetujui.

### 3.3 Catatan

- Klaim Content ID di YouTube (mis. klaim melodi/lirik lagu) **bukan teguran** dan umumnya **tidak berdampak pada jangkauan/visibilitas** — klaim tidak menghalangi penerbitan maupun submission ke Whop. Klaim hanya berarti pendapatan iklan YouTube (bila ada) pergi ke pemegang hak; pembayaran Whop tetap terpisah.
- Brief Google Doc dibaca ulang 4 Des 2026 dan **isinya TIDAK berubah**: audio live, min 8 detik, analitik setelah 1.500 views, maks 30% anggaran per clipper, 4 hashtag wajib.
- Contoh klip yang sudah dikerjakan: "Here" Live at CMA Awards 2026, window 74,8–111,5 dtk (36,7 dtk), overlay **04_Big_Meme_Caption**, subtitle Montserrat ExtraBold, audio live dipertahankan.
- **Potensi benturan — brief menang:** campaign ini mewajibkan format Overlays, sementara sebagian campaign menulis aturan "posting di halaman sendiri: hapus layer Clip Ship, tanpa watermark". Bila brief Mumford terbaru mengubah aturan overlay/watermark, **brief yang dipakai** — bukan aturan campaign lain, bukan dokumen ini.

---

## 4. Ella Langley x Kameron Marlowe

```yaml
status: aktif
last_verified: 2026-12-04
expires: [perlu-verifikasi]
rate: $3 per 1.000 views
min_payout: $4.50
max_payout: $400
budget_total: $4.144
budget_terpakai: $1.673
budget_sisa: $2.471
creators: 31
```

| Item | Keterangan |
|---|---|
| Campaign page | https://contentrewards.com/c/campaigns/73994536-d25c-4577-b351-ddfee2e18586 |
| Rate | **$3 / 1.000 views** (bersih setelah fee 10%: $2,70/1K) |
| Min payout / klip | **$4,50** (1.500 views) |
| Max payout / klip | **$400** (≈133.333 views; bersih $360) |
| Budget | **$4.144** total; terpakai **$1.673**; sisa **$2.471** `[teruji]` 2026-12-04 (cek ulang 02:39 WIB; laju bakar ~$46/hari → sisa ~38 hari, proyeksi ClippingAlpha, BUKAN deadline) |
| Deadline | **[perlu-verifikasi]** — tidak ada tanggal di halaman campaign maupun brief |
| Creators | **31** (naik dari 30) `[teruji]` 2026-12-04 |
| Diluncurkan | 2 bulan lalu (per halaman campaign, 2026-12-04) |

### 4.1 Aturan DO (lakukan)

- **Pakai semua 3 folder asset** yang disediakan.
- **On-screen text WAJIB di setiap klip** — teks diambil dari **daftar teks per folder** (tiap folder punya daftar teksnya sendiri). **Teks WAJIB NON-LIRIK** (hook/komentar/narasi) — **lirik karaoke TIDAK dihitung sebagai on-screen text** `[teruji]` (penolakan 6 Des 2026: Clip 1 ditolak, $5,99 dibalikkan, alasan resmi: "no on-screen text lyrics doesn't count as on-screen text"). Karaoke lirik BOLEH tetap ada sebagai subtitle, tapi klip WAJIB punya teks non-lirik yang jelas.
- **Buat judul sendiri** untuk tiap klip.
- Hashtag wajib: **#kameronmarlowe #country #ellalangley** + kata **"Strangers"** di judul/caption.
- Durasi **min 8 detik** (tabel posting: **15 detik – 2 menit**).
- Posting **1–2/hari per platform, maks 3/hari**.
- Akun sosial **harus terhubung ke Whop**.

### 4.2 Aturan DON'T (TIDAK DIBAYAR)

- Tanpa on-screen text.
- Repost video orang lain.
- Video tanpa edit (uncut).
- Hashtag selain "Strangers" (di luar hashtag yang didaftar).
- Konten AI / deepfake / "AI slop".
- Posting video yang sama **lebih dari 1x per platform**.
- Repost video yang sama dengan **edit berbeda**.
- Watermark — **KECUALI watermark The Clip Ship diizinkan**.

### 4.3 ⚠️ ATURAN PALING PENTING — lintas platform DILARANG

> **Ella MELARANG klip yang sama lintas platform. SATU klip = SATU platform saja.**
>
> "Uploading the same clip across multiple platforms" ada di daftar NOT-PAID.
>
> Artinya: kalau satu momen sudah dibuat jadi klip untuk TikTok, **jangan** posting klip yang sama (atau versi edit berbeda dari momen yang sama) ke YouTube atau Instagram. Buat klip **baru dari momen berbeda** untuk tiap platform.

Ini kebalikan dari Mumford — jangan sampai tertukar.

### 4.4 Ambang penghasilan

- Brief menyatakan: **klip harus mencapai 2.000 views sebelum mulai menghasilkan**.
- (Perhitungan min payout $4,50 pada rate $3/1K = 1.500 views. Kedua angka ini sama-sama tertulis di brief — patuhi ambang **2.000 views** sebagai syarat mulai menghasilkan. Sumber: brief campaign Ella; keputusan ini didokumentasikan di sini supaya tidak "diperbaiki" diam-diam jadi 1.500.)

---

## 5. Slash

```yaml
status: kandidat
last_verified: 2026-12-04
expires: [perlu-verifikasi]
rate: $3 per 1.000 views
min_payout: $6
max_payout: $200
budget_total: $1.825
budget_terpakai: $1.060  # [perlu-verifikasi]
budget_sisa: $765  # [perlu-verifikasi] — ClippingAlpha: habis ~2-3 hari
creators: 5  # [perlu-verifikasi]
```

| Item | Keterangan |
|---|---|
| Campaign page | **[perlu-verifikasi]** — URL halaman Content Rewards Slash belum ada di repo; angka di blok ini tidak bisa dicek ulang dari sumber primer |
| Rate | **$3 / 1.000 views** (bersih setelah fee 10%: $2,70/1K) |
| Min payout / klip | **$6** (2.000 views) |
| Max payout / klip | **$200** (≈66.667 views; bersih $180) |
| Budget | **$1.825** total; terpakai **$1.060**; sisa **$765** `[perlu-verifikasi]` 2026-12-04 — ClippingAlpha 3 Des: "Slash · Press Circuit Clips" masih live, TAPI budget diperkirakan habis **~2–3 hari**; jangan kerjakan tanpa cek live dulu |
| Deadline | **[perlu-verifikasi]** — tidak ditampilkan di halaman campaign |
| Creators | **5** `[perlu-verifikasi]` 2026-12-04 |
| Tipe | **Apply-only** (butuh persetujuan sebelum materials terbuka) |
| Diluncurkan | 3 hari lalu (per halaman campaign, 2026-12-04) |

### 5.1 Syarat screening (wajib di formulir aplikasi)

- **Halaman dengan 200rb+ views/bulan.** Formulir aplikasi menanyakan hal ini secara eksplisit.
- Syarat ini **TIDAK BISA diverifikasi dari halaman publik**: brief terkunci sampai diterima, dan pertanyaan screening hanya muncul di dialog aplikasi saat login — terakhir terlihat 3 Des 2026: wajib pilih akun + "Only apply if you have a page that generates 200k+ views/month *". Tetap **KANDIDAT**, `[perlu-verifikasi]` — JANGAN klaim apa pun soal syarat ini sampai terlihat langsung di formulir.

### 5.2 ⚠️ JANGAN menulis klaim palsu

- **Jangan pernah mengklaim** sebuah halaman punya 200rb+ views/bulan kalau tidak ada buktinya.
- Risiko: aplikasi **ditolak** dan akun Whop bisa **di-flag**.
- Kalau tidak ada halaman yang memenuhi syarat, **lewati campaign ini** dan fokus ke campaign lain.
- Tanyakan ke pemilik akun halaman mana yang benar-benar memenuhi syarat sebelum mengisi formulir.

### 5.3 Aturan lain

- Detail rules, folder asset, hashtag, durasi, dan batas posting **terkunci sampai aplikasi disetujui** — perlu dicek di campaign setelah approved.

---

## 6. Folder Overlays (Format Posting)

> Satu sumber folder Overlays — `SKILL.md` menautkan ke sini, bukan mengulang
> isinya.

Sebagian campaign (termasuk **Mumford — WAJIB**) mengharuskan format posting dari folder ini:

- **Google Drive:** https://drive.google.com/drive/folders/1tNb55mmteEYkZIs2GRyl-yI3pqQBEvYP
- **Isi:** 13 format + `HOW_TO_USE.txt`:

| # | Format |
|---|---|
| 01 | Tweet Card Dark |
| 02 | Tweet Card Light |
| 03 | Tweet Plus Reply |
| 04 | Big Meme Caption |
| 05 | White Meme |
| 06 | Stacked Comparison |
| 07 | Comment Reply |
| 08 | News Card |
| 09 | Fullscreen Text Box |
| 10 | Reddit Thread |
| 11 | Condensed Headline |
| 12 | Collage Pill |
| 13 | Reaction Split Pill |

**Cara memilih format:** baca `HOW_TO_USE.txt` dan brief campaign. Pilih format yang membuat hook paling jelas dan tidak menutupi performer / subjek utama.

Contoh yang terbukti `[dari-repo]`:

- **Live music (Mumford):** **04_Big_Meme_Caption** — caption besar di bar atas, jendela video besar di bawah (67% frame) sehingga penampilan live tetap jadi bintang.
- Format tweet / Reddit / News (01, 02, 03, 08, 10) terlalu kecil dan berorientasi screenshot — kurang cocok untuk live music.
- **09_Fullscreen_Text_Box** (kotak teks putih di tengah) akan menutupi performer — hindari untuk live performance.
- Pill (12, 13) untuk reaksi / komparasi, bukan live music.

**Catatan watermark:** sebagian campaign menulis aturan "posting di halaman sendiri: hapus layer Clip Ship, tanpa watermark". Periksa brief campaign — jangan memakai watermark The Clip Ship kecuali campaign secara eksplisit mengizinkannya (Ella mengizinkan; Mumford tidak). Bila brief dan aturan Overlays berbenturan, **brief menang** (lihat §3.3).

---

## 7. Cara Submit (Ringkasan)

Detail lengkap cara submit adalah satu sumber di **`SKILL.md` Langkah 5**
(clip picker → tempel URL bila klip tidak muncul → catat ID submission →
verifikasi di daftar Kiriman). **Syarat sebelum submit: aturan jendela
15 jam (§2.4) — klip harus sudah 1.500 views dalam 15 jam setelah
posting; bila belum, JANGAN submit, laporkan ke pemilik repo.** Ringkasan:

1. Buka campaign di https://contentrewards.com → **Kiriman / Submit**.
2. Pilih akun + klip lewat **pemilih klip bawaan form**.
3. **Kalau klip tidak muncul di pemilih (terutama YouTube):** batalkan pemilih, lalu **tempel URL publik klip langsung di kotak tautan**.
4. Kirim — dialog **"Klip terkirim"** menandakan berhasil.
5. **Catat ID submission** (UUID) di `references/submission-tracker.csv`.
6. Verifikasi di https://contentrewards.com/c/submissions — status harus **MENUNGGU REVIEW**.
7. Total akun di halaman Kiriman: **Klip, Menunggu, Disetujui, Ditolak, Dihapus**.

---

## 8. Template Aturan Campaign Baru

> Salin blok ini saat menambah campaign baru. Isi dari halaman publik
> Content Rewards (tanpa login) + brief setelah join. Yang belum diketahui
> tulis `[perlu-verifikasi]` — jangan ditebak. Setelah terisi, jalankan
> `python3 scripts/lint_skills.py` dari root repo: tiap blok campaign wajib
> lolos cek `status:` + `last_verified:`.

```yaml
status: aktif            # aktif | kandidat | (arsip -> pindah ke archive/)
last_verified: 2026-12-04
expires: [perlu-verifikasi]   # tanggal YYYY-MM-DD bila ada, atau [perlu-verifikasi]
rate: $X per 1.000 views
min_payout: $X
max_payout: $X
budget_total: $X
budget_terpakai: $X
budget_sisa: $X
creators: N
```

Checklist pengisian:

1. Rate, min/max payout, budget total/terpakai/sisa, creators — dari halaman publik campaign; cantumkan tanggal cek sebagai `last_verified`.
2. Deadline — hanya tulis tanggal bila tercantum di halaman campaign atau brief. Bila tidak ada tanggalnya, tulis `[perlu-verifikasi]` dan perlakukan sebagai "sampai anggaran habis". **Jangan memakai tanggal brief lama sebagai dasar arsip tanpa cek live** (lihat koreksi §0).
3. Lintas platform: BOLEH (1x per platform) / DILARANG (1 klip = 1 platform) / `[perlu-verifikasi]`.
4. Aturan DO/DON'T: audio (live/diganti), on-screen text (wajib/opsional + daftar teks), hashtag wajib + kata judul, durasi min + rentang, batas posting harian, format Overlays (wajib/opsional), watermark (dilarang/diizinkan), kapan kirim analitik, maks payout per clipper.
5. Tipe: join langsung / apply-only (+ syarat screening bila ada).
6. Bila campaign berakhir (cek live: tidak menerima klip + budget habis + deadline lewat), pindahkan bloknya ke `archive/` dengan catatan tanggal + bukti — jangan hapus diam-diam.
7. Perbarui tabel perbandingan (§1) dan preset `scripts/campaign_calc.py` bila campaign ini masuk preset.

---

## 9. Referensi

- The Clip Ship (Whop): https://whop.com/theclipship/exp_gELKSum0xoWk9l/app/?type=clipping
- Content Rewards (login langsung): https://contentrewards.com/login
- Content Rewards (daftar Kiriman): https://contentrewards.com/c/submissions
- Content Rewards (pengaturan akun): https://contentrewards.com/c/settings
- Whop (pengaturan akun eksternal): https://whop.com/@me/settings/external-accounts/
- Folder Overlays: https://drive.google.com/drive/folders/1tNb55mmteEYkZIs2GRyl-yI3pqQBEvYP
- Panduan lengkap workflow: lihat `SKILL.md` di folder skill ini.
- Campaign Mumford: https://contentrewards.com/c/campaigns/ab601e43-9404-4375-8e1e-2b49db1aef26
- Campaign Ella: https://contentrewards.com/c/campaigns/73994536-d25c-4577-b351-ddfee2e18586
- Arsip campaign berakhir: `archive/README.md`
