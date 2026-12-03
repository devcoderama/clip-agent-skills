---
name: clip-qa-gate
description: Gerbang QA otomatis sebelum upload klip short-form — jalankan qa_check.py setelah render dan loudnorm untuk memeriksa durasi, resolusi, codec, frame hitam/beku, hening, loudness, clipping, dan caption di safe zone, lalu nilai rubrik 0-5 sebelum upload ke TikTok, Reels, atau Shorts.
version: 0.1.0
last_verified: 2026-12-04
---

# Clip QA Gate — Gerbang QA Sebelum Upload

> **Aturan tertinggi:** kebijakan campaign dan platform SELALU menang atas
> taktik growth. Bila taktik bertentangan dengan aturan campaign atau
> kebijakan platform, aturan campaign/platform yang dipakai.
> Satu-satunya sumber angka platform: `../../references/platform-specs.md`.
> Aturan hak cipta/etika: `../../references/policies.md`.
>
> **Kejujuran:** tidak ada skill atau teknik yang menjamin FYP/viral.
> Gerbang ini hanya memastikan klip **layak upload secara teknis dan patuh
> aturan** — distribusi tetap diukur setelah tayang, bukan dijanjikan di sini.
>
> Label fakta: `[teruji]` = dijalankan/diukur sendiri; `[dari-repo]` = klaim
> lama, belum diuji ulang; `[perlu-verifikasi]` = belum bisa dipastikan.

## Tujuan

Menahan klip cacat sebelum sampai ke penonton: satu perintah
(`qa_check.py`) memeriksa semua yang bisa diperiksa mesin, lalu rubrik
manual menilai yang hanya bisa dinilai manusia (hook, retention,
orisinalitas). Klip yang FAIL di gerbang ini **kembali ke edit, bukan
upload** — tanpa pengecualian "sekali ini saja".

## Kapan dipakai

- **Setelah render + loudnorm, SEBELUM upload apa pun** (Shorts, Reels,
  TikTok, submit Whop). Urutan pipeline:
  `youtube-clipping` (moments.json) → `clip-production` (render + caption
  ASS + loudnorm) → **clip-qa-gate (skill ini)** → upload.
- Setiap render ulang (perbaikan edit, ganti preset caption, ganti audio)
  = jalankan gerbang ini lagi dari awal. Jangan pakai laporan QA dari
  render lama untuk file baru.
- Dipakai untuk SEMUA klip, termasuk klip yang "cuma ganti satu kata
  caption" — satu baris ASS yang salah bisa menggeser semua caption.

## Input yang dibutuhkan

| Input | Wajib? | Keterangan |
|---|---|---|
| File video hasil render (`.mp4`) | Ya | 1080x1920, H.264, yuv420p, AAC — lihat `platform-specs.md` §4 `[dari-repo]` |
| File caption (`.ass`) | Ya bila klip pakai caption | Harus `PlayResX=1080`, `PlayResY=1920` eksplisit; preset di `config.example.yaml` (`shorts_only` tepi bawah y1500–1560, `cross_post` y≤1248) `[dari-repo]` |
| `moments.json` | Bila klip dari `youtube-clipping` | Berisi `start`/`end`/`score`/`alasan`/`hook`/`layout`/`risiko_hak_cipta` |
| Preset caption | Ya | `--caption-preset cross-post` (default, tayang di >1 platform) atau `shorts-only` (HANYA Shorts) |
| Aturan campaign aktif | Ya bila submit Whop | Audio live, teks wajib, durasi minimum, larangan watermark — brief campaign menang atas gerbang ini |

## Langkah

### 1. Siapkan file

Perintah di bawah `[teruji]` — dijalankan 4 Des 2026 (ffmpeg 8.1.2):

```bash
ls -la klip_final.mp4 caption.ass moments.json
```

Pastikan nama file final (bukan `render_v7_coba.mp4`) — laporan QA
mencatat nama file apa adanya; nama yang ambigu bikin laporan salah klip.

### 2. Jalankan gerbang otomatis

```bash
# [teruji]
python3 scripts/qa_check.py klip_final.mp4 \
  --ass caption.ass --moments moments.json \
  --caption-preset cross-post
```

Keluar: `0` = PASS, `1` = FAIL, `2` = error (file hilang / ffmpeg tidak
ada). Laporan tersimpan berdampingan dengan video:
`klip_final_qa_report.txt`, `klip_final_qa_report.json`,
`klip_final_contact_sheet.png`.

### 3. Baca laporan — perbaiki SEMUA FAIL

Cek otomatis yang dijalankan `qa_check.py` `[teruji — ffmpeg 8.1.2]`:

