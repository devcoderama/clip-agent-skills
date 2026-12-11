---
name: clip-performance-loop
description: "Belajar dari data performa klip — catat metrik per klip dan per variabel eksperimen (hook, durasi, jam posting, layout, caption), analisis mingguan, dan putuskan lakukan lagi / hentikan / uji. Dipakai setelah klip tayang (pemicu: metrik, retention, review mingguan, payout Whop, rubrik momen) dan sebelum memilih momen berikutnya."
version: 0.3.0
last_verified: 2026-12-11
---

# Clip Performance Loop — Belajar dari Data

> **Bahasa:** Bahasa Indonesia; istilah teknis (retention, completion, hook, payout, submission) tetap Inggris.
>
> **Kejujuran growth:** tidak ada teknik yang menjamin FYP/viral. Algoritma tidak dibuka ke publik. Skill ini hanya membuat keputusan berdasar data yang kamu ukur sendiri — bukan tebakan, bukan perasaan. Aturan lengkap: lihat [policies.md](../../references/policies.md) §6.
>
> **Label fakta:** `[teruji]` = dijalankan/diukur sendiri; `[dari-repo]` = klaim lama, belum diuji ulang; `[perlu-verifikasi]` = belum bisa dipastikan, butuh data/uji lanjutan.

## 1. Tujuan

- Mengubah angka performa klip (views, retention, completion, share, save, follower gain) menjadi keputusan yang bisa dieksekusi: **lakukan lagi / hentikan / uji**.
- Menghubungkan performa ke tiga tempat lain: payout Whop yang sebenarnya (`whop-clip-ship`), bobot rubrik momen (`youtube-clipping`), dan kegagalan QA (`clip-qa-gate`).
- Mencegah keputusan dari satu klip yang kebetulan bagus/jelek: semua kesimpulan memakai **sampel minimum** dan ditulis dengan batasannya.

## 2. Kapan dipakai

- **Setelah posting:** catat metrik tiap klip pada 24 jam, 48 jam, dan 7 hari (§4.1).
- **Setiap minggu:** jalankan review mingguan (§5) — idealnya di hari yang sama tiap minggu, sesudah semua klip minggu itu mencapai umur 48 jam.
- **Sebelum memilih momen berikutnya:** cek tabel keputusan minggu lalu; jangan ulangi variabel yang sudah diputuskan "hentikan".
- **Setelah payout Whop cair:** bandingkan payout aktual vs estimasi (§6).
- **Jangan dipakai untuk:** menilai klip yang belum berumur 48 jam (vonis Shorts di 48 jam — §4.1), atau membandingkan klip beda platform tanpa mencatat platformnya (angka antar-platform tidak sebanding begitu saja `[dari-repo]`).

## 3. Input yang dibutuhkan

| Input | Dari mana | Wajib? |
|---|---|---|
| `templates/metrics-log.csv` (terisi) | File ini, satu baris per klip | Ya |
| Angka metrik per klip (views, avg watch, retention %, completion %, shares, saves, follower gain) | Analytics platform (YouTube Studio / TikTok Analytics / Instagram Insights) | Ya |
| Variabel eksperimen tiap klip (hook, durasi, jam posting, layout, preset caption) | Catatan saat produksi/posting | Ya |
| `submission-tracker.csv` (Whop) | `skills/whop-clip-ship/references/submission-tracker.csv` | Bila klip itu submission Whop |
| Log keputusan minggu lalu | `templates/weekly-review.md` yang sudah terisi | Ya (untuk review ke-2 dan seterusnya) |

**Aturan pencatatan:** satu klip = satu baris. Jangan gabung dua platform dalam satu baris — klip yang sama tayang di Shorts dan Reels = dua baris. Jam posting dicatat dalam WIB. Alasan gagal QA dari laporan `clip-qa-gate` ikut dicatat (§4.4).

## 4. Langkah

### 4.1 Catat metrik tiap klip (24 jam / 48 jam / 7 hari)

