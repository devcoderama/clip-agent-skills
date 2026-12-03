---
name: clip-performance-loop
description: "Belajar dari data performa klip — catat metrik per klip dan per variabel eksperimen (hook, durasi, jam posting, layout, caption), analisis mingguan, dan putuskan lakukan lagi / hentikan / uji. Dipakai setelah klip tayang (pemicu: metrik, retention, review mingguan, payout Whop, rubrik momen) dan sebelum memilih momen berikutnya."
version: 0.1.0
last_verified: 2026-12-04
---

# Clip Performance Loop — Belajar dari Data

> **Bahasa:** Bahasa Indonesia; istilah teknis (retention, completion,
> hook, payout, submission) tetap Inggris.
>
> **Kejujuran growth:** tidak ada teknik yang menjamin FYP/viral. Algoritma
> tidak dibuka ke publik. Skill ini hanya membuat keputusan berdasar data
> yang kamu ukur sendiri — bukan tebakan, bukan perasaan.
> Aturan lengkap: lihat [policies.md](../../references/policies.md) §6.
>
> **Label fakta:** `[teruji]` = dijalankan/diukur sendiri;
> `[dari-repo]` = klaim lama, belum diuji ulang;
> `[perlu-verifikasi]` = belum bisa dipastikan, butuh data/uji lanjutan.

## 1. Tujuan

- Mengubah angka performa klip (views, retention, completion, share, save,
  follower gain) menjadi keputusan yang bisa dieksekusi: **lakukan lagi /
  hentikan / uji**.
- Menghubungkan performa ke tiga tempat lain: payout Whop yang sebenarnya
  (`whop-clip-ship`), bobot rubrik momen (`youtube-clipping`), dan kegagalan
  QA (`clip-qa-gate`).
- Mencegah keputusan dari satu klip yang kebetulan bagus/jelek: semua
  kesimpulan memakai **sampel minimum** dan ditulis dengan batasannya.

## 2. Kapan dipakai

- **Setelah posting:** catat metrik tiap klip pada 24 jam, 48 jam, dan 7 hari
  (lihat §4.1).
- **Setiap minggu:** jalankan review mingguan (§5) — idealnya di hari yang
  sama tiap minggu, sesudah semua klip minggu itu mencapai umur 48 jam.
- **Sebelum memilih momen berikutnya:** cek tabel keputusan minggu lalu;
  jangan ulangi variabel yang sudah diputuskan "hentikan".
- **Setelah payout Whop cair:** bandingkan payout aktual vs estimasi (§6).
- **Jangan dipakai untuk:** menilai klip yang belum berumur 24 jam, atau
  membandingkan klip beda platform tanpa mencatat platformnya (angka
  antar-platform tidak sebanding begitu saja `[dari-repo]`).

## 3. Input yang dibutuhkan

| Input | Dari mana | Wajib? |
|---|---|---|
| `templates/metrics-log.csv` (terisi) | File ini, satu baris per klip | Ya |
| Angka metrik per klip (views, avg watch, retention %, completion %, shares, saves, follower gain) | Analytics platform (YouTube Studio / TikTok Analytics / Instagram Insights) | Ya |
| Variabel eksperimen tiap klip (hook, durasi, jam posting, layout, preset caption) | Catatan saat produksi/posting | Ya |
| `submission-tracker.csv` (Whop) | `skills/whop-clip-ship/references/submission-tracker.csv` | Bila klip itu submission Whop |
| Log keputusan minggu lalu | `templates/weekly-review.md` yang sudah terisi | Ya (untuk review ke-2 dan seterusnya) |
| Alasan gagal QA | Laporan `clip-qa-gate` (skor + alasan FAIL) | Bila ada klip gagal QA minggu itu |

**Aturan pencatatan:** satu klip = satu baris. Jangan gabung dua platform
dalam satu baris — klip yang sama tayang di Shorts dan Reels = dua baris
(platform berbeda). Jam posting dicatat dalam WIB.

## 4. Langkah

### 4.1 Catat metrik tiap klip (24 jam / 48 jam / 7 hari)

1. Isi satu baris di `templates/metrics-log.csv` saat klip diposting
   (kolom identitas + variabel eksperimen + `qa_result`).