| Cek | Lolos bila | Bila FAIL |
|---|---|---|
| Durasi | ≥8 dtk (minimum campaign Whop) `[dari-repo]` | Perpanjang klip / pilih window lebih panjang |
| Resolusi | 1080x1920 | Render ulang `scale`+`crop` ke 9:16, jangan stretch |
| Codec + pix_fmt | H.264 + `yuv420p` | Encode ulang `-c:v libx264 -pix_fmt yuv420p -movflags +faststart` |
| fps | 24–60 (di luar itu WARN) `[dari-repo]` | Pertahankan fps sumber |
| Audio | Ada + codec AAC | Render ulang dengan audio (`-c:a aac -b:a 128k`) |
| `blackdetect` | Tidak ada hitam >0,5 dtk | Potong segmen hitam / perbaiki fade yang salah |
| `freezedetect` | Tidak ada beku >1 dtk | Ganti/potong segmen beku |
| `silencedetect` | Hening total ≤30% durasi dan jeda tunggal ≤3 dtk | Potong dead air, pertahankan hanya jeda dramatis |
| Loudness (`ebur128`) | Integrated −14 LUFS ±2 | Normalisasi ulang dua-pass `loudnorm` ke −14 LUFS `[dari-repo]` |
| True peak (`loudnorm` stats) | ≤ −1 dBTP `[dari-repo]` | Turunkan gain / `loudnorm TP=-1` |
| Clipping (`volumedetect`) | `max_volume` ≤ −1 dB (WARN −1 s.d. −0,5 dB, FAIL ≥ −0,5 dB) | Turunkan gain, periksa ducking SFX/musik |
| Caption ASS | PlayRes 1080/1920, tepi bawah estimasi ≤ batas preset, maks 2 baris/event | Naikkan `MarginV` / pecah chunk caption |
| `moments.json` | Field wajib lengkap, `start`/`end` di dalam durasi | Lengkapi di `youtube-clipping` |
| Contact sheet | Frame 0, 1, 3, tengah, akhir berhasil diekstrak | Cek ffmpeg bisa ekstrak frame |

**Cara jujur cek caption [dari-repo]:** script TIDAK mengukur piksel teks
di frame — itu estimasi dari file ASS (tepi bawah = `1920 − MarginV`;
tinggi blok ≈ jumlah baris × `FontSize` × 1,2). Estimasi benar bila style
dipakai apa adanya (tanpa override `\pos`/`\move`/`\fs` per baris).
Kepastian hanya dari cek frame (langkah 4). Bila ada override posisi,
script menandai baris itu dan minta cek manual.

**Yang TIDAK bisa dicek otomatis:** apakah frame hook terbaca tanpa suara,
apakah retention bertahan, apakah klip terasa orisinal. Itu tugas rubrik
langkah 5 — jangan klaim "QA lolos" hanya dari laporan mesin.

### 4. Lihat contact sheet (wajib, 60 detik)

Buka `klip_final_contact_sheet.png` — 5 frame: detik **0, 1, 3, tengah,
akhir**. Tanyakan pada tiap frame:

1. **Detik 0–1:** apakah hook terbaca TANPA suara? (teks hook jelas,
   wajah/subjek dalam safe zone, bukan frame hitam/blur).
2. **Detik 3:** apakah penonton sudah tahu "ini video tentang apa"?
3. **Tengah:** apakah caption masih di dalam safe zone (tidak ketutup UI)?
   Bandingkan dengan overlay panduan safe zone di `platform-specs.md` §2.
4. **Akhir:** apakah ending mendorong replay/loop, bukan outro panjang?
5. Semua frame: adakah teks terpotong, wajah terpotong, atau artefak render?

Bila satu jawaban "tidak" — kembali ke edit, meski laporan mesin PASS.

### 5. Nilai rubrik manual (0–5 per item)

Nilai sendiri (atau minta reviewer kedua) **sambil menonton klip dengan
suara mati DAN dengan suara**. Skor 0 = gagal total, 3 = cukup, 5 = kuat.

| # | Item | 0 berarti | 5 berarti |
|---|---|---|---|
| 1 | Hook (1–3 dtk) | Tidak jelas apa videonya | Momen terkuat di depan, terbaca tanpa suara |
| 2 | Retention | Ingin skip sebelum detik 5 | Pattern interrupt tiap ±2–4 dtk mengikuti isi, tanpa dead air |
| 3 | Caption | Tidak terbaca / keluar safe zone / >2 baris | Terbaca di HP kecil, ≤2 baris, 3–5 kata/chunk, di safe zone |
| 4 | Audio | Dialog tenggelam / clipping / hening panjang | Dialog jelas, SFX/musik di-ducking, loudness −14 LUFS |
| 5 | Orisinalitas | Repost mentah / template repetitif tanpa nilai tambah | Edit transformatif: reframing, pacing, konteks baru |
| 6 | Kepatuhan campaign | Melanggar brief (audio diganti, teks wajib hilang, watermark) | Semua checklist brief terpenuhi; brief menang atas taktik |

**Ambang (mengikat):**

- **Total <18 dari 30 → kembali ke edit, bukan upload.**
- **Item mana pun = 0 → kembali ke edit, bukan upload** (berapa pun totalnya).
- Total 18–23 → perbaiki item terlemah dulu, lalu nilai ulang.
- Total ≥24 DAN `qa_check.py` PASS → boleh upload.

Catat skor + alasan tiap item di laporan (lihat § Output). Skor tanpa
alasan = tidak dihitung; "feeling bagus" bukan skor.

### 6. Keputusan akhir + catat