1. Isi satu baris di `templates/metrics-log.csv` saat klip diposting (kolom identitas + variabel eksperimen + `qa_result`).
2. Kembali pada **24 jam, 48 jam, dan 7 hari** setelah posting, isi `views`, `avg_watch_s`, `retention_pct`, `completion_pct`, `shares`, `saves`, `follower_gain`. Tulis angka yang sama persis dengan yang ditampilkan analytics — jangan dibulatkan ke "sekitar".
3. Bila analytics platform tidak menampilkan salah satu metrik, kosongkan kolomnya dan tulis alasannya di `notes` — jangan isi 0 dan jangan tebak angkanya `[perlu-verifikasi]` (ketersediaan metrik per platform belum dipetakan lengkap; lihat §8).
4. Untuk klip Whop, isi juga kolom submission (`campaign`, `submission_id`, `payout_estimate_usd`) saat submit, dan `payout_actual_usd` setelah payout cair (§6).
5. **Vonis di 48 jam, bukan 24 jam** — tes distribusi Shorts berjalan bergelombang 24–72 jam dan angka views publik lag; klip yang flat di 24 jam belum tentu gagal. Keputusan "lakukan lagi / hentikan" memakai metrik **48 jam** sebagai titik vonis pertama (metrik 7 hari tetap dicatat, butir 7).
6. **Diagnosis Shorts stuck (Studio — bukan angka publik):** buka Analytics → Content → Shorts per klip, catat `Shown in feed` dan `How many chose to view` di `notes`. `Shown in feed` rendah = masalah distribusi/topik/restriksi (cek kolom Restrictions di halaman Content); shown OK tapi chose-to-view rendah = masalah hook. Tulis diagnosisnya di review mingguan — tanpa ini, perbaikan menebak-nebak. Detail: `../../docs/RESEARCH-SHORTS-VIEWS-2026-12.md` §3.
7. **Bandingkan vs median kanal sendiri, bukan angka absolut** — YouTube tidak mempublikasikan threshold viewed/APV yang bagus; angka vendor (65%/70%/75%) saling bertentangan dan bukan aturan. Pakai median kanal itu dari §4.2 sebagai baseline. **Lonjakan telat itu normal:** data vendor Socialinsider (3 jt Shorts, 2025) — rata-rata views terbesar justru di hari 25–30; klip yang flat di 48 jam tetap dipantau sampai 7 hari sebelum diputuskan "hentikan".

**Definisi kolom** — lihat [references/metrics-columns.md](references/metrics-columns.md). Kolom baru (§5.7): `style_preset` (gaya edit), `hook_variant` (A/B/C), `cut_count` (jumlah cut), `qa_score` (skor QA 0–30), `metric_age` (`24h`/`48h`/`7d`). Skor rubrik momen asal dicatat di `notes` sebagai `skor-hook:16, skor-emosi:14, ...` (ketujuh kriteria, untuk kalibrasi §7).

### 4.2 Jalankan analisis otomatis

```bash
python3 scripts/analyze_metrics.py templates/metrics-log.csv
```

Script (stdlib saja, tanpa dependensi) mengeluarkan: klip terbaik/terburuk berdasar retention + completion, **median + IQR** per hook / durasi / jam posting / layout / platform / preset / gaya / varian hook / jumlah cut / skor QA, deteksi outlier (pagar IQR 1,5x), dan saran awal "lakukan lagi / hentikan / uji" lengkap dengan alasan (n, median, IQR). **Script tidak memutuskan sendiri** — sarannya harus dibaca bersama konteks minggu itu (§5). Bandingkan dua varian dengan `--compare A B --by hook_variant` (uji sederhana Mann-Whitney U, lihat [references/weekly-report.md](references/weekly-report.md) §3).

**Batasan jujur `[teruji]`:** pada sampel kecil (di bawah 3 klip per kelompok), rata-rata per kelompok tidak stabil — satu klip ekstrem bisa membalikkan kesimpulan. Script menandai kelompok dengan n < 3 sebagai "data tipis, jangan putuskan dari sini" dan memakai median (lebih tahan terhadap ekstrem daripada rata-rata). Yang TIDAK bisa dihitung script ini: pengaruh variabel yang bercampur (mis. hook bagus + jam bagus dalam satu klip) dan efek distribusi platform yang tidak terlihat dari angka. Uji Mann-Whitney-nya UJI SEDERHANA (bukan bukti kausal; p hanya agak stabil pada n ≥ 5 per varian). Untuk itu, pakai §5 (penilaian manusia + log keputusan), bukan angka mentah.

