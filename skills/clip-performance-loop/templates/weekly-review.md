# Review Mingguan — Clip Performance Loop

> Salin file ini per minggu. Jangan timpa review minggu lalu.
> Isi dengan data dari `templates/metrics-log.csv` + output
> `scripts/analyze_metrics.py`. Semua angka contoh di file ini generik/fiktif
> dan diberi label CONTOH — ganti dengan angka asli sebelum dipakai.

## 1. Identitas review

- **Periode review:** YYYY-MM-DD s.d. YYYY-MM-DD (CONTOH: 2026-12-01 s.d. 2026-12-07)
- **Jumlah klip tayang minggu ini:** __ klip (__ Shorts / __ TikTok / __ Reels)
- **Jumlah klip gagal QA (tidak tayang):** __ klip
- **Metrik diambil pada umur:** 24 jam / 48 jam / 7 hari (lingkari yang dipakai;
  jangan campur umur metrik dalam satu perbandingan)
- **Reviewer:** __________

## 2. Ringkasan otomatis (tempel output `analyze_metrics.py`)

> Bisa dibuat otomatis dalam satu perintah (lihat
> `skills/clip-performance-loop/references/weekly-report.md` §1):
>
> ```bash
> python3 skills/clip-performance-loop/scripts/analyze_metrics.py templates/metrics-log.csv --weekly-report review-YYYY-MM-DD.md --period "YYYY-MM-DD s.d. YYYY-MM-DD"
> ```
>
> Laporan otomatis berisi tabel keputusan + pemenang + status kalibrasi —
> keputusan final tetap dibaca bersama konteks minggu itu (§5 SKILL.md)
> sebelum ditulis sebagai keputusan final di file ini.

```text
(TEMPEL OUTPUT SCRIPT DI SINI)
```

## 3. Pertanyaan review (jawab dengan angka + n, bukan perasaan)

1. Klip terbaik minggu ini (retention + completion tertinggi) — apa yang sama
   di antara 2–3 klip teratas? Hook? Durasi? Jam? Layout? Preset caption?
2. Klip terburuk minggu ini — apa yang sama di antara 2–3 klip terbawah?
   Apakah penyebabnya teknis (audio rusak, caption keluar safe zone, gagal
   QA yang lolos) sebelum menyalahkan hook/jam?
3. Hook mana yang rata-ratanya paling baik / paling buruk minggu ini, dan
   berapa n (jumlah klip) per hook?
4. Durasi: apakah klip lebih pendek / lebih panjang menyelesaikan (completion)
   lebih baik? Pada jenis konten apa?
5. Jam posting: apakah jam baru yang diuji (bila ada) lebih baik dari baseline
   07:00/19:00 WIB pada platform dan jenis konten yang sama? Berapa n-nya?
6. Layout / preset caption: ada pola yang terlihat? Atau n terlalu kecil
   untuk menyimpulkan?
7. Kegagalan QA: alasan FAIL apa yang paling sering minggu ini? Apakah ada
   alasan yang muncul ≥2 kali (sinyal proses, bukan kebetulan)?
8. Payout Whop (bila ada yang cair): campaign mana yang aktualnya di bawah /
   sesuai / di atas estimasi? Berapa selisih rata-ratanya?
9. Rubrik momen (`youtube-clipping`): apakah ada kriteria skor yang terlihat
   membedakan klip bagus vs jelek minggu ini (n ≥ 5 klip berskor lengkap)?
   Bila ya, tulis sebagai USULAN di §5 — jangan ubah rubrik di sini.
10. Kurva retensi (bila diimpor minggu ini — lihat
    `references/retention-curve.md`): drop-off terbesar di detik berapa,
    dan apa yang dicek manual di detik itu? Apakah ada bump (bagian yang
    kemungkinan ditonton ulang)?
11. Pemenang minggu ini: klip mana yang masuk
    `skills/fyp-strategy/references/winners.md`, dan pola apa yang berulang
    di antara mereka (hook? durasi? gaya? jam? layout?) — atau tulis
    "belum ada pemenang, n = …" bila syarat belum terpenuhi.

## 4. Klip terbaik & terburuk

### 4.1 Terbaik (2–3 klip)

| # | clip_id | Platform | Retention % | Completion % | Yang sama di antara mereka |
|---|---|---|---|---|---|
| 1 | CONTOH-001 | shorts | 63,3 (CONTOH) | 58,0 (CONTOH) | CONTOH: hook `kejutan`, durasi 38–45 dtk |
| 2 | | | | | |