- **PASS + rubrik ≥24 → upload.** Simpan laporan QA + skor rubrik
  bersama file final (jangan hapus — dipakai loop belajar).
- **FAIL / rubrik <18 / ada item 0 → kembali ke edit.** Catat kegagalan
  (cek apa yang FAIL + skor rubrik) ke
  [`../clip-performance-loop/SKILL.md`](../clip-performance-loop/SKILL.md)
  agar pola kegagalan berulang terlihat di analisis mingguan.
- Jangan upload "dulu, perbaiki nanti" — klip yang sudah tayang dengan
  cacat teknis merusak sinyal retention yang dipakai loop belajar.

## Output & kriteria lulus

- `klip_final_qa_report.txt` — verdict PASS/FAIL + hasil per cek + alasan
  tiap FAIL + saran perbaikan. Verdict FAIL bila ADA SATU cek FAIL.
- `klip_final_qa_report.json` — hasil yang sama, machine-readable
  (untuk tracker/loop belajar).
- `klip_final_contact_sheet.png` — 5 frame (0, 1, 3, tengah, akhir).
- Skor rubrik 0–5 × 6 item + alasan per item (di laporan / tracker).

**Kriteria lulus gerbang ini:** `qa_check.py` verdict PASS (boleh ada WARN
yang sudah dibaca dan diterima sadar) DAN rubrik total ≥24 DAN tidak ada
item rubrik = 0. Satu syarat tidak terpenuhi = belum lulus.

## Perangkap

- **Laporan QA dari render lama dipakai untuk file baru.** Nama file sama,
  isi beda. Selalu jalankan ulang setelah render ulang.
- **Caption "kelihatan aman" di editor tapi FAIL di HP.** Editor pakai
  PlayRes default libass (384x288) bila ASS tidak eksplisit 1080/1920 —
  `FontSize` diskala ±6,67x `[dari-repo]`. Selalu cek PlayRes + contact sheet.
- **Preset caption salah.** Klip cross-post dicek dengan preset
  `shorts-only` (lolos palsu di TikTok/Reels) atau sebaliknya. Default =
  `cross-post` bila ragu.
- **Loudness diukur dari file SEBELUM loudnorm.** Urutan: render →
  loudnorm → QA. QA atas file pra-loudnorm mengukur angka yang salah.
- **Blackdetect/false positive pada dip-to-black disengaja.** Hitam
  0,15–0,3 dtk (transisi) itu WARN, bukan FAIL — ambang FAIL >0,5 dtk.
  Sebaliknya, fade in+out yang salah bikin video hitam/putih hampir
  penuh — itu FAIL dan harus diperbaiki, bukan diterima.
- **Suara "kedengaran oke" di speaker laptop.** Clipping dan dialog
  tenggelam baru terdengar di HP / earphone. Percaya angka
  (`volumedetect`, `ebur128`), bukan telinga di satu perangkat.
- **Contact sheet tidak dibuka.** Gerbang otomatis TIDAK menilai hook.
  Skip langkah 4 = skip setengah gerbang.
- **Rubrik dinilai sambil membaca naskah, bukan menonton.** Nilai sambil
  menonton klip bisu + bersuara, seperti penonton pertama kali.

## Larangan etika (eksplisit — berlaku untuk skill ini)

- TIDAK ADA fake engagement / fake views — QA tidak boleh dipakai untuk
  memoles klip yang views-nya dibeli.
- TIDAK ADA judul/thumbnail menyesatkan — hook di rubrik dinilai dari isi
  klip yang sebenarnya, bukan janji yang tidak ditepati.
- TIDAK ADA repost video orang lain tanpa transformasi (rubrik item 5 = 0).
- TIDAK ADA musik berhak cipta tanpa izin.
- TIDAK ADA konten AI "slop" massal (template repetitif tanpa nilai tambah).
- TIDAK ADA klaim palsu di formulir campaign.
- TIDAK ADA penyimpanan / penebakan / pengiriman ulang kode login / OTP.
  Login selalu dilakukan pemilik akun sendiri; gerbang ini tidak pernah
  meminta atau memakai kredensial.
- Jangan tulis "pasti FYP/viral" di laporan QA atau di mana pun.

## Referensi

- Angka platform + safe zone + loudness:
  [`../../references/platform-specs.md`](../../references/platform-specs.md)
- Hak cipta, orisinalitas, etika:
  [`../../references/policies.md`](../../references/policies.md)
- Preset caption + konfigurasi:
  [`../../config.example.yaml`](../../config.example.yaml) dan preset caption
  [`../clip-production/references/caption-preset.md`](../clip-production/references/caption-preset.md).
- Script gerbang: [`scripts/qa_check.py`](scripts/qa_check.py)
  (stdlib + ffmpeg/ffprobe saja; tanpa PIL/numpy).
- Riset momen + `moments.json`: `../youtube-clipping/SKILL.md`
- Render + caption ASS + loudnorm: `../clip-production/SKILL.md`
- Pencatatan kegagalan QA + analisis mingguan:
  [`../clip-performance-loop/SKILL.md`](../clip-performance-loop/SKILL.md).
