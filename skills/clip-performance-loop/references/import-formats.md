# Impor Data — Format Ekspor per Platform

> Prosedur impor metrics-log dari file ekspor lokal. Skrip:
> [`scripts/import_metrics.py`](../scripts/import_metrics.py) (stdlib saja).
>
> **Aturan keras:** impor HANYA dari file ekspor lokal yang pemilik akun
> sendiri unduh. Skrip TIDAK memanggil API dan TIDAK PERNAH membaca /
> menyimpan kredensial (API key / token / OAuth). Bila suatu saat
> diperlukan akses API langsung (YouTube Analytics API), kredensial
> dipegang pemilik akun dan TIDAK PERNAH masuk repo — lihat §5.
>
> `last_verified: 2026-12-04`.

## 0. Prinsip

1. **Satu baris = satu klip di satu platform.** Klip yang sama tayang di
   Shorts dan Reels = dua baris (platform berbeda).
2. **Satu snapshot umur metrik per impor.** Angka di file ekspor adalah
   snapshot pada umur tertentu — catat di `--age` (`24h` / `48h` / `7d`,
   default `48h`). Kolom `metric_age` + `notes` mencatatnya. Jangan
   campur umur metrik dalam satu perbandingan.
3. **Kolom yang tidak ada di ekspor dibiarkan KOSONG** (hook, layout,
   preset, varian hook, jumlah cut, skor QA, campaign). Isi manual dari
   catatan produksi — jangan isi 0, jangan tebak.
4. **Format ekspor BERUBAH tanpa pemberitahuan.** Importer memakai alias
   kolom + deteksi otomatis dan GAGAL dengan pesan jelas bila header tidak
   dikenali. Bila itu terjadi: buka file ekspor, baca header sebenarnya,
   perbaiki alias di `import_metrics.py`, uji lagi — jangan tebak pemetaan.

## 1. YouTube Studio — `youtube-studio`

**Jalur unduh:** YouTube Studio → Analytics → Advanced Mode → pilih
rentang tanggal + metrik → tombol unduh → CSV (atau Google Sheets).
Unduhan berupa ZIP berisi `Chart data.csv`, `Table data.csv`, `Totals.csv`
— yang diimpor adalah **`Table data.csv`**.

**Kolom yang dipakai importer** (kolom lain di file diabaikan):

| Kolom ekspor | -> metrics-log | Catatan |
|---|---|---|
| `Content` | `clip_id` | ID video YouTube |
| `Video title` | `title` | |
| `Video publish time` | `posted_at` | Tanggal saja; jam posting TIDAK ada di ekspor — isi manual `post_time_wib` |
| `Duration` | `duration_s` | Detik |
| `Views` | `views` | |
| `Average view duration` | `avg_watch_s` | Ditulis sebagai jam `M:SS` / `H:MM:SS` di ekspor — importer mengurai ke detik |
| `Average percentage viewed (%)` | `retention_pct` | Rata-rata % durasi yang ditonton |
| `Shares` | `shares` | |
| `Subscribers` | `follower_gain` | Subscriber neto (naik − hilang) pada rentang tanggal ekspor |

**Yang TIDAK tersedia di ekspor ini:** `completion_pct` (persen yang
menonton sampai habis — TIDAK sama dengan rata-rata % ditonton; jangan
dihitung dari `avg_watch_s / duration_s`), `saves`, `hook`, `layout`,
`preset`, `varian`, `cut`, `skor QA`. Dikosongkan.

**Perangkap yang ditangani importer:** baris pertama `Total` dilewati;
ekspor dibatasi **500 video** per laporan (tanpa peringatan dari YouTube
— bila kanal punya >500 video, ekspor per rentang tanggal); metrik baru
final setelah **48–72 jam** (data 2–3 hari terakhir belum final).

**Status verifikasi:** kolom di atas didukung 3 sumber publik independen
(freecodecamp, thinkermetrics, exploremydata — semuanya mendeskripsikan
kolom `Table data.csv` yang sama). BUKAN dari ekspor akun sendiri, jadi
**cek header file nyata pertama kali** sebelum percaya penuh pada pemetaan
ini. Bila ada kolom yang tidak cocok, importer gagal dengan daftar header
yang ditemukan.

## 2. YouTube Analytics API — `youtube-analytics-api`

**Jalur:** pemilik akun menjalankan query Analytics API-nya sendiri
(dimensi `video`; metrik `views`, `averageViewDuration`,
`averagePercentageViewed`, `shares`, `subscribersGained`) lalu menyimpan
hasilnya sebagai CSV. **Skrip repo TIDAK memanggil API** — ia hanya
membaca file CSV lokal itu.

**Kolom yang dipakai:** `video` / `videoId` -> `clip_id`; `views`;
`averageViewDuration` (detik) -> `avg_watch_s`; `averagePercentageViewed`
-> `retention_pct`; `shares`; `subscribersGained` -> `follower_gain`;
`Video title` / `Video publish time` / `Duration` bila ada di file.

**Status verifikasi:** nama dimensi/metrik adalah nama RESMI YouTube
Analytics API (dokumentasi Google for Developers). `completion_pct`
tetap tidak tersedia lewat metrik ini — dikosongkan.