2. Kembali pada **24 jam, 48 jam, dan 7 hari** setelah posting, isi
   `views`, `avg_watch_s`, `retention_pct`, `completion_pct`, `shares`,
   `saves`, `follower_gain`. Tulis angka yang sama persis dengan yang
   ditampilkan analytics — jangan dibulatkan ke "sekitar".
3. Bila analytics platform tidak menampilkan salah satu metrik (mis.
   retention % tidak tersedia di satu platform), kosongkan kolomnya dan
   tulis alasannya di `notes` — jangan isi 0 dan jangan tebak angkanya
   `[perlu-verifikasi]` (ketersediaan metrik per platform belum dipetakan
   lengkap; lihat §8).
4. Untuk klip Whop, isi juga kolom submission (`campaign`,
   `submission_id`, `payout_estimate_usd`) saat submit, dan
   `payout_actual_usd` setelah payout cair (§6).

**Definisi kolom** (lihat header persis di
[templates/metrics-log.csv](templates/metrics-log.csv)):

| Kolom | Arti |
|---|---|
| `clip_id` | ID unik klip, mis. `CONTOH-001` (format bebas, konsisten) |
| `title` | Judul klip (generik pada contoh; jangan pakai judul asli di template) |
| `platform` | `shorts` / `tiktok` / `reels` |
| `posted_at` / `post_time_wib` | Tanggal (`YYYY-MM-DD`) / jam posting WIB (`HH:MM`) |
| `hook` | Teks hook ≤3 detik, dikodekan singkat, mis. `pertanyaan`, `kejutan`, `angka` |
| `duration_s` / `layout` / `caption_preset` | Durasi (detik) / `v3-split` / `vertical-crop` / `split-dua` / `blur-bg` / lainnya / `shorts-only` / `cross-post` (lihat [platform-specs.md](../../references/platform-specs.md) §2.4) |
| `views`, `avg_watch_s`, `retention_pct`, `completion_pct`, `shares`, `saves`, `follower_gain` | Angka dari analytics platform |
| `qa_result` | `PASS` / `FAIL:<alasan>` (lihat §4.4) |
| `notes` | Catatan bebas (mis. "views naik setelah dibagikan", "metrik X tidak tersedia") |
| `campaign`, `submission_id`, `payout_estimate_usd`, `payout_actual_usd` | Merujuk ke tracker Whop (lihat §6) |

### 4.2 Jalankan analisis otomatis

```bash
python3 scripts/analyze_metrics.py templates/metrics-log.csv
```

Script (stdlib saja, tanpa dependensi) mengeluarkan: klip terbaik/terburuk
berdasar retention + completion, rata-rata per hook / durasi / jam posting,
dan saran awal "lakukan lagi / hentikan / uji". **Script tidak memutuskan
sendiri** — sarannya harus dibaca bersama konteks minggu itu (§5).

**Batasan jujur `[teruji]`:** pada sampel kecil (di bawah 3 klip per
kelompok), rata-rata per kelompok tidak stabil — satu klip ekstrem bisa
membalikkan kesimpulan. Script menandai kelompok dengan n < 3 sebagai
"data tipis, jangan putuskan dari sini". Statistik yang TIDAK bisa dihitung
script ini: signifikansi statistik (uji-t / interval kepercayaan), pengaruh
variabel yang bercampur (mis. hook bagus + jam bagus dalam satu klip), dan
efek algoritma/distribusi platform yang tidak terlihat dari angka. Untuk
itu, pakai §5 (penilaian manusia + log keputusan), bukan angka mentah.

### 4.3 Uji jam posting sebagai eksperimen (bukan jam tetap)

**Keputusan pemilik, 4 Des 2026:** jadwal 07:00 + 19:00 WIB
(`config.example.yaml` → `posting.default_times_wib`) adalah **variabel
eksperimen**, bukan jam tetap tanpa data `[dari-repo]`.

Cara menguji jam lain (satu variabel berubah, sisanya tetap):

1. **Uji satu jam baru** (mis. 12:00 atau 21:00 WIB) sambil
   mempertahankan hook, durasi, layout, dan jenis konten yang sebanding.
   Jangan ganti jam + hook sekaligus — hasilnya tidak bisa
   diatribusikan ke jam.
2. **Sampel minimum: 3 klip per jam yang diuji**, dalam platform yang
   sama (jam 19:00 di Shorts vs di Reels = dua eksperimen berbeda).
   Di bawah 3 klip, tulis "belum cukup data" — jangan simpulkan.