### 4.3 Uji jam posting sebagai eksperimen (bukan jam tetap)

**Keputusan pemilik, 4 Des 2026:** jadwal 07:00 + 19:00 WIB (`config.example.yaml` → `posting.default_times_wib`) adalah **variabel eksperimen**, bukan jam tetap tanpa data `[dari-repo]`. Cara menguji jam lain (satu variabel berubah, sisanya tetap):

1. **Uji satu jam baru** (mis. 12:00 atau 21:00 WIB) sambil mempertahankan hook, durasi, layout, dan jenis konten yang sebanding. Jangan ganti jam + hook sekaligus — hasilnya tidak bisa diatribusikan ke jam.
2. **Sampel minimum: 3 klip per jam yang diuji**, dalam platform yang sama (jam 19:00 di Shorts vs di Reels = dua eksperimen berbeda). Di bawah 3 klip, tulis "belum cukup data" — jangan simpulkan.
3. **Keputusan:** jam baru jadi default hanya bila retention + completion 3 klipnya **lebih baik dari baseline 07:00/19:00 pada platform dan jenis konten yang sama**, dan selisihnya konsisten (bukan 1 klip bagus + 2 klip biasa). Bila ragu, uji 3 klip lagi. Catat perubahan default di `notes` review + (bila ada) `config.yaml` — jangan ubah diam-diam.

### 4.4 Catat kegagalan QA sebagai data

Klip yang gagal QA (`clip-qa-gate`) **tidak di-upload, tapi alasannya dicatat** — kegagalan yang tidak dicatat akan terulang.

1. Tambahkan satu baris di `metrics-log.csv` untuk klip gagal QA dengan `qa_result` = `FAIL:<alasan singkat>` (mis. `FAIL:caption-keluar-safe-zone`).
2. Kolom metrik (`views` dst.) dikosongkan — klip tidak tayang, jadi tidak ada metrik. Isi `notes` dengan apa yang diperbaiki sebelum render ulang (atau "dibuang, tidak di-render ulang").
3. Di review mingguan, hitung **jumlah + pola alasan gagal QA** minggu itu. Bila satu alasan muncul ≥2 kali, itu sinyal proses (bukan kebetulan): perbaiki langkah produksinya, bukan klipnya saja. Contoh generik: dua kali `FAIL:caption-keluar-safe-zone` → cek preset caption sebelum render berikutnya.

### 4.5 Review mingguan (prosedur)

Pakai [templates/weekly-review.md](templates/weekly-review.md) — atau buat drafnya otomatis dengan `--weekly-report` (§4.8). Urutan tetap:

1. Jalankan `analyze_metrics.py`, salin ringkasannya ke template.
2. **Klip terbaik / terburuk:** 2–3 klip tiap ujung — tulis APA yang sama di antara mereka (hook? durasi? jam? layout? gaya?). Untuk yang terburuk, cek dulu penyebab teknis (gagal QA yang lolos, audio rusak) sebelum menyalahkan hook/jam.
3. **Pola per variabel + keputusan** `lakukan lagi` / `hentikan` / `uji` (lihat §5.1) — satu baris kesimpulan per variabel, lengkap dengan n.
4. **Payout Whop** (§6), **usulan bobot rubrik** (§7), **pemenang** (§4.8) bila relevan minggu itu.
5. Simpan review dengan tanggal; jangan timpa review minggu lalu.

### 4.6 Impor data dari ekspor platform

Jangan salin angka manual bila ekspor tersedia — impor dari file lokal: `python3 scripts/import_metrics.py ekspor.csv --age 48h --append templates/metrics-log.csv`. Didukung: YouTube Studio (`Table data.csv`), YouTube Analytics API (hasil query disimpan sebagai CSV), TikTok Studio, Meta Business Suite. **Tidak memanggil API, tidak pernah membaca/menyimpan kredensial.** Kolom yang tidak ada di ekspor (hook, layout, preset, varian, cut, skor QA) dibiarkan kosong, diisi manual. Prosedur + status verifikasi format: [references/import-formats.md](references/import-formats.md).

### 4.7 Kurva retensi → saran edit per detik