## 3. TikTok Studio — `tiktok-studio`

**Jalur unduh:** TikTok.com (desktop) → ikon profil → TikTok Studio →
Analytics → atur rentang tanggal → **Export Data** → CSV. Hanya tersedia
di desktop; aplikasi HP tidak memberi CSV. Jendela data bergulir
**60 hari** — ekspor yang terlewat tidak bisa diambil kembali.

**Kolom yang dipakai importer** (alias ditoleransi karena nama header
bervariasi per wilayah):

| Kolom ekspor (alias) | -> metrics-log |
|---|---|
| `Video title` / `Video name` / `Video caption` | `title` |
| `Video post time` / `Posted date` / `Date` | `posted_at` + `post_time_wib` |
| `Video duration` / `Duration` | `duration_s` |
| `Views` / `Video views` | `views` |
| `Average watch duration` / `Average time watched` | `avg_watch_s` (detik) |
| `Watched full video rate` | `completion_pct` |
| `Shares` | `shares` |
| `Favorites` / `Saves` | `saves` |
| `New followers` | `follower_gain` |
| `Video ID` | `clip_id` (bila tidak ada, importer membuat `TI-<n>` sementara + peringatan — isi ID asli manual) |

**Yang TIDAK tersedia:** `retention_pct` (TikTok tidak memberi retensi %
di ekspor; yang ada hanya rata-rata durasi + watched-full rate).
**Kurva retensi per-detik TIDAK ADA di ekspor TikTok** — lihat
[retention-curve.md](retention-curve.md).

**Status verifikasi:** jalur + isi file didukung 3 sumber publik
independen; **nama header pasti `[perlu-verifikasi]`** (sumber mencatat
`Video title` vs `Video name` antar ekspor dan antar wilayah). Bila
header file nyata berbeda, importer melaporkan kolom tak dikenal — tambah
aliasnya, jangan tebak.

## 4. Instagram / Meta Business Suite — `instagram-business-suite`

**Jalur unduh:** business.facebook.com (desktop) → pilih akun Instagram →
Insights → Content → filter Instagram → atur rentang tanggal → Export →
CSV. File konten = satu baris per Reel/post.

**Kolom yang dipakai importer:**

| Kolom ekspor (alias) | -> metrics-log |
|---|---|
| `Description` | `title` (caption Reel) |
| `Publication time` / `Publish time` | `posted_at` + `post_time_wib` |
| `Duration` | `duration_s` |
| `Views` | `views` |
| `Shares` | `shares` |
| `Saves` | `saves` |
| `Followers gained` | `follower_gain` |
| `Post ID` / `Permalink` | `clip_id` (bila tidak ada, `IG-<n>` sementara) |

`Reach` (bila ada di file) dicatat di `notes` sebagai `reach:<n>` — bukan
kolom metrics-log.

**Yang TIDAK tersedia:** `avg_watch_s`, `retention_pct`, `completion_pct`
(tidak ada di ekspor konten Business Suite; rata-rata durasi tonton Reels
hanya lewat Instagram Graph API — jalurnya `[perlu-verifikasi]`, belum
diuji di repo ini). Dikosongkan.

**Perangkap yang ditangani importer:** encoding file bisa **UTF-16**
(dicoba otomatis setelah utf-8-sig); tanggal/waktu memakai beberapa
format (dicoba berurutan, lihat `parse_datetime`).

**Status verifikasi:** jalur + kolom didukung 2 sumber publik independen
(instapipe, gainsty). **Nama header pasti `[perlu-verifikasi]`** — cek
file nyata pertama kali.

## 5. Yang TIDAK dilakukan importer (sengaja)

- **Tidak ada pemanggilan API.** YouTube Analytics API / TikTok Display
  API / Instagram Graph API butuh kredensial pemilik (OAuth). Bila suatu
  saat dibutuhkan, yang dibangun adalah skrip terpisah yang membaca token
  dari environment pemilik (BUKAN dari repo, BUKAN dari chat) — di luar
  cakupan upgrade ini (keputusan D5 di UPGRADE-PLAN.md: mulai dari ekspor
  CSV manual).
- **Tidak ada pengiriman data ke mana pun.** Semua pemrosesan lokal.
- **Tidak ada penebakan metrik.** Kolom yang tidak ada = kosong.

## 6. Perintah

```bash
# Deteksi format otomatis, cetak hasil ke stdout (cek dulu sebelum menulis)
python3 scripts/import_metrics.py ekspor.csv --age 48h

# Tulis ke file baru / tambahkan ke metrics-log (duplikat clip_id+platform dilewati)
python3 scripts/import_metrics.py ekspor.csv --format youtube-studio --age 7d --out metrics-baru.csv
python3 scripts/import_metrics.py ekspor.csv --format tiktok-studio --age 48h --append templates/metrics-log.csv

# Contoh file (SINTETIS, angka fiktif) untuk latihan — lihat templates/examples/README.md
python3 scripts/import_metrics.py templates/examples/youtube-studio-table-data-contoh.csv --format youtube-studio --age 48h
```