3. **Keputusan:** jam baru jadi default hanya bila rata-rata retention
   + completion 3 klipnya **lebih baik dari baseline 07:00/19:00 pada
   platform dan jenis konten yang sama**, dan selisihnya konsisten
   (bukan 1 klip bagus + 2 klip biasa). Bila ragu, uji 3 klip lagi.
   Catat perubahan default di `notes` review + (bila ada) `config.yaml`
   — jangan ubah default diam-diam.

### 4.4 Catat kegagalan QA sebagai data

Klip yang gagal QA (`clip-qa-gate`) **tidak di-upload, tapi alasannya
dicatat** — kegagalan yang tidak dicatat akan terulang.

1. Tambahkan satu baris di `metrics-log.csv` untuk klip gagal QA dengan
   `qa_result` = `FAIL:<alasan singkat>` (mis. `FAIL:caption-keluar-safe-zone`,
   `FAIL:audio-clip`, `FAIL:durasi-lebih-3-menit`).
2. Kolom metrik (`views` dst.) dikosongkan — klip tidak tayang, jadi tidak
   ada metrik. Isi `notes` dengan apa yang diperbaiki sebelum render ulang
   (atau "dibuang, tidak di-render ulang").
3. Di review mingguan, hitung **jumlah + pola alasan gagal QA** minggu itu.
   Bila satu alasan muncul ≥2 kali dalam seminggu, itu sinyal proses
   (bukan kebetulan): perbaiki langkah produksinya, bukan klipnya saja.
   Contoh generik: dua kali `FAIL:caption-keluar-safe-zone` dalam seminggu
   → cek preset caption di `clip-production` sebelum render berikutnya.

### 4.5 Review mingguan (prosedur)

Pakai [templates/weekly-review.md](templates/weekly-review.md). Urutan
tetap tiap minggu:

1. Jalankan `analyze_metrics.py`, salin ringkasannya ke template.
2. **Klip terbaik:** 2–3 klip teratas (retention + completion). Tulis
   APA yang sama di antara mereka (hook? durasi? jam? layout?).
3. **Klip terburuk:** 2–3 klip terbawah. Tulis APA yang sama di antara
   mereka — dan cek dulu apakah penyebabnya teknis (gagal QA yang
   lolos, audio rusak) sebelum menyalahkan hook/jam.
4. **Pola per variabel:** hook, durasi, jam, layout, preset caption —
   satu baris kesimpulan per variabel, lengkap dengan n (jumlah klip).
5. **Keputusan** per variabel: `lakukan lagi` / `hentikan` / `uji`
   (lihat §5.1 untuk contoh).
6. **Payout Whop** (§6) dan **usulan bobot rubrik** (§7) bila relevan
   minggu itu.
7. Simpan review dengan tanggal; jangan timpa review minggu lalu.

## 5. Output & kriteria lulus

**Output tiap minggu:**

- `metrics-log.csv` terisi (satu baris per klip + per klip gagal QA).
- Satu `weekly-review.md` terisi: ringkasan script + tabel keputusan +
  log keputusan.
- Bila ada payout cair: kolom `payout_actual_usd` terisi + selisih vs
  estimasi dicatat.
- Bila ada usulan bobot rubrik: tertulis sebagai **usulan** (bukan
  perubahan rubrik) dengan data pendukungnya.

**Kriteria lulus (review mingguan dianggap selesai):**

- [ ] Semua klip minggu itu ada barisnya (termasuk yang gagal QA).
- [ ] Metrik 48 jam terisi untuk semua klip yang sudah berumur ≥48 jam.
- [ ] Setiap kesimpulan menyebut n (jumlah klip) — tidak ada klaim dari
      1 klip.
- [ ] Setiap keputusan `lakukan lagi / hentikan / uji` punya alasan +
      data pendukung (bukan "feeling").
- [ ] Tidak ada kalimat "pasti FYP/viral" di review mana pun.

### 5.1 Contoh keputusan generik (CONTOH — bukan data asli)

