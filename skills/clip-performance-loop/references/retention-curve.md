# Kurva Retensi — Impor + Drop-off → Saran Edit

> Skrip: [`scripts/retention_curve.py`](../scripts/retention_curve.py)
> (stdlib saja). Input: file CSV lokal; tanpa API, tanpa kredensial.
>
> `last_verified: 2026-12-04`.

## 1. Yang bisa (dan tidak bisa) diimpor

| Platform | Kurva per-detik tersedia? | Jalur |
|---|---|---|
| YouTube (Shorts) | **Ya** — 100 titik (`elapsedVideoTimeRatio` 0,01–1,0) | YouTube Analytics API (dimensi `elapsedVideoTimeRatio`, metrik `audienceWatchRatio` + `relativeRetentionPerformance`) — hasil query disimpan pengguna sebagai CSV; skrip hanya membaca file itu |
| TikTok | **Tidak** `[perlu-verifikasi]` | Ekspor TikTok Studio hanya memberi rata-rata durasi tonton + "watched full video rate" — tidak ada kurva per-detik |
| Instagram | **Tidak** `[perlu-verifikasi]` | Ekspor Business Suite tidak memberi kurva; Graph API pun tidak menyediakan kurva 100-titik seperti YouTube |

**Jangan mengarang kurva** untuk TikTok/IG dari angka agregat. Untuk
kedua platform itu, diagnosis memakai metrik agregat di metrics-log saja
(retention %, completion %, avg watch).

## 2. Bentuk input yang diterima

**A. Per-detik generik** — kolom `second` + `retention_pct` (atau
`audience_pct`). Satu baris per detik (atau per bucket detik). Dipakai
bila kurva disalin manual dari grafik Studio atau dari alat lain.

**B. YouTube Analytics API** — kolom `elapsedVideoTimeRatio`,
`audienceWatchRatio`, opsional `relativeRetentionPerformance`. WAJIB
`--duration DETIK` (durasi klip) karena rasio harus dikali durasi untuk
menjadi detik. `audienceWatchRatio` bisa **>1** — itu normal di Shorts
(penonton memutar ulang / loop); importer mengubahnya ke persen apa
adanya, jangan dipotong ke 100. `relativeRetentionPerformance` 0–1
(0,5 = median video sejenis; >0,5 = di atas median).

Contoh file (SINTETIS): `templates/examples/retention-seconds-contoh.csv`
dan `templates/examples/youtube-analytics-retention-contoh.csv`.

## 3. Cara membaca hasil

Skrip menghitung dari selisih antar titik berurutan (poin persentase):

| Ukuran | Arti |
|---|---|
| **Hook drop (0–3 dtk)** | Retensi awal vs titik di/terdekat 3 detik. Turun ≥5 poin = hook bermasalah (ambang kerja repo, bukan ambang resmi — platform tidak mempublikasikan ambang apa pun) |
| **Drop-off terbesar** | 3 penurunan antar titik terbesar (≥ `--min-drop`, default 5 poin). Dipetakan ke detik klip |
| **Kenaikan (bump)** | Kenaikan ≥3 poin antar titik — kemungkinan bagian itu ditonton ulang; kandidat "pemenang" |
| **Menembus 50% / 30%** | Detik pertama retensi jatuh di bawah 50% / 30% dari retensi awal |
| **Relative retention** | (Hanya bentuk B) median `relativeRetentionPerformance` vs video sejenis |

**Kurva menjelaskan KAPAN penonton pergi, bukan MENGAPA.** Setiap saran
edit adalah hipotesis yang dicek manual di detik itu — bukan diagnosis:

| Temuan | Saran edit (cek manual di detik itu) |
|---|---|
| Hook drop ≥5 poin di 0–3 dtk | "Hook gagal di detik 0–3" — cek apakah 3 detik pertama sudah berisi visual/klaim terkuat; uji varian hook lain (`score_hook.py`) sebelum menyalahkan isi |
| Drop-off besar di tengah klip | Cek detik itu: dead air? Pergantian topik mendadak? Caption hilang / visual diam? Bila dead air: potong (`remove_deadair.py`). Bila topik berganti: pangkas transisi atau pindah payoff lebih awal |
| Drop-off di akhir klip | Wajar bila payoff sudah lewat; cek apakah ending memberi alasan menonton ulang (loop close) |
| Bump (kenaikan) | Catat apa yang terjadi di detik itu sebagai kandidat "pemenang" — pola yang layak diulang |
| Tidak ada drop-off ≥ ambang | Kurva datar — bila views tetap rendah, masalahnya mungkin distribusi/judul, bukan isi klip |

## 4. Batasan jujur

- Kurva dari video dengan views sangat sedikit tidak stabil — skrip
  menulis n titik + rentang, dan memberi peringatan bila titik < 5.
- Satu kurva = satu klip. Jangan ubah strategi dari satu kurva; tunggu
  pola yang sama di ≥3 klip.
- Retensi awal 100% adalah titik pertama kurva (bukan "semua penonton") —
  baca penurunan RELATIF terhadap titik awal, bukan angka absolutnya.

## 5. Perintah

```bash
python3 scripts/retention_curve.py kurva.csv --duration 45 --clip-id CONTOH-001
python3 scripts/retention_curve.py kurva-api.csv --duration 45 --clip-id CONTOH-001 --out retention-report.md
python3 scripts/retention_curve.py kurva.csv --duration 45 --json
python3 scripts/retention_curve.py kurva.csv --duration 45 --min-drop 8
```
