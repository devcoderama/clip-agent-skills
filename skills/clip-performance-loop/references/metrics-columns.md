# Definisi Kolom metrics-log.csv

> Satu baris = satu klip di satu platform. Klip yang sama tayang di
> Shorts dan Reels = dua baris. Jam posting dalam WIB. File:
> [`templates/metrics-log.csv`](../templates/metrics-log.csv).
>
> `last_verified: 2026-12-04`.

## 1. Kolom identitas + variabel eksperimen

| Kolom | Arti | Nilai |
|---|---|---|
| `clip_id` | ID unik klip | Format bebas, konsisten (mis. `CONTOH-001`; dari impor: ID video / Post ID platform) |
| `title` | Judul klip | Generik pada contoh; jangan pakai judul asli di template |
| `platform` | Platform tayang | `shorts` / `tiktok` / `reels` |
| `posted_at` / `post_time_wib` | Tanggal (`YYYY-MM-DD`) / jam posting WIB (`HH:MM`) | |
| `hook` | Teks hook ≤3 detik, dikodekan singkat | Mis. `pertanyaan`, `kejutan`, `angka` |
| `hook_variant` | **(baru §5.7)** Varian hook yang diuji | `A` / `B` / `C`, atau teks singkat varian. Satu variabel berubah per klip — jangan ganti hook + jam + durasi sekaligus |
| `duration_s` | Durasi klip (detik) | |
| `layout` | Layout klip | `v3-split` / `vertical-crop` / `split-dua` / `blur-bg` / lainnya |
| `caption_preset` | Preset caption | `shorts-only` / `cross-post` (lihat [platform-specs.md](../../../references/platform-specs.md) §2.4) |
| `style_preset` | **(baru §5.7)** Gaya/preset edit yang dipakai | Nilai bebas, konsisten — mis. `standar`, `podcast-clean`, `gaming-hype`, `musik-perform`, `storytelling` (nama gaya dari `editing-advanced/styles/`) |
| `cut_count` | **(baru §5.7)** Jumlah cut dalam klip | Integer (0 bila satu take tanpa potongan). Dipakai untuk korelasi pacing vs completion |
| `qa_score` | **(baru §5.7)** Skor QA gate | Angka 0–30 (boleh `27/30` — importer/skrip mengambil pembilangnya). Ambang lolos ≥18 (clip-qa-gate) |

## 2. Kolom metrik (dari analytics platform — salin persis, jangan dibulatkan)

| Kolom | Arti |
|---|---|
| `views`, `avg_watch_s`, `retention_pct`, `completion_pct`, `shares`, `saves`, `follower_gain` | Angka dari analytics platform |
| `metric_age` | **(baru §5.7)** Umur snapshot metrik pada baris ini: `24h` / `48h` / `7d`. Angka di satu baris = SATU umur — jangan campur umur dalam satu perbandingan. Kalibrasi bobot rubrik hanya memakai baris `7d` |

**Aturan pencatatan:** isi satu baris saat klip diposting (identitas +
variabel + `qa_result`), kembali pada **24 jam, 48 jam, dan 7 hari**
untuk mengisi metrik. Bila analytics tidak menampilkan satu metrik,
kosongkan kolomnya dan tulis alasannya di `notes` — jangan isi 0 dan
jangan tebak angkanya `[perlu-verifikasi]` (ketersediaan metrik per
platform belum dipetakan lengkap).

**Angka yang dicatat di `notes` (format yang dibaca skrip):**

- **Skor rubrik momen asal** (dari `moments.json`, untuk kalibrasi):
  `skor-hook:16, skor-emosi:14, skor-mandiri:12, skor-payoff:12,
  skor-kutip:7, skor-visual:8, skor-risiko:10` — ketujuh kriteria
  rubrik youtube-clipping (rentang: hook 0–20, emosi 0–20, mandiri
  0–15, payoff 0–15, kutip 0–10, visual 0–10, risiko 0–10).
  `analyze_metrics.py` membaca token ini untuk usulan kalibrasi.
- **Umur metrik** (bila `metric_age` kosong, mis. baris lama): tulis
  `metrik 7 hari` / `metrik 48 jam` di notes — tapi kalibrasi hanya
  menghitung kolom `metric_age = 7d`, jadi isi kolomnya bila bisa.

## 3. Kolom QA + Whop

| Kolom | Arti |
|---|---|
| `qa_result` | `PASS` / `FAIL:<alasan>` (mis. `FAIL:caption-keluar-safe-zone`). Klip gagal QA tetap dicatat barisnya — metrik dikosongkan |
| `notes` | Catatan bebas (alasan metrik kosong, perbaikan setelah FAIL, skor rubrik — lihat §2) |
| `campaign`, `submission_id`, `payout_estimate_usd`, `payout_actual_usd` | Merujuk ke tracker Whop (lihat SKILL.md §6). Estimasi BUKAN janji bayar |

## 4. Privasi

Jangan tulis email, nama akun, atau nama channel asli di metrics-log
atau review. Data contoh harus generik/fiktif dan diberi label CONTOH.