| Variabel | Pengamatan (contoh) | Keputusan | Alasan |
|---|---|---|---|
| Hook `pertanyaan` | 4 klip, retention rata-rata lebih tinggi dari hook `angka` (3 klip) | **Lakukan lagi** | Pola konsisten di n=4 vs n=3, platform sama |
| Durasi >60 dtk | 3 klip, completion di bawah 40% semua | **Hentikan** (untuk jenis konten ini) | Completion rendah konsisten; coba potong lebih pendek |
| Jam 12:00 WIB | 2 klip, hasil campur (1 bagus, 1 biasa) | **Uji** | n=2, di bawah sampel minimum 3 — tambah 1 klip lagi |
| Layout `blur-bg` | 1 klip, retention tinggi tapi n=1 | **Uji** | Satu klip tidak cukup; ulangi 2 klip lagi sebelum simpulkan |
| Hook `kejutan` | 3 klip, shares tinggi tapi completion rendah | **Uji** | Sinyal bertentangan (share vs completion); cek apakah hook menjanjikan lebih dari isi (risiko clickbait — lihat §8) |

## 6. Hubungan ke whop-clip-ship — payout aktual vs estimasi

1. **Sumber data payout:** [submission-tracker.csv](../whop-clip-ship/references/submission-tracker.csv)
   — headernya `[teruji]` cocok persis dengan yang disepakati (dicek 4 Des 2026):
   `campaign,submission_id,platform,url,posted_at,status,views_24h,views_48h,views_7d,payout_estimate_usd`.
2. **Kunci penghubung:** `submission_id` — nilai yang sama di
   `metrics-log.csv` dan di `submission-tracker.csv`. Bila ID tidak cocok,
   jangan gabungkan angkanya; perbaiki ID-nya dulu.
3. **Estimasi payout** (diisi saat submit): `views` × rate campaign /
   1.000, dibatasi min/max payout per klip dari `campaign-rules.md`.
   Estimasi BUKAN janji bayar — views dihitung SETELAH klip disetujui
   `[dari-repo]`, dan campaign berhenti membayar saat budget habis.
4. **Payout aktual** (diisi setelah cair): angka dari Content Rewards /
   Whop. Hitung **selisih = aktual − estimasi** per klip dan rata-rata
   per campaign. Bila selisih negatif konsisten (aktual < estimasi),
   cek dulu penyebabnya sebelum menyalahkan estimasi: views dihitung
   setelah approval? Ada batas max payout? Budget campaign habis di
   tengah jalan? **Keputusan dari selisih:** campaign dengan aktual
   yang konsisten di bawah estimasi → turunkan prioritasnya minggu
   berikut (catat di review); yang sesuai/melebihi estimasi →
   pertahankan. Jangan putuskan dari 1 klip.
5. **Larangan:** jangan klaim palsu di formulir submission, jangan
   laporkan views yang belum disetujui sebagai views final. Aturan lengkap:
   [policies.md](../../references/policies.md) §5 dan
   [whop-clip-ship/SKILL.md](../whop-clip-ship/SKILL.md).

## 7. Hubungan ke youtube-clipping — usulan penyesuaian bobot rubrik

Rubrik skor kandidat momen (`youtube-clipping`, 7 kriteria: hook kuat,
puncak emosi, berdiri sendiri tanpa konteks, payoff jelas, bisa dikutip,
dinamika visual, risiko hak cipta) **tidak diubah oleh skill ini**.
Yang dilakukan skill ini: **mengusulkan** penyesuaian bobot berdasar hasil
nyata, dengan prosedur:

1. Untuk tiap klip yang tayang, catat skor momen asalnya (dari
   `moments.json`) di `notes` metrics-log (mis. `skor-hook:4, skor-emosi:5`).
2. Setelah ≥5 klip dengan skor lengkap dan metrik 7 hari, bandingkan:
   kriteria mana yang skornya tinggi pada klip ber-retention tinggi, dan
   kriteria mana yang tidak membedakan klip bagus vs jelek.
3. **Usulan yang valid** harus menyebut: kriteria, arah perubahan bobot
   (naik/turun), data pendukung (n klip + angka rata-rata), dan contoh
   klipnya. Contoh generik: "5 klip, kriteria 'bisa dikutip' skor 4–5
   pada 3 klip teratas dan 1–2 pada 2 klip terbawah → usulkan bobot
   'bisa dikutip' naik". **Usulan yang TIDAK valid:** dari n < 5 klip;
   dari satu platform saja lalu digeneralisasi ke semua; tanpa angka.
   Tulis usulannya di review mingguan sebagai "USULAN — belum diterapkan";
   perubahan rubriknya sendiri diputuskan dan dilakukan di skill
   `youtube-clipping`, bukan di sini.