`python3 scripts/retention_curve.py kurva.csv --duration 45 --clip-id CONTOH-001` — skrip menandai drop-off terbesar + hook drop (0–3 dtk) dan memetakannya ke detik klip ("hook gagal di detik 2", "drop-off di detik 14 — cek dead air di detik itu"). **Kurva menjelaskan KAPAN penonton pergi, bukan MENGAPA** — sarannya hipotesis yang dicek manual. Saat ini hanya YouTube yang menyediakan kurva (TikTok/IG tidak — `[perlu-verifikasi]`). Detail: [references/retention-curve.md](references/retention-curve.md).

### 4.8 Laporan mingguan otomatis + pemenang

`python3 scripts/analyze_metrics.py templates/metrics-log.csv --weekly-report review-2026-12-07.md --period "2026-12-01 s.d. 2026-12-07"` dan `python3 scripts/analyze_metrics.py templates/metrics-log.csv --winners ../fyp-strategy/references/winners.md`. Pemenang = skor gabungan ≥ median + 5 dan retention ≥ median (median kanal sendiri; butuh n ≥ 3 klip tayang) — dicatat otomatis ke `skills/fyp-strategy/references/winners.md` + pola yang berulang (hook, durasi, gaya, jam). Sebelum syarat terpenuhi, file itu berisi "belum ada data / belum ada pemenang". Aturan lengkap: [references/weekly-report.md](references/weekly-report.md).

## 5. Output & kriteria lulus

**Output tiap minggu:**

- `metrics-log.csv` terisi (satu baris per klip + per klip gagal QA).
- Satu `weekly-review.md` terisi: ringkasan script + tabel keputusan + log keputusan (drafnya bisa dibuat `--weekly-report`, §4.8).
- `winners.md` (`fyp-strategy/references/`) diperbarui dari data — atau tertulis jujur "belum ada data / belum ada pemenang" bila syarat belum terpenuhi.
- Bila ada payout cair: kolom `payout_actual_usd` terisi + selisih vs estimasi dicatat.
- Bila ada usulan bobot rubrik: tertulis sebagai **usulan** (bukan perubahan rubrik) dengan data pendukungnya.

**Kriteria lulus (review mingguan dianggap selesai):**

- [ ] Semua klip minggu itu ada barisnya (termasuk yang gagal QA).
- [ ] Metrik 48 jam terisi untuk semua klip yang sudah berumur ≥48 jam.
- [ ] Setiap kesimpulan menyebut n (jumlah klip) — tidak ada klaim dari 1 klip.
- [ ] Setiap keputusan `lakukan lagi / hentikan / uji` punya alasan + data pendukung (bukan "feeling").
- [ ] Tidak ada kalimat "pasti FYP/viral" di review mana pun.

### 5.1 Contoh keputusan generik (CONTOH — bukan data asli)

| Variabel | Pengamatan (contoh) | Keputusan | Alasan |
|---|---|---|---|
| Hook `pertanyaan` | 4 klip, retention rata-rata lebih tinggi dari hook `angka` (3 klip) | **Lakukan lagi** | Pola konsisten di n=4 vs n=3, platform sama |
| Durasi >60 dtk | 3 klip, completion di bawah 40% semua | **Hentikan** (untuk jenis konten ini) | Completion rendah konsisten; coba potong lebih pendek |
| Jam 12:00 WIB | 2 klip, hasil campur (1 bagus, 1 biasa) | **Uji** | n=2, di bawah sampel minimum 3 — tambah 1 klip lagi |

## 6. Hubungan ke whop-clip-ship — payout aktual vs estimasi

