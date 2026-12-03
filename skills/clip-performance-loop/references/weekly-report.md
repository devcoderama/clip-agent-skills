# Laporan Mingguan Otomatis, Pemenang & Kalibrasi

> Cara kerja `--weekly-report`, `--winners`, dan `--compare` di
> [`scripts/analyze_metrics.py`](../scripts/analyze_metrics.py), plus aturan
> kapan sebuah usulan kalibrasi boleh ditulis.
>
> `last_verified: 2026-12-04`.

## 1. Laporan mingguan satu perintah

```bash
python3 scripts/analyze_metrics.py templates/metrics-log.csv \
  --weekly-report review-2026-12-07.md --period "2026-12-01 s.d. 2026-12-07"
```

Laporan berisi: klip terbaik/terburuk, tabel keputusan otomatis per
variabel (hook, jam, durasi, layout, platform, preset, gaya, varian hook,
jumlah cut, skor QA), pola gagal QA, pemenang, dan status kalibrasi.
**Keputusan otomatis BUKAN keputusan final** — baca konteks tiap klip
(SKILL.md §5) lalu salin yang disetujui ke `templates/weekly-review.md`.
Jangan timpa review minggu lalu.

## 2. Statistik yang dipakai (dan mengapa median)

- **Median + IQR** dilaporkan di samping rata-rata untuk tiap kelompok.
  Median lebih tahan terhadap satu klip ekstrem daripada rata-rata; IQR
  (rentang antar-kuartil) menunjukkan seberapa bervariasi hasil dalam
  kelompok itu — IQR lebar = kesimpulan belum kokoh walau mediannya bagus.
- **Saran "lakukan lagi / hentikan / uji"** memakai median skor gabungan
  `(retention + completion) / 2` vs median keseluruhan, ambang **±5 poin**
  (ambang kerja repo, bukan ambang resmi platform) dan **n >= 3** per
  kelompok. Di bawah n = 3: hanya "uji".
- **Outlier** dideteksi via pagar IQR 1,5x pada skor gabungan (hanya bila
  total n >= 5). Outlier dicek dulu penyebab teknis/datanya sebelum
  dipakai sebagai bukti pola — satu klip ekstrem bukan pola.

## 3. Uji antar varian — `--compare A B --by <variabel>`

```bash
python3 scripts/analyze_metrics.py metrics-log.csv --compare A B --by hook_variant
python3 scripts/analyze_metrics.py metrics-log.csv --compare 07:00 19:00 --by post_time_wib
```

Uji yang dipakai: **Mann-Whitney U** (non-parametrik, dua sisi,
aproksimasi normal + koreksi ties) pada skor gabungan. Ini UJI SEDERHANA,
bukan bukti kausal: tidak memisahkan variabel yang bercampur (hook bagus
+ jam bagus dalam satu klip tetap tidak bisa diatribusikan), dan p hanya
agak stabil pada **n >= 5 per varian** (di bawah itu skrip menulis
peringatan eksplisit).

Verdict repo:

| Kondisi | Verdict |
|---|---|
| Salah satu n < 3 | `belum cukup data` |
| \|selisih median\| >= 5 DAN p < 0,05 DAN n >= 5 tiap varian | `beda konsisten` |
| \|selisih median\| >= 5 tapi p >= 0,05 atau n < 5 | `beda terlihat tapi belum meyakinkan` |
| \|selisih median\| < 5 | `tidak ada beda yang jelas` |

## 4. Pemenang → `winners.md`

```bash
python3 scripts/analyze_metrics.py templates/metrics-log.csv \
  --winners ../fyp-strategy/references/winners.md
```

**Definisi pemenang:** klip tayang dengan skor gabungan **>= median + 5**
DAN retention **>= median retention** (median kanal sendiri — bukan
ambang universal; platform tidak mempublikasikan ambang apa pun, lihat
docs/RESEARCH-2026-12.md §2.4). Butuh total **n >= 3 klip tayang**;
sebelum itu file berisi "belum ada pemenang — n = …".

File `winners.md` ditulis OTOMATIS oleh skrip (jangan edit manual —
jalankan ulang skripnya). Isinya: daftar pemenang + pola yang berulang di
antara mereka (hook, durasi, gaya, jam, layout, varian) + status
kalibrasi. Pemenang adalah pola TERUKUR, bukan janji FYP/viral.

Bila umur metrik (`metric_age`) dalam data tidak seragam, skrip menulis
peringatan itu di file — pemenang bersifat awal sampai semua klip
mencapai 7 hari.

## 5. Kalibrasi bobot rubrik — kapan usulan boleh ditulis

Syarat (dari `youtube-clipping/references/calibration.md` §2 — dipatuhi
di sini, bukan dihafal ulang):

1. **>= 5 klip** dengan ketujuh skor rubrik lengkap di `notes`
   (`skor-hook:…` dst., lihat [metrics-columns.md](metrics-columns.md) §2)
   DAN `metric_age = 7d` DAN retention + completion terisi.
2. Klip-klip itu dari **>= 2 platform**; bila 1 platform saja, usulan
   hanya berlaku untuk platform itu (ditulis eksplisit di status).
3. Klip yang dibandingkan sejenis (jenis konten/campaign sama atau
   perbedaannya dicatat).

**Cara usulan dihitung:** klip dibagi kelompok atas (skor >= median) vs
bawah. Kriteria diusulkan **naik** bila rata-rata kelompok atas melebihi
bawah **>= 20% dari rentang skor kriteria itu**, **turun** bila sebaliknya.
Kriteria **risiko hak cipta tidak pernah diusulkan turun** — bila
hitungannya mengarah ke sana, skrip menulis "TIDAK DIUSULKAN" + alasannya.

**Sebelum syarat terpenuhi**, skrip menulis di konsol, laporan mingguan,
dan winners.md: **"belum memenuhi syarat, n = …"** — bukan usulan palsu.
Usulan yang lolos tetap berstatus **USULAN — belum diterapkan**; perubahan
rubrik diputuskan dan dilakukan di skill `youtube-clipping`, bukan di sini.