4. Kriteria **risiko hak cipta tidak pernah diturunkan bobotnya** demi
   performa — kebijakan menang atas taktik growth
   ([policies.md](../../references/policies.md)).

## 8. Perangkap

- **Satu klip viral ≠ pola.** Jangan ubah strategi dari satu klip. Tunggu n ≥ 3 per kelompok, dan tulis n-nya.
- **Membandingkan apel vs jeruk / variabel bercampur.** Klip beda platform, jenis konten, atau campaign tidak bisa dibandingkan langsung tanpa mencatat perbedaannya; klip yang ganti hook + jam + durasi sekaligus tidak bisa dipakai untuk menyimpulkan variabel mana yang berpengaruh.
- **Metrik vanity.** Views tinggi + retention rendah = orang klik lalu pergi. Baca retention/completion/shares dulu, views belakangan.
- **Hook menyesatkan.** Hook yang menjanjikan lebih dari isi klip bisa menaikkan klik tapi merusak completion dan kepercayaan penonton — jangan ulangi hook seperti itu walau views-nya tinggi (larangan clickbait: [policies.md](../../references/policies.md) §5).
- **Survivorship bias.** Klip gagal QA tidak tayang dan tidak punya metrik — tapi alasannya tetap data (§4.4). Jangan hanya belajar dari klip yang lolos.
- **Estimasi payout ≠ janji.** Views sebelum approval tidak dihitung `[dari-repo]`; budget campaign bisa habis. Jangan laporkan estimasi sebagai pemasukan.
- **Angka platform berubah.** Definisi metrik dan ketersediaan analytics per platform bisa berubah `[perlu-verifikasi]` — cek ulang bila ada kolom yang tiba-tiba kosong/berbeda.
- **Larangan etika (eksplisit):** tidak ada fake engagement/views, tidak ada judul menyesatkan, tidak ada repost tanpa transformasi, tidak ada musik berhak cipta tanpa izin, tidak ada konten AI "slop" massal, tidak ada klaim palsu di formulir, tidak ada penyimpanan/penebakan/pengiriman ulang kode login/OTP. Login selalu dilakukan pemilik akun sendiri. Detail: [policies.md](../../references/policies.md) §5.
- **Privasi:** jangan tulis email, nama akun, atau nama channel asli di `metrics-log.csv` atau review. Data contoh harus generik/fiktif dan diberi label CONTOH.

## 9. Referensi

- [templates/metrics-log.csv](templates/metrics-log.csv) — template
  pencatatan metrik + kolom submission Whop.
- [templates/weekly-review.md](templates/weekly-review.md) — template
  review mingguan.
- [scripts/analyze_metrics.py](scripts/analyze_metrics.py) — analisis
  otomatis (stdlib saja). Dijalankan pada CSV sintetis 10 baris saat
  skill ini ditulis — lihat `docs/TESTING.md` bila sudah dicatat di sana
  `[perlu-verifikasi]`.
- [platform-specs.md](../../references/platform-specs.md) — durasi
  maksimum, safe zone, preset caption (`shorts-only` / `cross-post`),
  loudness (last_verified 2026-12-03).
- [policies.md](../../references/policies.md) — hak cipta, orisinalitas,
  larangan etika, kejujuran growth.
- [config.example.yaml](../../config.example.yaml) — jadwal default
  07:00 + 19:00 WIB (variabel eksperimen, §4.3).
- [whop-clip-ship/SKILL.md](../whop-clip-ship/SKILL.md) — alur campaign,
  submission, dan tracker (`references/submission-tracker.csv`).
- [youtube-clipping/SKILL.md](../youtube-clipping/SKILL.md) — rubrik skor
  kandidat momen + output `moments.json`.
- [clip-qa-gate/SKILL.md](../clip-qa-gate/SKILL.md) — gerbang QA sebelum
  upload (skor + laporan FAIL yang dicatat di sini, §4.4).
- [fyp-strategy/SKILL.md](../fyp-strategy/SKILL.md) — strategi distribusi /
  desain eksperimen (hook library, metadata sebagai eksperimen).
