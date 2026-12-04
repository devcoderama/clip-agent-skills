# Pemenang — Pola Klip yang Berkinerja Terbaik

> File ini ditulis OTOMATIS oleh
> `clip-performance-loop/scripts/analyze_metrics.py --winners` dari
> `templates/metrics-log.csv` begitu ada data nyata. **Isi di bawah ini
> adalah STATUS AWAL (4 Des 2026), bukan hasil analisis** — jangan
> dibaca sebagai pola. Pemenang di sini adalah pola yang TERUKUR lebih
> baik dari median kanal sendiri, BUKAN janji FYP/viral (lihat
> `references/policies.md` §6).

- Sumber data: `skills/clip-performance-loop/templates/metrics-log.csv`
- Klip nyata dihitung: **0** (template hanya berisi baris CONTOH fiktif)
- Status: **belum ada data** — belum ada pemenang.

## Pemenang

Belum ada pemenang — belum ada data yang memenuhi syarat (butuh >= 3 klip
tayang nyata; pemenang = skor gabungan >= median + 5 dan retention >=
median retention kanal sendiri).

## Pola yang berulang di antara pemenang

Belum ada pola — belum ada pemenang.

## Cara pemenang ditentukan (begitu data ada)

1. Jalankan:
   `python3 skills/clip-performance-loop/scripts/analyze_metrics.py templates/metrics-log.csv --winners skills/fyp-strategy/references/winners.md`
2. Skrip menimpa file ini dengan: daftar pemenang (hook, varian hook,
   durasi, layout, gaya, jam posting, retention, completion, skor) +
   pola yang berulang di antara mereka.
3. Bila umur metrik (`metric_age`) dalam data tidak seragam, skrip
   menulis peringatan itu — pemenang bersifat awal sampai semua klip
   mencapai 7 hari.
4. Jangan edit file ini manual — jalankan ulang skripnya.

## Usulan bobot rubrik (kalibrasi youtube-clipping)

Status: **belum memenuhi syarat, n = 0** klip (butuh >= 5 klip berskor
rubrik lengkap + metrik 7 hari + >= 2 platform — lihat
`skills/youtube-clipping/references/calibration.md` §2).

Belum ada usulan: sampel belum memenuhi syarat. Usulan yang lolos nanti
tetap berstatus **USULAN — belum diterapkan**; perubahan rubrik
diputuskan dan dilakukan di skill `youtube-clipping`, bukan di sini.
Kriteria risiko hak cipta tidak pernah diusulkan turun.
