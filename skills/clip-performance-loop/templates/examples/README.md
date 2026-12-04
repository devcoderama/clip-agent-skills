# Contoh File Ekspor — SINTETIS (CONTOH)

Semua file CSV di folder ini adalah **CONTOH SINTETIS** — angka fiktif,
judul generik, ID video fiktif (`dQw4w9WgXcQ` di sini BUKAN video nyata).
Fungsinya: (1) menunjukkan bentuk file ekspor yang diterima
`scripts/import_metrics.py` / `scripts/retention_curve.py` tanpa
membuka dashboard akun siapa pun; (2) dipakai sebagai fixture di
`tests/test_analyze_metrics.py`.

JANGAN pakai file-file ini sebagai data performa nyata. Untuk data nyata,
unduh ekspor dari akun sendiri (prosedur di
`../references/import-formats.md`) lalu jalankan importer pada file itu.

## Isi folder

| File | Format importer | Keterangan |
|---|---|---|
| `youtube-studio-table-data-contoh.csv` | `youtube-studio` | Table data.csv Advanced Mode; baris `Total` ikut disertakan untuk menguji bahwa importer melewatinya. `Average view duration` ditulis sebagai jam `0:28` (format asli ekspor). |
| `youtube-analytics-retention-contoh.csv` | kurva API (`retention_curve.py`) | `elapsedVideoTimeRatio` + `audienceWatchRatio` + `relativeRetentionPerformance`; pakai `--duration 45`. |
| `retention-seconds-contoh.csv` | kurva per-detik (`retention_curve.py`) | `second` + `retention_pct`; ada drop 8 poin di detik 14 dan penurunan hook di detik 0–2. |
| `tiktok-studio-content-contoh.csv` | `tiktok-studio` | File konten TikTok Studio; header di sini memakai varian `Video title` (varian `Video name` juga diterima — lihat alias di `import_metrics.py`). |
| `instagram-business-suite-contoh.csv` | `instagram-business-suite` | File konten Meta Business Suite; `Post ID` fiktif. |

## Perintah uji cepat

```bash
python3 scripts/import_metrics.py templates/examples/youtube-studio-table-data-contoh.csv --format youtube-studio --age 48h
python3 scripts/import_metrics.py templates/examples/tiktok-studio-content-contoh.csv --format tiktok-studio --age 48h
python3 scripts/import_metrics.py templates/examples/instagram-business-suite-contoh.csv --format instagram-business-suite --age 48h
python3 scripts/retention_curve.py templates/examples/retention-seconds-contoh.csv --duration 45
python3 scripts/retention_curve.py templates/examples/youtube-analytics-retention-contoh.csv --duration 45
```