1. **Sumber data payout:** [submission-tracker.csv](../whop-clip-ship/references/submission-tracker.csv) — headernya `[teruji]` cocok persis dengan yang disepakati (dicek 4 Des 2026): `campaign,submission_id,platform,url,posted_at,status,views_24h,views_48h,views_7d,payout_estimate_usd`.
2. **Kunci penghubung:** `submission_id` — nilai yang sama di `metrics-log.csv` dan di `submission-tracker.csv`. Bila ID tidak cocok, jangan gabungkan angkanya; perbaiki ID-nya dulu.
3. **Estimasi payout** (diisi saat submit): `views` × rate campaign / 1.000, dibatasi min/max payout per klip dari `campaign-rules.md`. Estimasi BUKAN janji bayar — views dihitung SETELAH klip disetujui `[dari-repo]`, dan campaign berhenti membayar saat budget habis.
4. **Payout aktual** (diisi setelah cair): angka dari Content Rewards / Whop. Hitung **selisih = aktual − estimasi** per klip dan rata-rata per campaign. Bila selisih negatif konsisten, cek dulu penyebabnya (views dihitung setelah approval? Ada batas max payout? Budget habis?). **Keputusan:** campaign yang aktualnya konsisten di bawah estimasi → turunkan prioritas minggu berikut (catat di review); yang sesuai / melebihi estimasi → pertahankan. Jangan putuskan dari 1 klip.
5. **Larangan:** jangan klaim palsu di formulir submission, jangan laporkan views yang belum disetujui sebagai views final. Aturan lengkap: [policies.md](../../references/policies.md) §5 dan [whop-clip-ship/SKILL.md](../whop-clip-ship/SKILL.md).

## 7. Hubungan ke youtube-clipping — usulan penyesuaian bobot rubrik

Rubrik skor kandidat momen (`youtube-clipping`, 7 kriteria: hook kuat, puncak emosi, berdiri sendiri tanpa konteks, payoff jelas, bisa dikutip, dinamika visual, risiko hak cipta) **tidak diubah oleh skill ini**. Yang dilakukan skill ini: **mengusulkan** penyesuaian bobot berdasar hasil nyata, dengan prosedur:

1. Untuk tiap klip yang tayang, catat skor momen asalnya (dari `moments.json`) di `notes` metrics-log (mis. `skor-hook:16, skor-emosi:14, ...` — ketujuh kriteria; format persis di [references/metrics-columns.md](references/metrics-columns.md) §2) dan isi `metric_age` = `7d` saat metrik 7 hari dicatat.
2. Setelah ≥5 klip dengan skor lengkap dan metrik 7 hari, bandingkan: kriteria mana yang skornya tinggi pada klip ber-retention tinggi, dan kriteria mana yang tidak membedakan klip bagus vs jelek. Syarat sampel lengkap (termasuk ≥2 platform) ada di [references/weekly-report.md](references/weekly-report.md) §5 — sebelum syarat terpenuhi, `analyze_metrics.py` menulis "belum memenuhi syarat, n = …", bukan usulan.
3. **Usulan yang valid** harus menyebut: kriteria, arah perubahan bobot (naik/turun), data pendukung (n klip + angka rata-rata), dan contoh klipnya. **Usulan yang TIDAK valid:** dari n < 5 klip; dari satu platform saja lalu digeneralisasi ke semua; tanpa angka. Tulis usulannya di review mingguan sebagai "USULAN — belum diterapkan"; perubahan rubriknya sendiri diputuskan dan dilakukan di skill `youtube-clipping`, bukan di sini.
4. Kriteria **risiko hak cipta tidak pernah diturunkan bobotnya** demi performa — kebijakan menang atas taktik growth ([policies.md](../../references/policies.md)).

## 8. Perangkap