### 4.2 Terburuk (2–3 klip)

| # | clip_id | Platform | Retention % | Completion % | Dugaan penyebab (cek teknis dulu) |
|---|---|---|---|---|---|
| 1 | CONTOH-002 | shorts | 41,0 (CONTOH) | 35,0 (CONTOH) | CONTOH: hook `angka` + durasi >60 dtk |
| 2 | | | | | |

## 5. Tabel keputusan — "lakukan lagi / hentikan / uji"

> Satu baris per variabel yang diputuskan minggu ini. Keputusan tanpa n dan
> tanpa alasan TIDAK SAH — isi kolomnya atau tulis "belum cukup data".

| Variabel | Nilai yang diuji | n | Rata-rata retention / completion | Keputusan | Alasan + data pendukung |
|---|---|---|---|---|---|
| Hook | `pertanyaan` | 4 (CONTOH) | 62% / 57% (CONTOH) | Lakukan lagi | CONTOH: konsisten di atas hook `angka` (n=3) |
| Durasi | >60 dtk | 3 (CONTOH) | 45% / 38% (CONTOH) | Hentikan (jenis konten ini) | CONTOH: completion rendah konsisten |
| Jam posting | 12:00 WIB | 2 (CONTOH) | campur (CONTOH) | Uji | CONTOH: n=2 < minimum 3 — tambah 1 klip lagi |
| Layout | `blur-bg` | 1 (CONTOH) | 70% / 65% (CONTOH) | Uji | CONTOH: n=1 tidak cukup; ulangi 2 klip lagi |
| Preset caption | `cross-post` | 5 (CONTOH) | 60% / 55% (CONTOH) | Lakukan lagi | CONTOH: tidak ada keluhan keterbacaan |
| Campaign Whop | CONTOH-Campaign | 2 (CONTOH) | aktual − estimasi: −US$2,50 (CONTOH) | Uji | CONTOH: selisih kecil, n=2 — pantau 1 minggu lagi |

### 5.1 Usulan bobot rubrik momen (ke `youtube-clipping` — USULAN, bukan perubahan)

| Kriteria rubrik | Arah usulan | Data pendukung (n + angka) | Status |
|---|---|---|---|
| `bisa dikutip` | Naik (CONTOH) | CONTOH: 5 klip — skor 4–5 pada 3 klip teratas, 1–2 pada 2 terbawah | USULAN — belum diterapkan |
| | | | |

> Kriteria **risiko hak cipta tidak pernah diusulkan turun** demi performa.

### 5.2 Pemenang minggu ini → `winners.md`

| clip_id | Hook | Varian | Durasi | Gaya | Jam WIB | Skor |
|---|---|---|---|---|---|---|
| CONTOH-001 | `kejutan` (CONTOH) | A (CONTOH) | 45 dtk (CONTOH) | standar (CONTOH) | 19:00 (CONTOH) | 60,7 (CONTOH) |
| | | | | | | |

> Pemenang ditulis otomatis oleh `analyze_metrics.py --winners` ke
> `skills/fyp-strategy/references/winners.md`. Bila belum ada yang
> memenuhi syarat, tulis "belum ada pemenang, n = …" — jangan isi tabel
> ini dari 1–2 klip.

## 6. Log keputusan (akumulasi — salin dari minggu lalu, tambah baris baru)

| Tanggal | Keputusan | Variabel / nilai | Alasan singkat |
|---|---|---|---|
| 2026-12-07 (CONTOH) | Uji | Jam 12:00 WIB | n=2, tambah 1 klip lagi |
| | | | |

## 7. Tindak lanjut minggu depan

- [ ] Klip yang harus dibuat dengan variabel "lakukan lagi": __________
- [ ] Variabel "hentikan" yang TIDAK BOLEH diulang: __________
- [ ] Eksperimen "uji" yang dilanjutkan (variabel + target n): __________
- [ ] Perbaikan proses dari pola gagal QA: __________
- [ ] Perubahan default jam posting (bila ada — catat juga di `config.yaml`): __________

## 8. Hal yang belum bisa disimpulkan minggu ini

> Tulis jujur di sini: kelompok dengan n < 3, variabel yang bercampur,
> metrik yang tidak tersedia di satu platform, payout yang belum cair.

- CONTOH: jam 21:00 WIB baru n=1 — belum bisa disimpulkan.
- CONTOH: retention % tidak tersedia di satu platform minggu ini — kolom dikosongkan, bukan diisi 0.