- **Satu klip viral ≠ pola.** Jangan ubah strategi dari satu klip. Tunggu n ≥ 3 per kelompok, dan tulis n-nya.
- **Vonis di bawah 48 jam.** Klip Shorts yang flat di 24 jam belum tentu gagal — tes distribusi bergelombang 24–72 jam dan angka publik lag. Vonis di 48 jam vs median kanal sendiri (§4.1).
- **Membandingkan apel vs jeruk / variabel bercampur.** Klip beda platform, jenis konten, atau campaign tidak bisa dibandingkan langsung tanpa mencatat perbedaannya; klip yang ganti hook + jam + durasi sekaligus tidak bisa dipakai untuk menyimpulkan variabel mana yang berpengaruh.
- **Metrik vanity.** Views tinggi + retention rendah = orang klik lalu pergi. Baca retention/completion/shares dulu, views belakangan.
- **Hook menyesatkan.** Hook yang menjanjikan lebih dari isi klip bisa menaikkan klik tapi merusak completion dan kepercayaan penonton — jangan ulangi hook seperti itu walau views-nya tinggi (larangan clickbait: [policies.md](../../references/policies.md) §5).
- **Survivorship bias.** Klip gagal QA tidak tayang dan tidak punya metrik — tapi alasannya tetap data (§4.4). Jangan hanya belajar dari klip yang lolos.
- **Estimasi payout ≠ janji.** Views sebelum approval tidak dihitung `[dari-repo]`; budget campaign bisa habis. Jangan laporkan estimasi sebagai pemasukan.
- **Angka platform berubah.** Definisi metrik dan ketersediaan analytics per platform bisa berubah `[perlu-verifikasi]` — cek ulang bila ada kolom yang tiba-tiba kosong/berbeda.
- **Larangan etika (eksplisit):** tidak ada fake engagement/views, judul menyesatkan, repost tanpa transformasi, musik berhak cipta tanpa izin, konten AI "slop" massal, klaim palsu di formulir, penyimpanan/penebakan/pengiriman ulang kode login/OTP. Login selalu dilakukan pemilik akun sendiri. Detail: [policies.md](../../references/policies.md) §5.
- **Privasi:** jangan tulis email, nama akun, atau nama channel asli di `metrics-log.csv` atau review. Data contoh harus generik/fiktif dan diberi label CONTOH.

## 9. Referensi

- [templates/metrics-log.csv](templates/metrics-log.csv) — template pencatatan metrik + kolom submission Whop.
- [templates/weekly-review.md](templates/weekly-review.md) — template review mingguan.
- [scripts/analyze_metrics.py](scripts/analyze_metrics.py) — analisis otomatis (stdlib saja): median/IQR, uji varian, outlier, `--weekly-report`, `--winners`.
- [scripts/import_metrics.py](scripts/import_metrics.py) — impor ekspor CSV platform ke metrics-log (tanpa API, tanpa kredensial).
- [scripts/retention_curve.py](scripts/retention_curve.py) — impor kurva retensi + drop-off → saran edit per detik.
- [references/import-formats.md](references/import-formats.md) — prosedur impor per platform + status verifikasi formatnya.
- [references/retention-curve.md](references/retention-curve.md) — kurva retensi: yang bisa/tidak bisa diimpor + drop-off ke saran edit.
- [references/metrics-columns.md](references/metrics-columns.md) — definisi semua kolom metrics-log (termasuk kolom baru §5.7).
- [references/weekly-report.md](references/weekly-report.md) — laporan mingguan otomatis, definisi pemenang, aturan kalibrasi.
- [templates/examples/README.md](templates/examples/README.md) — contoh file ekspor SINTETIS untuk latihan impor.
- [../fyp-strategy/references/winners.md](../fyp-strategy/references/winners.md) — pemenang (ditulis otomatis `--winners`; saat ini belum ada data nyata).
- [platform-specs.md](../../references/platform-specs.md) — durasi maksimum, safe zone, preset caption (`shorts-only` / `cross-post`), loudness (last_verified 2026-12-03).
- [docs/RESEARCH-SHORTS-VIEWS-2026-12.md](../../docs/RESEARCH-SHORTS-VIEWS-2026-12.md) — riset Des 2026: kenapa Shorts stuck (aturan orisinalitas 1 Okt 2026, zona mati durasi, vonis 48 jam) + diagnosis Studio vs median kanal sendiri.
- [policies.md](../../references/policies.md) — hak cipta, orisinalitas, larangan etika, kejujuran growth.
- [config.example.yaml](../../config.example.yaml) — jadwal default 07:00 + 19:00 WIB (variabel eksperimen, §4.3).
- [whop-clip-ship/SKILL.md](../whop-clip-ship/SKILL.md) — alur campaign, submission, dan tracker (`references/submission-tracker.csv`).
- [youtube-clipping/SKILL.md](../youtube-clipping/SKILL.md) — rubrik skor kandidat momen + output `moments.json`.
- [clip-qa-gate/SKILL.md](../clip-qa-gate/SKILL.md) — gerbang QA sebelum upload (skor + laporan FAIL yang dicatat di sini, §4.4).
- [fyp-strategy/SKILL.md](../fyp-strategy/SKILL.md) — strategi distribusi / desain eksperimen (hook library, metadata sebagai eksperimen).
